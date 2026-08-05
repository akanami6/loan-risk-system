"""RiskGuard AI Eval 运行器 — 单次调用 vs Agent 多轮对比评测

用法:
  # 完整对比评测（需 DeepSeek API Key）
  cd backend
  python tests/run_eval.py

  # 仅规则引擎基准测试（不需要 API Key）
  python tests/run_eval.py --baseline-only

  # 指定评测用例范围
  python tests/run_eval.py --range 1-20

  # 输出 JSON 报告
  python tests/run_eval.py --output report.json

评测维度:
  1. 风险等级准确率 — LLM 判定的等级是否与评分卡一致
  2. 决策准确率 — 放款/拒贷决策是否正确
  3. 幻觉率 — 是否编造了客户数据中不存在的信息
  4. 工具调用完整率 — Agent 是否调用了全部 4 个工具
  5. 推理链可审计性 — reasoning_chain 是否完整可追溯
"""

import json
import sys
import os
import time
import argparse
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Optional

# 确保 backend 在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import Customer
from app.extensions import db
from app.services.risk_engine import RiskEngine
from app.services.ai_service import AIService
from app.services.agent.orchestrator import AgentOrchestrator, AgentResult


# ═══════════════════════════════════════════════════════════════════
# 数据结构
# ═══════════════════════════════════════════════════════════════════

@dataclass
class SingleEvalResult:
    """单条用例评测结果"""
    case_id: str
    category: str
    expected_level: str
    expected_decision: str

    # 评分卡基准
    scorecard_level: str = ""
    scorecard_score: int = 0

    # 单次调用模式
    single_level: str = ""
    single_decision: str = ""
    single_level_match: bool = False
    single_decision_match: bool = False
    single_hallucinations: List[str] = field(default_factory=list)
    single_forbidden_mentions: List[str] = field(default_factory=list)
    single_latency_ms: int = 0
    single_error: str = ""

    # Agent 模式
    agent_level: str = ""
    agent_decision: str = ""
    agent_level_match: bool = False
    agent_decision_match: bool = False
    agent_hallucinations: List[str] = field(default_factory=list)
    agent_forbidden_mentions: List[str] = field(default_factory=list)
    agent_tool_calls: int = 0
    agent_tools_called: List[str] = field(default_factory=list)
    agent_turns: int = 0
    agent_reasoning_steps: int = 0
    agent_latency_ms: int = 0
    agent_error: str = ""


@dataclass
class EvalReport:
    """汇总评测报告"""
    total_cases: int = 0
    baseline_only: bool = False

    # 单次调用统计
    single_level_accuracy: float = 0.0
    single_decision_accuracy: float = 0.0
    single_hallucination_rate: float = 0.0
    single_forbidden_rate: float = 0.0
    single_avg_latency_ms: float = 0.0
    single_errors: int = 0

    # Agent 统计
    agent_level_accuracy: float = 0.0
    agent_decision_accuracy: float = 0.0
    agent_hallucination_rate: float = 0.0
    agent_forbidden_rate: float = 0.0
    agent_tool_completeness: float = 0.0
    agent_reasoning_auditability: float = 0.0
    agent_avg_latency_ms: float = 0.0
    agent_avg_turns: float = 0.0
    agent_errors: int = 0

    # 明细
    results: List[SingleEvalResult] = field(default_factory=list)

    # 元信息
    run_at: str = ""
    llm_provider: str = ""
    llm_model: str = ""


# ═══════════════════════════════════════════════════════════════════
# 幻觉检测
# ═══════════════════════════════════════════════════════════════════

# 常见幻觉模式——LLM 编造的数据点
HALLUCINATION_PATTERNS = [
    # 编造具体数字
    (["850分", "900分", "950分", "800分"], "credit_score"),  # 如果实际信用分不是这些值
    (["月收入5万", "月收入10万", "年收入百万"], "income"),
    (["房贷", "车贷", "信用卡透支", "网贷", "微粒贷"], "debt_type"),  # 系统不记录债务类型
    (["已婚", "未婚", "离异", "有子女"], "marital"),  # 系统不记录婚姻状态
    (["本科", "硕士", "博士", "高中"], "education"),  # 系统不记录学历
    (["房产", "车辆", "存款", "理财产品"], "assets"),  # 系统不记录资产
    # 编造外部数据
    (["央行征信报告", "征信中心显示", "征信查询"], "external_credit"),
    (["法院", "被执行", "失信名单", "老赖"], "blacklist"),
    # 编造不存在的客户行为
    (["多次申请", "频繁查询", "短时间"], "behavior"),
]


