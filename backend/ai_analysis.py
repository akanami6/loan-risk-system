"""贷款风控评分管理系统 - AI 智能风险分析引擎

基于规则引擎 + 特征贡献度分析，生成专业的中文风控分析报告。
模拟 AI 风控模型的决策解释能力。
"""


def generate_ai_analysis(customer, score_result):
    """
    生成 AI 风险分析报告

    参数:
        customer: Customer 模型实例
        score_result: risk_engine 返回的评分结果字典

    返回:
        str: 格式化的中文分析报告
    """
    feature_scores = score_result["feature_scores"]
    risk_score = score_result["risk_score"]
    risk_level = score_result["risk_level"]
    risk_advice = score_result["risk_advice"]

    # 找出最强和最弱特征
    sorted_features = sorted(feature_scores.items(), key=lambda x: x[1], reverse=True)
    best_feature = sorted_features[0]
    worst_feature = sorted_features[-1]

    # 负债收入比计算
    income = customer.monthly_income
    debt = customer.debt_amount
    dti_ratio = round(debt / income * 100, 1) if income > 0 else 100

    # 年龄评估
    age_assessment = _assess_age(customer.age)

    # 收入评估
    income_assessment = _assess_income(customer.monthly_income)

    # 信用评估
    credit_assessment = _assess_credit(customer.credit_score)

    # 逾期评估
    late_assessment = _assess_late(customer.late_payments)

    # 工作评估
    job_assessment = _assess_job(customer.job_stability, customer.employment_type)

    # 生成完整分析报告
    analysis = f"""
╔══════════════════════════════════════════════════════════════╗
║              贷 款 风 控 智 能 分 析 报 告                     ║
╚══════════════════════════════════════════════════════════════╝

📊 【综合评估】
  风险评分：{risk_score} / 1000 分
  风险等级：{risk_level} 级（{'低风险，建议放款' if risk_level in 'AB' else '中等风险，需审核' if risk_level == 'C' else '高风险，慎重决策'}）
  负债收入比：{dti_ratio}%（{'健康' if dti_ratio <= 30 else '偏高' if dti_ratio <= 50 else '过高'}）

📈 【各维度特征分析】

  1️⃣  年龄因素（权重15%）
     客户年龄 {customer.age} 岁 → {age_assessment}
     得分：{feature_scores['年龄']} / 150

  2️⃣  收入水平（权重25%）
     月收入 {income:.0f} 元 → {income_assessment}
     得分：{feature_scores['月收入']} / 250

  3️⃣  负债情况（权重25%）
     总负债 {debt:.0f} 元，负债收入比 {dti_ratio}% → {'负债水平可控' if dti_ratio <= 30 else '存在一定还款压力' if dti_ratio <= 50 else '负债过高，还款压力大'}
     得分：{feature_scores['负债收入比']} / 250

  4️⃣  信用历史（权重20%）
     信用分 {customer.credit_score} → {credit_assessment}
     得分：{feature_scores['信用分']} / 200

  5️⃣  逾期记录（权重10%）
     逾期 {customer.late_payments} 次 → {late_assessment}
     得分：{feature_scores['逾期次数']} / 100

  6️⃣  工作稳定性（权重5%）
     稳定性 {customer.job_stability}/5 级，{customer.employment_type or '未知行业'} → {job_assessment}
     得分：{feature_scores['工作稳定性']} / 50

🎯 【关键发现】

  ✅ 最佳维度：{best_feature[0]}（得分 {best_feature[1]} 分）
     该维度表现优秀，是客户的主要加分项。

  ⚠️  最弱维度：{worst_feature[0]}（得分 {worst_feature[1]} 分）
     该维度是客户的主要风险来源，建议重点审查。

💡 【风控建议】

  {risk_advice}

📋 【审核要点】
  • 核实收入证明的真实性（银行流水 / 工资单）
  • 查询央行征信报告，确认逾期记录
  • 验证工作单位及职位的真实性
  • 评估借款用途的合理性

══════════════════════════════════════════════════════════════
  报告生成时间：由 AI 风控引擎自动生成  |  仅供参考，最终决策需人工审核
══════════════════════════════════════════════════════════════
"""
    return analysis.strip()


# ==================== 各维度辅助评估函数 ====================

def _assess_age(age):
    if 25 <= age <= 45:
        return "处于职业黄金年龄段，收入稳定，还款能力较强"
    elif 18 <= age < 25:
        return "较年轻，职业发展初期，收入增长潜力大但当前不够稳定"
    elif 45 < age <= 55:
        return "中年阶段，收入稳定但未来收入增长空间有限"
    elif 55 < age <= 65:
        return "接近退休年龄，未来收入可能下降，需关注还款持续性"
    else:
        return "已超过常规工作年龄，还款能力存疑"


def _assess_income(income):
    if income >= 30000:
        return "高收入群体，还款能力极强"
    elif income >= 20000:
        return "中高收入，还款能力充裕"
    elif income >= 10000:
        return "中等收入，具备正常还款能力"
    elif income >= 5000:
        return "中低收入，需控制贷款额度"
    else:
        return "低收入，还款能力较弱"


def _assess_credit(credit):
    if credit >= 750:
        return "信用记录优秀，历史还款表现良好"
    elif credit >= 650:
        return "信用记录良好，偶有轻微逾期但总体可控"
    elif credit >= 550:
        return "信用记录一般，存在一定违约风险"
    elif credit >= 400:
        return "信用记录较差，历史违约概率较高"
    else:
        return "信用记录极差，存在严重违约历史"


def _assess_late(late):
    if late == 0:
        return "无逾期记录，还款习惯优秀"
    elif late == 1:
        return "仅有1次逾期，可视为偶然因素"
    elif late == 2:
        return "2次逾期，需关注是否存在还款意愿问题"
    elif late <= 4:
        return "多次逾期，还款意愿或能力存在明显问题"
    else:
        return "频繁逾期，存在严重信用风险"


def _assess_job(stability, emp_type):
    type_map = {
        "公务员/事业单位": "职业稳定性高",
        "国企": "职业稳定性较高",
        "上市公司": "企业规模大，稳定性较好",
        "民营企业": "需关注企业经营状况",
        "自由职业": "收入波动较大",
        "个体经营": "经营风险需评估",
    }
    type_desc = type_map.get(emp_type, "行业信息待核实")

    if stability >= 4:
        return f"工作稳定性高，{type_desc}"
    elif stability >= 3:
        return f"工作稳定性中等，{type_desc}"
    else:
        return f"工作稳定性偏低，{type_desc}，需重点核实"
