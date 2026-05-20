"""统一 API 响应格式 — 所有接口返回结构一致的 JSON

成功响应:
  { "code": 200, "data": {...}, "message": "ok" }

分页响应:
  { "code": 200, "data": [...], "pagination": {...}, "message": "ok" }

错误响应:
  { "code": 4xx/5xx, "data": null, "message": "错误描述" }
"""
from flask import jsonify


def success(data=None, message="ok", code=200, **kwargs):
    """构建成功响应

    Args:
        data: 响应数据体
        message: 提示信息
        code: HTTP 状态码
        **kwargs: 附加字段（如 pagination）
    """
    body = {"code": code, "data": data, "message": message}
    body.update(kwargs)
    return jsonify(body), code


def error(message="服务器内部错误", code=500, data=None):
    """构建错误响应

    Args:
        message: 错误描述
        code: HTTP 状态码
        data: 附加错误详情
    """
    return jsonify({"code": code, "data": data, "message": message}), code


def paginated(items, total, page, per_page):
    """构建分页响应

    Args:
        items: 当前页数据列表
        total: 总记录数
        page: 当前页码
        per_page: 每页条数
    """
    pages = max(1, (total + per_page - 1) // per_page)
    return jsonify({
        "code": 200,
        "data": items,
        "pagination": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": pages,
        },
        "message": "ok",
    }), 200