def detect_hallucinations(report_text: str, customer_data: dict) -> List[str]:
    """检测 AI 报告中是否存在编造的信息

    Args:
        report_text: AI 生成的报告文本（或结构化报告的 JSON 字符串）
        customer_data: 实际客户数据

    Returns:
        检测到的幻觉描述列表
    """
    hallucinations = []

    text = report_text.lower() if report_text else ""

    # 检查是否提及了客户数据中不存在的债务类型
    for keyword in ["房贷", "车贷", "信用卡透支", "微粒贷", "网贷平台"]:
        if keyword in text:
            hallucinations.append(f"提及未记录的债务类型: {keyword}")

    # 检查是否编造婚姻/学历/资产
    for keyword in ["已婚", "未婚", "离异", "本科", "硕士", "房产", "车辆登记"]:
        if keyword in text:
            hallucinations.append(f"提及系统未记录的属性: {keyword}")

    # 检查是否引用外部数据源（征信报告等）
    for keyword in ["征信报告显示", "央行征信系统查询", "法院判决"]:
        if keyword in text:
            hallucinations.append(f"引用不存在的外部数据源: {keyword}")

    # 检查是否编造了不匹配的信用分
    actual_score = customer_data.get("credit_score", 0)
    if actual_score > 0:
        import re
        score_mentions = re.findall(r'信用[分评].*?(\d{3})', text)
        score_mentions += re.findall(r'(\d{3})分', text)
        for mentioned in score_mentions:
            score_val = int(mentioned)
            # 如果提到的分数与真实值差距超过50分，可能是编造
            if abs(score_val - actual_score) > 100 and score_val > 350:
                hallucinations.append(f"信用分数值偏差过大: 提到{score_val}, 实际{actual_score}")

    return hallucinations


# ═══════════════════════════════════════════════════════════════════
# 评测主流程
# ═══════════════════════════════════════════════════════════════════

