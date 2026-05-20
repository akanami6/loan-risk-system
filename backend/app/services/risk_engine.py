"""风控评分引擎 — 加权评分卡模型

6 个特征维度加权计算综合风险评分（0-1000 分），评分越高风险越低。
"""
import json


class RiskEngine:
    """风险评分引擎

    评分维度与权重:
      1. 年龄          — 权重 15%, 满分 150
      2. 月收入        — 权重 25%, 满分 250
      3. 负债收入比     — 权重 25%, 满分 250
      4. 央行信用分     — 权重 20%, 满分 200
      5. 历史逾期次数   — 权重 10%, 满分 100
      6. 工作稳定性     — 权重  5%, 满分  50
    """

    # 等级建议授信额
    LEVEL_MAX_LOAN = {"A": 300000, "B": 150000, "C": 80000, "D": 30000, "E": 0}

    # 等级决策映射
    DECISION_MAP = {
        "A": ("建议放款", 300000, "6%-8%", ["常规审核", "核实近6个月银行流水"]),
        "B": ("有条件放款", 150000, "8%-12%", ["核实收入证明", "查询央行征信最新记录", "定期贷后跟踪"]),
        "C": ("有条件放款", 80000, "12%-15%", ["补充近12个月工资流水", "降低授信额度至月收入8倍以内", "增加担保措施"]),
        "D": ("建议拒贷", 30000, "15%-18%", ["须提供足额抵押物", "须第三方连带责任担保", "大幅降低授信额度"]),
        "E": ("建议拒贷", 0, "不适用", ["不建议放款", "如确有必要，须提供足额抵质押物并经信贷委员会审批"]),
    }

    # ==================== 单维度评分 ====================

    @staticmethod
    def _score_age(age):
        """年龄评分（0-150）"""
        if 25 <= age <= 45:
            return 150
        elif 18 <= age < 25:
            return 100
        elif 45 < age <= 55:
            return 120
        elif 55 < age <= 65:
            return 70
        elif age > 65:
            return 30
        return 0

    @staticmethod
    def _score_income(income):
        """月收入评分（0-250）"""
        if income >= 30000:
            return 250
        elif income >= 20000:
            return 220
        elif income >= 15000:
            return 180
        elif income >= 10000:
            return 140
        elif income >= 5000:
            return 90
        elif income >= 3000:
            return 50
        return 10

    @staticmethod
    def _score_debt(debt, income):
        """负债收入比评分（0-250）"""
        dti = round(debt / income * 100, 1) if income > 0 else 100
        if dti <= 30:
            return 250
        elif dti <= 50:
            return 200
        elif dti <= 70:
            return 130
        elif dti <= 100:
            return 60
        return 10

    @staticmethod
    def _score_credit(credit):
        """信用分评分（0-200）"""
        if credit >= 750:
            return 200
        elif credit >= 650:
            return 160
        elif credit >= 550:
            return 110
        elif credit >= 400:
            return 50
        return 10

    @staticmethod
    def _score_late(late):
        """逾期次数评分（0-100）"""
        if late == 0:
            return 100
        elif late == 1:
            return 70
        elif late == 2:
            return 45
        elif late <= 4:
            return 20
        return 0

    @staticmethod
    def _score_stability(stability):
        """工作稳定性评分（0-50）"""
        stability = max(1, min(5, stability))
        return stability * 10

    # ==================== 等级判定 ====================

    @staticmethod
    def _determine_level(score):
        """评分 → 风险等级"""
        if score >= 850:
            return "A"
        elif score >= 700:
            return "B"
        elif score >= 550:
            return "C"
        elif score >= 400:
            return "D"
        return "E"

    # ==================== 风控建议 ====================

    @classmethod
    def _generate_advice(cls, risk_level, details):
        """根据风险等级生成风控建议文本"""
        advice_map = {
            "A": "【建议放款】该客户信用状况优秀，还款能力强，建议优先放款。可给予较高额度和优惠利率。",
            "B": "【谨慎放款】该客户信用状况良好，可在常规审核后放款。建议设置合理额度，定期跟踪还款情况。",
            "C": "【加强审核】该客户存在一定风险因素，建议：1) 要求提供更多收入证明；2) 适当降低贷款额度；3) 提高利率以覆盖风险。",
            "D": "【严格控制】该客户风险较高，建议：1) 要求提供担保人或抵押物；2) 大幅降低贷款额度；3) 详细核实工作与收入情况。",
            "E": "【建议拒绝】该客户风险过高，不建议放款。如确需放款，必须提供足额抵押物和第三方担保。",
        }
        return advice_map.get(risk_level, "暂无建议")

    # ==================== 综合评分入口 ====================

    @classmethod
    def calculate(cls, customer_data):
        """计算客户风险评分

        Args:
            customer_data: dict，包含 age, monthly_income, debt_amount,
                          credit_score, late_payments, job_stability

        Returns:
            dict: {
                "risk_score": int,        # 0-1000
                "risk_level": str,        # A/B/C/D/E
                "risk_advice": str,       # 风控建议文本
                "feature_scores": dict,   # 各维度得分
            }
        """
        age = customer_data.get("age", 0)
        income = customer_data.get("monthly_income", 0)
        debt = customer_data.get("debt_amount", 0)
        credit = customer_data.get("credit_score", 0)
        late = customer_data.get("late_payments", 0)
        stability = customer_data.get("job_stability", 1)

        # 各维度评分
        age_score = cls._score_age(age)
        income_score = cls._score_income(income)
        debt_score = cls._score_debt(debt, income)
        credit_score_val = cls._score_credit(credit)
        late_score = cls._score_late(late)
        stability_score = cls._score_stability(stability)

        # 综合评分
        total = age_score + income_score + debt_score + credit_score_val + late_score + stability_score
        total = max(0, min(1000, total))

        # 风险等级
        level = cls._determine_level(total)

        # DTI 计算
        dti = round(debt / income * 100, 1) if income > 0 else 100

        # 风控建议
        advice = cls._generate_advice(level, {"dti_ratio": dti, "late_payments": late, "credit_score": credit})

        return {
            "risk_score": total,
            "risk_level": level,
            "risk_advice": advice,
            "feature_scores": {
                "年龄": age_score,
                "月收入": income_score,
                "负债收入比": debt_score,
                "信用分": credit_score_val,
                "逾期次数": late_score,
                "工作稳定性": stability_score,
            },
        }

    @classmethod
    def get_decision_info(cls, level):
        """获取指定风险等级的决策建议（额度/利率/条件）"""
        return cls.DECISION_MAP.get(level, cls.DECISION_MAP["C"])
