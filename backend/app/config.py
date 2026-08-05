"""RiskGuard 配置管理 — 多环境支持（开发/生产/测试）

配置优先级: 环境变量 > .env 文件 > 类默认值
"""
import os
from dotenv import load_dotenv

# 加载 .env（存在时覆盖系统环境变量）
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))


class BaseConfig:
    """基础配置 — 所有环境共享的默认值"""
    # 项目路径
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    # 数据库
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DATABASE_PATH = os.path.join(BASE_DIR, "loan_risk.db")

    # JWT
    JWT_EXPIRATION_HOURS = 24

    # AI 默认参数
    AI_TEMPERATURE = 0.15
    AI_REQUEST_TIMEOUT = 25
    AI_MAX_INPUT_TOKENS = 2500
    AI_MAX_OUTPUT_TOKENS = 600
    AI_AGENT_MAX_OUTPUT_TOKENS = 2500  # Agent 模式 generate_risk_report 需要更多
    AI_COST_TIER = 1

    # 限流
    RATELIMIT_DEFAULT = "60 per minute"
    RATELIMIT_AI_ANALYSIS = "5 per minute"
    RATELIMIT_AUTH = "10 per minute"

    # 日志
    LOG_LEVEL = "INFO"


class DevConfig(BaseConfig):
    """开发环境配置"""
    DEBUG = True
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{BaseConfig.DATABASE_PATH}"
    )
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "DEBUG")

    # AI Providers
    DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
    DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
    DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

    OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct")
    OPENROUTER_BASE_URL = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")


class ProdConfig(BaseConfig):
    """生产环境配置 — 强制从环境变量读取敏感信息"""
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY")  # 必须设置，无默认值会报错
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", f"sqlite:///{BaseConfig.DATABASE_PATH}")

    DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
    DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
    DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

    OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct")
    OPENROUTER_BASE_URL = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")

    # 生产环境用 Redis 做限流存储
    RATELIMIT_STORAGE_URI = os.environ.get("REDIS_URL", "memory://")
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "WARNING")


class TestConfig(BaseConfig):
    """测试环境配置"""
    TESTING = True
    DEBUG = False
    SECRET_KEY = "test-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    DEEPSEEK_API_KEY = ""
    OPENROUTER_API_KEY = ""
    ANTHROPIC_API_KEY = ""


# 环境映射
config_map = {
    "development": DevConfig,
    "production": ProdConfig,
    "testing": TestConfig,
}


def get_config(env=None):
    """获取当前环境配置"""
    if env is None:
        env = os.environ.get("FLASK_ENV", "development")
    return config_map.get(env, DevConfig)