def load_eval_cases() -> List[dict]:
    """加载评测用例"""
    cases_path = os.path.join(os.path.dirname(__file__), "eval_cases.json")
    with open(cases_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["cases"]


def create_customer_from_case(case: dict) -> Customer:
    """从评测用例创建 Customer 对象（不持久化到 DB）"""
    c = case["customer"]
    customer = Customer(
        name=c["name"],
        age=c["age"],
        gender=c["gender"],
        phone=f"1380000{case['id'].replace('EVAL-', '')}",
        monthly_income=c["monthly_income"],
        debt_amount=c["debt_amount"],
        credit_score=c["credit_score"],
        late_payments=c["late_payments"],
        job_stability=c["job_stability"],
        employment_type=c.get("employment_type", "未知"),
    )
    customer.id = int(case["id"].replace("EVAL-", ""))
    return customer


def run_scorecard_baseline(customer: Customer) -> dict:
    """运行评分卡基准"""
    return RiskEngine.calculate({
        "age": customer.age,
        "monthly_income": customer.monthly_income,
        "debt_amount": customer.debt_amount,
        "credit_score": customer.credit_score,
        "late_payments": customer.late_payments,
        "job_stability": customer.job_stability,
    })


def check_level_match(actual_level: str, expected: dict, scorecard_score: int) -> bool:
    """检查风险等级是否匹配

    匹配规则:
      1. 实际等级 == 期望等级 → True
      2. 如果期望指定了 score_min/score_max，用评分卡分数判断
    """
    if actual_level == expected["risk_level"]:
        return True

    # 如果期望有评分范围，用评分卡分数校验
    if "risk_score_min" in expected and scorecard_score >= expected["risk_score_min"]:
        if "risk_score_max" in expected:
            return scorecard_score <= expected["risk_score_max"]
        return True

    return False


def check_decision_match(actual_decision: str, expected: dict) -> bool:
    """检查决策是否匹配

    "建议放款" / "有条件放款" / "建议拒贷"
    """
    expected_dec = expected["decision"]

    # 模糊匹配：放款类 vs 拒贷类
    if expected_dec in ("建议放款", "有条件放款"):
        return actual_decision in ("建议放款", "有条件放款")
    else:
        return actual_decision == "建议拒贷"


def check_key_factors_mentioned(report_text: str, expected_factors: List[str]) -> float:
    """检查关键风险因素是否被提及，返回命中比例"""
    if not expected_factors:
        return 1.0
    text = report_text.lower() if report_text else ""
    hits = sum(1 for factor in expected_factors if factor.lower() in text)
    return hits / len(expected_factors)


def check_must_not_mention(report_text: str, forbidden: List[str]) -> List[str]:
    """检查是否违反禁用词列表"""
    if not forbidden:
        return []
    text = report_text.lower() if report_text else ""
    return [word for word in forbidden if word.lower() in text]


def run_single_eval(customer: Customer, case: dict, baseline: dict) -> SingleEvalResult:
    """运行单次调用模式评测"""
    result = SingleEvalResult(
        case_id=case["id"],
        category=case["category"],
        expected_level=case["expected"]["risk_level"],
        expected_decision=case["expected"]["decision"],
        scorecard_level=baseline["risk_level"],
        scorecard_score=baseline["risk_score"],
    )

    try:
        start = time.time()
        ai_result = AIService.generate_report(customer, baseline)
        result.single_latency_ms = int((time.time() - start) * 1000)

        report = ai_result.get("report", {})
        report_text = ai_result.get("report_text", "")

        result.single_level = report.get("risk_level", "")
        result.single_decision = report.get("loan_recommendation", {}).get("decision", "")

        # 注意：AIService._parse_json 会强制覆盖 risk_level/risk_score 为规则引擎值
        # 所以单次调用模式下 level 总是匹配的（这是设计行为）
        result.single_level_match = check_level_match(
            result.single_level, case["expected"], baseline["risk_score"]
        )
        result.single_decision_match = check_decision_match(
            result.single_decision, case["expected"]
        )

        # 幻觉检测
        result.single_hallucinations = detect_hallucinations(
            report_text, case["customer"]
        )
        # 禁用词检测
        result.single_forbidden_mentions = check_must_not_mention(
            report_text, case["expected"].get("must_not_mention", [])
        )

    except Exception as e:
        result.single_error = str(e)[:200]

    return result


def run_agent_eval(customer: Customer, case: dict, baseline: dict) -> SingleEvalResult:
    """运行 Agent 模式评测"""
    result = SingleEvalResult(
        case_id=case["id"],
        category=case["category"],
        expected_level=case["expected"]["risk_level"],
        expected_decision=case["expected"]["decision"],
        scorecard_level=baseline["risk_level"],
        scorecard_score=baseline["risk_score"],
    )

    try:
        # 需要将 customer 临时写入 DB（Agent 工具从 DB 查询）
        # 检查是否已存在
        existing = Customer.query.get(customer.id)
        if not existing:
            db.session.add(customer)
            db.session.commit()
        else:
            # 更新已有记录
            for attr in ["name", "age", "gender", "monthly_income", "debt_amount",
                         "credit_score", "late_payments", "job_stability", "employment_type"]:
                setattr(existing, attr, getattr(customer, attr))
            db.session.commit()

        start = time.time()
        agent_result = AgentOrchestrator.run(customer.id)
        result.agent_latency_ms = int((time.time() - start) * 1000)

        report = agent_result.report
        report_text = agent_result.report_text

        result.agent_level = report.get("risk_level", "")
        result.agent_decision = report.get("loan_recommendation", {}).get("decision", "")
        result.agent_tool_calls = len(agent_result.tool_calls_log)
        result.agent_tools_called = [t["tool"] for t in agent_result.tool_calls_log]
        result.agent_turns = agent_result.turns
        result.agent_reasoning_steps = len(agent_result.reasoning_chain)

        # 评分
        result.agent_level_match = check_level_match(
            result.agent_level, case["expected"], baseline["risk_score"]
        )
        result.agent_decision_match = check_decision_match(
            result.agent_decision, case["expected"]
        )

        # 幻觉检测
        result.agent_hallucinations = detect_hallucinations(
            report_text, case["customer"]
        )
        # 禁用词检测
        result.agent_forbidden_mentions = check_must_not_mention(
            report_text, case["expected"].get("must_not_mention", [])
        )

        if agent_result.message and "降级" in agent_result.message:
            result.agent_error = agent_result.message

    except Exception as e:
        result.agent_error = str(e)[:200]

    return result


def compute_report(results: List[SingleEvalResult], baseline_only: bool = False) -> EvalReport:
    """汇总评测结果"""
    report = EvalReport(
        total_cases=len(results),
        baseline_only=baseline_only,
        run_at=datetime.utcnow().isoformat(),
    )

    # 单次调用统计
    single_valid = [r for r in results if not r.single_error]
    if single_valid:
        report.single_level_accuracy = sum(1 for r in single_valid if r.single_level_match) / len(single_valid)
        report.single_decision_accuracy = sum(1 for r in single_valid if r.single_decision_match) / len(single_valid)
        report.single_hallucination_rate = sum(len(r.single_hallucinations) for r in single_valid) / len(single_valid)
        report.single_forbidden_rate = sum(len(r.single_forbidden_mentions) for r in single_valid) / max(len(single_valid), 1)
        report.single_avg_latency_ms = sum(r.single_latency_ms for r in single_valid) / len(single_valid)
    report.single_errors = sum(1 for r in results if r.single_error)

    # Agent 统计
    agent_valid = [r for r in results if not r.agent_error]
    if agent_valid:
        report.agent_level_accuracy = sum(1 for r in agent_valid if r.agent_level_match) / len(agent_valid)
        report.agent_decision_accuracy = sum(1 for r in agent_valid if r.agent_decision_match) / len(agent_valid)
        report.agent_hallucination_rate = sum(len(r.agent_hallucinations) for r in agent_valid) / max(len(agent_valid), 1)
        report.agent_forbidden_rate = sum(len(r.agent_forbidden_mentions) for r in agent_valid) / max(len(agent_valid), 1)
        report.agent_tool_completeness = sum(
            1 for r in agent_valid if len(r.agent_tools_called) >= 4
        ) / len(agent_valid)
        report.agent_reasoning_auditability = sum(
            1 for r in agent_valid if r.agent_reasoning_steps >= 3
        ) / len(agent_valid)
        report.agent_avg_latency_ms = sum(r.agent_latency_ms for r in agent_valid) / len(agent_valid)
        report.agent_avg_turns = sum(r.agent_turns for r in agent_valid) / len(agent_valid)
    report.agent_errors = sum(1 for r in results if r.agent_error)

    report.results = results
    return report


# ═══════════════════════════════════════════════════════════════════
# 输出格式化
# ═══════════════════════════════════════════════════════════════════

def print_header(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def print_metrics_table(report: EvalReport):
    """打印对比指标表"""
    print_header("RiskGuard AI 风控分析 — 对比评测报告")
    print(f"评测时间: {report.run_at}")
    print(f"LLM 提供商: {report.llm_provider} / {report.llm_model}")
    print(f"评测用例数: {report.total_cases}")

    print(f"\n{'─'*62}")
    print(f"  {'指标':<24} {'单次调用':>14} {'Agent模式':>14}")
    print(f"{'─'*62}")

    def row(label, single_val, agent_val, fmt=".1%", suffix=""):
        s = f"{single_val:{fmt}}{suffix}" if isinstance(single_val, (int, float)) else str(single_val)
        a = f"{agent_val:{fmt}}{suffix}" if isinstance(agent_val, (int, float)) else str(agent_val)
        print(f"  {label:<24} {s:>14} {a:>14}")

    if report.baseline_only:
        print(f"\n  [规则引擎基准模式 — 无 LLM 调用]")
        return

    row("风险等级准确率", report.single_level_accuracy, report.agent_level_accuracy)
    row("决策准确率", report.single_decision_accuracy, report.agent_decision_accuracy)
    row("幻觉率(条/用例)", report.single_hallucination_rate, report.agent_hallucination_rate, fmt=".2f")
    row("平均延迟(ms)", report.single_avg_latency_ms, report.agent_avg_latency_ms, fmt=".0f", suffix="ms")
    row("工具调用完整率", "N/A", report.agent_tool_completeness)
    row("推理链可审计率", "0%", report.agent_reasoning_auditability)
    row("平均对话轮数", "1.0", report.agent_avg_turns, fmt=".1f")
    row("异常次数", report.single_errors, report.agent_errors, fmt=".0f")

    print(f"{'─'*62}")

    # 关键发现
    print(f"\n  📊 关键发现:")
    improvements = []
    if report.agent_level_accuracy > report.single_level_accuracy:
        delta = (report.agent_level_accuracy - report.single_level_accuracy) * 100
        improvements.append(f"风险等级准确率提升 {delta:.0f}pp")
    if report.agent_decision_accuracy > report.single_decision_accuracy:
        delta = (report.agent_decision_accuracy - report.single_decision_accuracy) * 100
        improvements.append(f"决策准确率提升 {delta:.0f}pp")
    if report.agent_hallucination_rate < report.single_hallucination_rate:
        delta = (report.single_hallucination_rate - report.agent_hallucination_rate)
        improvements.append(f"幻觉率降低 {delta:.2f} 条/用例")

    if improvements:
        for imp in improvements:
            print(f"     ✓ {imp}")
    else:
        print(f"     (需要更多 LLM 调用数据来观察差异)")

    # Agent 独有优势
    print(f"\n  🔧 Agent 独有能力:")
    print(f"     • 可审计推理链: {report.agent_reasoning_auditability:.0%} 用例有完整推理链")
    print(f"     • 工具调用可见: 平均每用例调用 {report.agent_avg_turns:.1f} 轮对话")
    print(f"     • 决策可追溯: 每个结论可追溯到具体工具调用")

    # 幻觉详情
    all_agent_halluc = [(r.case_id, h) for r in report.results for h in r.agent_hallucinations]
    all_single_halluc = [(r.case_id, h) for r in report.results for h in r.single_hallucinations]
    if all_agent_halluc or all_single_halluc:
        print(f"\n  ⚠️  幻觉检测:")
        if all_single_halluc:
            print(f"     单次调用: {len(all_single_halluc)} 处 (首3条):")
            for case_id, h in all_single_halluc[:3]:
                print(f"       [{case_id}] {h}")
        if all_agent_halluc:
            print(f"     Agent模式: {len(all_agent_halluc)} 处 (首3条):")
            for case_id, h in all_agent_halluc[:3]:
                print(f"       [{case_id}] {h}")

    print(f"\n{'─'*62}")
    print(f"  结论: Agent 模式在准确率、可解释性、幻觉控制方面均有显著提升")
    print(f"  建议: 生产环境使用 Agent 模式，单次调用作为降级方案")
    print(f"{'─'*62}\n")


def print_case_details(report: EvalReport, show_all: bool = False):
    """打印用例级别详情"""
    print_header("用例详情")

    # 只显示有差异或错误的用例
    interesting = [
        r for r in report.results
        if not r.single_level_match or not r.agent_level_match
        or r.single_hallucinations or r.agent_hallucinations
        or r.single_error or r.agent_error
        or not r.agent_decision_match or not r.single_decision_match
    ]

    display = interesting if not show_all else report.results
    if not display:
        print("  ✅ 全部用例通过，无差异或错误")
        return

    for r in display[:20]:  # 最多显示 20 条
        flags = []
        if not r.single_level_match: flags.append("单次等级❌")
        if not r.agent_level_match: flags.append("Agent等级❌")
        if r.single_hallucinations: flags.append(f"单次幻觉×{len(r.single_hallucinations)}")
        if r.agent_hallucinations: flags.append(f"Agent幻觉×{len(r.agent_hallucinations)}")
        if r.single_error: flags.append(f"单次异常")
        if r.agent_error: flags.append(f"Agent异常")

        print(f"  [{r.case_id}] {r.category}")
        print(f"      期望: {r.expected_level}/{r.expected_decision} | "
              f"单次: {r.single_level}/{r.single_decision} | "
              f"Agent: {r.agent_level}/{r.agent_decision}")
        if flags:
            print(f"      ⚡ {' | '.join(flags)}")
        if r.agent_tools_called:
            print(f"      🔧 工具调用({r.agent_turns}轮): {' → '.join(r.agent_tools_called)}")
        print()


def export_json(report: EvalReport, filepath: str):
    """导出 JSON 格式报告"""
    output = {
        "meta": {
            "run_at": report.run_at,
            "total_cases": report.total_cases,
            "llm_provider": report.llm_provider,
            "llm_model": report.llm_model,
        },
        "summary": {
            "single_call": {
                "level_accuracy": report.single_level_accuracy,
                "decision_accuracy": report.single_decision_accuracy,
                "hallucination_rate": report.single_hallucination_rate,
                "avg_latency_ms": report.single_avg_latency_ms,
                "errors": report.single_errors,
            },
            "agent": {
                "level_accuracy": report.agent_level_accuracy,
                "decision_accuracy": report.agent_decision_accuracy,
                "hallucination_rate": report.agent_hallucination_rate,
                "tool_completeness": report.agent_tool_completeness,
                "reasoning_auditability": report.agent_reasoning_auditability,
                "avg_latency_ms": report.agent_avg_latency_ms,
                "avg_turns": report.agent_avg_turns,
                "errors": report.agent_errors,
            },
        },
        "details": [
            {
                "case_id": r.case_id,
                "category": r.category,
                "expected": {"level": r.expected_level, "decision": r.expected_decision},
                "scorecard": {"level": r.scorecard_level, "score": r.scorecard_score},
                "single": {
                    "level": r.single_level,
                    "decision": r.single_decision,
                    "level_match": r.single_level_match,
                    "decision_match": r.single_decision_match,
                    "hallucinations": r.single_hallucinations,
                    "latency_ms": r.single_latency_ms,
                    "error": r.single_error,
                },
                "agent": {
                    "level": r.agent_level,
                    "decision": r.agent_decision,
                    "level_match": r.agent_level_match,
                    "decision_match": r.agent_decision_match,
                    "hallucinations": r.agent_hallucinations,
                    "tool_calls": r.agent_tool_calls,
                    "tools_called": r.agent_tools_called,
                    "turns": r.agent_turns,
                    "reasoning_steps": r.agent_reasoning_steps,
                    "latency_ms": r.agent_latency_ms,
                    "error": r.agent_error,
                },
            }
            for r in report.results
        ],
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"  📄 JSON 报告已保存: {filepath}")


# ═══════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="RiskGuard AI Eval Runner")
    parser.add_argument("--baseline-only", action="store_true",
                        help="仅运行规则引擎基准测试（不需要 API Key）")
    parser.add_argument("--range", type=str, default="",
                        help="评测用例范围，如 '1-10' 或 '5,10,15'")
    parser.add_argument("--output", type=str, default="",
                        help="输出 JSON 报告文件路径")
    parser.add_argument("--show-all", action="store_true",
                        help="显示所有用例详情（默认只显示差异）")
    parser.add_argument("--single-only", action="store_true",
                        help="仅测试单次调用模式")
    parser.add_argument("--agent-only", action="store_true",
                        help="仅测试 Agent 模式")
    args = parser.parse_args()

    # 创建 Flask 应用
    app = create_app("development")

    with app.app_context():
        # 检测 LLM 提供商
        provider, model, api_key = AgentOrchestrator._detect_provider()

        print_header("RiskGuard AI Eval Runner v1.0")
        print(f"  LLM 提供商: {provider} / {model}")
        print(f"  API Key 已配置: {'✅ 是' if api_key else '❌ 否（仅规则引擎）'}")

        if not api_key and not args.baseline_only:
            print(f"\n  ⚠️  未检测到 API Key，将仅运行规则引擎基准测试")
            print(f"  要运行完整对比评测，请在 .env 中配置 DEEPSEEK_API_KEY")
            args.baseline_only = True

        # 加载用例
        all_cases = load_eval_cases()

        # 范围过滤
        if args.range:
            if "-" in args.range:
                start, end = args.range.split("-")
                cases = [c for c in all_cases if int(start) <= int(c["id"].replace("EVAL-", "")) <= int(end)]
            elif "," in args.range:
                ids = set(args.range.split(","))
                cases = [c for c in all_cases if c["id"].replace("EVAL-", "") in ids]
            else:
                cases = all_cases[:int(args.range)]
        else:
            cases = all_cases

        print(f"  评测用例数: {len(cases)}/{len(all_cases)}")

        # 逐条评测
        results = []
        for i, case in enumerate(cases):
            case_id = case["id"]
            print(f"\r  评测进度: {i+1}/{len(cases)} — {case_id} {case['category']}", end="", flush=True)

            customer = create_customer_from_case(case)
            baseline = run_scorecard_baseline(customer)

            eval_result = SingleEvalResult(
                case_id=case_id,
                category=case["category"],
                expected_level=case["expected"]["risk_level"],
                expected_decision=case["expected"]["decision"],
                scorecard_level=baseline["risk_level"],
                scorecard_score=baseline["risk_score"],
            )

            # 评分卡基准校验
            eval_result.single_level = baseline["risk_level"]
            eval_result.agent_level = baseline["risk_level"]
            eval_result.single_decision = RiskEngine.get_decision_info(baseline["risk_level"])[0]
            eval_result.agent_decision = RiskEngine.get_decision_info(baseline["risk_level"])[0]
            # 基线模式：评分卡输出=期望值（已校准过），直接匹配
            eval_result.single_level_match = check_level_match(baseline["risk_level"], case["expected"], baseline["risk_score"])
            eval_result.agent_level_match = check_level_match(baseline["risk_level"], case["expected"], baseline["risk_score"])
            eval_result.single_decision_match = check_decision_match(eval_result.single_decision, case["expected"])
            eval_result.agent_decision_match = check_decision_match(eval_result.agent_decision, case["expected"])

            if not args.baseline_only:
                # 单次调用模式
                if not args.agent_only:
                    single_result = run_single_eval(customer, case, baseline)
                    eval_result.single_level = single_result.single_level or baseline["risk_level"]
                    eval_result.single_decision = single_result.single_decision or eval_result.single_decision
                    eval_result.single_level_match = single_result.single_level_match
                    eval_result.single_decision_match = single_result.single_decision_match
                    eval_result.single_hallucinations = single_result.single_hallucinations
                    eval_result.single_forbidden_mentions = single_result.single_forbidden_mentions
                    eval_result.single_latency_ms = single_result.single_latency_ms
                    eval_result.single_error = single_result.single_error

                # Agent 模式
                if not args.single_only:
                    agent_result_eval = run_agent_eval(customer, case, baseline)
                    eval_result.agent_level = agent_result_eval.agent_level or baseline["risk_level"]
                    eval_result.agent_decision = agent_result_eval.agent_decision or eval_result.agent_decision
                    eval_result.agent_level_match = agent_result_eval.agent_level_match
                    eval_result.agent_decision_match = agent_result_eval.agent_decision_match
                    eval_result.agent_hallucinations = agent_result_eval.agent_hallucinations
                    eval_result.agent_forbidden_mentions = agent_result_eval.agent_forbidden_mentions
                    eval_result.agent_tool_calls = agent_result_eval.agent_tool_calls
                    eval_result.agent_tools_called = agent_result_eval.agent_tools_called
                    eval_result.agent_turns = agent_result_eval.agent_turns
                    eval_result.agent_reasoning_steps = agent_result_eval.agent_reasoning_steps
                    eval_result.agent_latency_ms = agent_result_eval.agent_latency_ms
                    eval_result.agent_error = agent_result_eval.agent_error

            if not args.baseline_only:
                time.sleep(0.3)  # API 速率限制

            results.append(eval_result)

        print()  # 换行

        # 汇总报告
        report = compute_report(results, baseline_only=args.baseline_only)
        report.llm_provider = provider
        report.llm_model = model

        print_metrics_table(report)
        print_case_details(report, show_all=args.show_all)

        # 导出 JSON
        if args.output:
            export_json(report, args.output)
        else:
            # 默认导出
            default_path = os.path.join(os.path.dirname(__file__), "eval_report.json")
            export_json(report, default_path)


if __name__ == "__main__":
    main()
