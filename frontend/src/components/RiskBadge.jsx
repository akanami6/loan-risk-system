/** 风险等级徽章组件 */
const LEVEL_STYLES = {
  A: "bg-emerald-500/15 text-emerald-400 border-emerald-500/30",
  B: "bg-blue-500/15 text-blue-400 border-blue-500/30",
  C: "bg-yellow-500/15 text-yellow-400 border-yellow-500/30",
  D: "bg-orange-500/15 text-orange-400 border-orange-500/30",
  E: "bg-red-500/15 text-red-400 border-red-500/30",
};

const LEVEL_LABELS = {
  A: "低风险",
  B: "较低风险",
  C: "中等风险",
  D: "较高风险",
  E: "高风险",
};

export default function RiskBadge({ level, size = "md" }) {
  const style = LEVEL_STYLES[level] || LEVEL_STYLES.C;
  const label = LEVEL_LABELS[level] || "未知";
  const sizeClass = size === "sm" ? "px-2 py-0.5 text-xs" : "px-3 py-1 text-sm";

  return (
    <span className={`inline-flex items-center gap-1 font-medium rounded-full border ${sizeClass} ${style}`}>
      <span className="w-1.5 h-1.5 rounded-full bg-current" />
      {level}级 · {label}
    </span>
  );
}
