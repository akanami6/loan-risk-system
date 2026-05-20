"""贷款风控评分管理系统 - Claude AI 真实分析引擎

通过 Anthropic Claude API 生成智能风控分析报告。
如未配置 API Key，自动降级为规则引擎模拟分析。
"""
from config import ANTHROPIC_API_KEY, ANTHROPIC_MODEL
from ai_analysis import generate_ai_analysis


def generate_claude_analysis(customer, score_result):
    """
    使用 Claude API 生成真实 AI 风控分析报告

    参数:
        customer: Customer 模型实例
        score_result: risk_engine 返回的评分结果字典

    返回:
        dict: {analysis: str, source: "claude"|"fallback", model: str}
    """
    if not ANTHROPIC_API_KEY:
        return {
            "analysis": generate_ai_analysis(customer, score_result),
            "source": "fallback",
            "model": "rule-engine",
            "message": "未配置 ANTHROPIC_API_KEY，使用规则引擎分析",
        }

    try:
        from anthropic import Anthropic

        client = Anthropic(api_key=ANTHROPIC_API_KEY)

        # 构建风控数据摘要
        feature_scores = score_result["feature_scores"]
        income = customer.monthly_income
        debt = customer.debt_amount
        dti = round(debt / income * 100, 1) if income > 0 else 100

        prompt = f"""你是一位资深金融风控专家。请根据以下客户数据，生成一份专业的风控分析报告。

## 客户信息
- 姓名: {customer.name}
- 年龄: {customer.age}岁
- 性别: {customer.gender}
- 就业类型: {customer.employment_type or "未知"}
- 工作稳定性: {customer.job_stability}/5级

## 财务数据
- 月收入: {income:.0f}元
- 总负债: {debt:.0f}元
- 负债收入比(DTI): {dti}%
- 央行信用分: {customer.credit_score}分
- 历史逾期次数: {customer.late_payments}次

## 风控评分结果
- 综合风险评分: {score_result["risk_score"]}/1000分
- 风险等级: {score_result["risk_level"]}级
- 各维度得分: {feature_scores}

## 要求
请生成一份结构化的风控分析报告，包含以下部分：
1. **综合评估** — 对该客户整体信用状况的总结（2-3句话）
2. **关键风险点** — 列出1-3个需要重点关注的风险因素
3. **优势分析** — 列出该客户的1-2个信用优势
4. **风控建议** — 给出具体的审批建议，包括建议额度范围、利率建议、附加条件等
5. **结论** — 一句话总结，是否建议放款

请使用专业、客观的语气，以中文输出。报告应简洁有力，总字数控制在300-500字。"""

        response = client.messages.create(
            model=ANTHROPIC_MODEL,
            max_tokens=1200,
            temperature=0.3,
            system="你是一位拥有10年经验的银行风控审批专家。你的分析专业、客观、注重数据。",
            messages=[{"role": "user", "content": prompt}],
        )

        analysis_text = response.content[0].text

        # 格式化为带标题的报告
        formatted = f"""
╔══════════════════════════════════════════════════════════════╗
║        Claude AI 智能风控分析报告（{ANTHROPIC_MODEL}）        ║
╚══════════════════════════════════════════════════════════════╝

{analysis_text}

──────────────────────────────────────────────────────────────
  风险评分: {score_result["risk_score"]}/1000 | 等级: {score_result["risk_level"]}级
  模型: {ANTHROPIC_MODEL} | 生成时间: AI 实时生成
  免责声明: 本报告由 AI 辅助生成，最终决策需人工审核确认
──────────────────────────────────────────────────────────────
"""
        return {
            "analysis": formatted.strip(),
            "source": "claude",
            "model": ANTHROPIC_MODEL,
        }

    except Exception as e:
        # API 调用失败，降级为规则引擎分析
        return {
            "analysis": generate_ai_analysis(customer, score_result),
            "source": "fallback",
            "model": "rule-engine",
            "message": f"Claude API 调用失败({str(e)[:100]})，已降级为规则引擎分析",
        }
