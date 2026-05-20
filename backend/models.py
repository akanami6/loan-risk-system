"""贷款风控评分管理系统 - 数据库模型"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    """用户表 - 存储系统登录账号"""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="analyst")  # admin / analyst
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Customer(db.Model):
    """客户表 - 存储贷款申请人信息和风控评估结果"""
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # 基本信息
    name = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # 男/女
    phone = db.Column(db.String(20), nullable=False)
    id_card = db.Column(db.String(30))  # 身份证号(脱敏存储)

    # 财务信息 - 用于风控评分
    monthly_income = db.Column(db.Float, nullable=False)   # 月收入(元)
    debt_amount = db.Column(db.Float, default=0)           # 总负债(元)
    credit_score = db.Column(db.Integer, nullable=False)   # 央行信用分(350-950)
    late_payments = db.Column(db.Integer, default=0)       # 历史逾期次数
    job_stability = db.Column(db.Integer, nullable=False)  # 工作稳定性 1-5
    employment_type = db.Column(db.String(30))             # 就业类型

    # 风控评估结果 - 由系统自动计算
    risk_score = db.Column(db.Integer)         # 风险评分 0-1000
    risk_level = db.Column(db.String(5))       # 风险等级 A/B/C/D/E
    risk_advice = db.Column(db.Text)           # 风控建议
    ai_analysis = db.Column(db.Text)           # AI 分析文本
    feature_scores = db.Column(db.Text)        # 各维度特征评分(JSON)

    # 时间戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self, include_analysis=False):
        """转换为字典，include_analysis 控制是否返回 AI 分析和特征评分详情"""
        import json as _json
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
