"""客户模型 — 贷款申请人信息与风控评估结果"""
import json as _json
from datetime import datetime
from app.extensions import db


class Customer(db.Model):
    """客户表 — 存储贷款申请人信息和风控评估结果"""
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # 基本信息
    name = db.Column(db.String(50), nullable=False, comment="姓名")
    age = db.Column(db.Integer, nullable=False, comment="年龄")
    gender = db.Column(db.String(10), nullable=False, comment="性别")
    phone = db.Column(db.String(20), nullable=False, comment="手机号")
    id_card = db.Column(db.String(30), comment="身份证号(脱敏)")

    # 财务信息（风控评分输入）
    monthly_income = db.Column(db.Float, nullable=False, comment="月收入(元)")
    debt_amount = db.Column(db.Float, default=0, comment="总负债(元)")
    credit_score = db.Column(db.Integer, nullable=False, comment="央行信用分(350-950)")
    late_payments = db.Column(db.Integer, default=0, comment="历史逾期次数")
    job_stability = db.Column(db.Integer, nullable=False, comment="工作稳定性(1-5)")
    employment_type = db.Column(db.String(30), comment="就业类型")

    # 风控评估结果（由系统自动计算）
    risk_score = db.Column(db.Integer, comment="风险评分(0-1000)")
    risk_level = db.Column(db.String(5), comment="风险等级(A/B/C/D/E)")
    risk_advice = db.Column(db.Text, comment="风控建议")
    ai_analysis = db.Column(db.Text, comment="AI分析文本")
    feature_scores = db.Column(db.Text, comment="特征评分(JSON)")

    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    def to_dict(self, include_analysis=False):
        """转换为字典

        Args:
            include_analysis: 是否包含 AI 分析文本（列表查询时不需要，详情页需要）
        """
        data = {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "phone": self.phone,
            "id_card": self.id_card,
            "monthly_income": self.monthly_income,
            "debt_amount": self.debt_amount,
            "credit_score": self.credit_score,
            "late_payments": self.late_payments,
            "job_stability": self.job_stability,
            "employment_type": self.employment_type,
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "risk_advice": self.risk_advice,
            "feature_scores": _json.loads(self.feature_scores) if self.feature_scores else {},
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_analysis:
            data["ai_analysis"] = self.ai_analysis
        return data

    @property
    def dti(self):
        """负债收入比（DTI）"""
        if self.monthly_income and self.monthly_income > 0:
            return round(self.debt_amount / self.monthly_income * 100, 1)
        return 100.0

    def __repr__(self):
        return f"<Customer {self.name} [{self.risk_level}]>"
