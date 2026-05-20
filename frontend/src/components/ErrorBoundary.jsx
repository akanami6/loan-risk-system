/** 错误边界 — React 组件树异常捕获

当子组件渲染崩溃时显示降级 UI，而非白屏。
用法: <ErrorBoundary><App /></ErrorBoundary>
*/
import { Component } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error("[ErrorBoundary] 组件渲染异常:", error, errorInfo);
  }

  handleReset = () => {
    this.setState({ hasError: false, error: null });
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center" style={{ background: "#0f172a" }}>
          <div className="text-center max-w-md">
            <div className="w-16 h-16 rounded-full bg-red-500/10 flex items-center justify-center mx-auto mb-5">
              <AlertTriangle size={32} className="text-red-400" />
            </div>
            <h2 className="text-lg font-semibold text-white mb-2">页面渲染异常</h2>
            <p className="text-sm text-gray-400 mb-2">
              系统遇到了一个意外错误，请尝试刷新页面。
            </p>
            {this.state.error && (
              <p className="text-xs text-gray-500 mb-6 font-mono bg-gray-800/50 rounded-lg p-3 max-h-24 overflow-auto">
                {this.state.error.message}
              </p>
            )}
            <button
              onClick={this.handleReset}
              className="inline-flex items-center gap-2 px-4 py-2 bg-violet-600 text-white rounded-lg text-sm hover:bg-violet-500 transition-colors"
            >
              <RefreshCw size={14} />
              重试
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
