"""贷款风控评分管理系统 - 配置文件"""
import os

# 项目根目录
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# 数据库配置
DATABASE_PATH = os.path.join(BASE_DIR, "loan_risk.db")
SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH}"
SQLALCHEMY_TRACK_MODIFICATIONS = False

# JWT 认证配置
SECRET_KEY = "loan-risk-system-secret-key-2024"
JWT_EXPIRATION_HOURS = 24

# Claude AI 配置（可选：设置环境变量 ANTHROPIC_API_KEY 启用真实 AI 分析）
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
# 可切换模型：claude-haiku-4-5（快速便宜）/ claude-sonnet-4-6（平衡）/ claude-opus-4-7（最强）
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")

# 服务配置
HOST = "0.0.0.0"
PORT = 5000
DEBUG = True
