/** 客户管理页 - 列表 + 搜索筛选 + 新增/编辑/删除 */
import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import { Plus, Search, Filter, ChevronLeft, ChevronRight, Pencil, Trash2 } from "lucide-react";
import { getCustomers, createCustomer, updateCustomer, deleteCustomer } from "../api";
import RiskBadge from "../components/RiskBadge";
import ConfirmDialog from "../components/ConfirmDialog";

const PAGE_SIZE = 10;
const RISK_LEVELS = ["", "A", "B", "C", "D", "E"];

// 空表单数据
const EMPTY_FORM = {
  name: "", age: "", gender: "男", phone: "", id_card: "",
  monthly_income: "", debt_amount: "0", credit_score: "",
  late_payments: "0", job_stability: "3", employment_type: "民营企业",
};

export default function Customers() {
  const [customers, setCustomers] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [riskFilter, setRiskFilter] = useState("");
  const [loading, setLoading] = useState(true);

  // 弹窗状态
  const [showModal, setShowModal] = useState(false);
  const [editingId, setEditingId] = useState(null);  // null=新增, 有值=编辑
  const [form, setForm] = useState(EMPTY_FORM);
  const [formError, setFormError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  // 确认删除弹窗
  const [confirmDelete, setConfirmDelete] = useState(null);  // { id, name }

  // ==================== 加载客户列表 ====================
  const loadCustomers = () => {
    setLoading(true);
    getCustomers({ page, per_page: PAGE_SIZE, search, risk_level: riskFilter })
      .then((res) => {
        setCustomers(res.data.customers);
        setTotal(res.data.total);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => { loadCustomers(); }, [page, riskFilter]);

  // ==================== 搜索防抖 ====================
  useEffect(() => {
    const timer = setTimeout(() => { setPage(1); loadCustomers(); }, 400);
    return () => clearTimeout(timer);
  }, [search]);

  // ==================== 打开新增/编辑弹窗 ====================
  const openCreate = () => {
    setEditingId(null);
    setForm(EMPTY_FORM);
    setFormError("");
    setShowModal(true);
  };

  const openEdit = (c) => {
    setEditingId(c.id);
    setForm({
      name: c.name, age: c.age, gender: c.gender, phone: c.phone, id_card: c.id_card || "",
      monthly_income: c.monthly_income, debt_amount: c.debt_amount, credit_score: c.credit_score,
      late_payments: c.late_payments, job_stability: c.job_stability, employment_type: c.employment_type || "",
    });
    setFormError("");
    setShowModal(true);
  };

  // ==================== 提交表单 ====================
  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormError("");

    // 基础验证
    if (!form.name || !form.age || !form.monthly_income || !form.credit_score) {
      setFormError("请填写必填字段：姓名、年龄、月收入、信用分");
      return;
    }

    const payload = {
      ...form,
      age: parseInt(form.age),
      monthly_income: parseFloat(form.monthly_income),
      debt_amount: parseFloat(form.debt_amount) || 0,
      credit_score: parseInt(form.credit_score),
      late_payments: parseInt(form.late_payments) || 0,
      job_stability: parseInt(form.job_stability),
    };

    setSubmitting(true);
    try {
      if (editingId) {
        await updateCustomer(editingId, payload);
        toast.success("客户信息已更新");
      } else {
        await createCustomer(payload);
        toast.success("客户创建成功");
      }
      setShowModal(false);
      loadCustomers();
    } catch (err) {
      setFormError(err.response?.data?.error || "操作失败");
      toast.error(err.response?.data?.error || "操作失败");
    } finally {
      setSubmitting(false);
    }
  };

  // ==================== 删除客户 ====================
  const handleDeleteClick = (id, name) => {
    setConfirmDelete({ id, name });
  };

  const handleDeleteConfirm = async () => {
    if (!confirmDelete) return;
    try {
      await deleteCustomer(confirmDelete.id);
      toast.success(`客户「${confirmDelete.name}」已删除`);
      loadCustomers();
    } catch {
      toast.error("删除失败，请重试");
    }
  };

  // ==================== 分页计算 ====================
  const totalPages = Math.ceil(total / PAGE_SIZE);

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">客户管理</h2>
          <p className="text-sm text-gray-400 mt-1">共 {total} 位客户</p>
        </div>
        <button
          onClick={openCreate}
          className="inline-flex items-center gap-1.5 px-4 py-2 bg-primary-600 hover:bg-primary-500 text-white text-sm font-medium rounded-lg transition-colors shadow-sm shadow-primary-500/25"
        >
          <Plus size={16} />
          新增客户
        </button>
      </div>

      {/* 筛选栏 */}
      <div className="flex gap-3 flex-wrap">
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="搜索姓名或手机号..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9 pr-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200
                       placeholder-gray-500 focus:outline-none focus:border-primary-500 w-64"
          />
        </div>
        <div className="relative">
          <Filter size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500 pointer-events-none" />
          <select
            value={riskFilter}
            onChange={(e) => { setRiskFilter(e.target.value); setPage(1); }}
            className="pl-9 pr-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none appearance-none cursor-pointer"
          >
            <option value="">全部等级</option>
            <option value="A">A级 · 低风险</option>
            <option value="B">B级 · 较低风险</option>
            <option value="C">C级 · 中等风险</option>
            <option value="D">D级 · 较高风险</option>
            <option value="E">E级 · 高风险</option>
          </select>
        </div>
      </div>

      {/* 客户表格 */}
      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          {loading ? (
            <div className="flex items-center justify-center h-48">
              <div className="animate-spin rounded-full h-8 w-8 border-2 border-primary-500 border-t-transparent" />
            </div>
          ) : customers.length === 0 ? (
            <div className="text-center py-16 text-gray-500">
              <p className="text-lg mb-2">暂无客户数据</p>
              <p className="text-sm">点击"新增客户"添加第一条记录</p>
            </div>
          ) : (
            <table className="dark-table">
              <thead>
                <tr>
                  <th>姓名</th>
                  <th>年龄</th>
                  <th>月收入</th>
                  <th>负债</th>
                  <th>信用分</th>
                  <th>逾期</th>
                  <th>风险评分</th>
                  <th>风险等级</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                {customers.map((c) => (
                  <tr key={c.id}>
                    <td>
                      <Link to={`/customers/${c.id}`} className="font-medium text-white hover:text-primary-400 transition-colors">
                        {c.name}
                      </Link>
                    </td>
                    <td>{c.age}</td>
                    <td>{c.monthly_income?.toLocaleString()}元</td>
                    <td>{c.debt_amount?.toLocaleString()}元</td>
                    <td>{c.credit_score}</td>
                    <td>{c.late_payments}次</td>
                    <td className="font-mono font-medium">{c.risk_score}</td>
                    <td><RiskBadge level={c.risk_level} size="sm" /></td>
                    <td>
                      <div className="flex gap-1">
                        <button onClick={() => openEdit(c)} className="p-1.5 rounded-md text-gray-400 hover:text-primary-400 hover:bg-gray-800 transition-colors" title="编辑">
                          <Pencil size={14} />
                        </button>
                        <button onClick={() => handleDeleteClick(c.id, c.name)} className="p-1.5 rounded-md text-gray-400 hover:text-red-400 hover:bg-gray-800 transition-colors" title="删除">
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* 分页 */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-gray-800">
            <span className="text-xs text-gray-500">第 {page} / {totalPages} 页，共 {total} 条</span>
            <div className="flex items-center gap-1">
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page === 1}
                className="p-1.5 rounded-md text-gray-400 hover:text-gray-200 hover:bg-gray-800 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
              >
                <ChevronLeft size={14} />
              </button>
              {Array.from({ length: totalPages }, (_, i) => i + 1)
                .filter(p => p === 1 || p === totalPages || Math.abs(p - page) <= 1)
                .reduce((acc, p, i, arr) => {
                  if (i > 0 && p - arr[i - 1] > 1) acc.push("...");
                  acc.push(p);
                  return acc;
                }, [])
                .map((p, i) =>
                  p === "..." ? (
                    <span key={`dots-${i}`} className="px-1 text-gray-600 text-xs">...</span>
                  ) : (
                    <button
                      key={p}
                      onClick={() => setPage(p)}
                      className={`px-3 py-1 text-xs rounded-md transition-colors font-medium ${
                        p === page
                          ? "bg-primary-600 text-white shadow-sm shadow-primary-500/25"
                          : "text-gray-400 hover:text-gray-200 hover:bg-gray-800"
                      }`}
                    >
                      {p}
                    </button>
                  )
                )}
              <button
                onClick={() => setPage(Math.min(totalPages, page + 1))}
                disabled={page === totalPages}
                className="p-1.5 rounded-md text-gray-400 hover:text-gray-200 hover:bg-gray-800 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
              >
                <ChevronRight size={14} />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* ==================== 确认删除弹窗 ==================== */}
      <ConfirmDialog
        open={!!confirmDelete}
        onClose={() => setConfirmDelete(null)}
        onConfirm={handleDeleteConfirm}
        title="删除客户"
        message={`确认删除客户「${confirmDelete?.name}」？此操作不可撤销，风控记录将一并删除。`}
        confirmText="确认删除"
      />

      {/* ==================== 新增/编辑弹窗 ==================== */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-start justify-center pt-20 px-4 bg-black/60 backdrop-blur-sm">
          <div className="glass-card w-full max-w-lg p-6 max-h-[80vh] overflow-y-auto">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-bold text-white">
                {editingId ? "编辑客户" : "新增客户"}
              </h3>
              <button onClick={() => setShowModal(false)} className="text-gray-400 hover:text-white text-xl">&times;</button>
            </div>

            {formError && (
              <div className="p-3 mb-4 bg-red-500/10 border border-red-500/20 rounded-lg text-sm text-red-400">{formError}</div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {/* 基本信息 */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs text-gray-400 mb-1">姓名 *</label>
                  <input type="text" value={form.name} onChange={(e) => setForm({...form, name: e.target.value})}
                         className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none focus:border-primary-500" />
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">年龄 *</label>
                  <input type="number" value={form.age} onChange={(e) => setForm({...form, age: e.target.value})}
                         className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none focus:border-primary-500" />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs text-gray-400 mb-1">性别</label>
                  <select value={form.gender} onChange={(e) => setForm({...form, gender: e.target.value})}
                          className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none">
                    <option value="男">男</option>
                    <option value="女">女</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">手机号</label>
                  <input type="text" value={form.phone} onChange={(e) => setForm({...form, phone: e.target.value})}
                         className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none focus:border-primary-500" />
                </div>
              </div>

              {/* 财务信息 */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs text-gray-400 mb-1">月收入(元) *</label>
                  <input type="number" value={form.monthly_income} onChange={(e) => setForm({...form, monthly_income: e.target.value})}
                         className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none focus:border-primary-500" />
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">总负债(元)</label>
                  <input type="number" value={form.debt_amount} onChange={(e) => setForm({...form, debt_amount: e.target.value})}
                         className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none focus:border-primary-500" />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs text-gray-400 mb-1">信用分 *</label>
                  <input type="number" value={form.credit_score} onChange={(e) => setForm({...form, credit_score: e.target.value})}
                         min="350" max="950"
                         className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none focus:border-primary-500" />
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">逾期次数</label>
                  <input type="number" value={form.late_payments} onChange={(e) => setForm({...form, late_payments: e.target.value})}
                         min="0"
                         className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none focus:border-primary-500" />
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">工作稳定性</label>
                  <select value={form.job_stability} onChange={(e) => setForm({...form, job_stability: e.target.value})}
                          className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none">
                    {[1,2,3,4,5].map((n) => <option key={n} value={n}>{n} 级</option>)}
                  </select>
                </div>
              </div>

              <div>
                <label className="block text-xs text-gray-400 mb-1">就业类型</label>
                <select value={form.employment_type} onChange={(e) => setForm({...form, employment_type: e.target.value})}
                        className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:outline-none">
                  {["公务员/事业单位", "国企", "上市公司", "民营企业", "自由职业", "个体经营"].map((t) => (
                    <option key={t} value={t}>{t}</option>
                  ))}
                </select>
              </div>

              {/* 按钮 */}
              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowModal(false)}
                        className="flex-1 px-4 py-2 border border-gray-700 text-gray-400 text-sm rounded-lg hover:text-gray-200 transition-colors">
                  取消
                </button>
                <button type="submit" disabled={submitting}
                        className="flex-1 px-4 py-2 bg-primary-600 hover:bg-primary-500 text-white text-sm font-medium rounded-lg transition-colors disabled:opacity-50">
                  {submitting ? "提交中..." : editingId ? "保存修改" : "创建客户"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
