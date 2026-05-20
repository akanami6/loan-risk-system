"""认证 API — 注册/登录/获取当前用户"""
from flask import Blueprint, request
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
from datetime import datetime, timedelta
from app.extensions import limiter
from app.repository import UserRepository
from app.middleware.auth import jwt_required
from app.utils.response import success, error
from app.utils.errors import ValidationError
from flask import current_app, g

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _generate_token(user_id, username):
    """生成 JWT Token"""
    payload = {
        "user_id": user_id,
        "username": username,
        "exp": datetime.utcnow() + timedelta(hours=current_app.config.get("JWT_EXPIRATION_HOURS", 24)),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


@auth_bp.route("/register", methods=["POST"])
def register():
    """用户注册"""
    data = request.get_json(silent=True)
    if not data:
        raise ValidationError("请提供注册信息")

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or len(username) < 3:
        raise ValidationError("用户名至少3个字符")
    if len(username) > 50:
        raise ValidationError("用户名不能超过50个字符")
    if not password or len(password) < 6:
        raise ValidationError("密码至少6个字符")
    if UserRepository.exists(username):
        return error("用户名已被注册", code=409)

    user = UserRepository.create(username, generate_password_hash(password))
    token = _generate_token(user.id, user.username)
    return success({"token": token, "user": user.to_dict()}, "注册成功", code=201)


@auth_bp.route("/login", methods=["POST"])
def login():
    """用户登录"""
    data = request.get_json(silent=True)
    if not data:
        raise ValidationError("请提供登录信息")

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        raise ValidationError("请输入用户名和密码")

    user = UserRepository.find_by_username(username)
    if not user or not check_password_hash(user.password_hash, password):
        return error("用户名或密码错误", code=401)

    token = _generate_token(user.id, user.username)
    return success({"token": token, "user": user.to_dict()}, "登录成功")


@auth_bp.route("/me", methods=["GET"])
@jwt_required
def get_current_user():
    """获取当前登录用户信息"""
    return success(g.current_user.to_dict())
