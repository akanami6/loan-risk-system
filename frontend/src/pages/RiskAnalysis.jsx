/** 风控分析详情页 - 单客户完整风控评估（含结构化 AI 报告） */
import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  ArrowLeft, Bot, Sparkles, RefreshCw, AlertTriangle, ShieldCheck,
  TrendingDown, TrendingUp, Target, FileText, CheckCircle2, XCircle,
  AlertCircle, DollarSign, Percent, Shield, ExternalLink,
} from "lucide-react";
import toast from "react-hot-toast";
import ReactEChartsCore from "echarts-for-react/lib/core";
import * as echarts from "echarts/core";
import { GaugeChart, RadarChart } from "echarts/charts";
import { TooltipComponent, TitleComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import { getCustomer, generateAiAnalysisLong } from "../api";
import RiskBadge from "../components/RiskBadge";

echarts.use([GaugeChart, RadarChart, TooltipComponent, TitleComponent, CanvasRenderer]);

const LEVEL_COLORS = { A: "#10b981", B: "#3b82f6", C: "#eab308", D: "#f97316", E: "#ef4444" };

export default function RiskAnalysis() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [customer, setCustomer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiReport, setAiReport] = useState(null);     // 结构化 JSON 报告
  const [aiSource, setAiSource] = useState(null);      // "deepseek"|"openrouter"|"anthropic"|"fallback"
  const [aiModel, setAiModel] = useState("");           // 使用的模型名

  useEffect(() => {
    getCustomer(id)
      .then((res) => setCustomer(res.data))
      .catch(() => navigate("/customers"))
      .finally(() => setLoading(false));
  }, [id]);

  // 调用 AI 生成分析报告（60 秒超时，适配 AI 响应时间）
  const handleGenerateAI = async () => {
    setAiLoading(true);
    try {
      const res = await generateAiAnalysisLong(id);
      const data = res.data;
      // 新版结构化报告
      if (data.report) {
        setAiReport(data.report);
      }
      // 同时保留文本版（兼容）
      setCustomer((prev) => ({ ...prev, ai_analysis: data.ai_analysis }));
      setAiSource(data.source);
      setAiModel(data.model || "");
      if (data.source !== "fallback") {
        toast.success(`AI 报告已生成（${data.provider || data.source}）`);
      } else {
        toast(data.message || "已使用规则引擎生成报告", { icon: "ℹ️" });
      }
    } catch (err) {
      const msg = err.response?.status === 429
        ? "请求过于频繁，请稍后再试"
        : err.response?.data?.error || "AI 分析生成失败";
      toast.error(msg);
    } finally {
      setAiLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-10 w-10 border-2 border-primary-500 border-t-transparent" />
      </div>
    );
  }

  if (!customer) return null;

  const levelColor = LEVEL_COLORS[customer.risk_level] || "#94a3b8";

  // 仪表盘配置
  const gaugeOption = {
    series: [{
      type: "gauge",
      startAngle: 210, endAngle: -30,
      center: ["50%", "60%"],
      radius: "90%",
      min: 0, max: 1000,
      splitNumber: 10,
      axisLine: {
        show: true,
        lineStyle: {
          width: 20,
          color: [
            [0.4, "#ef4444"], [0.55, "#f97316"],
            [0.7, "#eab308"], [0.85, "#3b82f6"], [1, "#10b981"],
          ],
        },
      },
      pointer: {
        icon: "path://M12.8,0.7l12,40.1H0.7L12.8,0.7z",
        length: "70%", width: 8,
        itemStyle: { color: "auto" },
      },
      axisTick: { distance: -20, length: 6, lineStyle: { width: 1, color: "#64748b" } },
      splitLine: { distance: -25, length: 16, lineStyle: { width: 2, color: "#64748b" } },
      axisLabel: { color: "#94a3b8", fontSize: 10, distance: 30 },
      detail: {
        valueAnimation: true,
        formatter: "{value}",
        color: "#fff",
        fontSize: 28,
        fontWeight: "bold",
        offsetCenter: [0, "70%"],
      },
      data: [{ value: customer.risk_score, name: "风险评分" }],
    }],
  };

  // 雷达图 - 使用后端返回的真实特征评分
  const featureScores = customer.feature_scores || {};
  const radarOption = {
    radar: {
      center: ["50%", "55%"],
      radius: "70%",
      indicator: [
        { name: "年龄适配", max: 150 },
        { name: "收入水平", max: 250 },
        { name: "负债情况", max: 250 },
        { name: "信用历史", max: 200 },
        { name: "逾期记录", max: 100 },
        { name: "工作稳定", max: 50 },
      ],
      axisName: { color: "#94a3b8", fontSize: 10 },
      splitArea: { areaStyle: { color: ["rgba(255,255,255,0.02)", "rgba(255,255,255,0.04)"] } },
      splitLine: { lineStyle: { color: "#334155" } },
    },
    series: [{
      type: "radar",
      data: [{
        value: [
          featureScores["年龄"] || Math.round(customer.risk_score * 0.15),
          featureScores["月收入"] || Math.round(customer.risk_score * 0.25),
          featureScores["负债收入比"] || Math.round(customer.risk_score * 0.25),
          featureScores["信用分"] || Math.round(customer.risk_score * 0.20),
          featureScores["逾期次数"] || Math.round(customer.risk_score * 0.10),
          featureScores["工作稳定性"] || Math.round(customer.risk_score * 0.05),
        ],
        name: "客户得分",
        areaStyle: { color: "rgba(59, 130, 246, 0.2)" },
        lineStyle: { color: "#3b82f6", width: 2 },
        itemStyle: { color: "#3b82f6" },
      }],
    }],
  };

  return (
    <div className="space-y-6">
      {/* 返回按钮 */}
      <button
        onClick={() => navigate("/customers")}
        className="inline-flex items-center gap-1.5 text-sm text-gray-400 hover:text-gray-200 transition-colors"
      >
        <ArrowLeft size={15} />
        返回客户列表
      </button>

      {/* 客户基本信息 */}
      <div className="glass-card p-6">
        <div className="flex items-start justify-between flex-wrap gap-4">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <h2 className="text-xl font-bold text-white">{customer.name}</h2>
              <RiskBadge level={customer.risk_level} />
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-x-8 gap-y-1 text-sm">
              <span className="text-gray-400">年龄：<span className="text-gray-200">{customer.age}岁</span></span>
              <span className="text-gray-400">性别：<span className="text-gray-200">{customer.gender}</span></span>
              <span className="text-gray-400">手机：<span className="text-gray-200">{customer.phone}</span></span>
              <span className="text-gray-400">行业：<span className="text-gray-200">{customer.employment_type}</span></span>
            </div>
          </div>
          <div className="text-right">
            <div className="text-3xl font-bold font-mono" style={{ color: levelColor }}>
              {customer.risk_score}
            </div>
            <div className="text-xs text-gray-500">/ 1000 分</div>
          </div>
        </div>

        {/* 关键指标 */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6 pt-6 border-t border-gray-800">
          {[
            { label: "月收入", value: `${customer.monthly_income?.toLocaleString()}元`, sub: "月度税前收入" },
            { label: "总负债", value: `${customer.debt_amount?.toLocaleString()}元`, sub: "当前总负债" },
            { label: "信用分", value: customer.credit_score, sub: "央行信用评分" },
            { label: "逾期次数", value: `${customer.late_payments}次`, sub: "历史逾期记录" },
          ].map((item) => (
            <div key={item.label} className="text-center p-3 bg-gray-800/50 rounded-lg">
              <div className="text-xs text-gray-500 mb-1">{item.label}</div>
              <div className="text-lg font-semibold text-white">{item.value}</div>
              <div className="text-xs text-gray-500">{item.sub}</div>
            </div>
          ))}
        </div>
      </div>

      {/* 图表区域 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-2">风险评分仪表盘</h3>
          <ReactEChartsCore echarts={echarts} option={gaugeOption} style={{ height: 320 }} />
        </div>
        <div className="glass-card p-5">
          <h3 className="text-sm font-semibold text-gray-300 mb-2">六维特征雷达图</h3>
          <ReactEChartsCore echarts={echarts} option={radarOption} style={{ height: 320 }} />
        </div>
      </div>

      {/* ==================== AI 结构化风控报告 ==================== */}
      <div className="space-y-5">
        {/* 报告标题栏 */}
        <div className="flex items-center justify-between">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-gray-300">
            <Bot size={18} className="text-violet-400" />
            AI 智能风控分析报告
            {aiSource && aiSource !== "fallback" && (
              <span className="inline-flex items-center gap-1 px-2 py-0.5 bg-violet-500/10 border border-violet-500/20 rounded-full text-xs text-violet-400">
                <Sparkles size={11} />
                {aiSource === "deepseek" ? "DeepSeek" : aiSource === "openrouter" ? "OpenRouter" : aiSource === "anthropic" ? "Claude" : aiSource}
                {aiModel && <span className="text-gray-500 ml-0.5">· {aiModel.split("/").pop()}</span>}
              </span>
            )}
            {aiSource === "fallback" && (
              <span className="inline-flex items-center px-2 py-0.5 bg-gray-500/10 border border-gray-700 rounded-full text-xs text-gray-500">
                规则引擎
              </span>
            )}
          </h3>
          <button
            onClick={handleGenerateAI}
            disabled={aiLoading}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-lg
                       bg-violet-600/20 text-violet-400 border border-violet-500/20
                       hover:bg-violet-600/30 hover:text-violet-300
                       disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          >
            {aiLoading ? (
              <>
                <RefreshCw size={13} className="animate-spin" />
                分析中...（最长30秒）
              </>
            ) : (
              <>
                <Sparkles size={13} />
                {aiReport ? "重新生成" : "生成 AI 分析"}
              </>
            )}
          </button>
        </div>

        {/* 有结构化报告 → 卡片布局 */}
        {aiReport ? (
          <div className="space-y-4">
            {/* 摘要卡片 */}
            <div className="glass-card p-5 border-l-4" style={{ borderLeftColor: levelColor }}>
              <div className="flex items-start gap-3">
                <FileText size={20} className="text-gray-400 mt-0.5 shrink-0" />
                <div>
                  <h4 className="text-sm font-semibold text-white mb-2">风险画像摘要</h4>
                  <p className="text-sm text-gray-300 leading-relaxed">{aiReport.risk_summary}</p>
                </div>
              </div>
            </div>

            {/* 风险因素 + 信用优势 并排 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* 关键风险因素 */}
              <div className="glass-card p-5">
                <h4 className="flex items-center gap-2 text-sm font-semibold text-red-400 mb-3">
                  <TrendingDown size={16} />
                  关键风险因素
                </h4>
                {aiReport.key_risk_factors?.length > 0 ? (
                  <div className="space-y-2.5">
                    {aiReport.key_risk_factors.map((r, i) => (
                      <div key={i} className="flex items-start gap-2.5 p-3 bg-red-500/5 border border-red-500/10 rounded-lg">
                        <AlertCircle size={15} className={`mt-0.5 shrink-0 ${
                          r.severity === "high" ? "text-red-400" : r.severity === "medium" ? "text-yellow-400" : "text-blue-400"
                        }`} />
                        <div>
                          <p className="text-sm font-medium text-gray-200">{r.factor}</p>
                          <p className="text-xs text-gray-400 mt-0.5">{r.detail}</p>
                        </div>
                        <span className={`ml-auto px-1.5 py-0.5 rounded text-xs font-medium shrink-0 ${
                          r.severity === "high" ? "bg-red-500/15 text-red-400" :
                          r.severity === "medium" ? "bg-yellow-500/15 text-yellow-400" :
                          "bg-blue-500/15 text-blue-400"
                        }`}>
                          {r.severity === "high" ? "高危" : r.severity === "medium" ? "中危" : "低危"}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">暂无显著风险因素</p>
                )}
              </div>

              {/* 信用优势 */}
              <div className="glass-card p-5">
                <h4 className="flex items-center gap-2 text-sm font-semibold text-emerald-400 mb-3">
                  <TrendingUp size={16} />
                  信用优势
                </h4>
                {aiReport.credit_strengths?.length > 0 ? (
                  <div className="space-y-2.5">
                    {aiReport.credit_strengths.map((s, i) => (
                      <div key={i} className="flex items-start gap-2.5 p-3 bg-emerald-500/5 border border-emerald-500/10 rounded-lg">
                        <CheckCircle2 size={15} className="text-emerald-400 mt-0.5 shrink-0" />
                        <div>
                          <p className="text-sm font-medium text-gray-200">{s.factor}</p>
                          <p className="text-xs text-gray-400 mt-0.5">{s.detail}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">暂无突出信用优势</p>
                )}
              </div>
            </div>

            {/* 审批决策卡片 */}
            {aiReport.loan_recommendation && (
              <div className="glass-card p-5 border border-gray-800">
                <h4 className="flex items-center gap-2 text-sm font-semibold text-gray-300 mb-4">
                  <Target size={16} className="text-primary-400" />
                  审批决策建议
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <DecisionCard
                    icon={aiReport.loan_recommendation.decision.includes("拒") ? XCircle : CheckCircle2}
                    color={aiReport.loan_recommendation.decision.includes("拒") ? "red" :
                           aiReport.loan_recommendation.decision.includes("建议") ? "emerald" : "yellow"}
                    label="审批结论"
                    value={aiReport.loan_recommendation.decision}
                  />
                  <DecisionCard
                    icon={DollarSign} color="blue" label="建议最高额度"
                    value={aiReport.loan_recommendation.max_amount > 0
                      ? `${aiReport.loan_recommendation.max_amount.toLocaleString()}元`
                      : "不予放款"}
                  />
                  <DecisionCard
                    icon={Percent} color="violet" label="建议利率区间"
                    value={aiReport.loan_recommendation.suggested_rate}
                  />
                </div>
                {aiReport.loan_recommendation.conditions?.length > 0 && (
                  <div className="mt-4 p-4 bg-gray-800/50 rounded-lg">
                    <p className="text-xs text-gray-400 font-medium mb-2">放款条件</p>
                    <ul className="space-y-1">
                      {aiReport.loan_recommendation.conditions.map((c, i) => (
                        <li key={i} className="flex items-start gap-2 text-sm text-gray-300">
                          <span className="text-primary-400 mt-1">•</span>
                          {c}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* 风险缓释措施 */}
            {aiReport.risk_mitigation?.length > 0 && (
              <div className="glass-card p-5">
                <h4 className="flex items-center gap-2 text-sm font-semibold text-gray-300 mb-3">
                  <Shield size={16} className="text-blue-400" />
                  风险缓释措施
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                  {aiReport.risk_mitigation.map((m, i) => (
                    <div key={i} className="flex items-start gap-2 p-3 bg-blue-500/5 border border-blue-500/10 rounded-lg">
                      <ShieldCheck size={15} className="text-blue-400 mt-0.5 shrink-0" />
                      <span className="text-sm text-gray-300">{m}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ) : (
          /* 无结构化报告 → 显示文本版或空状态 */
          <div className="glass-card p-6 text-center">
            {customer.ai_analysis ? (
              <pre className="text-sm text-gray-300 whitespace-pre-wrap font-sans leading-relaxed bg-gray-800/50 rounded-lg p-5 max-h-96 overflow-y-auto text-left">
                {customer.ai_analysis}
              </pre>
            ) : (
              <div className="py-8">
                <Bot size={40} className="text-gray-600 mx-auto mb-3" />
                <p className="text-gray-500 text-sm">暂无 AI 分析报告</p>
                <p className="text-gray-600 text-xs mt-1">点击上方"生成 AI 分析"按钮，AI 将自动分析该客户的风险状况</p>
              </div>
            )}
          </div>
        )}

        {/* 来源说明 */}
        {aiSource && (
          <div className="flex items-center justify-end gap-1 text-xs text-gray-600">
            <span>分析引擎：{aiSource === "fallback" ? "规则引擎" : aiSource}</span>
            <span>·</span>
            <span>仅供参考，最终决策需人工审核</span>
          </div>
        )}
      </div>
    </div>
  );
}

/** 决策维度卡片子组件 */
function DecisionCard({ icon: Icon, color, label, value }) {
  const colors = {
    red: "from-red-500/20 to-red-600/5 border-red-500/20",
    emerald: "from-emerald-500/20 to-emerald-600/5 border-emerald-500/20",
    yellow: "from-yellow-500/20 to-yellow-600/5 border-yellow-500/20",
    blue: "from-blue-500/20 to-blue-600/5 border-blue-500/20",
    violet: "from-violet-500/20 to-violet-600/5 border-violet-500/20",
  };
  const iconColors = {
    red: "bg-red-500/10 text-red-400",
    emerald: "bg-emerald-500/10 text-emerald-400",
    yellow: "bg-yellow-500/10 text-yellow-400",
    blue: "bg-blue-500/10 text-blue-400",
    violet: "bg-violet-500/10 text-violet-400",
  };
  return (
    <div className={`p-4 bg-gradient-to-br ${colors[color]} rounded-lg border`}>
      <div className="flex items-center gap-2 mb-2">
        <div className={`w-7 h-7 rounded-md ${iconColors[color]} flex items-center justify-center`}>
          <Icon size={14} />
        </div>
        <span className="text-xs text-gray-400">{label}</span>
      </div>
      <p className="text-base font-semibold text-white">{value}</p>
    </div>
  );
}
