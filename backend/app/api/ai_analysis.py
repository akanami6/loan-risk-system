"""AI 分析 API — 调用 LLM 生成风控报告"""
import json
from flask import Blueprint, request
from app.extensions import limiter
from app.repository import CustomerRepository
from app.services.risk_engine import RiskEngine
from app.services.ai_service import AIService
from app.middleware.auth import jwt_required
from app.utils.response import success, error
from app.utils.errors import NotFoundError
from flask import current_app

ai_bp = Blueprint("ai", __name__, url_prefix="/api/customers")


@ai_bp.route("/<int:customer_id>/ai-analysis", methods=["POST"])
@jwt_required
@limiter.limit(lambda: current_app.config.get("RATELIMIT_AI_ANALYSIS", "5 per minute"))
def generate_ai_analysis(customer_id):
    """调用 LLM 生成结构化风控分析报告

    安全机制:
      - JWT 认证 + IP 限流
      - API Key 仅在后端使用
      - Token 超限检查
      - 异常自动降级到规则引擎
    """
    customer = CustomerRepository.find_by_id(customer_id)
    if not customer:
        raise NotFoundError("客户不存在")

    # 重新计算评分
    score = RiskEngine.calculate({
        "age": customer.age,
        "monthly_income": customer.monthly_income,
        "debt_amount": customer.debt_amount,
        "credit_score": customer.credit_score,
        "late_payments": customer.late_payments,
        "job_stability": customer.job_stability,
    })

    # Token 预算检查
    input_est = int(len(str(customer.__dict__)) * 0.7)
    if input_est > 3000:
        return error("输入数据超出 Token 预算", code=413)

    # 调用 AI 服务
    result = AIService.generate_report(customer, score)

    # 持久化
    customer.ai_analysis = result["report_text"]
    customer.feature_scores = json.dumps({
        **score["feature_scores"],
        "_ai_report": result["report"],
        "_ai_source": result["source"],
        "_ai_model": result["model"],
    }, ensure_ascii=False)
    from app.extensions import db
    db.session.commit()

    return success({
        "report": result["report"],
        "ai_analysis": result["report_text"],
        "source": result["source"],
        "model": result["model"],
        "provider": result["provider"],
        "message": result.get("message", ""),
    }, "AI 分析完成")
