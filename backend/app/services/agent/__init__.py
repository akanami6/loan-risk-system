"""Agent 模块 — 多轮 Tool Loop 风控分析

提供:
  - AgentOrchestrator: 多轮 LLM 工具调用编排器
  - TOOL_DEFINITIONS: OpenAI function calling 格式工具定义
  - TOOL_EXECUTORS: 工具名→执行函数映射
  - RISK_REPORT_SCHEMA: 最终报告 JSON Schema
"""

from app.services.agent.tools import TOOL_DEFINITIONS, TOOL_EXECUTORS, execute_tool
from app.services.agent.schemas import RISK_REPORT_SCHEMA, FALLBACK_REPORT_SCHEMA
from app.services.agent.orchestrator import AgentOrchestrator, AgentResult

__all__ = [
    "AgentOrchestrator",
    "AgentResult",
    "TOOL_DEFINITIONS",
    "TOOL_EXECUTORS",
    "execute_tool",
    "RISK_REPORT_SCHEMA",
    "FALLBACK_REPORT_SCHEMA",
]
