/** 风险预警横幅 — Bloomberg Terminal 风格警报条
 *
 * 用途: Dashboard 顶部显示实时风险预警
 * 级别: critical（红色）/ warning（黄色）/ info（蓝色）
 * 支持展开/收起详情
 */
import { useState } from "react";
import { AlertTriangle, AlertCircle, Info, X, ChevronDown, ChevronUp } from "lucide-react";

const LEVEL_CONFIG = {
  critical: {
    bg: "rgba(239,68,68,0.1)",
    border: "border-red-500/30",
    text: "text-red-300",
    icon: AlertTriangle,
    iconBg: "bg-red-500/15 text-red-400",
    dot: "bg-red-400",
  },
  warning: {
    bg: "rgba(234,179,8,0.08)",
    border: "border-yellow-500/30",
    text: "text-yellow-300",
    icon: AlertCircle,
    iconBg: "bg-yellow-500/15 text-yellow-400",
    dot: "bg-yellow-400",
  },
  info: {
    bg: "rgba(59,130,246,0.08)",
    border: "border-blue-500/30",
    text: "text-blue-300",
    icon: Info,
    iconBg: "bg-blue-500/15 text-blue-400",
    dot: "bg-blue-400",
  },
};

export default function AlertBanner({
  level = "warning",       // critical | warning | info
  title = "",              // 预警标题
  summary = "",            // 简短摘要
  details = [],            // 详情列表（展开后可见）
  timestamp = "",          // 时间戳
  onDismiss = null,        // 关闭回调
  compact = false,         // 紧凑模式（只显示标题）
}) {
  const [expanded, setExpanded] = useState(false);
  const [dismissed, setDismissed] = useState(false);

  if (dismissed) return null;

  const cfg = LEVEL_CONFIG[level] || LEVEL_CONFIG.info;
  const Icon = cfg.icon;

  return (
    <div
      className={`relative rounded-xl border ${cfg.border} p-4 transition-all duration-300`}
      style={{ background: cfg.bg }}
    >
      {/* 关闭按钮 */}
      {onDismiss && (
        <button
          onClick={() => { setDismissed(true); onDismiss?.(); }}
          className="absolute top-3 right-3 p-1 rounded-md text-gray-500 hover:text-gray-300 hover:bg-gray-700/50 transition-colors"
        >
          <X size={14} />
        </button>
      )}

      <div className="flex items-start gap-3">
        {/* 图标 */}
        <div className={`w-10 h-10 rounded-full ${cfg.iconBg} flex items-center justify-center shrink-0 mt-0.5`}>
          <Icon size={19} />
        </div>

        {/* 内容 */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <h4 className={`text-sm font-semibold ${cfg.text}`}>
              {title}
            </h4>
            {timestamp && (
              <span className="text-xs text-gray-500">{timestamp}</span>
            )}
            {/* 展开按钮 */}
            {details.length > 0 && !compact && (
              <button
                onClick={() => setExpanded(!expanded)}
                className="ml-auto inline-flex items-center gap-1 px-2 py-0.5 text-xs text-gray-400 hover:text-gray-200 transition-colors rounded"
              >
                {expanded ? "收起" : "详情"}
                {expanded ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
              </button>
            )}
          </div>

          {!compact && summary && (
            <p className="text-sm text-gray-300 mt-1.5 leading-relaxed">{summary}</p>
          )}

          {/* 详情列表 */}
          {expanded && details.length > 0 && (
            <ul className="mt-3 space-y-1.5 pl-1">
              {details.map((d, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-gray-400">
                  <span className={`mt-1.5 w-1.5 h-1.5 rounded-full ${cfg.dot} shrink-0`} />
                  <span>{d}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
