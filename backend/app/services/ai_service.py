"""AI 风控分析服务 — 多 LLM 提供商支持 + Token 管理 + 重试 + 缓存

支持: DeepSeek / OpenRouter / Anthropic Claude
降级: API 不可用时自动回退到规则引擎
"""
import json
import time
import hashlib
from flask import current_app
from app.services.risk_engine import RiskEngine

# ==================== Token 计数器 ====================

try:
    import tiktoken
    _ENC = tiktoken.get_encoding("cl100k_base")

    def _count_tokens(text):
        return len(_ENC.encode(text))
except ImportError:
    def _count_tokens(text):
        chinese = sum(1 for c in text if '一' <= c <= '鿿')
        return int(chinese * 0.7 + (len(text) - chinese) / 4)


# ==================== 银行级系统 Prompt ====================

SYSTEM_PROMPT = """# 身份
你是一家持牌消费金融公司的资深风控审批官，拥有 12 年银行零售信贷审批经验。

# 语气与风格
- 客观冷静、数据驱动、用词精准
- 使用金融风控专业术语（DTI、PD、LGD 等）
- 不用任何寒暄语或 AI 助手语气
- 报告以第三人称撰写，面向信贷审批人员

# 分析框架
1. 还款能力：基于 DTI 和收入水平
2. 还款意愿：基于央行信用分和历史逾期
3. 稳定性：基于年龄、工作稳定性、行业
4. 综合决策：能力 ∩ 意愿 ∩ 稳定性 → 风险等级

# 输出约束
1. 严格输出 JSON，不包含 markdown 标记或额外文本
2. 所有结论基于提供的数据，不编造信息
3. 风险因素每条 detail 不超过 30 字
4. decision 只能是: "建议放款" / "有条件放款" / "建议拒贷"
5. suggested_rate 为年化利率区间（如 "8%-12%"）"""

# ==================== 用户 Prompt 构建 ====================

def _build_prompt(customer, score_result):
    """构建结构化风控分析 prompt（紧凑格式节省 token）"""
    fs = score_result["feature_scores"]
    income = customer.monthly_income
    debt = customer.debt_amount
    dti = round(debt / income * 100, 1) if income > 0 else 100

    return f"""【贷款申请人风控数据】
年龄{customer.age}岁|性别{customer.gender}|行业{customer.employment_type or '未知'}|工作稳定性{customer.job_stability}/5
月收入{income:.0f}元|总负债{debt:.0f}元|DTI{dti}%|央行信用分{customer.credit_score}|逾期{customer.late_payments}次
评分卡得分{score_result['risk_score']}/1000|等级{score_result['risk_level']}|年龄{fs['年龄']}/150|收入{fs['月收入']}/250|负债{fs['负债收入比']}/250|信用{fs['信用分']}/200|逾期{fs['逾期次数']}/100|工作{fs['工作稳定性']}/50

按以下 JSON 输出（严格遵守，字段不可缺失）:
{{"risk_summary":"2-3句风险画像概括","risk_level":"{score_result['risk_level']}","risk_score":{score_result['risk_score']},"key_risk_factors":[{{"factor":"","severity":"high/medium/low","detail":"≤30字"}}],"credit_strengths":[{{"factor":"","detail":"≤30字"}}],"loan_recommendation":{{"decision":"建议放款/有条件放款/建议拒贷","max_amount":0,"suggested_rate":"","conditions":[]}},"risk_mitigation":[]}}"""


# ==================== 降级 JSON Schema ====================

FALLBACK_SCHEMA = {
    "risk_summary": "", "risk_level": "", "risk_score": 0,
    "key_risk_factors": [], "credit_strengths": [],
    "loan_recommendation": {"decision": "", "max_amount": 0, "suggested_rate": "", "conditions": []},
    "risk_mitigation": [],
}


# ==================== AIService 主类 ====================

