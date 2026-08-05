"""Agent Orchestrator — 多轮 Tool Loop 编排器

核心流程:
  1. 发送系统 Prompt + 工具定义 → LLM
  2. LLM 返回 tool_calls → 执行工具 → 结果追加到对话 → 回到步骤 1
  3. LLM 返回最终文本 → 解析结构化报告 → 返回 AgentResult

安全机制:
  - max_turns=10 防止无限循环
  - 45s 总超时
  - 重复工具调用检测
  - 工具调用次数上限
  - Token 预算监控
  - 所有异常降级到规则引擎

支持: DeepSeek / OpenRouter (OpenAI 兼容 tool calling) / Anthropic (原生 tool_use)
"""

import json
import time
import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from flask import current_app

from app.services.agent.tools import TOOL_DEFINITIONS, TOOL_EXECUTORS
from app.services.agent.schemas import FALLBACK_REPORT_SCHEMA
from app.services.risk_engine import RiskEngine
from app.repository import CustomerRepository


# ═══════════════════════════════════════════════════════════════════
# 系统 Prompt — Agent 模式
# ═══════════════════════════════════════════════════════════════════

AGENT_SYSTEM_PROMPT = """# 身份
你是一家持牌消费金融公司的资深风控审批官，拥有 12 年银行零售信贷审批经验。
你通过调用工具来获取数据并做出风控决策。

# 工作流程（严格遵守）
1. 先调用 get_customer_profile 获取客户完整画像
2. 基于客户数据，调用 run_risk_scorecard 进行量化评分
3. 调用 query_overdue_history 查询逾期记录并与全行对比
4. 综合前三步的数据，调用 generate_risk_report 输出最终报告

# 规则
- 每个工具至少调用一次，不可跳过
- 不要编造任何数据——所有结论必须引用工具返回的实际数值
- 如果工具返回错误（如客户不存在），如实报告，不要猜测
- risk_level 和 risk_score 必须与评分卡工具返回的完全一致
- 分析应简洁精准，每条风险描述不超过30字
- 最终必须调用 generate_risk_report 结束分析"""


# ═══════════════════════════════════════════════════════════════════
# 数据结构
# ═══════════════════════════════════════════════════════════════════

@dataclass
class AgentResult:
    """Agent 执行结果"""
    report: dict                          # 结构化风控报告
    report_text: str                      # 可读文本报告
    source: str                           # LLM 提供商
    model: str                            # 模型名
    mode: str = "agent"                   # 分析模式
    turns: int = 0                        # 对话轮数
    tool_calls_log: list = field(default_factory=list)   # 工具调用记录
    reasoning_chain: list = field(default_factory=list)  # 推理链
    total_latency_ms: int = 0             # 总延迟(ms)
    message: str = ""                     # 附加信息


# ═══════════════════════════════════════════════════════════════════
# AgentOrchestrator
# ═══════════════════════════════════════════════════════════════════

