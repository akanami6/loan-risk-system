/** 增强型 KPI 卡片 — Stripe/Plaid 风格
 *
 * 特性:
 *   - 渐变边框 + 图标
 *   - 趋势指示（▲/▼ + 百分比变化）
 *   - 迷你进度条（可选）
 *   - hover 微动效
 */
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

const COLOR_MAP = {
  blue:    { from: "from-blue-500/20", to: "to-blue-600/5", border: "border-blue-500/20", icon: "bg-blue-500/10 text-blue-400", bar: "#3b82f6" },
  emerald: { from: "from-emerald-500/20", to: "to-emerald-600/5", border: "border-emerald-500/20", icon: "bg-emerald-500/10 text-emerald-400", bar: "#10b981" },
  orange:  { from: "from-orange-500/20", to: "to-orange-600/5", border: "border-orange-500/20", icon: "bg-orange-500/10 text-orange-400", bar: "#f97316" },
  violet:  { from: "from-violet-500/20", to: "to-violet-600/5", border: "border-violet-500/20", icon: "bg-violet-500/10 text-violet-400", bar: "#8b5cf6" },
  red:     { from: "from-red-500/20", to: "to-red-600/5", border: "border-red-500/20", icon: "bg-red-500/10 text-red-400", bar: "#ef4444" },
  cyan:    { from: "from-cyan-500/20", to: "to-cyan-600/5", border: "border-cyan-500/20", icon: "bg-cyan-500/10 text-cyan-400", bar: "#06b6d4" },
  amber:   { from: "from-amber-500/20", to: "to-amber-600/5", border: "border-amber-500/20", icon: "bg-amber-500/10 text-amber-400", bar: "#f59e0b" },
  pink:    { from: "from-pink-500/20", to: "to-pink-600/5", border: "border-pink-500/20", icon: "bg-pink-500/10 text-pink-400", bar: "#ec4899" },
};

export default function KpiCard({
  title = "",
  value = 0,
  format = "number",     // number | currency | percent
  icon: Icon,
  color = "blue",
  subtitle = "",
  trend = null,          // { direction: "up"|"down"|"flat", value: "+12.5%" }
  progress = null,       // { value: 45, max: 100, label: "" }
  warning = false,       // 高亮预警（红色脉冲光晕）
  onClick = null,
}) {
  const c = COLOR_MAP[color] || COLOR_MAP.blue;

  // 格式化值
  const formattedValue = () => {
    if (format === "currency") {
      if (Math.abs(value) >= 10000) {
        return `¥${(value / 10000).toFixed(1)}万`;
      }
      return `¥${value.toLocaleString()}`;
    }
    if (format === "percent") return `${value}%`;
    return value.toLocaleString();
  };

  return (
    <div
      className={`glass-card p-5 bg-gradient-to-br ${c.from} ${c.to} border ${c.border}
                  transition-all duration-200 hover:scale-[1.02] hover:shadow-lg
                  ${warning ? "animate-pulse ring-1 ring-red-500/30" : ""}
                  ${onClick ? "cursor-pointer" : ""}`}
      onClick={onClick}
    >
      {/* 顶部：图标 + 趋势 */}
      <div className="flex items-start justify-between mb-3">
        <div className={`w-10 h-10 rounded-lg ${c.icon} flex items-center justify-center`}>
          <Icon size={20} />
        </div>
        {trend && (
          <div className={`inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded-md text-xs font-medium ${
            trend.direction === "up"
              ? "bg-emerald-500/10 text-emerald-400"
              : trend.direction === "down"
              ? "bg-red-500/10 text-red-400"
              : "bg-gray-500/10 text-gray-400"
          }`}>
            {trend.direction === "up" ? <TrendingUp size={11} /> :
             trend.direction === "down" ? <TrendingDown size={11} /> :
             <Minus size={11} />}
            <span>{trend.value}</span>
          </div>
        )}
      </div>

      {/* 标题 */}
      <p className="text-xs text-gray-400 font-medium uppercase tracking-wider mb-1">
        {title}
      </p>

      {/* 数值 */}
      <p className={`text-2xl font-bold tracking-tight ${warning ? "text-red-400" : "text-white"}`}>
        {formattedValue()}
      </p>

      {/* 副标题 */}
      {subtitle && (
        <p className="text-xs text-gray-500 mt-1">{subtitle}</p>
      )}

      {/* 进度条 */}
      {progress && (
        <div className="mt-3">
          <div className="flex justify-between text-xs text-gray-500 mb-1">
            <span>{progress.label || "进度"}</span>
            <span>{Math.round((progress.value / progress.max) * 100)}%</span>
          </div>
          <div className="h-1.5 rounded-full bg-gray-700/50 overflow-hidden">
            <div
              className="h-full rounded-full transition-all duration-700 ease-out"
              style={{
                width: `${Math.min((progress.value / progress.max) * 100, 100)}%`,
                backgroundColor: c.bar,
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