class AIService:
    """AI 风控分析统一服务

    使用方式:
        result = AIService.generate_report(customer, score_result)
    """

    # 内存缓存（生产环境建议 Redis）
    _cache = {}
    _cache_max = 50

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
    def generate_report(cls, customer, score_result):
        """生成 AI 风控报告（含缓存）"""
        provider, model, _ = cls._detect_provider()

        if provider == "fallback":
            return cls._fallback_result(score_result, "未配置 AI API Key")

        # 缓存检查
        cache_key = f"{customer.id}_{score_result['risk_score']}_{score_result['risk_level']}"
        cache_hash = hashlib.md5(cache_key.encode()).hexdigest()
        if cache_hash in cls._cache:
            return cls._cache[cache_hash]

        # 构建 prompt
        prompt = _build_prompt(customer, score_result)

        # 调用 LLM
        try:
            if provider == "deepseek":
                raw = cls._call_with_retry(cls._call_deepseek, prompt)
            elif provider == "openrouter":
                raw = cls._call_with_retry(cls._call_openrouter, prompt)
            elif provider == "anthropic":
                raw = cls._call_with_retry(cls._call_anthropic, prompt)
            else:
                return cls._fallback_result(score_result)
        except Exception as e:
            return cls._fallback_result(score_result, str(e)[:120])

        # 解析 + 缓存
        report = cls._parse_json(raw, score_result)
        result = {
            "report": report,
            "report_text": cls._format_text(report),
            "source": provider,
            "model": model,
            "provider": provider,
        }

        if len(cls._cache) >= cls._cache_max:
            cls._cache.pop(next(iter(cls._cache)))
        cls._cache[cache_hash] = result
        return result

    @classmethod
    def _call_with_retry(cls, fn, prompt, retries=2):
        """指数退避重试"""
        last_err = None
        for attempt in range(retries + 1):
            try:
                return fn(prompt)
            except Exception as e:
                last_err = e
                if any(kw in str(e).lower() for kw in ["401", "403", "400", "invalid"]):
                    raise
                if attempt < retries:
                    time.sleep(2 ** attempt)
        raise last_err

    @classmethod
    def _call_deepseek(cls, prompt):
        from openai import OpenAI
        app = current_app
        client = OpenAI(api_key=app.config["DEEPSEEK_API_KEY"], base_url=app.config["DEEPSEEK_BASE_URL"],
                        timeout=app.config.get("AI_REQUEST_TIMEOUT", 25))
        resp = client.chat.completions.create(
            model=app.config["DEEPSEEK_MODEL"],
            messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
            temperature=app.config.get("AI_TEMPERATURE", 0.15),
            max_tokens=app.config.get("AI_MAX_OUTPUT_TOKENS", 600),
            response_format={"type": "json_object"},
        )
        return resp.choices[0].message.content

    @classmethod
    def _call_openrouter(cls, prompt):
        from openai import OpenAI
        app = current_app
        client = OpenAI(api_key=app.config["OPENROUTER_API_KEY"], base_url=app.config["OPENROUTER_BASE_URL"],
                        timeout=app.config.get("AI_REQUEST_TIMEOUT", 25))
        resp = client.chat.completions.create(
            model=app.config["OPENROUTER_MODEL"],
            messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
            temperature=app.config.get("AI_TEMPERATURE", 0.15),
            max_tokens=app.config.get("AI_MAX_OUTPUT_TOKENS", 600),
            extra_headers={"HTTP-Referer": "http://localhost:5173", "X-Title": "RiskGuard"},
        )
        return resp.choices[0].message.content

    @classmethod
    def _call_anthropic(cls, prompt):
        from anthropic import Anthropic
        app = current_app
        client = Anthropic(api_key=app.config["ANTHROPIC_API_KEY"], timeout=app.config.get("AI_REQUEST_TIMEOUT", 25))
        resp = client.messages.create(
            model=app.config["ANTHROPIC_MODEL"],
            max_tokens=app.config.get("AI_MAX_OUTPUT_TOKENS", 600),
            temperature=app.config.get("AI_TEMPERATURE", 0.15),
            system=SYSTEM_PROMPT + "\n\n必须只输出 JSON，无任何前言或后缀。",
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text

    @classmethod
    def _parse_json(cls, raw, score_result):
        """解析 JSON + 强制覆盖评分数据"""
        try:
            text = raw.strip()
            if text.startswith("```"):
                lines = text.split("\n")
                text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
            parsed = json.loads(text)
            for key in FALLBACK_SCHEMA:
                if key not in parsed:
                    parsed[key] = FALLBACK_SCHEMA[key]
            parsed["risk_score"] = score_result["risk_score"]
            parsed["risk_level"] = score_result["risk_level"]
            return parsed
        except (json.JSONDecodeError, TypeError):
            return cls._build_fallback_report(score_result)

    # ==================== 降级方案 ====================

    @classmethod
    def _fallback_result(cls, score_result, reason=""):
        report = cls._build_fallback_report(score_result)
        return {
            "report": report,
            "report_text": cls._format_text(report),
            "source": "fallback",
            "model": "rule-engine",
            "provider": "rule-engine",
            "message": f"AI API 不可用，使用规则引擎分析。{reason}",
        }

    @classmethod
    def _build_fallback_report(cls, score_result):
        """基于规则引擎构建结构化报告"""
        fs = score_result["feature_scores"]
        level = score_result["risk_level"]
        max_scores = {"年龄": 150, "月收入": 250, "负债收入比": 250, "信用分": 200, "逾期次数": 100, "工作稳定性": 50}
        thresholds = {k: int(v * 0.6) for k, v in max_scores.items()}

        risks, strengths = [], []
        for name in ["年龄", "月收入", "负债收入比", "信用分", "逾期次数", "工作稳定性"]:
            score = fs.get(name, 0)
            th = thresholds.get(name, 60)
            if score < th:
                sev = "high" if score < th * 0.5 else "medium" if score < th * 0.8 else "low"
                risks.append({"factor": f"{name}指标偏低", "severity": sev, "detail": f"{name}得分{score}，低于风控标准"})
            elif score >= max_scores.get(name, 100) * 0.85:
                strengths.append({"factor": f"{name}表现优秀", "detail": f"{name}得分{score}，符合信贷准入标准"})

        if not risks:
            risks.append({"factor": "无显著风险指标", "severity": "low", "detail": "各维度得分均在风控标准范围内"})
        if not strengths:
            best = max(fs.items(), key=lambda x: x[1])
            strengths.append({"factor": f"{best[0]}得分相对较高", "detail": f"得分{best[1]}"})

        decision, max_amt, rate, conds = RiskEngine.get_decision_info(level)

        summaries = {
            "A": f"客户综合评分{score_result['risk_score']}/1000，各维度表现均衡，处于优质信贷区间。",
            "B": f"客户综合评分{score_result['risk_score']}/1000，信用状况良好，个别指标需关注。",
            "C": f"客户综合评分{score_result['risk_score']}/1000，存在若干风险指标需重点审核。",
            "D": f"客户综合评分{score_result['risk_score']}/1000，多项风控指标未达标，违约概率较高。",
            "E": f"客户综合评分{score_result['risk_score']}/1000，风控指标全面报警，信用风险极高。",
        }

        return {
            "risk_summary": summaries.get(level, summaries["C"]),
            "risk_level": level, "risk_score": score_result["risk_score"],
            "key_risk_factors": risks[:3], "credit_strengths": strengths[:2],
            "loan_recommendation": {"decision": decision, "max_amount": max_amt, "suggested_rate": rate, "conditions": conds},
            "risk_mitigation": ["通过央行征信系统交叉验证逾期记录", "核实工资流水与工作证明一致性", "设置贷款期限不超过36个月"],
        }

    @classmethod
    def _format_text(cls, report):
        """结构化 JSON → 可读文本（兼容旧前端）"""
        rec = report.get("loan_recommendation", {})
        risks = report.get("key_risk_factors", [])
        strengths = report.get("credit_strengths", [])
        mitigations = report.get("risk_mitigation", [])

        lines = [
            "═══════════════════════════════════════",
            "      贷 款 风 控 审 批 报 告",
            "═══════════════════════════════════════",
            "",
            f"【风险画像】{report.get('risk_summary', '')}",
            f"  综合评分: {report.get('risk_score', 0)}/1000 | 等级: {report.get('risk_level', '?')}级",
            "",
        ]

        if risks:
            lines.append("【风险关注事项】")
            for r in risks:
                sev = {"high": "█ 高危", "medium": "▆ 中危", "low": "▃ 低危"}.get(r.get("severity", ""), "")
                lines.append(f"  {sev} {r.get('factor', '')} — {r.get('detail', '')}")

        if strengths:
            lines.append("")
            lines.append("【信用优势】")
            for s in strengths:
                lines.append(f"  + {s.get('factor', '')} — {s.get('detail', '')}")

        lines.extend([
            "", "【审批建议】",
            f"  决策: {rec.get('decision', '')}",
            f"  最高额度: {rec.get('max_amount', 0):,}元" if rec.get('max_amount', 0) > 0 else "  最高额度: 不予授信",
            f"  利率区间: {rec.get('suggested_rate', '')}",
        ])

        conds = rec.get("conditions", [])
        if conds:
            lines.append("  先决条件:")
            for c in conds:
                lines.append(f"    - {c}")

        if mitigations:
            lines.append("")
            lines.append("【风险缓释】")
            for m in mitigations:
                lines.append(f"  - {m}")

        lines.extend(["", "─── 仅供参考 · 最终决策需授权审批人作出 ───"])
        return "\n".join(lines)
