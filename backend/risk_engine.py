"""贷款风控评分管理系统 - 风控评分引擎

采用加权评分卡模型，根据6个特征维度计算综合风险评分(0-1000分)。
评分越高，风险越低，客户越优质。
"""


def calculate_risk_score(customer_data):
    """
    计算客户风险评分

    参数:
        customer_data: dict, 包含 age, monthly_income, debt_amount,
                       credit_score, late_payments, job_stability

    返回:
        dict: {risk_score, risk_level, risk_advice, feature_scores}
    """
    # ============ 1. 年龄评分（权重15%，满分150分） ============
    age = customer_data.get("age", 0)
    if 25 <= age <= 45:
        age_score = 150  # 25-45岁是黄金年龄
    elif 18 <= age < 25:
        age_score = 100  # 较年轻，收入不稳定
    elif 45 < age <= 55:
        age_score = 120  # 中年偏大
    elif 55 < age <= 65:
        age_score = 70   # 接近退休
    elif age > 65:
        age_score = 30   # 已退休
    else:
        age_score = 0

    # ============ 2. 月收入评分（权重25%，满分250分） ============
    income = customer_data.get("monthly_income", 0)
    if income >= 30000:
        income_score = 250
    elif income >= 20000:
        income_score = 220
    elif income >= 15000:
        income_score = 180
    elif income >= 10000:
        income_score = 140
    elif income >= 5000:
        income_score = 90
    elif income >= 3000:
        income_score = 50
    else:
        income_score = 10

    # ============ 3. 负债收入比评分（权重25%，满分250分） ============
    debt = customer_data.get("debt_amount", 0)
    dti_ratio = (debt / income * 100) if income > 0 else 100  # 负债收入比(%)

    if dti_ratio <= 30:
        debt_score = 250  # 负债可控
    elif dti_ratio <= 50:
        debt_score = 200  # 略有压力
    elif dti_ratio <= 70:
        debt_score = 130  # 压力较大
    elif dti_ratio <= 100:
        debt_score = 60   # 负债过高
    else:
        debt_score = 10   # 严重透支

    # ============ 4. 信用分评分（权重20%，满分200分） ============
    credit = customer_data.get("credit_score", 0)
    if credit >= 750:
        credit_score = 200  # 信用优秀
    elif credit >= 650:
        credit_score = 160  # 信用良好
    elif credit >= 550:
        credit_score = 110  # 信用一般
    elif credit >= 400:
        credit_score = 50   # 信用较差
    else:
        credit_score = 10   # 信用极差

    # ============ 5. 逾期次数评分（权重10%，满分100分） ============
    late = customer_data.get("late_payments", 0)
    if late == 0:
        late_score = 100
    elif late == 1:
        late_score = 70
    elif late == 2:
        late_score = 45
    elif late <= 4:
        late_score = 20
    else:
        late_score = 0

    # ============ 6. 工作稳定性评分（权重5%，满分50分） ============
    stability = customer_data.get("job_stability", 1)
    stability = max(1, min(5, stability))  # 限制在1-5之间
    stability_score = stability * 10  # 1级=10分, 5级=50分

    # ============ 综合评分 ============
    risk_score = age_score + income_score + debt_score + credit_score + late_score + stability_score
    risk_score = max(0, min(1000, risk_score))  # 限制在0-1000

    # ============ 风险等级分类 ============
    if risk_score >= 850:
        risk_level = "A"
    elif risk_score >= 700:
        risk_level = "B"
    elif risk_score >= 550:
        risk_level = "C"
    elif risk_score >= 400:
        risk_level = "D"
    else:
        risk_level = "E"

    # ============ 风控建议 ============
    risk_advice = generate_advice(risk_level, {
        "dti_ratio": dti_ratio,
        "late_payments": late,
        "credit_score": credit,
    })

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "risk_advice": risk_advice,
        "feature_scores": {
            "年龄": age_score,
            "月收入": income_score,
            "负债收入比": debt_score,
            "信用分": credit_score,
            "逾期次数": late_score,
            "工作稳定性": stability_score,
        },
    }


def generate_advice(risk_level, details):
    """根据风险等级生成风控建议"""
    advice_map = {
        "A": "【建议放款】该客户信用状况优秀，还款能力强，建议优先放款。可给予较高额度和优惠利率。",
        "B": "【谨慎放款】该客户信用状况良好，可在常规审核后放款。建议设置合理额度，定期跟踪还款情况。",
        "C": "【加强审核】该客户存在一定风险因素，建议：1) 要求提供更多收入证明；2) 适当降低贷款额度；3) 提高利率以覆盖风险。",
        "D": "【严格控制】该客户风险较高，建议：1) 要求提供担保人或抵押物；2) 大幅降低贷款额度；3) 详细核实工作与收入情况。",
        "E": "【建议拒绝】该客户风险过高，不建议放款。如确需放款，必须提供足额抵押物和第三方担保。",
    }
    return advice_map.get(risk_level, "暂无建议")
