"""RiskGuard 启动入口 — Flask 应用工厂模式

用法:
    python run.py                        # 开发环境，端口 5000
    FLASK_ENV=production python run.py   # 生产环境

首次使用:
    python scripts/seed_data.py          # 初始化数据库和假数据
"""
import os
from app import create_app

env = os.environ.get("FLASK_ENV", "development")
app = create_app(env)

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"

    print("=" * 50)
    print("  RiskGuard v2.1 — 贷款风控评分管理系统")
    print("=" * 50)
    print(f"  Environment: {env}")
    print(f"  API:  http://localhost:{port}")
    print(f"  Docs: http://localhost:{port}/api/health")
    print("=" * 50)

    app.run(host=host, port=port, debug=debug)
