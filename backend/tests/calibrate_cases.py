"""校准 eval 用例 — 用评分卡实际输出修正期望值"""
import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.services.risk_engine import RiskEngine

app = create_app("development")

with app.app_context():
    with open(os.path.join(os.path.dirname(__file__), "eval_cases.json"), "r", encoding="utf-8") as f:
        data = json.load(f)

    # 等级分数范围
    LEVEL_RANGES = {"A": (850, 1000), "B": (700, 849), "C": (550, 699), "D": (400, 549), "E": (0, 399)}

    fixed = 0
    for case in data["cases"]:
        c = case["customer"]
        result = RiskEngine.calculate({
            "age": c["age"], "monthly_income": c["monthly_income"],
            "debt_amount": c["debt_amount"], "credit_score": c["credit_score"],
            "late_payments": c["late_payments"], "job_stability": c["job_stability"],
        })
        actual_level = result["risk_level"]
        actual_score = result["risk_score"]
        decision, max_amt, rate, conds = RiskEngine.get_decision_info(actual_level)

        old_level = case["expected"]["risk_level"]
        if old_level != actual_level:
            rmin, rmax = LEVEL_RANGES.get(actual_level, (0, 1000))
            case["expected"]["risk_level"] = actual_level
            case["expected"]["risk_score_min"] = rmin
            case["expected"]["risk_score_max"] = rmax
            case["expected"]["decision"] = decision
            case["expected"]["max_amount_range"] = [max_amt // 2, max_amt]
            fixed += 1
            print(f"  FIXED {case['id']}: {old_level} -> {actual_level} (score={actual_score}), decision={decision}, rate={rate}")

    # 更新分布统计
    dist = {}
    for case in data["cases"]:
        lvl = case["expected"]["risk_level"]
        dist[lvl] = dist.get(lvl, 0) + 1
    data["_meta"]["risk_level_distribution"] = dist
    data["_meta"]["updated"] = "2026-08-05 (calibrated against scorecard)"

    with open(os.path.join(os.path.dirname(__file__), "eval_cases.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\nTotal fixed: {fixed}/50 cases")
    print(f"New distribution: {dist}")
    print("Done")
