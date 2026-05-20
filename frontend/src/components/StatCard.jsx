/** 统计卡片组件 - 用于 Dashboard 概览 */
export default function StatCard({ title, value, icon: Icon, color = "blue", subtitle }) {
  const gradients = {
    blue: "from-blue-500/20 to-blue-600/5 border-blue-500/20",
    green: "from-emerald-500/20 to-emerald-600/5 border-emerald-500/20",
    orange: "from-orange-500/20 to-orange-600/5 border-orange-500/20",
    violet: "from-violet-500/20 to-violet-600/5 border-violet-500/20",
  };

  const iconBg = {
    blue: "bg-blue-500/10 text-blue-400",
    green: "bg-emerald-500/10 text-emerald-400",
    orange: "bg-orange-500/10 text-orange-400",
    violet: "bg-violet-500/10 text-violet-400",
  };

  return (
    <div className={`glass-card p-5 bg-gradient-to-br ${gradients[color]} transition-transform hover:scale-[1.02]`}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs text-gray-400 font-medium uppercase tracking-wider">{title}</p>
          <p className="text-2xl font-bold text-white mt-1 tracking-tight">{value}</p>
          {subtitle && <p className="text-xs text-gray-500 mt-1">{subtitle}</p>}
        </div>
        <div className={`w-10 h-10 rounded-lg ${iconBg} flex items-center justify-center`}>
          <Icon size={20} />
        </div>
      </div>
    </div>
  );
}
