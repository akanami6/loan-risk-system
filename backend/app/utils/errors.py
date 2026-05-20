"""自定义异常类 — 业务语义化的错误类型，便于全局异常处理中间件捕获"""


class AppError(Exception):
    """应用基础异常"""
    def __init__(self, message="应用内部错误", code=500):
        self.message = message
        self.code = code
        super().__init__(self.message)


class AuthError(AppError):
    """认证/鉴权异常"""
    def __init__(self, message="未登录或登录已过期"):
        super().__init__(message, code=401)


class ForbiddenError(AppError):
    """权限不足"""
    def __init__(self, message="无权限执行此操作"):
        super().__init__(message, code=403)


class NotFoundError(AppError):
    """资源不存在"""
    def __init__(self, message="请求的资源不存在"):
        super().__init__(message, code=404)


class ValidationError(AppError):
    """参数校验失败"""
    def __init__(self, message="请求参数有误"):
        super().__init__(message, code=400)


class RateLimitError(AppError):
    """请求频率超限"""
    def __init__(self, message="请求过于频繁，请稍后再试"):
        super().__init__(message, code=429)


class AIServiceError(AppError):
    """AI 服务异常"""
    def __init__(self, message="AI 服务暂时不可用"):
        super().__init__(message, code=503)
