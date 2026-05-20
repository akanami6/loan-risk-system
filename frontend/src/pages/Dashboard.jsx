/** 仪表盘 Dashboard — Bloomberg/Stripe 风格 FinTech 数据看板 v2.0
 *
 * 模块:
 *   1. KPI 卡片行（8张）— 核心经营指标
 *   2. 风险预警横幅 — 实时风险提示
 *   3. 图表网格（2×2）— 等级分布/信用分布/月度趋势/风险热力图
 *   4. 高风险客户列表 + 最近客户
 *   5. 骨架屏加载 + 60s 自动刷新
 */
import { useState, useEffect, useCallback, useRef } from "react";
import { Link } from "react-router-dom";
import {
  Users, UserPlus, TrendingUp, CheckCircle, AlertTriangle,
  DollarSign, Clock, CreditCard, ShieldAlert, ArrowRight,
  RefreshCw, Activity, BarChart3,
} from "lucide-react";
import ReactEChartsCore from "echarts-for-react/lib/core";
import * as echarts from "echarts/core";
import { PieChart, BarChart, LineChart, ScatterChart } from "echarts/charts";
import {
  GridComponent, TooltipComponent, TitleComponent, LegendComponent,
  VisualMapComponent, DataZoomComponent,
} from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import toast from "react-hot-toast";
import { getOverview, getCharts, getHeatmap, getHighRisk, getPortfolio, getCustomers } from "../api";
import KpiCard from "../components/KpiCard";
import ChartCard from "../components/ChartCard";
import AlertBanner from "../components/AlertBanner";
import RiskBadge from "../components/RiskBadge";
import { SkeletonKpi, SkeletonChart, SkeletonTable } from "../components/Skeleton";

echarts.use([
  PieChart, BarChart, LineChart, ScatterChart,
  GridComponent, TooltipComponent, TitleComponent, LegendComponent,
  VisualMapComponent, DataZoomComponent,
  CanvasRenderer,
]);

// 风险等级配色
const LEVEL_COLORS = { A: "#10b981", B: "#3b82f6", C: "#eab308", D: "#f97316", E: "#ef4444" };

// 深色主题 ECharts 公共配置
const darkTheme = {
  textStyle: { color: "#94a3b8" },
  axisLine: { lineStyle: { color: "#334155" } },
  splitLine: { lineStyle: { color: "rgba(51,65,85,0.5)" } },
};

