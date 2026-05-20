/** 登录/注册页面 */
import { useState } from "react";
import { useNavigate, Navigate } from "react-router-dom";
import { Shield, LogIn, UserPlus } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { user, login, register } = useAuth();
  const navigate = useNavigate();

  const [isRegister, setIsRegister] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // 已登录则跳转首页
  if (user) return <Navigate to="/" replace />;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (!username.trim() || !password.trim()) {
      setError("请输入用户名和密码");
      return;
    }

    setLoading(true);
    try {
      if (isRegister) {
        await register(username, password);
      } else {
        await login(username, password);
      }
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.error || "操作失败，请重试");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-950 flex items-center justify-center p-4">
      {/* 背景装饰 */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-primary-600/10 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-violet-600/10 rounded-full blur-3xl" />
      </div>

      {/* 登录卡片 */}
      <div className="relative w-full max-w-md">
        <div className="glass-card p-8">
          {/* Logo */}
          <div className="text-center mb-8">
            <div className="inline-flex w-14 h-14 rounded-2xl bg-gradient-to-br from-primary-500 to-violet-500 items-center justify-center mb-4 shadow-lg shadow-primary-500/25">
              <Shield size={26} className="text-white" />
            </div>
            <h1 className="text-2xl font-bold text-white tracking-tight">RiskGuard</h1>
            <p className="text-gray-400 text-sm mt-1">贷款风控评分管理系统</p>
          </div>

          {/* 表单 */}
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs text-gray-400 font-medium mb-1.5">用户名</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="请输入用户名"
                className="w-full px-4 py-2.5 bg-gray-800 border border-gray-700 rounded-lg
                           text-sm text-gray-200 placeholder-gray-500
                           focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500
                           transition-all"
              />
            </div>

            <div>
              <label className="block text-xs text-gray-400 font-medium mb-1.5">密码</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="请输入密码"
                className="w-full px-4 py-2.5 bg-gray-800 border border-gray-700 rounded-lg
                           text-sm text-gray-200 placeholder-gray-500
                           focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500
                           transition-all"
              />
            </div>

            {error && (
              <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-lg text-sm text-red-400">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 bg-gradient-to-r from-primary-600 to-violet-600
                         text-white text-sm font-medium rounded-lg
                         hover:from-primary-500 hover:to-violet-500
                         disabled:opacity-50 disabled:cursor-not-allowed
                         transition-all duration-200 flex items-center justify-center gap-2"
            >
              {loading ? (
                <span className="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : isRegister ? <UserPlus size={16} /> : <LogIn size={16} />}
              {loading ? "处理中..." : isRegister ? "注 册" : "登 录"}
            </button>
          </form>

          {/* 切换登录/注册 */}
          <div className="mt-6 text-center">
            <button
              onClick={() => { setIsRegister(!isRegister); setError(""); }}
              className="text-sm text-gray-400 hover:text-primary-400 transition-colors"
            >
              {isRegister ? "已有账号？去登录" : "没有账号？去注册"}
            </button>
          </div>

          {/* 测试账号提示 */}
          <div className="mt-6 p-3 bg-gray-800/50 rounded-lg">
            <p className="text-xs text-gray-500 text-center">
              演示账号：admin / admin123
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
