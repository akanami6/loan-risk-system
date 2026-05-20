"""RiskGuard 假数据生成器 — 生成 50 条逼真的客户数据

运行方式:
    cd backend
    python scripts/seed_data.py
"""
import json
import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from app import create_app
from app.models import User, Customer
from app.extensions import db
from app.services.risk_engine import RiskEngine

# ==================== 姓名库 ====================
SURNAMES = ["张", "李", "王", "刘", "陈", "杨", "黄", "赵", "周", "吴",
            "徐", "孙", "马", "朱", "胡", "林", "郭", "何", "高", "罗",
            "郑", "梁", "谢", "宋", "唐", "韩", "曹", "许", "邓", "冯"]
GIVEN_NAMES = ["伟", "芳", "娜", "秀英", "敏", "静", "丽", "强", "磊", "军",
               "洋", "勇", "艳", "杰", "娟", "涛", "明", "超", "秀兰", "霞",
               "平", "刚", "桂英", "文", "华", "飞", "玉兰", "斌", "玲", "国强",
               "建国", "建军", "建华", "志强", "志明", "文博", "雨桐", "梓涵", "一诺", "欣怡"]

EMPLOYMENT_TYPES = ["公务员/事业单位", "国企", "上市公司", "民营企业",
                    "民营企业", "民营企业", "自由职业", "个体经营", "上市公司"]

PHONE_PREFIXES = ["138", "139", "150", "151", "152", "186", "187", "188", "189", "135"]


def generate_phone():
    return random.choice(PHONE_PREFIXES) + "".join(str(random.randint(0, 9)) for _ in range(8))


def generate_id_card():
    return f"{random.randint(310000, 510000)}****{random.randint(1000, 9999)}"


def generate_customer_data():
    """生成一条随机的客户数据"""
    age = random.randint(20, 62)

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

    credit_score = int(random.triangular(400, 850, 650))
    late_payments = random.choices([0, 1, 2, 3, 4, 5], weights=[50, 20, 15, 8, 5, 2])[0]
    debt_ratio = random.uniform(0, 2.0)
    debt_amount = round(income * debt_ratio, -2)

    if age < 25:
        job_stability = random.choices([1, 2, 3, 4, 5], weights=[2, 3, 3, 1, 1])[0]
    elif age < 35:
        job_stability = random.choices([1, 2, 3, 4, 5], weights=[1, 2, 4, 2, 1])[0]
    else:
        job_stability = random.choices([1, 2, 3, 4, 5], weights=[1, 1, 2, 3, 3])[0]

    return {
        "name": random.choice(SURNAMES) + random.choice(GIVEN_NAMES),
        "age": age, "gender": random.choice(["男", "女"]),
        "phone": generate_phone(), "id_card": generate_id_card(),
        "monthly_income": income, "debt_amount": debt_amount,
        "credit_score": credit_score, "late_payments": late_payments,
        "job_stability": job_stability,
        "employment_type": random.choice(EMPLOYMENT_TYPES),
    }


def seed():
    """初始化数据库并填充假数据"""
    app = create_app()

    with app.app_context():
        db.drop_all()
        db.create_all()

        print("=" * 50)
        print("  RiskGuard — 数据初始化")
        print("=" * 50)

        # 管理员账号
        admin = User(username="admin", password_hash=generate_password_hash("admin123"), role="admin")
        db.session.add(admin)
        print("[OK] 管理员: admin / admin123")

        # 分析师账号
        analyst = User(username="analyst", password_hash=generate_password_hash("analyst123"), role="analyst")
        db.session.add(analyst)
        print("[OK] 分析师: analyst / analyst123")

        print("\n[*] 生成 50 条客户数据...")

        for i in range(50):
            data = generate_customer_data()
            score = RiskEngine.calculate(data)

            customer = Customer(
                risk_score=score["risk_score"],
                risk_level=score["risk_level"],
                risk_advice=score["risk_advice"],
                feature_scores=json.dumps(score["feature_scores"], ensure_ascii=False),
                created_at=datetime.utcnow() - timedelta(days=random.randint(0, 90)),
                **data,
            )
            customer.updated_at = customer.created_at
            db.session.add(customer)

            if (i + 1) % 10 == 0:
                print(f"  {i + 1}/50 ...")

        db.session.commit()
        print("\n[OK] 50 条客户数据生成完成！")

        # 统计
        from app.repository import CustomerRepository
        total = CustomerRepository.total_count()
        levels = {lv: CustomerRepository.count_by_level(lv) for lv in "ABCDE"}

        print("\n" + "=" * 50)
        print("  数据概览")
        print("=" * 50)
        print(f"  客户总数: {total}")
        for lv in "ABCDE":
            print(f"  {lv}级: {levels[lv]} 人")
        print("=" * 50)
        print("\n[OK] 初始化完成！运行 python run.py 启动服务。")


if __name__ == "__main__":
    seed()
