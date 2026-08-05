"""RiskGuard 贷款风控管理系统 — Flask 应用工厂

架构分层:
  API 层 (app/api/)         — 路由定义 + 参数校验 + 权限控制
  Service 层 (app/services/) — 业务逻辑 + 规则计算
  Repository 层 (app/repository/) — 数据访问抽象
  Model 层 (app/models/)    — ORM 实体定义
"""
from flask import Flask, request, g
from flask_cors import CORS
import time
from app.config import get_config
from app.extensions import db, migrate, limiter
from app.api import register_blueprints
from app.utils.response import error
from app.utils.errors import AppError
from app.utils.logger import setup_logging


def create_app(env=None):
    """创建并配置 Flask 应用

    Args:
        env: "development" | "production" | "testing"

    Returns:
        Flask 应用实例
    """
    app = Flask(__name__)

    # 加载配置
    config_class = get_config(env)
    app.config.from_object(config_class)

    # 初始化日志
    setup_logging(app)

    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)

    # 跨域支持
    CORS(app)

    # 请求日志中间件
    @app.before_request
    def _log_request_start():
        g.start_time = time.time()
        g.request_ip = request.remote_addr

    @app.after_request
    def _log_request_end(response):
        if hasattr(g, "start_time") and request.path.startswith("/api/"):
            elapsed = (time.time() - g.start_time) * 1000
            app.logger.info(
                "%s %s → %s (%.0fms)",
                request.method, request.path, response.status_code, elapsed,
            )
        return response

    # 全局异常处理
    @app.errorhandler(AppError)
    def _handle_app_error(e):
        return error(e.message, code=e.code)

    @app.errorhandler(400)
    def _handle_400(e):
        return error("请求参数有误", code=400)

    @app.errorhandler(404)
    def _handle_404(e):
        return error("资源不存在", code=404)

    @app.errorhandler(429)
    def _handle_429(e):
        return error("请求过于频繁，请稍后再试", code=429)

    @app.errorhandler(500)
    def _handle_500(e):
        app.logger.error("服务器内部错误: %s", str(e))
        return error("服务器内部错误，请稍后重试", code=500)

    # 注册所有 API 蓝图
    register_blueprints(app)

    # 创建数据库表（开发环境；生产环境用 flask db upgrade）
    with app.app_context():
        db.create_all()

    # 健康检查
    @app.route("/api/health", methods=["GET"])
    def health():
        providers = []
        if app.config.get("DEEPSEEK_API_KEY"): providers.append("deepseek")
        if app.config.get("OPENROUTER_API_KEY"): providers.append("openrouter")
        if app.config.get("ANTHROPIC_API_KEY"): providers.append("anthropic")
        if not providers: providers.append("fallback(rule-engine)")
        return {
            "status": "ok",
            "service": "RiskGuard - 贷款风控评分管理系统",
            "version": "2.2.0",
            "ai_providers": providers,
            "database": "sqlite",
        }

    return app
