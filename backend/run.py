"""贷款风控评分管理系统 - 启动脚本

使用方法：
1. 首次运行：python seed_data.py     → 初始化数据库和假数据
2. 启动服务：python run.py            → 启动后端 API 服务
3. 访问地址：http://localhost:5000
"""
from app import create_app

if __name__ == "__main__":
    app = create_app()
    print("=" * 50)
    print("  贷款风控评分管理系统 - 后端服务")
    print("=" * 50)
    print("  API 地址: http://localhost:5000")
    print("  健康检查: http://localhost:5000/api/auth/me")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5000, debug=True)
