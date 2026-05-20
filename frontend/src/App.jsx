/** 贷款风控评分管理系统 - 应用主组件（路由配置） */
import { useState } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Toaster } from "react-hot-toast";
import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Layout from "./components/Layout";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Customers from "./pages/Customers";
import RiskAnalysis from "./pages/RiskAnalysis";
import Statistics from "./pages/Statistics";

export default function App() {
  const [theme, setTheme] = useState("dark");
  const [search, setSearch] = useState("");

  // 切换主题
  const toggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    document.documentElement.className = next;
  };

  return (
    <BrowserRouter>
      <AuthProvider>
        <Toaster
          position="top-right"
          toastOptions={{
            duration: 3000,
            style: {
              background: "#1e293b",
              color: "#f1f5f9",
              border: "1px solid #334155",
              fontSize: "14px",
              borderRadius: "10px",
            },
            success: { iconTheme: { primary: "#10b981", secondary: "#f1f5f9" } },
            error: { iconTheme: { primary: "#ef4444", secondary: "#f1f5f9" } },
          }}
        />
        <Routes>
          {/* 登录页 - 不需要 Layout */}
          <Route path="/login" element={<Login />} />

          {/* 需要登录的页面 - 使用 Layout 包装（Outlet 模式） */}
          <Route element={
            <ProtectedRoute>
              <Layout theme={theme} onToggleTheme={toggleTheme} search={search} onSearchChange={setSearch} />
            </ProtectedRoute>
          }>
            <Route index element={<Dashboard />} />
            <Route path="customers" element={<Customers />} />
            <Route path="customers/:id" element={<RiskAnalysis />} />
            <Route path="statistics" element={<Statistics />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
