"""Agent 结构化输出 Schema — 最终风控报告 + 推理链

所有 Schema 均以 JSON Schema (Draft 7) 定义，兼容 OpenAI function calling 格式。
"""

# ==================== 最终风控报告 JSON Schema ====================

RISK_REPORT_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "risk_report",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "risk_summary": {
                    "type": "string",
                    "description": "2-3句风险画像概括，基于工具返回的实际数据，不超过100字"
                },
                "risk_level": {
                    "type": "string",
                    "enum": ["A", "B", "C", "D", "E"],
                    "description": "风险等级，必须与评分卡工具返回的risk_level一致"
                },
                "risk_score": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 1000,
                    "description": "综合风险评分，必须与评分卡工具返回的risk_score一致"
                },
                "key_risk_factors": {
                    "type": "array",
                    "description": "关键风险因素，每条必须引用工具返回的具体数据",
                    "items": {
                        "type": "object",
                        "properties": {
                            "factor": {"type": "string", "description": "风险因素名称"},
                            "severity": {"type": "string", "enum": ["high", "medium", "low"]},
                            "detail": {"type": "string", "description": "基于实际数据的风险描述，≤30字"},
                            "data_source": {"type": "string", "description": "支撑该结论的工具调用（如get_customer_profile）"}
                        },
                        "required": ["factor", "severity", "detail", "data_source"],
                        "additionalProperties": False
                    }
                },
                "credit_strengths": {
                    "type": "array",
                    "description": "信用优势",
                    "items": {
                        "type": "object",
                        "properties": {
                            "factor": {"type": "string"},
                            "detail": {"type": "string", "description": "≤30字"},
                            "data_source": {"type": "string"}
                        },
                        "required": ["factor", "detail", "data_source"],
                        "additionalProperties": False
                    }
                },
                "loan_recommendation": {
                    "type": "object",
                    "properties": {
                        "decision": {
                            "type": "string",
                            "enum": ["建议放款", "有条件放款", "建议拒贷"],
                            "description": "审批决策"
                        },
                        "max_amount": {"type": "integer", "minimum": 0},
                        "suggested_rate": {"type": "string", "description": "年化利率区间，如 8%-12%"},
                        "conditions": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "放款先决条件"
                        }
                    },
                    "required": ["decision", "max_amount", "suggested_rate", "conditions"],
                    "additionalProperties": False
                },
                "risk_mitigation": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "风险缓释建议"
                },
                "reasoning_chain": {
                    "type": "array",
                    "description": "可审计的逐步推理链",
                    "items": {
                        "type": "object",
                        "properties": {
                            "step": {"type": "integer"},
                            "action": {"type": "string", "description": "这一步做了什么（调用了哪个工具/做了什么判断）"},
                            "finding": {"type": "string", "description": "从数据中发现了什么"},
                            "confidence": {"type": "string", "enum": ["high", "medium", "low"]}
                        },
                        "required": ["step", "action", "finding", "confidence"],
                        "additionalProperties": False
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


# ==================== 降级报告 Schema（规则引擎生成） ====================

FALLBACK_REPORT_SCHEMA = {
    "risk_summary": "",
    "risk_level": "",
    "risk_score": 0,
    "key_risk_factors": [],
    "credit_strengths": [],
    "loan_recommendation": {
        "decision": "",
        "max_amount": 0,
        "suggested_rate": "",
        "conditions": []
    },
    "risk_mitigation": [],
    "reasoning_chain": []
}
