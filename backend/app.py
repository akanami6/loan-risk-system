"""贷款风控评分管理系统 - Flask 主应用 + 业务路由"""
import json
from flask import Flask, request, jsonify, g
from flask_cors import CORS
from models import db, Customer
from auth import auth_bp, login_required, generate_token
from risk_engine import calculate_risk_score
from ai_analysis import generate_ai_analysis
from claude_ai import generate_claude_analysis
from config import SECRET_KEY, DATABASE_PATH


def create_app():
    """创建并配置 Flask 应用"""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DATABASE_PATH}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JSON_AS_ASCII"] = False  # 支持中文 JSON

    CORS(app)
    db.init_app(app)

    # 注册认证蓝图
    app.register_blueprint(auth_bp)

    # 注册业务路由
    register_customer_routes(app)
    register_statistics_routes(app)

    # 创建数据库表
    with app.app_context():
        db.create_all()

    return app


# ==================== 客户管理路由 ====================

def register_customer_routes(app):
    """注册客户 CRUD 相关路由"""

    @app.route("/api/customers", methods=["GET"])
    @login_required
    def get_customers():
        """获取客户列表，支持搜索、筛选、分页"""
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
        search = request.args.get("search", "").strip()
        risk_level = request.args.get("risk_level", "").strip()

        # 构建查询
        query = Customer.query

        # 按姓名或手机号搜索
        if search:
            query = query.filter(
                db.or_(
                    Customer.name.contains(search),
                    Customer.phone.contains(search),
                )
            )

        # 按风险等级筛选
        if risk_level and risk_level in "ABCDE":
            query = query.filter(Customer.risk_level == risk_level)

        # 按创建时间倒序
        query = query.order_by(Customer.created_at.desc())

        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return jsonify({
            "customers": [c.to_dict() for c in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "per_page": pagination.per_page,
            "pages": pagination.pages,
        }), 200

    @app.route("/api/customers/<int:customer_id>", methods=["GET"])
    @login_required
    def get_customer(customer_id):
        """获取单个客户详情（含完整 AI 分析）"""
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({"error": "客户不存在"}), 404
        return jsonify(customer.to_dict(include_analysis=True)), 200

    @app.route("/api/customers", methods=["POST"])
    @login_required
    def create_customer():
        """新增客户 - 自动计算风险评分和 AI 分析"""
        data = request.get_json()
        if not data:
            return jsonify({"error": "请提供客户信息"}), 400

        # 必填字段验证
        required = ["name", "age", "monthly_income", "credit_score", "job_stability"]
        for field in required:
            if field not in data or data[field] in [None, ""]:
                return jsonify({"error": f"缺少必填字段: {field}"}), 400

        customer = Customer(
            name=data["name"],
            age=data["age"],
            gender=data.get("gender", "未知"),
            phone=data.get("phone", ""),
            id_card=data.get("id_card", ""),
            monthly_income=data["monthly_income"],
            debt_amount=data.get("debt_amount", 0),
            credit_score=data["credit_score"],
            late_payments=data.get("late_payments", 0),
            job_stability=data["job_stability"],
            employment_type=data.get("employment_type", ""),
        )

        # 计算风险评分
        score_result = calculate_risk_score({
            "age": customer.age,
            "monthly_income": customer.monthly_income,
            "debt_amount": customer.debt_amount,
            "credit_score": customer.credit_score,
            "late_payments": customer.late_payments,
            "job_stability": customer.job_stability,
        })

        # 填充风控结果（含特征评分 JSON）
        customer.risk_score = score_result["risk_score"]
        customer.risk_level = score_result["risk_level"]
        customer.risk_advice = score_result["risk_advice"]
        customer.feature_scores = json.dumps(score_result["feature_scores"], ensure_ascii=False)
        customer.ai_analysis = generate_ai_analysis(customer, score_result)

        db.session.add(customer)
        db.session.commit()

        return jsonify(customer.to_dict(include_analysis=True)), 201

    @app.route("/api/customers/<int:customer_id>", methods=["PUT"])
    @login_required
    def update_customer(customer_id):
        """更新客户信息 - 重新计算风险评分"""
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({"error": "客户不存在"}), 404

        data = request.get_json()
        if not data:
            return jsonify({"error": "请提供更新信息"}), 400

        # 更新可编辑字段
        updatable = ["name", "age", "gender", "phone", "id_card",
                      "monthly_income", "debt_amount", "credit_score",
                      "late_payments", "job_stability", "employment_type"]
        for field in updatable:
            if field in data and data[field] is not None:
                setattr(customer, field, data[field])

        # 重新计算风险评分
        score_result = calculate_risk_score({
            "age": customer.age,
            "monthly_income": customer.monthly_income,
            "debt_amount": customer.debt_amount,
            "credit_score": customer.credit_score,
            "late_payments": customer.late_payments,
            "job_stability": customer.job_stability,
        })

        customer.risk_score = score_result["risk_score"]
        customer.risk_level = score_result["risk_level"]
        customer.risk_advice = score_result["risk_advice"]
        customer.feature_scores = json.dumps(score_result["feature_scores"], ensure_ascii=False)
        customer.ai_analysis = generate_ai_analysis(customer, score_result)

        db.session.commit()

        return jsonify(customer.to_dict(include_analysis=True)), 200

    @app.route("/api/customers/<int:customer_id>", methods=["DELETE"])
    @login_required
    def delete_customer(customer_id):
        """删除客户"""
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({"error": "客户不存在"}), 404

        db.session.delete(customer)
        db.session.commit()

        return jsonify({"message": "删除成功"}), 200

    @app.route("/api/customers/<int:customer_id>/ai-analysis", methods=["POST"])
    @login_required
    def generate_customer_ai_analysis(customer_id):
        """调用 Claude API 为客户生成 AI 风控分析报告"""
        customer = Customer.query.get(customer_id)
        if not customer:
            return jsonify({"error": "客户不存在"}), 404

        # 重新计算评分（获取最新 feature_scores）
        score_result = calculate_risk_score({
            "age": customer.age,
            "monthly_income": customer.monthly_income,
            "debt_amount": customer.debt_amount,
            "credit_score": customer.credit_score,
            "late_payments": customer.late_payments,
            "job_stability": customer.job_stability,
        })

        # 调用 Claude AI 分析
        result = generate_claude_analysis(customer, score_result)

        # 更新客户记录中的 AI 分析
        customer.ai_analysis = result["analysis"]
        db.session.commit()

        return jsonify({
            "ai_analysis": result["analysis"],
            "source": result["source"],
            "model": result.get("model", ""),
            "message": result.get("message", ""),
        }), 200


# ==================== 统计路由 ====================

def register_statistics_routes(app):
    """注册统计数据相关路由"""

    @app.route("/api/statistics/overview", methods=["GET"])
    @login_required
    def get_overview():
        """获取仪表盘概览数据"""
        total = Customer.query.count()
        avg_score = db.session.query(db.func.avg(Customer.risk_score)).scalar() or 0

        # 各风险等级数量
        level_counts = {}
        for level in ["A", "B", "C", "D", "E"]:
            level_counts[level] = Customer.query.filter_by(risk_level=level).count()

        # 今日新增
        from datetime import datetime
        today = datetime.utcnow().date()
        today_count = Customer.query.filter(
            db.func.date(Customer.created_at) == today
        ).count()

        # 通过率（A+B 视为通过）
        pass_count = level_counts["A"] + level_counts["B"]
        pass_rate = round(pass_count / total * 100, 1) if total > 0 else 0

        return jsonify({
            "total_customers": total,
            "today_new": today_count,
            "avg_risk_score": round(avg_score, 1),
            "pass_rate": pass_rate,
            "level_distribution": level_counts,
        }), 200

    @app.route("/api/statistics/charts", methods=["GET"])
    @login_required
    def get_charts():
        """获取图表数据"""
        customers = Customer.query.all()

        # 年龄分布
        age_groups = {"18-25": 0, "26-35": 0, "36-45": 0, "46-55": 0, "56+": 0}
        for c in customers:
            if c.age <= 25:
                age_groups["18-25"] += 1
            elif c.age <= 35:
                age_groups["26-35"] += 1
            elif c.age <= 45:
                age_groups["36-45"] += 1
            elif c.age <= 55:
                age_groups["46-55"] += 1
            else:
                age_groups["56+"] += 1

        # 收入分布
        income_groups = {"<5k": 0, "5k-10k": 0, "10k-20k": 0, "20k-30k": 0, ">30k": 0}
        for c in customers:
            income = c.monthly_income
            if income < 5000:
                income_groups["<5k"] += 1
            elif income < 10000:
                income_groups["5k-10k"] += 1
            elif income < 20000:
                income_groups["10k-20k"] += 1
            elif income < 30000:
                income_groups["20k-30k"] += 1
            else:
                income_groups[">30k"] += 1

        # 风险等级分布
        level_counts = {}
        for level in ["A", "B", "C", "D", "E"]:
            level_counts[level] = sum(1 for c in customers if c.risk_level == level)

        # 逾期 vs 风险等级
        late_vs_level = []
        for c in customers:
            late_vs_level.append({
                "late_payments": c.late_payments,
                "risk_score": c.risk_score,
                "risk_level": c.risk_level,
            })

        # 月度新增（模拟近6个月）
        from datetime import datetime, timedelta
        monthly_new = []
        for i in range(5, -1, -1):
            month_start = datetime.utcnow().replace(day=1) - timedelta(days=30 * i)
            month_label = month_start.strftime("%Y-%m")
            count = Customer.query.filter(
                db.func.strftime("%Y-%m", Customer.created_at) == month_label
            ).count()
            monthly_new.append({"month": month_label, "count": count})

        return jsonify({
            "age_distribution": age_groups,
            "income_distribution": income_groups,
            "level_distribution": level_counts,
            "late_vs_level": late_vs_level,
            "monthly_new": monthly_new,
        }), 200

    @app.route("/api/statistics/export", methods=["GET"])
    @login_required
    def export_data():
        """导出客户数据为 JSON（可用于 Excel 导入）"""
        customers = Customer.query.all()
        export_list = []
        for c in customers:
            export_list.append({
                "姓名": c.name,
                "年龄": c.age,
                "性别": c.gender,
                "月收入": c.monthly_income,
                "负债": c.debt_amount,
                "信用分": c.credit_score,
                "逾期次数": c.late_payments,
                "工作稳定性": c.job_stability,
                "风险评分": c.risk_score,
                "风险等级": c.risk_level,
            })
        return jsonify(export_list), 200


# ==================== 启动入口 ====================

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
