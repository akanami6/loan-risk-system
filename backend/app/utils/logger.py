"""结构化日志系统 — JSON 格式、按级别输出、自动包含请求上下文

日志格式:
  {"time":"2025-01-01T12:00:00","level":"INFO","module":"app.api.customers",
   "message":"客户列表查询成功","ip":"127.0.0.1","user_id":1,"elapsed_ms":23.5}
"""
import logging
import json
import time
from datetime import datetime, timezone
from flask import has_request_context, request, g


class JsonFormatter(logging.Formatter):
    """JSON 格式日志输出 — 便于 ELK/Grafana 等工具解析"""

    def format(self, record):
        log_entry = {
            "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
            "level": record.levelname,
            "module": record.name,
            "message": record.getMessage(),
        }

        # 注入请求上下文（Flask 请求中才有）
        if has_request_context():
            log_entry["ip"] = getattr(g, "request_ip", request.remote_addr)
            log_entry["method"] = request.method
            log_entry["path"] = request.path
            if hasattr(g, "current_user") and g.current_user:
                log_entry["user_id"] = g.current_user.id
            if hasattr(g, "start_time"):
                log_entry["elapsed_ms"] = round((time.time() - g.start_time) * 1000, 2)

        # 附加上下文字段
        if hasattr(record, "extra_data"):
            log_entry.update(record.extra_data)

        return json.dumps(log_entry, ensure_ascii=False)


def setup_logging(app):
    """初始化应用日志

    策略:
      - 开发环境: DEBUG 级别, 同时输出到控制台
      - 生产环境: INFO 级别, JSON 格式, 可在部署时重定向到文件
    """
    level = getattr(logging, app.config.get("LOG_LEVEL", "INFO").upper(), logging.INFO)

    # 清除 Flask 默认 handler
    app.logger.handlers.clear()

    # 控制台 handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)

    if app.config.get("DEBUG"):
        # 开发环境: 可读文本格式
        fmt = logging.Formatter(
            "[%(asctime)s] %(levelname)s %(name)s: %(message)s",
            datefmt="%H:%M:%S",
        )
    else:
        # 生产环境: JSON 格式
        fmt = JsonFormatter()

    console_handler.setFormatter(fmt)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(level)

    # 同时配置 werkzeug 日志
    logging.getLogger("werkzeug").handlers.clear()
    logging.getLogger("werkzeug").addHandler(console_handler)
    logging.getLogger("werkzeug").setLevel(logging.WARNING if not app.config.get("DEBUG") else logging.INFO)

    app.logger.info("日志系统初始化完成 level=%s", logging.getLevelName(level))
