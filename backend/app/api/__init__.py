"""API 蓝图注册 — 统一注册所有路由模块"""


def register_blueprints(app):
    """注册所有 API 蓝图到 Flask 应用"""
    from app.api.auth import auth_bp
    from app.api.customers import customers_bp
    from app.api.ai_analysis import ai_bp
    from app.api.statistics import stats_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(stats_bp)
