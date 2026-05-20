/** Skeleton 加载占位符组件 — 模仿 Stripe/Linear 的微光动画效果 */

/** KPI 卡片骨架 */
export function SkeletonKpi() {
  return (
    <div className="glass-card p-5 animate-pulse">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="h-3 bg-gray-700 rounded w-16 mb-3" />
          <div className="h-7 bg-gray-700 rounded w-24 mb-2" />
          <div className="h-3 bg-gray-700 rounded w-20" />
        </div>
        <div className="w-10 h-10 rounded-lg bg-gray-700" />
      </div>
    </div>
  );
}

/** 图表卡片骨架 */
export function SkeletonChart({ height = 320 }) {
  return (
    <div className="glass-card p-5 animate-pulse">
      <div className="h-4 bg-gray-700 rounded w-28 mb-5" />
      <div
        className="bg-gray-700/50 rounded-lg flex items-center justify-center"
        style={{ height }}
      >
        <div className="flex flex-col items-center gap-2">
          <div className="w-8 h-8 border-2 border-gray-600 border-t-gray-400 rounded-full animate-spin" />
          <span className="text-xs text-gray-500">加载图表数据...</span>
        </div>
      </div>
    </div>
  );
}

/** 表格骨架 */
export function SkeletonTable({ rows = 5 }) {
  return (
    <div className="glass-card p-5 animate-pulse">
      <div className="h-4 bg-gray-700 rounded w-28 mb-4" />
      <div className="space-y-3">
        {/* 表头 */}
        <div className="grid grid-cols-7 gap-4 pb-3 border-b border-gray-800">
          {Array.from({ length: 7 }).map((_, i) => (
            <div key={i} className="h-3 bg-gray-700 rounded" />
          ))}
        </div>
        {/* 数据行 */}
        {Array.from({ length: rows }).map((_, r) => (
          <div key={r} className="grid grid-cols-7 gap-4 py-2">
            {Array.from({ length: 7 }).map((_, c) => (
              <div key={c} className="h-3 bg-gray-700/50 rounded" style={{ width: `${60 + Math.random() * 40}%` }} />
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}

/** 风险预警横幅骨架 */
export function SkeletonAlert() {
  return (
    <div className="animate-pulse rounded-xl p-4 flex items-center gap-4" style={{ background: "rgba(239,68,68,0.08)" }}>
      <div className="w-10 h-10 rounded-full bg-gray-700 shrink-0" />
      <div className="flex-1 space-y-2">
        <div className="h-4 bg-gray-700 rounded w-3/4" />
        <div className="h-3 bg-gray-700 rounded w-1/2" />
      </div>
    </div>
  );
}

export default { SkeletonKpi, SkeletonChart, SkeletonTable, SkeletonAlert };
