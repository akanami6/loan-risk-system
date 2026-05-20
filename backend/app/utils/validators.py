"""请求参数校验工具 — 减少路由层重复的校验逻辑"""


def validate_required(data, fields):
    """校验必填字段，返回缺失字段列表"""
    missing = [f for f in fields if f not in data or data[f] in [None, ""]]
    return missing


def validate_range(value, min_val, max_val, field_name="值"):
    """校验数值范围，返回错误信息或 None"""
    if value is None:
        return f"{field_name}不能为空"
    if not isinstance(value, (int, float)):
        return f"{field_name}必须为数字"
    if value < min_val or value > max_val:
        return f"{field_name}需在 {min_val}-{max_val} 之间"
    return None


def validate_customer_input(data, is_update=False):
    """校验客户信息输入，返回 (is_valid, error_message)

    Args:
        data: 请求体 JSON
        is_update: True=更新操作（部分字段可选）, False=创建操作（全部必填）
    """
    if is_update:
        # 更新操作：只校验提供的字段
        errors = []
        if "age" in data:
            err = validate_range(data["age"], 1, 120, "年龄")
            if err: errors.append(err)
        if "monthly_income" in data:
            if data["monthly_income"] < 0:
                errors.append("月收入不能为负数")
        if "credit_score" in data:
            err = validate_range(data["credit_score"], 0, 950, "信用分")
            if err: errors.append(err)
        if "job_stability" in data:
            err = validate_range(data["job_stability"], 1, 5, "工作稳定性")
            if err: errors.append(err)
        return (len(errors) == 0, "; ".join(errors) if errors else None)
    else:
        # 创建操作：全部必填
        required = ["name", "age", "monthly_income", "credit_score", "job_stability"]
        missing = validate_required(data, required)
        if missing:
            return (False, f"缺少必填字段: {', '.join(missing)}")

        errors = []
        err = validate_range(data["age"], 1, 120, "年龄")
        if err: errors.append(err)
        if data["monthly_income"] < 0:
            errors.append("月收入不能为负数")
        err = validate_range(data["credit_score"], 0, 950, "信用分")
        if err: errors.append(err)
        err = validate_range(data["job_stability"], 1, 5, "工作稳定性")
        if err: errors.append(err)
        return (len(errors) == 0, "; ".join(errors) if errors else None)