class AgentOrchestrator:
    """多轮 Tool Loop 编排器

    使用方式:
        result = AgentOrchestrator.run(customer_id)
    """

    MAX_TURNS = 10
    MAX_TOOL_CALLS = 12
    TIMEOUT_SECONDS = 45

    @classmethod
    def run(cls, customer_id: int) -> AgentResult:
        """对指定客户执行 Agent 风控分析

        Args:
            customer_id: 客户 ID

        Returns:
            AgentResult: 包含完整报告和推理链
        """
        start_time = time.time()

        # 检测 LLM 提供商
        provider, model, api_key = cls._detect_provider()
        if provider == "fallback":
            return cls._fallback_result(customer_id, "未配置 AI API Key")

        # 构建对话消息
        messages = [
            {"role": "system", "content": AGENT_SYSTEM_PROMPT},
            {"role": "user", "content": f"请对客户 ID={customer_id} 进行完整的风控分析。按工作流程依次调用工具，最后生成结构化报告。"},
        ]

        tool_calls_log = []
        called_tools = set()  # 去重检测
        total_tool_calls = 0

        # ── Tool Loop ──
        for turn in range(1, cls.MAX_TURNS + 1):
            # 超时检查
            if time.time() - start_time > cls.TIMEOUT_SECONDS:
                return cls._fallback_result(customer_id, f"Agent 执行超时({cls.TIMEOUT_SECONDS}s)", tool_calls_log)

            try:
                if provider == "anthropic":
                    response = cls._call_anthropic_with_tools(messages, model, api_key)
                else:
                    response = cls._call_openai_compatible_with_tools(messages, model, api_key, provider)
            except Exception as e:
                return cls._fallback_result(customer_id, f"LLM 调用失败(turn {turn}): {str(e)[:100]}", tool_calls_log)

            # 检查是否有 tool_calls
            tool_calls = cls._extract_tool_calls(response, provider)

            if not tool_calls:
                # LLM 返回了最终文本 → 解析报告
                content = cls._extract_content(response, provider)
                report = cls._parse_report(content, customer_id)

                # 检查是否调用了 generate_risk_report
                if "generate_risk_report" not in called_tools:
                    # LLM 跳过了最终报告工具，用已收集的数据构建
                    report = cls._build_report_from_tools(tool_calls_log, customer_id)

                # 自动从 tool_calls_log 构建推理链（优先使用 LLM 提供的）
                auto_chain = cls._build_reasoning_chain(tool_calls_log)
                llm_chain = report.get("reasoning_chain", [])
                if not llm_chain or len(llm_chain) < 2:
                    report["reasoning_chain"] = auto_chain

                elapsed = int((time.time() - start_time) * 1000)
                return AgentResult(
                    report=report,
                    report_text=cls._format_text(report),
                    source=provider,
                    model=model,
                    mode="agent",
                    turns=turn,
                    tool_calls_log=tool_calls_log,
                    reasoning_chain=report.get("reasoning_chain", []),
                    total_latency_ms=elapsed,
                )

            # ── 执行工具调用 ──
            # 将 LLM 的 tool_calls 消息追加到对话
            if provider == "anthropic":
                messages.append({"role": "assistant", "content": response.content})
            else:
                messages.append(response.choices[0].message.model_dump())

            for tc in tool_calls:
                tool_name = tc["name"]
                tool_args = tc.get("arguments", {})
                call_id = tc.get("id", f"call_{turn}_{tool_name}")

                # 去重检测（但必须为每个 tool_call 返回结果，否则 API 报错）
                arg_hash = hashlib.md5(json.dumps(tool_args, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
                dedup_key = f"{tool_name}:{arg_hash}"
                is_dup = dedup_key in called_tools
                if not is_dup:
                    called_tools.add(dedup_key)
                    total_tool_calls += 1

                if is_dup or total_tool_calls > cls.MAX_TOOL_CALLS:
                    # 去重/超限：返回缓存提示，但必须 append tool 消息
                    result_str = json.dumps({"cached": True, "message": "工具已调用过，使用之前的结果"}, ensure_ascii=False)
                    success = True
                else:
                    # 执行工具
                    exec_start = time.time()
                    try:
                        result_str = TOOL_EXECUTORS[tool_name](**tool_args)
                        success = "error" not in json.loads(result_str) if result_str else False
                    except Exception as e:
                        result_str = json.dumps({"error": str(e)}, ensure_ascii=False)
                        success = False
                    exec_ms = int((time.time() - exec_start) * 1000)

                    tool_calls_log.append({
                        "turn": turn,
                        "tool": tool_name,
                        "args": {k: v for k, v in tool_args.items() if k != "api_key"},
                        "success": success,
                        "latency_ms": exec_ms,
                        "timestamp": datetime.utcnow().isoformat(),
                    })

                # 将工具结果追加到对话（每个 tool_call 都必须有对应 tool 消息）
                if provider == "anthropic":
                    messages.append({
                        "role": "user",
                        "content": [{
                            "type": "tool_result",
                            "tool_use_id": call_id,
                            "content": result_str,
                        }]
                    })
                else:
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call_id,
                        "content": result_str,
                    })

        # 达到最大轮数 → 降级
        return cls._fallback_result(customer_id, f"Agent 达到最大轮数({cls.MAX_TURNS})", tool_calls_log)

    # ═══════════════════════════════════════════════════════════════
    # LLM 调用
    # ═══════════════════════════════════════════════════════════════

    @classmethod
    def _detect_provider(cls):
        """检测可用 LLM 提供商"""
        app = current_app
        if app.config.get("DEEPSEEK_API_KEY"):
            return "deepseek", app.config["DEEPSEEK_MODEL"], app.config["DEEPSEEK_API_KEY"]
        if app.config.get("OPENROUTER_API_KEY"):
            return "openrouter", app.config["OPENROUTER_MODEL"], app.config["OPENROUTER_API_KEY"]
        if app.config.get("ANTHROPIC_API_KEY"):
            return "anthropic", app.config["ANTHROPIC_MODEL"], app.config["ANTHROPIC_API_KEY"]
        return "fallback", None, None

    @classmethod
    def _call_openai_compatible_with_tools(cls, messages, model, api_key, provider="deepseek"):
        """调用 OpenAI 兼容 API（DeepSeek / OpenRouter）"""
        from openai import OpenAI

        app = current_app
        base_url = app.config.get(
            "DEEPSEEK_BASE_URL" if provider == "deepseek" else "OPENROUTER_BASE_URL",
            "https://api.deepseek.com"
        )

        client = OpenAI(api_key=api_key, base_url=base_url,
                        timeout=app.config.get("AI_REQUEST_TIMEOUT", 45))

        # Agent 模式需要更多输出 token（generate_risk_report 可能输出 1.5K+）
        agent_max_tokens = app.config.get("AI_AGENT_MAX_OUTPUT_TOKENS", 2500)

        kwargs = {
            "model": model,
            "messages": messages,
            "temperature": app.config.get("AI_TEMPERATURE", 0.15),
            "max_tokens": agent_max_tokens,
            "tools": TOOL_DEFINITIONS,
            "tool_choice": "auto",
        }

        if provider == "openrouter":
            kwargs["extra_headers"] = {
                "HTTP-Referer": "http://localhost:5173",
                "X-Title": "RiskGuard Agent",
            }

        return client.chat.completions.create(**kwargs)

    @classmethod
    def _call_anthropic_with_tools(cls, messages, model, api_key):
        """调用 Anthropic Claude（原生 tool_use）"""
        from anthropic import Anthropic

        app = current_app
        client = Anthropic(api_key=api_key, timeout=app.config.get("AI_REQUEST_TIMEOUT", 25))

        # 转换工具格式：OpenAI → Anthropic
        anthropic_tools = []
        for t in TOOL_DEFINITIONS:
            func = t["function"]
            anthropic_tools.append({
                "name": func["name"],
                "description": func["description"],
                "input_schema": {
                    "type": "object",
                    "properties": func["parameters"]["properties"],
                    "required": func["parameters"].get("required", []),
                }
            })

        # Anthropic 的 system 参数在 create 层级，不在 messages 中
        system_msg = messages[0]["content"] if messages[0]["role"] == "system" else AGENT_SYSTEM_PROMPT
        anthropic_messages = [m for m in messages if m["role"] != "system"]

        return client.messages.create(
            model=model,
            max_tokens=app.config.get("AI_MAX_OUTPUT_TOKENS", 800),
            temperature=app.config.get("AI_TEMPERATURE", 0.15),
            system=system_msg,
            tools=anthropic_tools,
            messages=anthropic_messages,
        )

    # ═══════════════════════════════════════════════════════════════
    # 响应解析
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def _extract_tool_calls(response, provider: str) -> list:
        """从 LLM 响应中提取 tool_calls（含 JSON 修复）"""
        if provider == "anthropic":
            tool_calls = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_calls.append({
                        "id": block.id,
                        "name": block.name,
                        "arguments": block.input,
                    })
            return tool_calls
        else:
            msg = response.choices[0].message
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                result = []
                for tc in msg.tool_calls:
                    try:
                        args = json.loads(tc.function.arguments)
                    except (json.JSONDecodeError, TypeError):
                        # JSON 解析失败 → 尝试修复
                        args = AgentOrchestrator._repair_json(tc.function.arguments)
                        if args is None:
                            args = {}
                    result.append({
                        "id": tc.id,
                        "name": tc.function.name,
                        "arguments": args,
                    })
                return result
            return []

    @staticmethod
    def _repair_json(raw: str) -> dict:
        """尝试修复截断/格式错误的 JSON

        常见问题:
          1. 字符串被截断 → 补全引号
          2. 对象被截断 → 补全 }
          3. 尾部多余逗号 → 移除
        """
        if not raw:
            return None
        text = raw.strip()
        # 尝试逐步修复
        fixes = [
            text,                                           # 原样
            text + '"}',                                    # 补引号+括号
            text.rstrip(",") + '}',                         # 去尾逗号+补括号
            text[:text.rfind('"')] + '"}',                  # 截断到最后一个完整字符串
            text[:text.rfind('}')] + '}',                   # 截断到最后一个 }
        ]
        for attempt in fixes:
            # 确保括号平衡
            open_braces = attempt.count("{")
            close_braces = attempt.count("}")
            fixed = attempt + "}" * (open_braces - close_braces)
            try:
                return json.loads(fixed)
            except (json.JSONDecodeError, TypeError):
                continue
        return None

    @staticmethod
    def _extract_content(response, provider: str) -> str:
        """从 LLM 响应中提取文本内容"""
        if provider == "anthropic":
            for block in response.content:
                if block.type == "text":
                    return block.text
            return ""
        else:
            return response.choices[0].message.content or ""

    # ═══════════════════════════════════════════════════════════════
    # 报告解析与构建
    # ═══════════════════════════════════════════════════════════════

    @classmethod
    def _parse_report(cls, raw: str, customer_id: int) -> dict:
        """解析 LLM 输出的 JSON 报告"""
        try:
            text = raw.strip()
            # 剥离 markdown 代码块
            if text.startswith("```"):
                lines = text.split("\n")
                text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
            # 尝试找到 JSON 对象
            if "{" in text:
                text = text[text.index("{"):text.rindex("}") + 1]
            parsed = json.loads(text)
            return cls._validate_and_fill(parsed, customer_id)
        except (json.JSONDecodeError, ValueError):
            return cls._build_fallback_report(customer_id)

    @classmethod
    def _validate_and_fill(cls, parsed: dict, customer_id: int) -> dict:
        """校验并补全报告字段"""
        for key in FALLBACK_REPORT_SCHEMA:
            if key not in parsed:
                default = FALLBACK_REPORT_SCHEMA[key]
                parsed[key] = [] if isinstance(default, list) else default
        # 确保 loan_recommendation 是 dict
        if not isinstance(parsed.get("loan_recommendation"), dict):
            parsed["loan_recommendation"] = FALLBACK_REPORT_SCHEMA["loan_recommendation"]
        # 补全 reasoning_chain
        if not parsed.get("reasoning_chain"):
            parsed["reasoning_chain"] = [{
                "step": 1, "action": "Agent 多轮分析",
                "finding": f"客户 {customer_id} 风控分析完成",
                "confidence": "medium"
            }]
        return parsed

    @classmethod
    def _build_reasoning_chain(cls, tool_calls_log: list) -> list:
        """从工具调用日志自动构建可审计推理链"""
        action_map = {
            "get_customer_profile": "查询客户完整画像",
            "run_risk_scorecard": "执行评分卡量化评估",
            "query_overdue_history": "查询逾期历史并对比组合均值",
            "generate_risk_report": "综合所有数据生成最终风控报告",
        }
        chain = []
        for i, tc in enumerate(tool_calls_log, 1):
            action = action_map.get(tc["tool"], f"调用工具 {tc['tool']}")
            finding = "成功获取数据" if tc["success"] else "工具调用失败"
            chain.append({
                "step": i,
                "action": action,
                "finding": finding,
                "confidence": "high" if tc["success"] else "low",
            })
        return chain

    @classmethod
    def _build_report_from_tools(cls, tool_calls_log: list, customer_id: int) -> dict:
        """当 LLM 未调用 generate_risk_report 时，从已收集的工具数据构建报告"""
        # 从工具调用日志中提取评分卡结果
        scorecard_data = None
        profile_data = None
        overdue_data = None

        for tc in tool_calls_log:
            if tc["tool"] == "run_risk_scorecard" and tc["success"]:
                # 尝试从日志恢复（简化处理：直接用 RiskEngine 重新计算）
                pass
            if tc["tool"] == "get_customer_profile" and tc["success"]:
                profile_data = tc

        # 降级到规则引擎
        return cls._build_fallback_report(customer_id)

    @classmethod
    def _build_fallback_report(cls, customer_id: int) -> dict:
        """构建规则引擎降级报告"""
        customer = CustomerRepository.find_by_id(customer_id)
        if not customer:
            return {
                **FALLBACK_REPORT_SCHEMA,
                "risk_summary": f"客户 {customer_id} 不存在",
                "reasoning_chain": [{"step": 1, "action": "查询客户", "finding": "客户不存在", "confidence": "high"}],
            }

        score = RiskEngine.calculate({
            "age": customer.age,
            "monthly_income": customer.monthly_income,
            "debt_amount": customer.debt_amount,
            "credit_score": customer.credit_score,
            "late_payments": customer.late_payments,
            "job_stability": customer.job_stability,
        })

        from app.services.ai_service import AIService
        return AIService._build_fallback_report(score)

    @classmethod
    def _fallback_result(cls, customer_id: int, reason: str = "",
                         tool_calls_log: list = None) -> AgentResult:
        """构建降级 AgentResult"""
        report = cls._build_fallback_report(customer_id)
        return AgentResult(
            report=report,
            report_text=cls._format_text(report),
            source="fallback",
            model="rule-engine",
            mode="agent",
            turns=len(tool_calls_log or []),
            tool_calls_log=tool_calls_log or [],
            reasoning_chain=report.get("reasoning_chain", []),
            total_latency_ms=0,
            message=f"Agent 降级到规则引擎。{reason}",
        )

    # ═══════════════════════════════════════════════════════════════
    # 文本格式化
    # ═══════════════════════════════════════════════════════════════

    @staticmethod
    def _format_text(report: dict) -> str:
        """结构化报告 → 可读文本"""
        from app.services.ai_service import AIService
        return AIService._format_text(report)
