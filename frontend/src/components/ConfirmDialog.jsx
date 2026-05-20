/** 通用确认弹窗组件 - 用于删除等危险操作确认 */
import { AlertTriangle, X } from "lucide-react";

export default function ConfirmDialog({ open, onClose, onConfirm, title, message, confirmText = "确认", danger = true }) {
  if (!open) return null;

  return (
    <div className="fixed inset-0 z-[60] flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div className="glass-card w-full max-w-sm p-6 animate-in">
        <div className="flex items-start gap-4">
          {danger && (
            <div className="w-10 h-10 rounded-full bg-red-500/10 flex items-center justify-center shrink-0">
              <AlertTriangle size={20} className="text-red-400" />
            </div>
          )}
          <div className="flex-1 min-w-0">
            <button
              onClick={onClose}
              className="absolute top-4 right-4 text-gray-500 hover:text-gray-300 transition-colors"
            >
              <X size={16} />
            </button>
            <h3 className="text-base font-semibold text-white mb-1">{title || "确认操作"}</h3>
            <p className="text-sm text-gray-400 leading-relaxed">{message}</p>
          </div>
        </div>

        <div className="flex gap-3 mt-6">
          <button
            onClick={onClose}
            className="flex-1 px-4 py-2 border border-gray-700 text-gray-400 text-sm rounded-lg hover:text-gray-200 hover:bg-gray-800 transition-colors"
          >
            取消
          </button>
          <button
            onClick={() => { onConfirm(); onClose(); }}
            className={`flex-1 px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
              danger
                ? "bg-red-600 hover:bg-red-500 text-white"
                : "bg-primary-600 hover:bg-primary-500 text-white"
            }`}
          >
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  );
}
