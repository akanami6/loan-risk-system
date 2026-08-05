"""Agent 工具集 — 4 个风控分析工具

每个工具包含:
  - OpenAI function calling 格式的 JSON Schema（供 LLM 理解何时调用）
  - Python 执行函数（实际查询数据库 / 调用评分卡）
  - 返回结构化 JSON 字符串（追加到 LLM 对话中）

工具列表:
  1. get_customer_profile     — 查询客户完整画像
  2. run_risk_scorecard       — 执行评分卡计算
  3. query_overdue_history    — 查询逾期历史与对比
  4. generate_risk_report     — 生成最终结构化报告
"""
import json
from datetime import datetime
from flask import current_app
from app.repository import CustomerRepository
from app.services.risk_engine import RiskEngine


# ═══════════════════════════════════════════════════════════════════
# Tool 1: 查询客户画像
# ═══════════════════════════════════════════════════════════════════

TOOL_GET_CUSTOMER_PROFILE = {
    "type": "function",
    "function": {
        "name": "get_customer_profile",
        "description": "根据客户ID查询完整客户画像，包括基本信息、财务数据、信用记录。在分析任何客户前必须先调用此工具获取数据。",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "integer",
                    "description": "客户唯一标识ID"
                }
            },
            "required": ["customer_id"],
            "additionalProperties": False
        }
    }
}


def execute_get_customer_profile(customer_id: int) -> str:
    """执行客户画像查询

    Args:
        customer_id: 客户ID

    Returns:
        JSON 字符串，包含客户完整信息或错误信息
    """
    customer = CustomerRepository.find_by_id(customer_id)
    if not customer:
        return json.dumps({"error": f"客户 {customer_id} 不存在"}, ensure_ascii=False)

    return json.dumps({
        "customer_id": customer.id,
        "name": customer.name,
        "age": customer.age,
        "gender": customer.gender,
        "employment_type": customer.employment_type or "未知",
        "job_stability": customer.job_stability,
        "monthly_income": customer.monthly_income,
        "debt_amount": customer.debt_amount,
        "dti": customer.dti,
        "credit_score": customer.credit_score,
        "late_payments": customer.late_payments,
        "existing_risk_score": customer.risk_score,
        "existing_risk_level": customer.risk_level,
    }, ensure_ascii=False)


# ═══════════════════════════════════════════════════════════════════
# Tool 2: 执行评分卡
# ═══════════════════════════════════════════════════════════════════

TOOL_RUN_SCORECARD = {
    "type": "function",
    "function": {
        "name": "run_risk_scorecard",
        "description": "基于客户数据执行加权评分卡计算，返回6维度评分和综合风险等级。在获取客户数据后调用此工具进行量化评估。",
        "parameters": {
            "type": "object",
            "properties": {
                "age": {
                    "type": "integer",
                    "description": "客户年龄"
                },
                "monthly_income": {
                    "type": "number",
                    "description": "月收入（元）"
                },
                "debt_amount": {
                    "type": "number",
                    "description": "总负债（元）"
                },
                "credit_score": {
                    "type": "integer",
                    "description": "央行信用分（350-950）"
                },
                "late_payments": {
                    "type": "integer",
                    "description": "历史逾期次数"
                },
                "job_stability": {
                    "type": "integer",
                    "description": "工作稳定性（1-5）"
                }
            },
            "required": ["age", "monthly_income", "debt_amount", "credit_score", "late_payments", "job_stability"],
            "additionalProperties": False
        }
    }
}


