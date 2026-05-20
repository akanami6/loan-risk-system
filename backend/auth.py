"""贷款风控评分管理系统 - 认证模块（注册/登录/JWT）"""
import jwt
from datetime import datetime, timedelta
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Blueprint, request, jsonify, g
from models import db, User
from config import SECRET_KEY, JWT_EXPIRATION_HOURS

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def generate_token(user_id, username):
    """生成 JWT Token"""
    payload = {
        "user_id": user_id,
        "username": username,
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def login_required(f):
    """装饰器：验证 JWT Token，未登录返回 401"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]

        if not token:
            return jsonify({"error": "请先登录"}), 401

        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            g.current_user = User.query.get(payload["user_id"])
            if not g.current_user:
                return jsonify({"error": "用户不存在"}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "登录已过期，请重新登录"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "无效的登录凭证"}), 401

        return f(*args, **kwargs)
    return decorated


# ==================== 注册 ====================

@auth_bp.route("/register", methods=["POST"])
def register():
    """用户注册接口"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "请提供注册信息"}), 400

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    # 验证用户名
    if not username or len(username) < 3:
        return jsonify({"error": "用户名至少3个字符"}), 400
    if len(username) > 50:
        return jsonify({"error": "用户名不能超过50个字符"}), 400

    # 验证密码
    if not password or len(password) < 6:
        return jsonify({"error": "密码至少6个字符"}), 400

    # 检查用户名是否已存在
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "用户名已被注册"}), 409

    # 创建用户
    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role="analyst",
    )
    db.session.add(user)
    db.session.commit()

    # 生成 Token
    token = generate_token(user.id, user.username)

    return jsonify({
        "message": "注册成功",
        "token": token,
        "user": user.to_dict(),
    }), 201


# ==================== 登录 ====================

@auth_bp.route("/login", methods=["POST"])
def login():
    """用户登录接口"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "请提供登录信息"}), 400

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "请输入用户名和密码"}), 400

    # 查找用户
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({"error": "用户名或密码错误"}), 401

    # 验证密码
    if not check_password_hash(user.password_hash, password):
        return jsonify({"error": "用户名或密码错误"}), 401

    # 生成 Token
    token = generate_token(user.id, user.username)

    return jsonify({
        "message": "登录成功",
        "token": token,
        "user": user.to_dict(),
    }), 200


# ==================== 获取当前用户 ====================

@auth_bp.route("/me", methods=["GET"])
@login_required
def get_current_user():
    """获取当前登录用户信息"""
    return jsonify(g.current_user.to_dict()), 200
