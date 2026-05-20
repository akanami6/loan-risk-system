/** 数据统计页 - ECharts 多图表可视化 */
import { useState, useEffect } from "react";
import toast from "react-hot-toast";
import { Download } from "lucide-react";
import ReactEChartsCore from "echarts-for-react/lib/core";
import * as echarts from "echarts/core";
import { BarChart, ScatterChart, PieChart } from "echarts/charts";
import {
  GridComponent, TooltipComponent, TitleComponent, LegendComponent,
} from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import { getCharts, exportData } from "../api";
import ChartCard from "../components/ChartCard";

echarts.use([
  BarChart, ScatterChart, PieChart,
  GridComponent, TooltipComponent, TitleComponent, LegendComponent,
  CanvasRenderer,
]);

export default function Statistics() {
  const [charts, setCharts] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getCharts()
      .then((res) => setCharts(res.data))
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
      a.download = `风控数据导出_${new Date().toISOString().slice(0,10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
      toast.success("数据导出成功");
    } catch {
      toast.error("导出失败，请重试");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-10 w-10 border-2 border-primary-500 border-t-transparent" />
      </div>
    );
  }

  // 年龄分布
  const ageOption = {
    tooltip: { trigger: "axis" },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: {
      type: "category",
      data: Object.keys(charts?.age_distribution || {}),
      axisLabel: { color: "#94a3b8" },
      axisLine: { lineStyle: { color: "#334155" } },
    },
    yAxis: {
      type: "value",
      name: "人数",
      splitLine: { lineStyle: { color: "#1e293b" } },
      axisLabel: { color: "#94a3b8" },
    },
    series: [{
      data: Object.values(charts?.age_distribution || {}),
      type: "bar",
      barWidth: "50%",
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: "#60a5fa" }, { offset: 1, color: "#3b82f6" },
        ]),
      },
    }],
  };

  // 收入分布
  const incomeOption = {
    tooltip: { trigger: "axis" },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: {
      type: "category",
      data: Object.keys(charts?.income_distribution || {}),
      axisLabel: { color: "#94a3b8" },
      axisLine: { lineStyle: { color: "#334155" } },
    },
    yAxis: {
      type: "value", name: "人数",
      splitLine: { lineStyle: { color: "#1e293b" } },
      axisLabel: { color: "#94a3b8" },
    },
    series: [{
      data: Object.values(charts?.income_distribution || {}),
      type: "bar",
      barWidth: "50%",
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: "#a78bfa" }, { offset: 1, color: "#7c3aed" },
        ]),
      },
    }],
  };

  // 逾期 vs 评分散点图
  const scatterData = (charts?.late_vs_level || []).map((item) => ({
    value: [item.late_payments, item.risk_score],
    itemStyle: {
      color: item.risk_level === "A" ? "#10b981" :
             item.risk_level === "B" ? "#3b82f6" :
             item.risk_level === "C" ? "#eab308" :
             item.risk_level === "D" ? "#f97316" : "#ef4444",
    },
  }));

  const scatterOption = {
    tooltip: {
      trigger: "item",
      formatter: (params) => `逾期: ${params.value[0]}次<br/>评分: ${params.value[1]}分`,
    },
    grid: { left: "8%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: {
      type: "value", name: "逾期次数",
      minInterval: 1, max: 6,
      splitLine: { lineStyle: { color: "#1e293b" } },
      axisLabel: { color: "#94a3b8" },
    },
    yAxis: {
      type: "value", name: "风险评分",
      splitLine: { lineStyle: { color: "#1e293b" } },
      axisLabel: { color: "#94a3b8" },
    },
    series: [{
      data: scatterData,
      type: "scatter",
      symbolSize: 12,
    }],
  };

  return (
    <div className="space-y-6">
      {/* 标题区 */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">数据统计</h2>
          <p className="text-sm text-gray-400 mt-1">客户数据可视化分析</p>
        </div>
        <button
          onClick={handleExport}
          className="inline-flex items-center gap-2 px-4 py-2 border border-gray-700 text-gray-400 text-sm rounded-lg hover:text-gray-200 hover:bg-gray-800 transition-colors"
        >
          <Download size={15} />
          导出数据
        </button>
      </div>

      {/* 图表 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard title="客户年龄分布">
          <ReactEChartsCore echarts={echarts} option={ageOption} style={{ height: 300 }} />
        </ChartCard>
        <ChartCard title="月收入分布">
          <ReactEChartsCore echarts={echarts} option={incomeOption} style={{ height: 300 }} />
        </ChartCard>
      </div>

      <ChartCard title="逾期次数 vs 风险评分（散点图）">
        <ReactEChartsCore echarts={echarts} option={scatterOption} style={{ height: 360 }} />
      </ChartCard>
    </div>
  );
}
