/** 数据统计页 v2.0 — 多维度风控数据可视化
 *
 * 图表清单:
 *   1. 年龄分布 + 收入分布（并排）
 *   2. 信用分分布 + DTI分布（并排）
 *   3. 风险热力图（年龄 × 收入 → 平均评分）
 *   4. 逾期 vs 评分（散点图）
 *   5. 月度风险趋势（折线+柱状混合）
 */
import { useState, useEffect } from "react";
import toast from "react-hot-toast";
import { Download, TrendingUp, TrendingDown, RefreshCw } from "lucide-react";
import ReactEChartsCore from "echarts-for-react/lib/core";
import * as echarts from "echarts/core";
import { BarChart, LineChart, ScatterChart, PieChart } from "echarts/charts";
import {
  GridComponent, TooltipComponent, TitleComponent, LegendComponent,
  VisualMapComponent,
} from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import { getCharts, getHeatmap, exportData } from "../api";
import ChartCard from "../components/ChartCard";
import { SkeletonChart } from "../components/Skeleton";

echarts.use([
  BarChart, LineChart, ScatterChart, PieChart,
  GridComponent, TooltipComponent, TitleComponent, LegendComponent,
  VisualMapComponent,
  CanvasRenderer,
]);

// 深色主题配置
const darkAxis = {
  axisLabel: { color: "#94a3b8", fontSize: 10 },
  axisLine: { lineStyle: { color: "#334155" } },
  splitLine: { lineStyle: { color: "rgba(51,65,85,0.5)" } },
};

