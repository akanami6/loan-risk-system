"""贷款风控评分管理系统 - 假数据生成器

生成 50 条逼真的客户数据，用于演示和测试。
运行方式：python seed_data.py
"""
import json
import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from app import create_app
from models import db, User, Customer
from risk_engine import calculate_risk_score
from ai_analysis import generate_ai_analysis


# ==================== 中文姓名库 ====================
SURNAMES = ["张", "李", "王", "刘", "陈", "杨", "黄", "赵", "周", "吴",
            "徐", "孙", "马", "朱", "胡", "林", "郭", "何", "高", "罗",
            "郑", "梁", "谢", "宋", "唐", "韩", "曹", "许", "邓", "冯"]
GIVEN_NAMES = ["伟", "芳", "娜", "秀英", "敏", "静", "丽", "强", "磊", "军",
               "洋", "勇", "艳", "杰", "娟", "涛", "明", "超", "秀兰", "霞",
               "平", "刚", "桂英", "文", "华", "飞", "玉兰", "斌", "玲", "国强",
               "建国", "建军", "建华", "志强", "志明", "文博", "雨桐", "梓涵", "一诺", "欣怡"]

# ==================== 行业分布 ====================
EMPLOYMENT_TYPES = [
    "公务员/事业单位", "国企", "上市公司", "民营企业",
    "民营企业", "民营企业",  # 加权
    "自由职业", "个体经营", "上市公司",
]

# ==================== 手机号前缀 ====================
PHONE_PREFIXES = ["138", "139", "150", "151", "152", "186", "187", "188", "189", "135"]


def generate_phone():
    """生成随机手机号"""
    return random.choice(PHONE_PREFIXES) + "".join(str(random.randint(0, 9)) for _ in range(8))


def generate_id_card():
    """生成脱敏身份证号"""
    return f"{random.randint(310000, 510000)}****{random.randint(1000, 9999)}"


def generate_customer_data():
    """生成一条随机的客户数据，模拟真实分布"""
    age = random.randint(20, 62)

    # 收入与年龄相关
    if age < 25:
        income = round(random.uniform(3000, 8000), -2)
    elif age < 35:
        income = round(random.uniform(6000, 25000), -2)
    elif age < 45:
        income = round(random.uniform(8000, 45000), -2)
    elif age < 55:
        income = round(random.uniform(5000, 30000), -2)
    else:
        income = round(random.uniform(3000, 15000), -2)

    # 信用分分布：大多数人在 550-750
    credit_score = int(random.triangular(400, 850, 650))

    # 逾期次数：大多数 0-2次
    late_payments = random.choices([0, 1, 2, 3, 4, 5], weights=[50, 20, 15, 8, 5, 2])[0]

    # 负债与收入相关
    debt_ratio = random.uniform(0, 2.0)
    debt_amount = round(income * debt_ratio, -2)

    # 工作稳定性与年龄相关
    if age < 25:
        job_stability = random.choices([1, 2, 3, 4, 5], weights=[2, 3, 3, 1, 1])[0]
    elif age < 35:
        job_stability = random.choices([1, 2, 3, 4, 5], weights=[1, 2, 4, 2, 1])[0]
    else:
        job_stability = random.choices([1, 2, 3, 4, 5], weights=[1, 1, 2, 3, 3])[0]

    return {
        "name": random.choice(SURNAMES) + random.choice(GIVEN_NAMES),
        "age": age,
        "gender": random.choice(["男", "女"]),
        "phone": generate_phone(),
        "id_card": generate_id_card(),
        "monthly_income": income,
        "debt_amount": debt_amount,
        "credit_score": credit_score,
        "late_payments": late_payments,
        "job_stability": job_stability,
        "employment_type": random.choice(EMPLOYMENT_TYPES),
    }


def seed_database():
    """初始化数据库并填充假数据"""
    app = create_app()

    with app.app_context():
        # 清空旧数据
        db.drop_all()
        db.create_all()

        print("=" * 50)
        print("  贷款风控评分管理系统 - 数据初始化")
        print("=" * 50)

        # 创建管理员账号
        admin = User(
            username="admin",
            password_hash=generate_password_hash("admin123"),
            role="admin",
        )
        db.session.add(admin)
        print("\n[OK] 管理员账号: admin / admin123")

        # 创建测试分析师账号
        analyst = User(
            username="analyst",
            password_hash=generate_password_hash("analyst123"),
            role="analyst",
        )
        db.session.add(analyst)
        print("[OK] 分析师账号: analyst / analyst123")

        # 生成 50 条客户数据
        customers_data = []
        print("\n[*] 正在生成 50 条客户数据...")

        for i in range(50):
            data = generate_customer_data()
            customer = Customer(**data)

            # 计算风控评分（含特征评分 JSON）
            score_result = calculate_risk_score(data)
            customer.risk_score = score_result["risk_score"]
            customer.risk_level = score_result["risk_level"]
            customer.risk_advice = score_result["risk_advice"]
            customer.feature_scores = json.dumps(score_result["feature_scores"], ensure_ascii=False)
            customer.ai_analysis = generate_ai_analysis(customer, score_result)

            # 随机创建时间（近3个月）
            days_ago = random.randint(0, 90)
            customer.created_at = datetime.utcnow() - timedelta(days=days_ago)
            customer.updated_at = customer.created_at

            db.session.add(customer)
            customers_data.append(customer)

            # 进度提示
            if (i + 1) % 10 == 0:
                print(f"  已生成 {i + 1} / 50 条...")

        db.session.commit()
        print("\n[OK] 50 条客户数据生成完成！")

        # 统计概览
        total = Customer.query.count()
        a_count = Customer.query.filter_by(risk_level="A").count()
        b_count = Customer.query.filter_by(risk_level="B").count()
        c_count = Customer.query.filter_by(risk_level="C").count()
        d_count = Customer.query.filter_by(risk_level="D").count()
        e_count = Customer.query.filter_by(risk_level="E").count()

        print("\n" + "=" * 50)
        print("  ** 数据统计 **")
        print("=" * 50)
        print(f"  客户总数: {total}")
        print(f"  A级(低风险): {a_count} 人")
        print(f"  B级(较低风险): {b_count} 人")
        print(f"  C级(中等风险): {c_count} 人")
        print(f"  D级(较高风险): {d_count} 人")
        print(f"  E级(高风险): {e_count} 人")
        print("=" * 50)
        print("\n[OK] 初始化完成！运行 python run.py 启动服务。")


if __name__ == "__main__":
    seed_database()