def execute_run_scorecard(age, monthly_income, debt_amount, credit_score, late_payments, job_stability) -> str:
    """执行评分卡计算

    Args:
        age: 年龄
        monthly_income: 月收入
        debt_amount: 总负债
        credit_score: 信用分
        late_payments: 逾期次数
        job_stability: 工作稳定性(1-5)

    Returns:
        JSON 字符串，包含评分卡完整结果
    """
    try:
        result = RiskEngine.calculate({
            "age": int(age),
            "monthly_income": float(monthly_income),
            "debt_amount": float(debt_amount),
            "credit_score": int(credit_score),
            "late_payments": int(late_payments),
            "job_stability": int(job_stability),
        })

        # 获取决策建议
        decision, max_amt, rate, conditions = RiskEngine.get_decision_info(result["risk_level"])

        return json.dumps({
            "risk_score": result["risk_score"],
            "risk_level": result["risk_level"],
            "risk_advice": result["risk_advice"],
            "feature_scores": {
                "年龄（满分150）": result["feature_scores"]["年龄"],
                "月收入（满分250）": result["feature_scores"]["月收入"],
                "负债收入比（满分250）": result["feature_scores"]["负债收入比"],
                "信用分（满分200）": result["feature_scores"]["信用分"],
                "逾期次数（满分100）": result["feature_scores"]["逾期次数"],
                "工作稳定性（满分50）": result["feature_scores"]["工作稳定性"],
            },
            "decision_guidance": {
                "decision": decision,
                "max_amount": max_amt,
                "suggested_rate": rate,
                "conditions": conditions,
            },
            "dti": round(debt_amount / monthly_income * 100, 1) if float(monthly_income) > 0 else 100.0,
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"评分卡计算失败: {str(e)}"}, ensure_ascii=False)


# ═══════════════════════════════════════════════════════════════════
# Tool 3: 查询逾期历史
# ═══════════════════════════════════════════════════════════════════

TOOL_QUERY_OVERDUE = {
    "type": "function",
    "function": {
        "name": "query_overdue_history",
        "description": "查询客户的逾期历史详情，并与全行平均水平对比，评估客户的还款意愿风险。",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "integer",
                    "description": "客户唯一标识ID"
                }
            },
            "required": ["customer_id"],
            "additionalProperties": False
        }
    }
}


def execute_query_overdue(customer_id: int) -> str:
    """查询逾期历史并与组合均值对比

    Args:
        customer_id: 客户ID

    Returns:
        JSON 字符串，包含逾期详情和对比数据
    """
    customer = CustomerRepository.find_by_id(customer_id)
    if not customer:
        return json.dumps({"error": f"客户 {customer_id} 不存在"}, ensure_ascii=False)

    # 组合统计
    total_customers = CustomerRepository.total_count()
    overdue_count = CustomerRepository.count_overdue()
    avg_score = CustomerRepository.avg_score()

    # 逾期严重度评估
    late = customer.late_payments
    if late == 0:
        severity = "无逾期记录"
        risk_flag = "low"
    elif late == 1:
        severity = "轻微逾期"
        risk_flag = "medium"
    elif late <= 3:
        severity = "中度逾期"
        risk_flag = "medium"
    else:
        severity = "严重逾期"
        risk_flag = "high"

    portfolio_overdue_rate = round(overdue_count / total_customers * 100, 1) if total_customers > 0 else 0

    return json.dumps({
        "customer_id": customer.id,
        "late_payments": late,
        "severity_assessment": severity,
        "risk_flag": risk_flag,
        "portfolio_comparison": {
            "total_customers": total_customers,
            "customers_with_overdue": overdue_count,
            "portfolio_overdue_rate": f"{portfolio_overdue_rate}%",
            "portfolio_avg_score": avg_score,
            "customer_vs_portfolio": "低于" if (customer.risk_score or 0) < avg_score else "高于或等于",
        },
        "interpretation": _interpret_overdue(late, portfolio_overdue_rate),
    }, ensure_ascii=False)


def _interpret_overdue(late_count: int, portfolio_rate: float) -> str:
    """逾期情况解读"""
    if late_count == 0:
        return "该客户无历史逾期记录，还款意愿指标优良。"
    elif late_count <= 2:
        return f"该客户有{late_count}次逾期，处于可接受范围，但需关注还款习惯。"
    else:
        return f"该客户逾期{late_count}次，还款意愿存在显著问题，违约概率大幅上升。"


# ═══════════════════════════════════════════════════════════════════
# Tool 4: 生成最终报告（LLM 调用此工具输出结构化结论）
# ═══════════════════════════════════════════════════════════════════

