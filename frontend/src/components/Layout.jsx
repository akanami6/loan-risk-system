/** 整体布局组件：侧边栏 + 顶栏 + 内容区 */
import { useState } from "react";
import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";
import Header from "./Header";

export default function Layout({ theme, onToggleTheme, search, onSearchChange }) {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  return (
    <div className="min-h-screen bg-gray-950">
      <Sidebar collapsed={sidebarCollapsed} onToggle={() => setSidebarCollapsed(!sidebarCollapsed)} />
      <div className={`transition-all duration-300 ${sidebarCollapsed ? "ml-16" : "ml-56"}`}>
        <Header
          theme={theme}
          onToggleTheme={onToggleTheme}
          search={search}
          onSearchChange={onSearchChange}
        />
        <main className="p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
