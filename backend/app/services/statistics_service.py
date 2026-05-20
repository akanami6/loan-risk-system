"""统计服务 — 风控仪表盘所有图表数据计算

从 Repository 层获取原始数据，计算统计指标，返回格式化结果。
"""
from datetime import datetime, timedelta
from app.repository import CustomerRepository
from app.services.risk_engine import RiskEngine


class StatisticsService:
    """风控统计分析服务"""

    # ==================== 概览数据 ====================

    @classmethod
    def get_overview(cls):
        """系统概览 — KPI 卡片数据"""
        total = CustomerRepository.total_count()
        if total == 0:
            return {
                "total_customers": 0, "today_new": 0, "avg_risk_score": 0,
                "pass_rate": 0, "bad_debt_rate": 0, "overdue_rate": 0,
                "total_estimated_loan": 0, "level_distribution": {},
            }

        avg_score = CustomerRepository.avg_score()
        today_count = CustomerRepository.count_today()

        level_counts = {}
        for lv in ["A", "B", "C", "D", "E"]:
            level_counts[lv] = CustomerRepository.count_by_level(lv)

        pass_count = level_counts["A"] + level_counts["B"]
        pass_rate = round(pass_count / total * 100, 1)
        bad_count = level_counts["D"] + level_counts["E"]
        bad_rate = round(bad_count / total * 100, 1)
        overdue_count = CustomerRepository.count_overdue()
        overdue_rate = round(overdue_count / total * 100, 1)

        total_loan = sum(level_counts[lv] * RiskEngine.LEVEL_MAX_LOAN[lv] for lv in level_counts)

        return {
            "total_customers": total,
            "today_new": today_count,
            "avg_risk_score": avg_score,
            "pass_rate": pass_rate,
            "bad_debt_rate": bad_rate,
            "overdue_rate": overdue_rate,
            "total_estimated_loan": total_loan,
            "level_distribution": level_counts,
        }

    # ==================== 图表数据 ====================

    @classmethod
    def get_charts(cls):
        """图表数据 — 分布统计"""
        customers = CustomerRepository.find_all_raw()

        # 年龄分布
        age = {"18-25": 0, "26-35": 0, "36-45": 0, "46-55": 0, "56+": 0}
        for c in customers:
            if c.age <= 25: age["18-25"] += 1
            elif c.age <= 35: age["26-35"] += 1
            elif c.age <= 45: age["36-45"] += 1
            elif c.age <= 55: age["46-55"] += 1
            else: age["56+"] += 1

        # 收入分布
        income_dist = {"<5k": 0, "5k-10k": 0, "10k-20k": 0, "20k-30k": 0, ">30k": 0}
        for c in customers:
            inc = c.monthly_income
            if inc < 5000: income_dist["<5k"] += 1
            elif inc < 10000: income_dist["5k-10k"] += 1
            elif inc < 20000: income_dist["10k-20k"] += 1
            elif inc < 30000: income_dist["20k-30k"] += 1
            else: income_dist[">30k"] += 1

        # 等级分布
        level_counts = {}
        for lv in ["A", "B", "C", "D", "E"]:
            level_counts[lv] = sum(1 for c in customers if c.risk_level == lv)

        # 信用分分布
        credit = {"350-450": 0, "450-550": 0, "550-650": 0, "650-750": 0, "750-850": 0, "850-950": 0}
        for c in customers:
            cs = c.credit_score
            if cs < 450: credit["350-450"] += 1
            elif cs < 550: credit["450-550"] += 1
            elif cs < 650: credit["550-650"] += 1
            elif cs < 750: credit["650-750"] += 1
            elif cs < 850: credit["750-850"] += 1
            else: credit["850-950"] += 1

        # DTI 分布
        dti_dist = {"≤30%": 0, "30%-50%": 0, "50%-70%": 0, "70%-100%": 0, ">100%": 0}
        for c in customers:
            dti = c.dti
            if dti <= 30: dti_dist["≤30%"] += 1
            elif dti <= 50: dti_dist["30%-50%"] += 1
            elif dti <= 70: dti_dist["50%-70%"] += 1
            elif dti <= 100: dti_dist["70%-100%"] += 1
            else: dti_dist[">100%"] += 1

        # 散点数据
        scatter = [{"late_payments": c.late_payments, "risk_score": c.risk_score, "risk_level": c.risk_level} for c in customers]

        # 月度趋势
        monthly_new = []
        monthly_trend = []
        for i in range(11, -1, -1):
            month_start = datetime.utcnow().replace(day=1) - timedelta(days=30 * i)
            label = month_start.strftime("%Y-%m")
            month_customers = CustomerRepository.find_by_month(label)
            count = len(month_customers)
            monthly_new.append({"month": label, "count": count})

            if count > 0:
                avg = sum(c.risk_score for c in month_customers) / count
                bad = sum(1 for c in month_customers if c.risk_level in ("D", "E"))
                ovd = sum(1 for c in month_customers if c.late_payments > 0)
            else:
                avg, bad, ovd = 0, 0, 0

            monthly_trend.append({
                "month": label, "count": count, "avg_score": round(avg, 1),
                "bad_debt_count": bad, "bad_debt_rate": round(bad / count * 100, 1) if count else 0,
                "overdue_count": ovd, "overdue_rate": round(ovd / count * 100, 1) if count else 0,
            })

        return {
            "age_distribution": age,
            "income_distribution": income_dist,
            "credit_distribution": credit,
            "dti_distribution": dti_dist,
            "level_distribution": level_counts,
            "late_vs_level": scatter,
            "monthly_new": monthly_new,
            "monthly_risk_trend": monthly_trend,
        }

    # ==================== 风险热力图 ====================

    @classmethod
    def get_heatmap(cls):
        """年龄 × 收入 → 平均风险评分 热力图矩阵"""
        customers = CustomerRepository.find_all_raw()
        age_bins = ["18-25", "26-35", "36-45", "46-55", "56+"]
        income_bins = ["<5k", "5k-10k", "10k-20k", "20k-30k", ">30k"]

        matrix_sum = [[0] * 5 for _ in range(5)]
        matrix_cnt = [[0] * 5 for _ in range(5)]

        for c in customers:
            row = 0 if c.age <= 25 else 1 if c.age <= 35 else 2 if c.age <= 45 else 3 if c.age <= 55 else 4
            inc = c.monthly_income
            col = 0 if inc < 5000 else 1 if inc < 10000 else 2 if inc < 20000 else 3 if inc < 30000 else 4
            matrix_sum[row][col] += c.risk_score
            matrix_cnt[row][col] += 1

        data = []
        for row in range(5):
            for col in range(5):
                avg = round(matrix_sum[row][col] / matrix_cnt[row][col], 1) if matrix_cnt[row][col] > 0 else -1
                data.append([col, row, avg])

        return {"x_labels": income_bins, "y_labels": age_bins, "data": data, "max_value": 1000, "min_value": 0}

    # ==================== 高风险客户 ====================

    @classmethod
    def get_high_risk(cls, limit=10):
        """高风险客户列表"""
        customers = CustomerRepository.find_high_risk(limit=min(limit, 50))
        result = []
        for c in customers:
            result.append({
                "id": c.id, "name": c.name, "age": c.age,
                "monthly_income": c.monthly_income, "debt_amount": c.debt_amount,
                "dti": c.dti, "credit_score": c.credit_score,
                "late_payments": c.late_payments,
                "risk_score": c.risk_score, "risk_level": c.risk_level,
            })
        return {"count": len(result), "customers": result}

    # ==================== 资产组合健康度 ====================

    @classmethod
    def get_portfolio(cls):
        """资产组合健康度"""
        customers = CustomerRepository.find_all_raw()
        total = len(customers)
        if total == 0:
            return {"total": 0, "avg_dti": 0, "avg_credit": 0, "level_ratio": {}, "concentration_risk": "无数据"}

        dti_list = [c.dti for c in customers]
        credit_list = [c.credit_score for c in customers]
        level_counts = {lv: sum(1 for c in customers if c.risk_level == lv) for lv in ["A", "B", "C", "D", "E"]}

        avg_dti = round(sum(dti_list) / total, 1)
        avg_credit = round(sum(credit_list) / total, 1)
        level_ratio = {lv: round(cnt / total * 100, 1) for lv, cnt in level_counts.items()}

        high_risk_pct = level_ratio.get("D", 0) + level_ratio.get("E", 0)
        if high_risk_pct > 30:
            risk = "高风险集中 — D/E级占比超过30%，建议立即收缩信贷敞口"
        elif high_risk_pct > 15:
            risk = "中等风险集中 — D/E级占比15%-30%，需加强贷后监控"
        else:
            risk = "风险分散良好 — D/E级占比低于15%"

        return {"total": total, "avg_dti": avg_dti, "avg_credit": avg_credit, "level_ratio": level_ratio, "concentration_risk": risk, "level_counts": level_counts}

    # ==================== 数据导出 ====================

    @classmethod
    def export_customers(cls):
        """导出全部客户"""
        customers = CustomerRepository.find_all_raw()
        return [{
            "姓名": c.name, "年龄": c.age, "性别": c.gender,
            "月收入": c.monthly_income, "负债": c.debt_amount,
            "信用分": c.credit_score, "逾期次数": c.late_payments,
            "工作稳定性": c.job_stability, "风险评分": c.risk_score, "风险等级": c.risk_level,
        } for c in customers]
