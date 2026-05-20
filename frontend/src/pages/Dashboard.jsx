/** 首页仪表盘 - 数据概览 + 图表 + 最近客户 */
import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { Users, UserPlus, TrendingUp, CheckCircle, ArrowRight, ShieldCheck } from "lucide-react";
import ReactEChartsCore from "echarts-for-react/lib/core";
import * as echarts from "echarts/core";
import { PieChart, BarChart } from "echarts/charts";
import {
  GridComponent,
  TooltipComponent,
  TitleComponent,
  LegendComponent,
} from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import { getOverview, getCharts, getCustomers } from "../api";
import StatCard from "../components/StatCard";
import ChartCard from "../components/ChartCard";
import RiskBadge from "../components/RiskBadge";

echarts.use([
  PieChart, BarChart,
  GridComponent, TooltipComponent, TitleComponent, LegendComponent,
  CanvasRenderer,
]);

export default function Dashboard() {
  const [overview, setOverview] = useState(null);
  const [charts, setCharts] = useState(null);
  const [recentCustomers, setRecentCustomers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getOverview(),
      getCharts(),
      getCustomers({ per_page: 5 }),
    ]).then(([overviewRes, chartsRes, customersRes]) => {
      setOverview(overviewRes.data);
      setCharts(chartsRes.data);
      setRecentCustomers(customersRes.data.customers);
    }).finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-10 w-10 border-2 border-primary-500 border-t-transparent" />
      </div>
    );
  }

  // 风险等级分布饼图配置
  const pieOption = {
    tooltip: { trigger: "item", formatter: "{b}: {c} 人 ({d}%)" },
    legend: { bottom: 0, textStyle: { color: "#94a3b8", fontSize: 11 } },
    series: [{
      type: "pie",
      radius: ["55%", "75%"],
      center: ["50%", "45%"],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 4, borderColor: "#0f172a", borderWidth: 3 },
      label: { show: false },
      emphasis: { label: { show: true, fontWeight: "bold", fontSize: 16 } },
      data: [
        { value: charts?.level_distribution?.A || 0, name: "A级 低风险", itemStyle: { color: "#10b981" } },
        { value: charts?.level_distribution?.B || 0, name: "B级 较低风险", itemStyle: { color: "#3b82f6" } },
        { value: charts?.level_distribution?.C || 0, name: "C级 中等风险", itemStyle: { color: "#eab308" } },
        { value: charts?.level_distribution?.D || 0, name: "D级 较高风险", itemStyle: { color: "#f97316" } },
        { value: charts?.level_distribution?.E || 0, name: "E级 高风险", itemStyle: { color: "#ef4444" } },
      ],
    }],
  };

  // 月度新增柱状图
  const barOption = {
    tooltip: { trigger: "axis" },
    grid: { left: "3%", right: "4%", bottom: "3%", containLabel: true },
    xAxis: {
      type: "category",
      data: charts?.monthly_new?.map((m) => m.month) || [],
      axisLine: { lineStyle: { color: "#334155" } },
      axisLabel: { color: "#94a3b8", fontSize: 11 },
    },
    yAxis: {
      type: "value",
      splitLine: { lineStyle: { color: "#1e293b" } },
      axisLabel: { color: "#94a3b8", fontSize: 11 },
    },
    series: [{
      data: charts?.monthly_new?.map((m) => m.count) || [],
      type: "bar",
      barWidth: "50%",
      itemStyle: {
        borderRadius: [6, 6, 0, 0],
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: "#6366f1" },
          { offset: 1, color: "#3b82f6" },
        ]),
      },
    }],
  };

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div>
        <h2 className="text-xl font-bold text-white">仪表盘</h2>
        <p className="text-sm text-gray-400 mt-1">风控数据概览</p>
      </div>

      {/* 4 个统计卡片 */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="客户总数" value={overview?.total_customers || 0} icon={Users} color="blue" subtitle="系统内所有客户" />
        <StatCard title="今日新增" value={overview?.today_new || 0} icon={UserPlus} color="green" subtitle="今日提交申请" />
        <StatCard title="平均风险分" value={`${overview?.avg_risk_score || 0}分`} icon={TrendingUp} color="orange" subtitle="满分 1000 分" />
        <StatCard title="审批通过率" value={`${overview?.pass_rate || 0}%`} icon={CheckCircle} color="violet" subtitle="A+B级占比" />
      </div>

      {/* 图表区域：饼图 + 柱状图 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard title="风险等级分布">
          <ReactEChartsCore echarts={echarts} option={pieOption} style={{ height: 320 }} />
        </ChartCard>
        <ChartCard title="月度新增客户">
          <ReactEChartsCore echarts={echarts} option={barOption} style={{ height: 320 }} />
        </ChartCard>
      </div>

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
    </div>
  );
}
