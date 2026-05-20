# RiskGuard — 贷款风控评分管理系统

基于 Flask + React 的全栈贷款风控评分管理系统，实现客户管理、风控评分、风险等级分类、数据仪表盘和 AI 智能分析等核心功能。

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | React 18 + Vite 5 + Tailwind CSS 3 | SPA 单页应用，深色主题 |
| 图表 | ECharts 5 + echarts-for-react | 仪表盘、雷达图、散点图等 |
| 图标 | lucide-react | 专业 SVG 图标 |
| 后端 | Python Flask 3 | RESTful API |
| 数据库 | SQLite + Flask-SQLAlchemy | 轻量级关系型数据库 |
| 认证 | PyJWT (JWT Token) | 无状态 Token 认证 |
| AI | 规则引擎 + Claude API（可选） | 智能风控分析报告 |

## 功能特性

- **用户认证** — 登录/注册，JWT Token 鉴权，角色管理
- **客户管理** — 客户信息 CRUD，搜索筛选，分页
- **风控评分引擎** — 加权评分卡模型（6 维度 × 5 级评分），输出 0–1000 风控分
- **风险等级分类** — A/B/C/D/E 五级风险等级，可视化风险徽章
- **数据仪表盘** — 统计概览卡片、风险等级分布饼图、月度趋势柱状图
- **风控分析详情** — 评分仪表盘、六维特征雷达图、AI 智能分析报告
- **数据统计** — 年龄/收入分布图、逾期 vs 评分散点图、JSON 数据导出
- **深色/浅色主题** — 一键切换，玻璃态卡片设计
- **响应式布局** — 可折叠侧边栏，适配桌面/平板

## 风控评分模型

采用**加权评分卡模型**，根据 6 个特征维度计算综合风险评分：

| 特征维度 | 权重 | 满分 | 评分逻辑 |
|----------|------|------|----------|
| 年龄 | 15% | 150 | 25–45 岁黄金年龄段满分 |
| 月收入 | 25% | 250 | 收入越高分数越高 |
| 负债收入比 | 25% | 250 | DTI ≤ 30% 满分 |
| 信用分 | 20% | 200 | 央行信用分映射 |
| 逾期次数 | 10% | 100 | 0 次逾期满分 |
| 工作稳定性 | 5% | 50 | 1–5 级线性评分 |

**风险等级**: A(≥850) → B(≥700) → C(≥550) → D(≥400) → E(<400)

## 项目结构

```
loan-risk-system/
├── backend/
│   ├── app.py              # Flask 应用工厂 + 业务路由
│   ├── auth.py             # JWT 认证蓝图（登录/注册/Token验证）
│   ├── config.py           # 应用配置（密钥/数据库路径）
│   ├── models.py           # SQLAlchemy 模型（User/Customer）
│   ├── risk_engine.py      # 加权评分卡风控引擎
│   ├── ai_analysis.py      # AI 智能分析报告生成
│   ├── seed_data.py        # 假数据生成器（50条客户数据）
│   ├── run.py              # 开发服务器启动入口
│   ├── requirements.txt    # Python 依赖
│   └── loan_risk.db        # SQLite 数据库文件
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # 路由配置 + Toast 容器
│   │   ├── main.jsx        # 应用入口
│   │   ├── index.css       # 全局样式 + TailwindCSS
│   │   ├── api/index.js    # Axios 封装（拦截器/Token注入）
│   │   ├── context/AuthContext.jsx  # 认证状态管理
│   │   ├── components/     # 可复用组件
│   │   │   ├── Layout.jsx          # 整体布局（侧边栏+顶栏+内容）
│   │   │   ├── Sidebar.jsx         # 侧边导航栏
│   │   │   ├── Header.jsx          # 顶栏（搜索+用户+主题）
│   │   │   ├── StatCard.jsx        # 统计卡片
│   │   │   ├── ChartCard.jsx       # 图表容器
│   │   │   ├── RiskBadge.jsx       # 风险等级徽章
│   │   │   ├── ConfirmDialog.jsx   # 确认弹窗
│   │   │   └── ProtectedRoute.jsx  # 路由守卫
│   │   └── pages/          # 页面组件
│   │       ├── Login.jsx           # 登录/注册页
│   │       ├── Dashboard.jsx       # 仪表盘首页
│   │       ├── Customers.jsx       # 客户管理页
│   │       ├── RiskAnalysis.jsx    # 风控分析详情页
│   │       └── Statistics.jsx      # 数据统计页
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
├── .gitignore
└── README.md
```

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 18+
- npm 8+

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd loan-risk-system
```

### 2. 启动后端

```bash
cd backend

# 创建虚拟环境（推荐）
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# 安装依赖
pip install -r requirements.txt

# 初始化数据库并生成假数据
python seed_data.py

# 启动 Flask 开发服务器
python run.py
```

后端运行在 http://localhost:5000

### 3. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动 Vite 开发服务器
npm run dev
```

前端运行在 http://localhost:5173

### 4. 登录系统

| 账号 | 密码 | 角色 |
|------|------|------|
| `admin` | `admin123` | 系统管理员 |
| `analyst` | `analyst123` | 风控分析师 |

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/register` | 用户注册 |
| POST | `/api/auth/login` | 用户登录 |
| GET | `/api/auth/me` | 获取当前用户 |
| GET | `/api/customers` | 客户列表（搜索/筛选/分页） |
| GET | `/api/customers/:id` | 客户详情（含 AI 分析） |
| POST | `/api/customers` | 新增客户（自动评分） |
| PUT | `/api/customers/:id` | 更新客户（重新评分） |
| DELETE | `/api/customers/:id` | 删除客户 |
| GET | `/api/statistics/overview` | 仪表盘概览数据 |
| GET | `/api/statistics/charts` | 图表数据 |
| GET | `/api/statistics/export` | 导出客户数据 JSON |

## AI 风控分析

系统内置两种 AI 分析模式：

1. **规则引擎（默认）** — 基于特征贡献度的模拟 AI 分析，无需外部依赖
2. **Claude API（可选）** — 接入真实大语言模型，生成更智能的分析报告

使用 Claude API 需设置环境变量 `ANTHROPIC_API_KEY`。

## 部署上线

### 前端构建

```bash
cd frontend
npm run build
# 产出 dist/ 目录，部署至 Nginx / Vercel / Netlify 等
```

### 后端部署

```bash
cd backend
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:create_app()
# 配合 Nginx 反向代理，或部署至云服务器
```

## License

MIT — 仅供学习与展示使用。