export default function Dashboard() {
  const [overview, setOverview] = useState(null);
  const [charts, setCharts] = useState(null);
  const [heatmap, setHeatmap] = useState(null);
  const [highRisk, setHighRisk] = useState(null);
  const [portfolio, setPortfolio] = useState(null);
  const [recentCustomers, setRecentCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const refreshTimer = useRef(null);

  // ==================== 数据加载 ====================
  const loadData = useCallback(async (showLoading = false) => {
    if (showLoading) setLoading(true);
    try {
      const [overviewRes, chartsRes, heatmapRes, highRiskRes, portfolioRes, customersRes] =
        await Promise.all([
          getOverview(),
          getCharts(),
          getHeatmap(),
          getHighRisk(10),
          getPortfolio(),
          getCustomers({ per_page: 5 }),
        ]);
      setOverview(overviewRes.data);
      setCharts(chartsRes.data);
      setHeatmap(heatmapRes.data);
      setHighRisk(highRiskRes.data);
      setPortfolio(portfolioRes.data);
      setRecentCustomers(customersRes.data.customers);
      setLastUpdate(new Date());
    } catch (err) {
      console.error("Dashboard 数据加载失败:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  // 首次加载
  useEffect(() => { loadData(true); }, [loadData]);

  // 自动刷新（60s）
  useEffect(() => {
    if (!autoRefresh) {
      if (refreshTimer.current) clearInterval(refreshTimer.current);
      return;
    }
    refreshTimer.current = setInterval(() => loadData(false), 60000);
    return () => clearInterval(refreshTimer.current);
  }, [autoRefresh, loadData]);

  // 手动刷新
  const handleRefresh = () => {
    loadData(true);
    toast.success("数据已刷新");
  };

  // ==================== 骨架屏 ====================
  if (loading && !overview) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-white">风控仪表盘</h2>
            <p className="text-sm text-gray-400 mt-1">RiskGuard 实时风险监控</p>
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {Array.from({ length: 8 }).map((_, i) => <SkeletonKpi key={i} />)}
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <SkeletonChart height={340} />
          <SkeletonChart height={340} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <SkeletonChart height={360} />
          <SkeletonChart height={360} />
        </div>
        <SkeletonTable rows={5} />
      </div>
    );
  }

  // ==================== ECharts 图表配置 ====================

  // 1. 风险等级环形图
  const levelPieOption = {
    tooltip: { trigger: "item", formatter: "{b}: {c}人 ({d}%)" },
    legend: { bottom: 0, textStyle: { color: "#94a3b8", fontSize: 11 } },
    series: [{
      type: "pie",
      radius: ["55%", "80%"],
      center: ["50%", "47%"],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 4, borderColor: "#0f172a", borderWidth: 3 },
      label: { show: false },
      emphasis: {
        label: { show: true, fontWeight: "bold", fontSize: 15 },
        scaleSize: 8,
      },
      data: [
        { value: charts?.level_distribution?.A || 0, name: "A级·优质", itemStyle: { color: LEVEL_COLORS.A } },
        { value: charts?.level_distribution?.B || 0, name: "B级·良好", itemStyle: { color: LEVEL_COLORS.B } },
        { value: charts?.level_distribution?.C || 0, name: "C级·关注", itemStyle: { color: LEVEL_COLORS.C } },
        { value: charts?.level_distribution?.D || 0, name: "D级·预警", itemStyle: { color: LEVEL_COLORS.D } },
        { value: charts?.level_distribution?.E || 0, name: "E级·高危", itemStyle: { color: LEVEL_COLORS.E } },
      ],
    }],
  };

  // 2. 信用分分布柱状图
  const creditBins = charts?.credit_distribution || {};
  const creditBarOption = {
    tooltip: { trigger: "axis", formatter: "{b}分: {c}人" },
    grid: { left: "3%", right: "4%", top: "8%", bottom: "3%", containLabel: true },
    xAxis: {
      type: "category",
      data: Object.keys(creditBins),
      axisLabel: { ...darkTheme.textStyle, fontSize: 10 },
      axisLine: darkTheme.axisLine,
    },
    yAxis: {
      type: "value", name: "人数",
      splitLine: darkTheme.splitLine,
      axisLabel: { ...darkTheme.textStyle, fontSize: 10 },
    },
    series: [{
      data: Object.values(creditBins),
      type: "bar",
      barWidth: "60%",
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: (params) => {
          const colors = ["#ef4444", "#f97316", "#eab308", "#3b82f6", "#10b981", "#06b6d4"];
          return colors[params.dataIndex] || "#3b82f6";
        },
      },
    }],
  };

  // 3. 月度风险趋势（折线+柱状混合）
  const trendData = charts?.monthly_risk_trend || [];
  const trendOption = {
    tooltip: {
      trigger: "axis",
      formatter: (params) => {
        const p = params.map(p => `${p.seriesName}: ${p.value}${p.seriesName.includes("率") ? "%" : p.seriesName.includes("评分") ? "分" : "人"}`).join("<br/>");
        return `${params[0].axisValue}<br/>${p}`;
      },
    },
    legend: {
      data: ["新增客户", "坏账率", "平均评分"],
      bottom: 0,
      textStyle: { color: "#94a3b8", fontSize: 10 },
    },
    grid: { left: "3%", right: "5%", top: "8%", bottom: "12%", containLabel: true },
    xAxis: {
      type: "category",
      data: trendData.map(t => t.month.slice(2)),
      axisLabel: { ...darkTheme.textStyle, fontSize: 10 },
      axisLine: darkTheme.axisLine,
    },
    yAxis: [
      {
        type: "value", name: "人数/评分",
        splitLine: darkTheme.splitLine,
        axisLabel: { ...darkTheme.textStyle, fontSize: 10 },
      },
      {
        type: "value", name: "坏账率%",
        axisLabel: { ...darkTheme.textStyle, fontSize: 10, formatter: "{value}%" },
        splitLine: { show: false },
      },
    ],
    series: [
      {
        name: "新增客户", type: "bar", barWidth: "40%",
        data: trendData.map(t => t.count),
        itemStyle: {
          borderRadius: [4, 4, 0, 0],
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "#6366f1" }, { offset: 1, color: "#3730a3" },
          ]),
        },
      },
      {
        name: "平均评分", type: "line",
        data: trendData.map(t => t.avg_score),
        smooth: true, symbol: "circle", symbolSize: 6,
        lineStyle: { color: "#34d399", width: 2 },
        itemStyle: { color: "#34d399" },
      },
      {
        name: "坏账率", type: "line", yAxisIndex: 1,
        data: trendData.map(t => t.bad_debt_rate),
        smooth: true, symbol: "diamond", symbolSize: 8,
        lineStyle: { color: "#f87171", width: 2, type: "dashed" },
        itemStyle: { color: "#f87171" },
      },
    ],
  };

  // 4. 风险热力图（年龄 × 收入 → 平均风险评分）
  const heatmapOption = {
    tooltip: {
      position: "top",
      formatter: (p) => {
        const val = p.data[2];
        if (val < 0) return `年龄: ${heatmap?.y_labels?.[p.data[1]]}<br/>收入: ${heatmap?.x_labels?.[p.data[0]]}<br/>评分: 无数据`;
        return `年龄: ${heatmap?.y_labels?.[p.data[1]]}<br/>收入: ${heatmap?.x_labels?.[p.data[0]]}<br/>平均评分: ${val}分`;
      },
    },
    grid: { left: "8%", right: "5%", top: "5%", bottom: "8%" },
    xAxis: {
      type: "category",
      data: heatmap?.x_labels || [],
      position: "top",
      axisLabel: { color: "#94a3b8", fontSize: 10 },
      splitArea: { show: true },
    },
    yAxis: {
      type: "category",
      data: heatmap?.y_labels || [],
      axisLabel: { color: "#94a3b8", fontSize: 10 },
    },
    visualMap: {
      min: 0, max: 1000,
      calculable: true,
      orient: "horizontal",
      left: "center", bottom: 0,
      inRange: { color: ["#ef4444", "#f97316", "#eab308", "#3b82f6", "#10b981"] },
      textStyle: { color: "#94a3b8", fontSize: 10 },
      itemWidth: 12, itemHeight: 80,
    },
    series: [{
      type: "heatmap",
      data: heatmap?.data || [],
      label: {
        show: true,
        color: "#e2e8f0",
        fontSize: 10,
        formatter: (p) => p.data[2] < 0 ? "-" : p.data[2],
      },
      emphasis: { itemStyle: { shadowBlur: 10, shadowColor: "rgba(0,0,0,0.5)" } },
    }],
  };

  // ==================== 风险预警逻辑 ====================
  const badDebtRate = overview?.bad_debt_rate || 0;
  const overdueRate = overview?.overdue_rate || 0;
  const concentrationRisk = portfolio?.concentration_risk || "";

  const alerts = [];
  if (badDebtRate > 30) {
    alerts.push({
      level: "critical",
      title: `坏账率预警 — 当前 ${badDebtRate}%`,
      summary: `D/E级高风险客户占比高达 ${badDebtRate}%，远超行业健康水平（<5%）。建议立即审查高风险敞口并考虑收紧信贷政策。`,
      details: [
        "D/E级客户数量异常，可能反映评分卡模型校准偏差",
        "建议对 D/E 级存量客户进行逐一复审",
        "考虑提高准入门槛，将最低信用分要求上调 50-100",
      ],
      timestamp: `截至 ${lastUpdate?.toLocaleTimeString() || ""}`,
    });
  } else if (badDebtRate > 15) {
    alerts.push({
      level: "warning",
      title: `坏账率关注 — 当前 ${badDebtRate}%`,
      summary: "高风险客户占比处于中度区间，需加强贷后监控与催收力度。",
      details: ["D级客户建议做季度复审", "加强还款提醒与早期预警信号监控"],
    });
  }

  if (overdueRate > 40) {
    alerts.push({
      level: "critical",
      title: `逾期率过高 — ${overdueRate}%`,
      summary: `近半数客户存在历史逾期记录，整体资产质量堪忧。`,
      details: ["建议排查逾期率异常的客户群体特征", "考虑引入还款行为评分模型"],
    });
  }

  // ==================== 渲染 ====================
  return (
    <div className="space-y-5">
      {/* 标题栏 */}
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div className="flex items-center gap-3">
          <div>
            <h2 className="text-xl font-bold text-white flex items-center gap-2">
              <Activity size={22} className="text-violet-400" />
              风控仪表盘
            </h2>
            <p className="text-sm text-gray-400 mt-0.5">
              RiskGuard 实时风险监控
              {lastUpdate && (
                <span className="text-gray-600 ml-2">
                  · 更新于 {lastUpdate.toLocaleTimeString()}
                </span>
              )}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {/* 自动刷新开关 */}
          <button
            onClick={() => setAutoRefresh(!autoRefresh)}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 text-xs rounded-lg border transition-colors ${
              autoRefresh
                ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                : "bg-gray-500/10 text-gray-500 border-gray-700"
            }`}
          >
            <Clock size={12} />
            {autoRefresh ? "自动刷新·60s" : "自动刷新·关"}
          </button>
          {/* 手动刷新 */}
          <button
            onClick={handleRefresh}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs text-gray-400 bg-gray-800/50 border border-gray-700 rounded-lg hover:text-gray-200 hover:bg-gray-700/50 transition-colors"
          >
            <RefreshCw size={12} className={loading ? "animate-spin" : ""} />
            刷新
          </button>
        </div>
      </div>

      {/* 风险预警横幅 */}
      {alerts.length > 0 && (
        <div className="space-y-3">
          {alerts.map((a, i) => (
            <AlertBanner
              key={i}
              level={a.level}
              title={a.title}
              summary={a.summary}
              details={a.details}
              timestamp={a.timestamp}
            />
          ))}
        </div>
      )}

      {/* KPI 卡片 — 第1行 (4张) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          title="客户总数" value={overview?.total_customers || 0}
          icon={Users} color="blue"
          subtitle="系统内所有贷款申请人"
          trend={{ direction: "up", value: `+${overview?.today_new || 0} 今日` }}
        />
        <KpiCard
          title="平均风险评分" value={overview?.avg_risk_score || 0}
          icon={TrendingUp} color={overview?.avg_risk_score >= 650 ? "emerald" : overview?.avg_risk_score >= 500 ? "amber" : "red"}
          subtitle="满分 1000 分"
          progress={{ value: overview?.avg_risk_score || 0, max: 1000, label: "资产质量" }}
        />
        <KpiCard
          title="审批通过率" value={overview?.pass_rate || 0}
          format="percent" icon={CheckCircle}
          color={overview?.pass_rate >= 60 ? "emerald" : overview?.pass_rate >= 35 ? "amber" : "red"}
          subtitle="A+B级客户占比"
          progress={{ value: overview?.pass_rate || 0, max: 100, label: "通过率" }}
        />
        <KpiCard
          title="坏账率" value={overview?.bad_debt_rate || 0}
          format="percent" icon={ShieldAlert}
          color={overview?.bad_debt_rate > 20 ? "red" : overview?.bad_debt_rate > 10 ? "amber" : "emerald"}
          subtitle="D+E级客户占比"
          warning={overview?.bad_debt_rate > 25}
          trend={{ direction: overview?.bad_debt_rate > 20 ? "up" : "down", value: overview?.bad_debt_rate > 20 ? "偏高" : "正常" }}
        />
      </div>

      {/* KPI 卡片 — 第2行 (4张) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          title="逾期率" value={overview?.overdue_rate || 0}
          format="percent" icon={AlertTriangle}
          color={overview?.overdue_rate > 40 ? "red" : overview?.overdue_rate > 20 ? "amber" : "emerald"}
          subtitle="有逾期记录的客户占比"
          warning={overview?.overdue_rate > 40}
        />
        <KpiCard
          title="今日新增" value={overview?.today_new || 0}
          icon={UserPlus} color="violet"
          subtitle="今日提交的贷款申请"
        />
        <KpiCard
          title="总授信敞口" value={overview?.total_estimated_loan || 0}
          format="currency" icon={DollarSign} color="cyan"
          subtitle="各等级建议授信合计"
        />
        <KpiCard
          title="平均信用分" value={portfolio?.avg_credit || 0}
          icon={CreditCard} color="pink"
          subtitle={`央行征信 | 平均DTI ${portfolio?.avg_dti || 0}%`}
          progress={{ value: portfolio?.avg_credit || 0, max: 950, label: "信用质量" }}
        />
      </div>

      {/* 图表区域 — 第1行 (2×2) */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <ChartCard title="风险等级分布">
          {charts ? (
            <ReactEChartsCore echarts={echarts} option={levelPieOption} style={{ height: 340 }} />
          ) : (
            <SkeletonChart height={340} />
          )}
        </ChartCard>
        <ChartCard title="信用分分布">
          {charts ? (
            <ReactEChartsCore echarts={echarts} option={creditBarOption} style={{ height: 340 }} />
          ) : (
            <SkeletonChart height={340} />
          )}
        </ChartCard>
      </div>

      {/* 图表区域 — 第2行 (2×2) */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <ChartCard title="月度风险趋势（近12个月）">
          {charts ? (
            <ReactEChartsCore echarts={echarts} option={trendOption} style={{ height: 360 }} />
          ) : (
            <SkeletonChart height={360} />
          )}
        </ChartCard>
        <ChartCard title="风险热力图（年龄 × 收入 → 平均评分）">
          {heatmap ? (
            <ReactEChartsCore echarts={echarts} option={heatmapOption} style={{ height: 360 }} />
          ) : (
            <SkeletonChart height={360} />
          )}
        </ChartCard>
      </div>

      {/* 高风险客户列表 */}
      <ChartCard title={
        <div className="flex items-center gap-2">
          <AlertTriangle size={16} className="text-red-400" />
          <span>高风险客户预警</span>
          <span className="text-xs text-gray-500 font-normal">
            （D/E级 + 逾期≥3次，共 {highRisk?.count || 0} 人）
          </span>
        </div>
      }>
        {highRisk ? (
          highRisk.customers.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="dark-table">
                <thead>
                  <tr>
                    <th>客户</th>
                    <th>年龄</th>
                    <th>月收入</th>
                    <th>DTI</th>
                    <th>信用分</th>
                    <th>逾期</th>
                    <th>评分</th>
                    <th>等级</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {highRisk.customers.map((c) => (
                    <tr key={c.id}>
                      <td className="font-medium text-white">{c.name}</td>
                      <td>{c.age}</td>
                      <td>{c.monthly_income?.toLocaleString()}元</td>
                      <td>
                        <span className={c.dti > 70 ? "text-red-400" : c.dti > 50 ? "text-yellow-400" : "text-gray-300"}>
                          {c.dti}%
                        </span>
                      </td>
                      <td>
                        <span className={c.credit_score < 550 ? "text-red-400" : "text-yellow-400"}>
                          {c.credit_score}
                        </span>
                      </td>
                      <td>
                        <span className={c.late_payments >= 3 ? "text-red-400 font-medium" : ""}>
                          {c.late_payments}次
                        </span>
                      </td>
                      <td>
                        <span className="font-mono font-medium text-red-400">{c.risk_score}</span>
                      </td>
                      <td><RiskBadge level={c.risk_level} size="sm" /></td>
                      <td>
                        <Link to={`/customers/${c.id}`} className="inline-flex items-center gap-1 text-primary-400 hover:text-primary-300 text-xs transition-colors">
                          详情 <ArrowRight size={12} />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="py-8 text-center">
              <CheckCircle size={32} className="text-emerald-400 mx-auto mb-2" />
              <p className="text-sm text-gray-400">暂无高风险客户</p>
              <p className="text-xs text-gray-500 mt-1">当前资产组合健康状况良好</p>
            </div>
          )
        ) : (
          <SkeletonTable rows={3} />
        )}
      </ChartCard>

      {/* 最近客户 */}
      <ChartCard title="最近客户">
        <div className="overflow-x-auto">
          <table className="dark-table">
            <thead>
              <tr>
                <th>姓名</th>
                <th>年龄</th>
                <th>月收入</th>
                <th>信用分</th>
                <th>风险评分</th>
                <th>风险等级</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              {recentCustomers.map((c) => (
                <tr key={c.id}>
                  <td className="font-medium text-white">{c.name}</td>
                  <td>{c.age}</td>
                  <td>{c.monthly_income?.toLocaleString()}元</td>
                  <td>{c.credit_score}</td>
                  <td>
                    <span className={`font-mono font-medium ${
                      c.risk_score >= 700 ? "text-emerald-400" :
                      c.risk_score >= 550 ? "text-yellow-400" : "text-red-400"
                    }`}>
                      {c.risk_score}
                    </span>
                  </td>
                  <td><RiskBadge level={c.risk_level} size="sm" /></td>
                  <td>
                    <Link to={`/customers/${c.id}`} className="inline-flex items-center gap-1 text-primary-400 hover:text-primary-300 text-xs transition-colors">
                      详情 <ArrowRight size={12} />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </ChartCard>

      {/* 资产组合健康度简报 */}
      {portfolio && (
        <div className="glass-card p-5">
          <div className="flex items-center gap-2 mb-3">
            <BarChart3 size={16} className="text-violet-400" />
            <h3 className="text-sm font-semibold text-gray-300">资产组合健康度</h3>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
            {Object.entries(portfolio.level_ratio || {}).map(([level, ratio]) => (
              <div key={level} className="text-center p-3 bg-gray-800/40 rounded-lg">
                <div className="text-lg font-bold" style={{ color: LEVEL_COLORS[level] }}>
                  {ratio}%
                </div>
                <div className="text-xs text-gray-500 mt-1">{level}级占比</div>
              </div>
            ))}
          </div>
          <div className="mt-3 pt-3 border-t border-gray-800 flex items-center justify-between text-xs">
            <span className="text-gray-400">
              平均 DTI: <span className="text-gray-200">{portfolio.avg_dti}%</span>
              {" | "}
              平均信用分: <span className="text-gray-200">{portfolio.avg_credit}</span>
            </span>
            <span className={portfolio.concentration_risk?.includes("高风险") ? "text-red-400" :
              portfolio.concentration_risk?.includes("中等") ? "text-yellow-400" : "text-emerald-400"}>
              {portfolio.concentration_risk}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
