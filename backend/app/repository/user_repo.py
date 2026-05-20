"""用户数据访问层 — 封装 User 模型的数据库操作"""
from app.extensions import db
from app.models import User


class UserRepository:
    """用户仓储"""

    @staticmethod
    def find_by_id(user_id):
        return User.query.get(user_id)

    @staticmethod
    def find_by_username(username):
        return User.query.filter_by(username=username).first()

    @staticmethod
    def create(username, password_hash, role="analyst"):
        user = User(username=username, password_hash=password_hash, role=role)
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def exists(username):
        return User.query.filter_by(username=username).first() is not None
