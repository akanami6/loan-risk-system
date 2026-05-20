"""客户管理 API — 客户 CRUD 操作"""
import json
from flask import Blueprint, request
from app.extensions import limiter
from app.repository import CustomerRepository
from app.services.risk_engine import RiskEngine
from app.middleware.auth import jwt_required
from app.utils.response import success, error, paginated
from app.utils.errors import NotFoundError, ValidationError
from app.utils.validators import validate_customer_input

customers_bp = Blueprint("customers", __name__, url_prefix="/api/customers")


# ==================== 客户列表 ====================

@customers_bp.route("", methods=["GET"])
@jwt_required
def get_customers():
    """获取客户列表（分页 + 搜索 + 筛选）"""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    search = request.args.get("search", "").strip()
    risk_level = request.args.get("risk_level", "").strip()

    items, total = CustomerRepository.find_all(
        search=search, risk_level=risk_level, page=page, per_page=per_page
    )

    return paginated(
        [c.to_dict() for c in items],
        total=total, page=page, per_page=per_page,
    )


# ==================== 客户详情 ====================

@customers_bp.route("/<int:customer_id>", methods=["GET"])
@jwt_required
def get_customer(customer_id):
    """获取单个客户详情（含 AI 分析）"""
    customer = CustomerRepository.find_by_id(customer_id)
    if not customer:
        raise NotFoundError("客户不存在")
    return success(customer.to_dict(include_analysis=True))


# ==================== 新增客户 ====================

@customers_bp.route("", methods=["POST"])
@jwt_required
def create_customer():
    """新增客户 — 自动计算风险评分"""
    data = request.get_json(silent=True)
    if not data:
        raise ValidationError("请提供客户信息")

    # 参数校验
    is_valid, err_msg = validate_customer_input(data, is_update=False)
    if not is_valid:
        raise ValidationError(err_msg)

    # 计算风险评分
    score = RiskEngine.calculate({
        "age": data["age"],
        "monthly_income": data["monthly_income"],
        "debt_amount": data.get("debt_amount", 0),
        "credit_score": data["credit_score"],
        "late_payments": data.get("late_payments", 0),
        "job_stability": data["job_stability"],
    })

    # 创建客户
    customer = CustomerRepository.create({
        "name": data["name"],
        "age": data["age"],
        "gender": data.get("gender", "未知"),
        "phone": data.get("phone", ""),
        "id_card": data.get("id_card", ""),
        "monthly_income": data["monthly_income"],
        "debt_amount": data.get("debt_amount", 0),
        "credit_score": data["credit_score"],
        "late_payments": data.get("late_payments", 0),
        "job_stability": data["job_stability"],
        "employment_type": data.get("employment_type", ""),
        "risk_score": score["risk_score"],
        "risk_level": score["risk_level"],
        "risk_advice": score["risk_advice"],
        "feature_scores": json.dumps(score["feature_scores"], ensure_ascii=False),
    })

    return success(customer.to_dict(include_analysis=True), "创建成功", code=201)


# ==================== 更新客户 ====================

@customers_bp.route("/<int:customer_id>", methods=["PUT"])
@jwt_required
def update_customer(customer_id):
    """更新客户信息 — 重新计算风险评分"""
    customer = CustomerRepository.find_by_id(customer_id)
    if not customer:
        raise NotFoundError("客户不存在")

    data = request.get_json(silent=True)
    if not data:
        raise ValidationError("请提供更新信息")

    # 参数校验
    is_valid, err_msg = validate_customer_input(data, is_update=True)
    if not is_valid:
        raise ValidationError(err_msg)

    # 更新字段（白名单）
    allowed = ["name", "age", "gender", "phone", "id_card",
               "monthly_income", "debt_amount", "credit_score",
               "late_payments", "job_stability", "employment_type"]
    CustomerRepository.update(customer, {k: v for k, v in data.items() if k in allowed})

    # 重新计算风险评分
    score = RiskEngine.calculate({
        "age": customer.age,
        "monthly_income": customer.monthly_income,
        "debt_amount": customer.debt_amount,
        "credit_score": customer.credit_score,
        "late_payments": customer.late_payments,
        "job_stability": customer.job_stability,
    })

    update_data = {
        "risk_score": score["risk_score"],
        "risk_level": score["risk_level"],
        "risk_advice": score["risk_advice"],
        "feature_scores": json.dumps(score["feature_scores"], ensure_ascii=False),
    }
    CustomerRepository.update(customer, update_data)

    return success(customer.to_dict(include_analysis=True), "更新成功")


# ==================== 删除客户 ====================

@customers_bp.route("/<int:customer_id>", methods=["DELETE"])
@jwt_required
def delete_customer(customer_id):
    """删除客户"""
    customer = CustomerRepository.find_by_id(customer_id)
    if not customer:
        raise NotFoundError("客户不存在")
    CustomerRepository.delete(customer)
    return success(message="删除成功")
