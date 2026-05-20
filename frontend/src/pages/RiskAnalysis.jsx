/** 风控分析详情页 - 单客户完整风控评估 */
import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { ArrowLeft, Bot, AlertTriangle, Sparkles, RefreshCw } from "lucide-react";
import toast from "react-hot-toast";
import ReactEChartsCore from "echarts-for-react/lib/core";
import * as echarts from "echarts/core";
import { GaugeChart, RadarChart } from "echarts/charts";
import { TooltipComponent, TitleComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import { getCustomer, generateAiAnalysis } from "../api";
import RiskBadge from "../components/RiskBadge";

echarts.use([GaugeChart, RadarChart, TooltipComponent, TitleComponent, CanvasRenderer]);

const LEVEL_COLORS = { A: "#10b981", B: "#3b82f6", C: "#eab308", D: "#f97316", E: "#ef4444" };

export default function RiskAnalysis() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [customer, setCustomer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiSource, setAiSource] = useState(null);  // "claude" | "fallback"

  useEffect(() => {
    getCustomer(id)
      .then((res) => setCustomer(res.data))
      .catch(() => navigate("/customers"))
      .finally(() => setLoading(false));
  }, [id]);

  // 调用 AI 生成分析报告
  const handleGenerateAI = async () => {
    setAiLoading(true);
    try {
      const res = await generateAiAnalysis(id);
      setCustomer((prev) => ({ ...prev, ai_analysis: res.data.ai_analysis }));
      setAiSource(res.data.source);
      if (res.data.source === "claude") {
        toast.success("AI 分析报告已生成（Claude API）");
      } else {
        toast("已使用规则引擎生成分析报告", { icon: "ℹ️" });
      }
    } catch {
      toast.error("AI 分析生成失败");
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

      {/* AI 风控分析报告 */}
      <div className="glass-card p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-gray-300">
            <Bot size={18} className="text-violet-400" />
            AI 智能风控分析报告
            {aiSource === "claude" && (
              <span className="inline-flex items-center gap-1 px-2 py-0.5 bg-violet-500/10 border border-violet-500/20 rounded-full text-xs text-violet-400">
                <Sparkles size={11} />
                Claude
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
              <RefreshCw size={13} className="animate-spin" />
            ) : (
              <Sparkles size={13} />
            )}
            {aiLoading ? "生成中..." : "生成 AI 分析"}
          </button>
        </div>
        <pre className="text-sm text-gray-300 whitespace-pre-wrap font-sans leading-relaxed bg-gray-800/50 rounded-lg p-5 max-h-96 overflow-y-auto">
          {customer.ai_analysis || "暂无分析报告，点击上方按钮生成"}
        </pre>
      </div>

      {/* 风控建议 */}
      <div className="glass-card p-6 border-l-4" style={{ borderLeftColor: levelColor }}>
        <h3 className="text-sm font-semibold text-gray-300 mb-2">风控决策建议</h3>
        <p className="text-sm text-gray-300 leading-relaxed">
          {customer.risk_advice || "暂无建议"}
        </p>
      </div>
    </div>
  );
}
