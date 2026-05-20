"""JWT 鉴权中间件 — 路由保护装饰器"""
from functools import wraps
import jwt
from flask import request, g
from app.utils.errors import AuthError
from app.repository import UserRepository


def jwt_required(f):
    """JWT Token 验证装饰器

    用法:
        @app.route("/api/protected")
        @jwt_required
        def protected():
            user = g.current_user  # 从 g 获取当前用户
            ...
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]

        if not token:
            raise AuthError("请先登录")

        try:
            from flask import current_app
            payload = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
            user = UserRepository.find_by_id(payload["user_id"])
            if not user:
                raise AuthError("用户不存在")
            g.current_user = user
        except jwt.ExpiredSignatureError:
            raise AuthError("登录已过期，请重新登录")
        except jwt.InvalidTokenError:
            raise AuthError("无效的登录凭证")

        return f(*args, **kwargs)
    return decorated
