/** 侧边导航栏 - 使用 lucide-react 专业图标 */
import { NavLink, useLocation } from "react-router-dom";
import { LayoutDashboard, Users, BarChart3, ChevronLeft, ChevronRight, Shield } from "lucide-react";

const NAV_ITEMS = [
  { path: "/", label: "仪表盘", icon: LayoutDashboard },
  { path: "/customers", label: "客户管理", icon: Users },
  { path: "/statistics", label: "数据统计", icon: BarChart3 },
];

export default function Sidebar({ collapsed, onToggle }) {
  const location = useLocation();

  return (
    <aside
      className={`fixed left-0 top-0 h-full bg-gray-900 border-r border-gray-800 z-40
        transition-all duration-300 flex flex-col
        ${collapsed ? "w-16" : "w-56"}`}
    >
      {/* Logo 区域 */}
      <div className="flex items-center h-16 px-4 border-b border-gray-800">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary-500 to-violet-500 flex items-center justify-center shrink-0">
          <Shield size={18} className="text-white" />
        </div>
        {!collapsed && (
          <span className="ml-3 font-bold text-base text-white whitespace-nowrap">
            RiskGuard
          </span>
        )}
      </div>

      {/* 导航菜单 */}
      <nav className="flex-1 px-2 py-4 space-y-1">
        {NAV_ITEMS.map((item) => {
          const isActive = location.pathname === item.path ||
            (item.path !== "/" && location.pathname.startsWith(item.path));
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={`flex items-center px-3 py-2.5 rounded-lg text-sm transition-all duration-200
                ${isActive
                  ? "bg-primary-600/20 text-primary-400 font-medium shadow-sm shadow-primary-500/10"
                  : "text-gray-400 hover:text-gray-200 hover:bg-gray-800"}`}
            >
              <Icon size={18} className="shrink-0" />
              {!collapsed && <span className="ml-3 whitespace-nowrap">{item.label}</span>}
            </NavLink>
          );
        })}
      </nav>

      {/* 折叠按钮 */}
      <div className="p-2 border-t border-gray-800">
        <button
          onClick={onToggle}
          className="w-full flex items-center justify-center px-3 py-2 text-gray-400 hover:text-gray-200 hover:bg-gray-800 rounded-lg transition-colors"
        >
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>
    </aside>
  );
}
