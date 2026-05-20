"""Flask 扩展初始化 — 统一管理所有第三方扩展实例

- db: SQLAlchemy 数据库 ORM
- migrate: Flask-Migrate 数据库迁移
- limiter: Flask-Limiter 限流
"""
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# SQLAlchemy ORM（延迟绑定 app）
db = SQLAlchemy()

# Flask-Migrate 数据库迁移
migrate = Migrate()

# Flask-Limiter 限流（延迟绑定 app）
limiter = Limiter(key_func=get_remote_address)
