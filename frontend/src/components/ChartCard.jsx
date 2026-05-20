/** 图表卡片容器 */
export default function ChartCard({ title, children, className = "" }) {
  return (
    <div className={`glass-card p-5 ${className}`}>
      {title && (
        <h3 className="text-sm font-semibold text-gray-300 mb-4">{title}</h3>
      )}
      {children}
    </div>
  );
}
