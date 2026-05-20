/** 贷款风控评分管理系统 - API 请求封装 */
import axios from "axios";

const API = axios.create({
  baseURL: "/api",
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
});

// ==================== 请求拦截器：自动附加 JWT Token ====================
API.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ==================== 响应拦截器：401 自动跳转登录 ====================
API.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem("token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// ==================== 认证相关 ====================
export const login = (username, password) =>
  API.post("/auth/login", { username, password });

export const register = (username, password) =>
  API.post("/auth/register", { username, password });

export const getMe = () => API.get("/auth/me");

// ==================== 客户管理 ====================
export const getCustomers = (params = {}) =>
  API.get("/customers", { params });

export const getCustomer = (id) =>
  API.get(`/customers/${id}`);

export const createCustomer = (data) =>
  API.post("/customers", data);

export const updateCustomer = (id, data) =>
  API.put(`/customers/${id}`, data);

export const deleteCustomer = (id) =>
  API.delete(`/customers/${id}`);

// ==================== AI 分析 ====================
export const generateAiAnalysis = (id) =>
  API.post(`/customers/${id}/ai-analysis`);

// 超时时间加长（AI 调用可能需要 10-30 秒）
export const generateAiAnalysisLong = (id) =>
  API.post(`/customers/${id}/ai-analysis`, {}, { timeout: 60000 });

// ==================== 数据统计（FinTech 增强版） ====================
export const getOverview = () =>
  API.get("/statistics/overview");

export const getCharts = () =>
  API.get("/statistics/charts");

export const getHeatmap = () =>
  API.get("/statistics/heatmap");

export const getHighRisk = (limit = 10) =>
  API.get("/statistics/high-risk", { params: { limit } });

export const getPortfolio = () =>
  API.get("/statistics/portfolio");

export const exportData = () =>
  API.get("/statistics/export");