TOOL_GENERATE_REPORT = {
    "type": "function",
    "function": {
        "name": "generate_risk_report",
        "description": "在完成所有数据查询和分析后，调用此工具输出最终的结构化风控报告。调用前必须已经获取了客户画像、评分卡结果和逾期历史。",
        "parameters": {
            "type": "object",
            "properties": {
                "risk_summary": {
                    "type": "string",
                    "description": "2-3句风险画像概括，基于实际数据"
                },
                "risk_level": {
                    "type": "string",
                    "enum": ["A", "B", "C", "D", "E"],
                    "description": "风险等级，必须与评分卡结果一致"
                },
                "risk_score": {
                    "type": "integer",
                    "description": "综合风险评分，必须与评分卡结果一致"
                },
                "key_risk_factors": {
                    "type": "array",
                    "description": "关键风险因素列表",
                    "items": {
                        "type": "object",
                        "properties": {
                            "factor": {"type": "string"},
                            "severity": {"type": "string", "enum": ["high", "medium", "low"]},
                            "detail": {"type": "string"},
                            "data_source": {"type": "string"}
                        },
                        "required": ["factor", "severity", "detail", "data_source"]
                    }
                },
                "credit_strengths": {
                    "type": "array",
                    "description": "信用优势列表"
                },
                "loan_recommendation": {
                    "type": "object",
                    "properties": {
                        "decision": {"type": "string", "enum": ["建议放款", "有条件放款", "建议拒贷"]},
                        "max_amount": {"type": "integer"},
                        "suggested_rate": {"type": "string"},
                        "conditions": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["decision", "max_amount", "suggested_rate", "conditions"]
                },
                "risk_mitigation": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "风险缓释建议"
                },
                "reasoning_chain": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "step": {"type": "integer"},
                            "action": {"type": "string"},
                            "finding": {"type": "string"},
                            "confidence": {"type": "string", "enum": ["high", "medium", "low"]}
                        },
                        "required": ["step", "action", "finding", "confidence"]
                    }
                }
            },
            "required": [
                "risk_summary", "risk_level", "risk_score",
                "key_risk_factors", "credit_strengths",
                "loan_recommendation", "risk_mitigation", "reasoning_chain"
            ],
            "additionalProperties": False
        }
    }
}


def execute_generate_report(report_data: dict) -> str:
    """将 LLM 输出的报告转为 JSON 并做校验

    Args:
        report_data: LLM 生成的报告字典

    Returns:
        JSON 字符串
    """
    # 确保必要字段存在
    required_fields = [
        "risk_summary", "risk_level", "risk_score",
        "key_risk_factors", "credit_strengths",
        "loan_recommendation", "risk_mitigation", "reasoning_chain"
    ]
    for field in required_fields:
        if field not in report_data:
            report_data[field] = [] if field in ("key_risk_factors", "credit_strengths", "risk_mitigation", "reasoning_chain") else ""

    return json.dumps({"report_generated": True, "report": report_data}, ensure_ascii=False)


# ═══════════════════════════════════════════════════════════════════
# 工具注册表 — 汇总所有工具的定义和执行函数
# ═══════════════════════════════════════════════════════════════════

# LLM 可见的工具定义列表（OpenAI function calling 格式）
TOOL_DEFINITIONS = [
    TOOL_GET_CUSTOMER_PROFILE,
    TOOL_RUN_SCORECARD,
    TOOL_QUERY_OVERDUE,
    TOOL_GENERATE_REPORT,
]

# 工具名 → 执行函数映射
TOOL_EXECUTORS = {
    "get_customer_profile": execute_get_customer_profile,
    "run_risk_scorecard": execute_run_scorecard,
    "query_overdue_history": execute_query_overdue,
    "generate_risk_report": execute_generate_report,
}


def execute_tool(tool_name: str, tool_args: dict) -> str:
    """统一工具调度器

    Args:
        tool_name: 工具名称
        tool_args: 工具参数字典

    Returns:
        工具执行结果的 JSON 字符串

    Raises:
        ValueError: 未知工具
    """
    executor = TOOL_EXECUTORS.get(tool_name)
    if not executor:
        return json.dumps({"error": f"未知工具: {tool_name}"}, ensure_ascii=False)

    try:
        return executor(**tool_args)
    except TypeError as e:
        return json.dumps({"error": f"工具参数错误: {str(e)}", "expected_args": list(tool_args.keys())}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"工具执行异常: {str(e)}"}, ensure_ascii=False)