export default function Statistics() {
  const [charts, setCharts] = useState(null);
  const [heatmap, setHeatmap] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getCharts(), getHeatmap()])
      .then(([chartsRes, heatmapRes]) => {
        setCharts(chartsRes.data);
        setHeatmap(heatmapRes.data);
      })
      .finally(() => setLoading(false));
  }, []);

  // 导出数据
  const handleExport = async () => {
    try {
      const res = await exportData();
      const blob = new Blob([JSON.stringify(res.data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `风控数据导出_${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
      toast.success("数据导出成功");
    } catch {
      toast.error("导出失败，请重试");
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-white">数据统计</h2>
            <p className="text-sm text-gray-400 mt-1">多维度风控数据可视化</p>
          </div>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {Array.from({ length: 6 }).map((_, i) => <SkeletonChart key={i} height={300} />)}
        </div>
      </div>
    );
  }

  // ==================== 图表配置 ====================

  // 1. 年龄分布
  const ageOption = {
    tooltip: { trigger: "axis" },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: { type: "category", data: Object.keys(charts?.age_distribution || {}), ...darkAxis },
    yAxis: { type: "value", name: "人数", ...darkAxis },
    series: [{
      data: Object.values(charts?.age_distribution || {}),
      type: "bar", barWidth: "50%",
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: "#60a5fa" }, { offset: 1, color: "#3b82f6" },
        ]),
      },
    }],
  };

  // 2. 收入分布
  const incomeOption = {
    tooltip: { trigger: "axis" },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: { type: "category", data: Object.keys(charts?.income_distribution || {}), ...darkAxis },
    yAxis: { type: "value", name: "人数", ...darkAxis },
    series: [{
      data: Object.values(charts?.income_distribution || {}),
      type: "bar", barWidth: "50%",
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: "#a78bfa" }, { offset: 1, color: "#7c3aed" },
        ]),
      },
    }],
  };

  // 3. 信用分分布（直方图风格）
  const creditBins = charts?.credit_distribution || {};
  const creditOption = {
    tooltip: { trigger: "axis", formatter: "{b}分: {c}人" },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: { type: "category", data: Object.keys(creditBins), ...darkAxis },
    yAxis: { type: "value", name: "客户数", ...darkAxis },
    series: [{
      data: Object.values(creditBins),
      type: "bar", barWidth: "55%", barCategoryGap: "10%",
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: (params) => {
          const colors = ["#ef4444", "#f97316", "#eab308", "#3b82f6", "#10b981", "#06b6d4"];
          return colors[params.dataIndex] || "#3b82f6";
        },
      },
      markLine: {
        silent: true,
        data: [{ yAxis: 5, label: { formatter: "基准线", color: "#94a3b8", fontSize: 10 }, lineStyle: { color: "#64748b", type: "dashed" } }],
      },
    }],
  };

  // 4. DTI 分布
  const dtiBins = charts?.dti_distribution || {};
  const dtiOption = {
    tooltip: { trigger: "axis", formatter: "{b} DTI: {c}人" },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: { type: "category", data: Object.keys(dtiBins), ...darkAxis },
    yAxis: { type: "value", name: "客户数", ...darkAxis },
    series: [{
      data: Object.values(dtiBins),
      type: "bar", barWidth: "50%",
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: (params) => {
          const colors = ["#10b981", "#3b82f6", "#eab308", "#f97316", "#ef4444"];
          return colors[params.dataIndex] || "#94a3b8";
        },
      },
    }],
  };

  // 5. 逾期 vs 评分散点图
  const scatterData = (charts?.late_vs_level || []).map((item) => ({
    value: [item.late_payments, item.risk_score],
    itemStyle: {
      color: item.risk_level === "A" ? "#10b981" :
             item.risk_level === "B" ? "#3b82f6" :
             item.risk_level === "C" ? "#eab308" :
             item.risk_level === "D" ? "#f97316" : "#ef4444",
      opacity: 0.75,
    },
  }));

  const scatterOption = {
    tooltip: {
      trigger: "item",
      formatter: (params) => `逾期: ${params.value[0]}次<br/>评分: ${params.value[1]}分`,
    },
    grid: { left: "8%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: { type: "value", name: "逾期次数", minInterval: 1, max: 6, ...darkAxis },
    yAxis: { type: "value", name: "风险评分", ...darkAxis },
    series: [{
      data: scatterData,
      type: "scatter",
      symbolSize: 14,
      emphasis: { scale: true, focus: "self" },
    }],
  };

  // 6. 风险热力图（年龄 × 收入）
  const heatmapOption = {
    tooltip: {
      position: "top",
      formatter: (p) => {
        const val = p.data[2];
        if (val < 0) return `年龄: ${heatmap?.y_labels?.[p.data[1]]}<br/>收入: ${heatmap?.x_labels?.[p.data[0]]}<br/>评分: 无数据`;
        return `年龄: ${heatmap?.y_labels?.[p.data[1]]}<br/>收入: ${heatmap?.x_labels?.[p.data[0]]}<br/>平均评分: <b>${val}</b> 分`;
      },
    },
    grid: { left: "8%", right: "5%", top: "5%", bottom: "10%" },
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

  // 7. 月度风险趋势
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
      data: trendData.map(t => t.month),
      ...darkAxis,
    },
    yAxis: [
      { type: "value", name: "人数/评分", ...darkAxis },
      { type: "value", name: "坏账率%", axisLabel: { ...darkAxis.axisLabel, formatter: "{value}%" }, splitLine: { show: false } },
    ],
    series: [
      {
        name: "新增客户", type: "bar", barWidth: "35%",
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

  return (
    <div className="space-y-6">
      {/* 标题区 */}
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <TrendingUp size={22} className="text-emerald-400" />
            数据统计
          </h2>
          <p className="text-sm text-gray-400 mt-1">多维度风控数据可视化分析</p>
        </div>
        <button
          onClick={handleExport}
          className="inline-flex items-center gap-2 px-4 py-2 border border-gray-700 text-gray-400 text-sm rounded-lg hover:text-gray-200 hover:bg-gray-800 transition-colors"
        >
          <Download size={15} />
          导出数据
        </button>
      </div>

      {/* 第1行: 年龄 + 收入 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard title="客户年龄分布">
          <ReactEChartsCore echarts={echarts} option={ageOption} style={{ height: 300 }} />
        </ChartCard>
        <ChartCard title="月收入分布">
          <ReactEChartsCore echarts={echarts} option={incomeOption} style={{ height: 300 }} />
        </ChartCard>
      </div>

      {/* 第2行: 信用分 + DTI */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard title="央行信用分分布">
          <ReactEChartsCore echarts={echarts} option={creditOption} style={{ height: 300 }} />
        </ChartCard>
        <ChartCard title="负债收入比（DTI）分布">
          <ReactEChartsCore echarts={echarts} option={dtiOption} style={{ height: 300 }} />
        </ChartCard>
      </div>

      {/* 第3行: 风险热力图 */}
      <ChartCard title="风险热力图 — 年龄 × 收入维度交叉分析">
        <ReactEChartsCore echarts={echarts} option={heatmapOption} style={{ height: 380 }} />
      </ChartCard>

      {/* 第4行: 逾期散点 + 月度趋势 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard title="逾期次数 vs 风险评分（散点图）">
          <ReactEChartsCore echarts={echarts} option={scatterOption} style={{ height: 340 }} />
        </ChartCard>
        <ChartCard title="月度风险趋势（近12个月）">
          <ReactEChartsCore echarts={echarts} option={trendOption} style={{ height: 340 }} />
        </ChartCard>
      </div>
    </div>
  );
}
