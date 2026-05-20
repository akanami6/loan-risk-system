/** Dashboard 数据加载 Hook — 封装数据获取、轮询、加载状态 */
import { useState, useEffect, useCallback, useRef } from "react";
import { getOverview, getCharts, getHeatmap, getHighRisk, getPortfolio, getCustomers } from "../api";

export default function useDashboard(autoRefresh = true) {
  const [overview, setOverview] = useState(null);
  const [charts, setCharts] = useState(null);
  const [heatmap, setHeatmap] = useState(null);
  const [highRisk, setHighRisk] = useState(null);
  const [portfolio, setPortfolio] = useState(null);
  const [recentCustomers, setRecentCustomers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(null);
  const timerRef = useRef(null);

  const loadData = useCallback(async (showLoading = true) => {
    if (showLoading) setLoading(true);
    try {
      const [overviewRes, chartsRes, heatmapRes, highRiskRes, portfolioRes, customersRes] =
        await Promise.all([
          getOverview(), getCharts(), getHeatmap(), getHighRisk(10),
          getPortfolio(), getCustomers({ per_page: 5 }),
        ]);
      setOverview(overviewRes.data.data || overviewRes.data);
      setCharts(chartsRes.data.data || chartsRes.data);
      setHeatmap(heatmapRes.data.data || heatmapRes.data);
      setHighRisk(highRiskRes.data.data || highRiskRes.data);
      setPortfolio(portfolioRes.data.data || portfolioRes.data);
      setRecentCustomers((customersRes.data.data || customersRes.data.customers || []));
      setLastUpdate(new Date());
    } catch (err) {
      console.error("Dashboard load error:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData(true);
  }, [loadData]);

  // 自动刷新（60s）
  useEffect(() => {
    if (!autoRefresh) return;
    timerRef.current = setInterval(() => loadData(false), 60000);
    return () => clearInterval(timerRef.current);
  }, [autoRefresh, loadData]);

  return { overview, charts, heatmap, highRisk, portfolio, recentCustomers, loading, lastUpdate, refresh: loadData };
}
