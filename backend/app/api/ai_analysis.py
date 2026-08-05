"""AI 分析 API — 支持单次调用 + Agent 多轮 Tool Loop 双模式"""
import json
from flask import Blueprint, request
from app.extensions import limiter
from app.repository import CustomerRepository
from app.services.risk_engine import RiskEngine
from app.services.ai_service import AIService
from app.services.agent.orchestrator import AgentOrchestrator
from app.middleware.auth import jwt_required
from app.utils.response import success, error
from app.utils.errors import NotFoundError
from flask import current_app

ai_bp = Blueprint("ai", __name__, url_prefix="/api/customers")


def _run_single_call(customer, score):
    """单次调用模式（原逻辑）"""
    result = AIService.generate_report(customer, score)
    return result


def _run_agent_mode(customer_id):
    """Agent 多轮 Tool Loop 模式"""
    agent_result = AgentOrchestrator.run(customer_id)
    return {
        "report": agent_result.report,
        "report_text": agent_result.report_text,
        "source": agent_result.source,
        "model": agent_result.model,
        "provider": agent_result.source,
        "mode": "agent",
        "turns": agent_result.turns,
        "tool_calls_log": agent_result.tool_calls_log,
        "reasoning_chain": agent_result.reasoning_chain,
        "total_latency_ms": agent_result.total_latency_ms,
        "message": agent_result.message,
    }


@ai_bp.route("/<int:customer_id>/ai-analysis", methods=["POST"])
@jwt_required
@limiter.limit(lambda: current_app.config.get("RATELIMIT_AI_ANALYSIS", "5 per minute"))
def generate_ai_analysis(customer_id):
    """调用 AI 生成风控分析报告

    模式选择（Query Param）:
      ?mode=single  — 单次 LLM 调用 + 结构化输出（默认，向后兼容）
      ?mode=agent   — Agent 多轮 Tool Loop（4 工具 + 推理链）

    安全机制:
      - JWT 认证 + IP 限流
      - API Key 仅在后端使用
      - Token 超限检查
      - 异常自动降级到规则引擎
    """
    mode = request.args.get("mode", "single")

    customer = CustomerRepository.find_by_id(customer_id)
    if not customer:
        raise NotFoundError("客户不存在")

    if mode == "agent":
        # ── Agent 模式 ──
        result = _run_agent_mode(customer_id)

        # 持久化
        customer.ai_analysis = result["report_text"]
        customer.feature_scores = json.dumps({
            "_ai_report": result["report"],
            "_ai_source": result["source"],
            "_ai_model": result["model"],
            "_ai_mode": "agent",
            "_ai_turns": result["turns"],
            "_ai_tool_calls": result["tool_calls_log"],
            "_ai_reasoning_chain": result["reasoning_chain"],
        }, ensure_ascii=False)
        from app.extensions import db
        db.session.commit()

        return success(result, "Agent 分析完成")

    else:
        # ── 单次调用模式（原逻辑，完全兼容） ──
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

        result = _run_single_call(customer, score)

        # 持久化
        customer.ai_analysis = result["report_text"]
        customer.feature_scores = json.dumps({
            "_ai_report": result["report"],
            "_ai_source": result["source"],
            "_ai_model": result["model"],
            "_ai_mode": "single",
        }, ensure_ascii=False)
        from app.extensions import db
        db.session.commit()

        return success({
            "report": result["report"],
            "ai_analysis": result["report_text"],
            "source": result["source"],
            "model": result["model"],
            "provider": result["provider"],
            "mode": "single",
            "message": result.get("message", ""),
        }, "AI 分析完成")
