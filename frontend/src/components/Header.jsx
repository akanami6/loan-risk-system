/** 顶部导航栏：搜索框 + 主题切换 + 用户信息 */
import { Search, Sun, Moon, LogOut, ChevronDown } from "lucide-react";
import { useState, useRef, useEffect } from "react";
import { useAuth } from "../context/AuthContext";

export default function Header({ theme, onToggleTheme, search, onSearchChange }) {
  const { user, logout } = useAuth();
  const [showMenu, setShowMenu] = useState(false);
  const menuRef = useRef(null);

  useEffect(() => {
    const handleClick = (e) => {
      if (menuRef.current && !menuRef.current.contains(e.target)) setShowMenu(false);
    };
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  return (
    <header className="sticky top-0 z-30 h-16 bg-gray-900/80 backdrop-blur-md border-b border-gray-800 flex items-center justify-between px-6">
      {/* 左侧：搜索框 */}
      <div className="flex-1 max-w-md">
        <div className="relative">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="搜索客户姓名、手机号..."
            value={search}
            onChange={(e) => onSearchChange?.(e.target.value)}
            className="w-full pl-9 pr-4 py-2 bg-gray-800 border border-gray-700 rounded-lg
                       text-sm text-gray-200 placeholder-gray-500
                       focus:outline-none focus:border-primary-500 focus:ring-1 focus:ring-primary-500
                       transition-all duration-200"
          />
        </div>
      </div>

      {/* 右侧：主题切换 + 用户 */}
      <div className="flex items-center gap-2 ml-4">
        {/* 主题切换 */}
        <button
          onClick={onToggleTheme}
          className="p-2 rounded-lg text-gray-400 hover:text-gray-200 hover:bg-gray-800 transition-colors"
          title={theme === "dark" ? "切换浅色模式" : "切换深色模式"}
        >
          {theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}
        </button>

        {/* 用户信息下拉 */}
        <div className="relative" ref={menuRef}>
          <button
            onClick={() => setShowMenu(!showMenu)}
            className="flex items-center gap-2 pl-3 border-l border-gray-700 hover:bg-gray-800/50 rounded-lg px-2 py-1.5 transition-colors"
          >
            <div className="w-7 h-7 rounded-full bg-primary-600 flex items-center justify-center text-xs font-bold text-white">
              {user?.username?.[0]?.toUpperCase() || "U"}
            </div>
            <div className="hidden sm:block text-left">
              <div className="text-sm text-gray-200 font-medium leading-tight">{user?.username}</div>
              <div className="text-xs text-gray-500 leading-tight">{user?.role === "admin" ? "管理员" : "分析师"}</div>
            </div>
            <ChevronDown size={14} className="text-gray-500 hidden sm:block" />
          </button>

          {showMenu && (
            <div className="absolute right-0 top-full mt-1 w-40 bg-gray-800 border border-gray-700 rounded-lg shadow-xl py-1 z-50">
              <div className="px-3 py-2 border-b border-gray-700">
                <p className="text-sm text-gray-200">{user?.username}</p>
                <p className="text-xs text-gray-500">{user?.role === "admin" ? "系统管理员" : "风控分析师"}</p>
              </div>
              <button
                onClick={() => { setShowMenu(false); logout(); }}
                className="w-full flex items-center gap-2 px-3 py-2 text-sm text-gray-400 hover:text-red-400 hover:bg-gray-700/50 transition-colors"
              >
                <LogOut size={14} />
                退出登录
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
