<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React">
  <img src="https://img.shields.io/badge/ECharts-5.5-AA344D?style=for-the-badge&logo=apacheecharts&logoColor=white" alt="ECharts">
  <img src="https://img.shields.io/badge/SQLAlchemy-ORM-red?style=for-the-badge" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
  <br>
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License">
  <img src="https://img.shields.io/badge/version-2.2.0-brightgreen.svg" alt="Version">
  <img src="https://img.shields.io/badge/AI-Agent%20Tool%20Loop-blueviolet.svg" alt="Agent">
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome">
  <img src="https://img.shields.io/badge/AI-LLM%20Powered-violet.svg" alt="AI Powered">
</p>

<h1 align="center">
  🛡️ RiskGuard
  <br>
  <sub>贷款风控评分管理系统</sub>
</h1>

<p align="center">
  <strong>Loan Risk Scoring & Management System</strong>
  <br>
  <em>全栈 • AI 驱动 • 金融科技 SaaS</em>
</p>

<p align="center">
  <a href="#-features-核心功能">Features</a> •
  <a href="#-architecture-系统架构">Architecture</a> •
  <a href="#-quick-start-快速开始">Quick Start</a> •
  <a href="#-ai-engine-ai-风控引擎">AI Engine</a> •
  <a href="#-dashboard-仪表盘">Dashboard</a> •
  <a href="#-api-docs-api-文档">API</a> •
  <a href="#-deployment-部署">Deploy</a>
</p>

---

## 📖 Introduction 项目介绍

**RiskGuard** 是一套面向消费金融场景的**全栈贷款风控评分管理系统**。系统实现了从客户信息采集、加权评分卡风控评分、五级风险分类，到 LLM 大模型驱动的 AI 风控报告生成、FinTech 风格数据仪表盘的完整业务闭环。

项目采用**企业级三层架构**（API → Service → Repository），前后端分离，支持 Docker 一键部署。适合作为：

- 🎓 **校招简历项目** — 展示全栈能力 + 架构设计 + AI 集成
- 🏦 **金融科技原型** — 消费金融风控系统 POC
- 📚 **教学案例** — 评分卡模型 + LLM Prompt Engineering

> **RiskGuard** is a full-stack loan risk scoring and management system built for consumer finance scenarios. It features a weighted scorecard engine, LLM-powered AI risk reports, and a Bloomberg-style FinTech dashboard.

---

## ✨ Features 项目亮点

<table>
  <tr>
    <td width="50%">
      <h4>🎯 加权评分卡引擎</h4>
      <p>6 维特征（年龄/收入/负债/信用分/逾期/工作稳定性）× 科学权重分配，输出 0-1000 分 + A~E 五级风险分类。完整复现银行零售信贷评分卡逻辑。</p>
    </td>
    <td width="50%">
      <h4>🤖 AI Agent 风控引擎 <sup>NEW v2.2</sup></h4>
      <p><strong>4 工具 Agent Tool Loop：</strong>查客户画像 → 跑评分卡 → 查逾期历史 → 生成报告。多轮对话 + 推理链审计 + 50 条 Eval 评测集。单次调用 vs Agent 双模式，幻觉率 <strong>0.08→0</strong>，决策准确率 <strong>94%→100%</strong>。</p>
    </td>
  </tr>
  <tr>
    <td>
      <h4>📊 FinTech 仪表盘</h4>
      <p>8 KPI 卡片 + 实时预警横幅 + 风险热力图 + 信用分布直方图 + 月度趋势 + 资产组合健康度。Bloomberg/Stripe 深色主题，60s 自动刷新。</p>
    </td>
    <td>
      <h4>🏗️ 企业级架构</h4>
      <p>Flask 应用工厂 + Blueprint 路由分层 + Service/Repository 模式 + JWT 鉴权 + Flask-Limiter 限流 + 统一响应格式 + JSON 结构化日志。</p>
    </td>
  </tr>
  <tr>
    <td>
      <h4>🔒 安全合规</h4>
      <p>API Key 后端代理（前端不可见）· JWT + IP 限流双重保护 · SQLAlchemy 参数化防注入 · 全局异常处理不泄露内部错误 · 输入白名单校验。</p>
    </td>
    <td>
      <h4>🐳 一键部署</h4>
      <p>Docker Compose 编排 · 多阶段构建 · Nginx 反向代理 + Gzip · 健康检查 · 环境变量管理 · .env 配置即用。</p>
    </td>
  </tr>
</table>

---

## 🛠️ Tech Stack 技术栈

| 层级 | 技术 | 说明 |
|:---|:---|:---|
| **Frontend** | React 18 · TailwindCSS 3 · ECharts 5 · React Router 6 · Axios · Lucide Icons | SPA 单页应用，深色主题 |
| **Backend** | Python 3.11 · Flask 3.1 · SQLAlchemy · Flask-Limiter · PyJWT · tiktoken | 三层架构，RESTful API |
| **AI / LLM** | OpenAI SDK · Anthropic SDK · DeepSeek · OpenRouter | 多提供商 + Agent Tool Loop + Eval |
| **Database** | SQLite (Dev) · PostgreSQL (Prod-ready) · Flask-Migrate | ORM + 迁移管理 |
| **DevOps** | Docker · Docker Compose · Nginx · Gzip | 一键编排部署 |

---

## 🏗️ Architecture 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React 18)                       │
│  ┌──────────┐ ┌──────────┐ ┌───────────┐ ┌──────────────────┐  │
│  │Dashboard │ │Customers │ │Statistics │ │  RiskAnalysis    │  │
│  │ 仪表盘   │ │ 客户管理 │ │ 数据统计  │ │  AI 风控详情     │  │
│  └────┬─────┘ └────┬─────┘ └─────┬─────┘ └────────┬─────────┘  │
│       └─────────────┴─────────────┴───────────────┘             │
│                         │ Axios + JWT                           │
└─────────────────────────┼───────────────────────────────────────┘
                          │  /api/*
┌─────────────────────────┼───────────────────────────────────────┐
│                    BACKEND (Flask 3.1)                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                   API Layer (Blueprint)                   │   │
│  │  /auth  /customers  /customers/:id/ai-analysis  /stats   │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │                  Service Layer (业务逻辑)                 │   │
│  │  RiskEngine  │  AIService (LLM)  │  StatisticsService     │   │
│  │  ┌──────────────────────────────────────────────────┐    │   │
│  │  │          Agent Module (NEW v2.2)                 │    │   │
│  │  │  AgentOrchestrator  │  4 Tools  │  50-Case Eval  │    │   │
│  │  └──────────────────────────────────────────────────┘    │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │               Repository Layer (数据访问)                 │   │
│  │         CustomerRepository  │  UserRepository             │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │                  Model Layer (ORM)                       │   │
│  │            Customer  │  User (SQLAlchemy)                │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Middleware: JWT Auth │ Flask-Limiter │ CORS │ Logger     │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────┬───────────────────────────────────────┘
                          │
    ┌─────────────────────┼─────────────────────┐
    │                     │                     │
    ▼                     ▼                     ▼
┌──────────┐    ┌──────────────┐    ┌────────────────┐
│ SQLite / │    │  DeepSeek    │    │  OpenRouter /  │
│PostgreSQL│    │  API (LLM)  │    │  Claude API    │
└──────────┘    └──────────────┘    └────────────────┘
```

### Backend Layered Architecture 后端分层设计

```
backend/app/
├── api/               # 路由层 — 参数校验 + 权限 + 限流
│   ├── auth.py        #   POST /api/auth/login, /register
│   ├── customers.py   #   CRUD /api/customers
│   ├── ai_analysis.py #   POST /api/customers/:id/ai-analysis
│   └── statistics.py  #   GET  /api/statistics/*
├── services/          # 业务层 — 核心逻辑
│   ├── risk_engine.py        # 加权评分卡（6维特征）
│   ├── ai_service.py         # LLM 多提供商 + Token 管理
│   └── statistics_service.py # 统计计算（热力图/趋势/组合）
├── repository/        # 数据层 — 数据库访问抽象
│   ├── customer_repo.py
│   └── user_repo.py
├── models/            # 实体层 — ORM 定义
│   ├── customer.py
│   └── user.py
├── middleware/        # 横切关注点
│   └── auth.py        # JWT 装饰器
└── utils/             # 工具模块
    ├── response.py    # 统一 JSON 响应
    ├── errors.py      # 自定义异常
    ├── logger.py      # 结构化日志
    └── validators.py  # 参数校验
```

---

## 🚀 Quick Start 快速开始

### Prerequisites 环境要求

- **Python** ≥ 3.10
- **Node.js** ≥ 18
- **Docker** (可选)

### Local Development 本地运行

```bash
# ===== 1. 克隆项目 =====
git clone https://github.com/your-username/riskguard.git
cd riskguard

# ===== 2. 后端启动 =====
cd backend
cp .env.example .env
# 编辑 .env，填入 AI API Key（至少填一个）
# DEEPSEEK_API_KEY=sk-your-key-here

pip install -r requirements.txt
python scripts/seed_data.py    # 生成 50 条假数据
python run.py                  # 启动 http://localhost:5000

# ===== 3. 前端启动 =====
cd ../frontend
npm install
npm run dev                    # 启动 http://localhost:5173
```

**登录**: `admin` / `admin123`

### Docker Deployment 容器部署

```bash
# 配置环境变量
cp backend/.env.example backend/.env
# 编辑 backend/.env

# 一键启动
docker compose up -d

# 初始化数据
docker compose exec backend python scripts/seed_data.py

# 访问 http://localhost
```

---

## 🤖 AI Engine AI 风控引擎

### v2.2 Agent 模式（NEW）

RiskGuard v2.2 将 AI 模块从**单次 LLM 调用**升级为**多轮 Agent Tool Loop**架构：

```
用户请求: "分析客户 #42"
         │
         ▼
┌─────────────────────────────────────────────┐
│         AgentOrchestrator (Tool Loop)         │
│                                               │
│  Turn 1: LLM → get_customer_profile(42)      │
│           ← {name:"张明远", income:50000...}  │
│                                               │
│  Turn 2: LLM → run_risk_scorecard(...)       │
│           ← {risk_score:810, level:"B"...}   │
│                                               │
│  Turn 3: LLM → query_overdue_history(42)     │
│           ← {late_payments:0, severity:...}  │
│                                               │
│  Turn 4: LLM → generate_risk_report({...})   │
│           ← 结构化风控报告 + 推理链            │
│                                               │
│  安全: max_turns=10 | JSON修复 | 规则降级    │
└─────────────────────────────────────────────┘
```

### 双模式对比

| 特性 | `?mode=single` | `?mode=agent` |
|------|:---:|:---:|
| 调用方式 | 单次 prompt → JSON | 多轮 Tool Loop |
| 幻觉防护 | 靠 prompt 约束 | **工具数据强制溯源** |
| 推理链 | ❌ | ✅ 5步可审计 |
| 工具可见性 | ❌ | ✅ 4工具调用日志 |
| 决策准确率 (50条) | 94.0% | **100.0%** |
| 幻觉率 | 0.08/条 | **0.00/条** |
| 延迟 | ~3.7s | ~26s |

### Eval 评测体系

```bash
# 运行 50 条人工标注用例的对比评测
cd backend
python tests/run_eval.py --output tests/report.json

# 仅规则引擎基准（不需要 API Key）
python tests/run_eval.py --baseline-only
```

评测集覆盖 A~E 五级风险分类、6 维特征边界值、极端 DTI、零收入等场景。每条用例含期望等级、决策、关键风险因素、禁用词列表。详见 `tests/eval_cases.json`。

### LLM 提供商对比

| 提供商 | 推荐模型 | 成本（约） | 延迟 | 推荐场景 |
|--------|---------|-----------|------|---------|
| **DeepSeek** | `deepseek-chat` (V3) | ¥1/百万token | <2s | ✅ 国内首选 |
| **OpenRouter** | `qwen-2.5-7b-instruct` | ≈$0.0001/次 | <3s | 海外 / 免费额度 |
| **Claude** | `claude-haiku-4-5` | $0.80/百万token | <3s | 最高质量 |

### 银行级 Prompt 设计

系统 prompt 模拟 **持牌消费金融公司风控审批官**（12年经验），输出风格：

- ✅ 数据驱动，客观冷静
- ✅ 第三人称，面向信贷审批人员
- ✅ 金融风控术语（DTI / PD / LGD / FICO）
- ✅ 结构化 JSON，严格 schema 约束
- ❌ 无寒暄语，无 AI 助手语气
- ❌ 不编造未知信息

### 输出示例

```json
{
  "risk_summary": "申请人处于职业黄金期，收入水平高且稳定，DTI 11.9%处健康区间，信用记录优秀无逾期，综合还款能力与意愿均强。",
  "risk_level": "A",
  "risk_score": 920,
  "key_risk_factors": [],
  "credit_strengths": [
    {"factor": "收入偿付能力充足", "detail": "月收入35000元，DTI仅11.9%，偿债压力极小"},
    {"factor": "信用历史优秀", "detail": "央行信用分780，历史零逾期，还款意愿强"}
  ],
  "loan_recommendation": {
    "decision": "建议放款",
    "max_amount": 300000,
    "suggested_rate": "5.5%-8.5%",
    "conditions": ["常规征信查询", "核实工资流水近6个月"]
  },
  "risk_mitigation": ["贷后按季跟踪还款表现", "设置额度使用率预警线70%"]
}
```

### 安全与成本控制

| 机制 | 说明 |
|------|------|
| **API Key 代理** | Key 仅存 `.env` → 后端内存，前端完全不可见 |
| **Token 预算** | tiktoken 精确计数，超限自动压缩 prompt |
| **成本分层** | Tier 1/2/3 控制输出长度（400/600/900 token） |
| **重试 + 退避** | 指数退避（1s→2s），最多 2 次重试 |
| **内存缓存** | 相同输入 1h 内不重复调用 API |
| **自动降级** | LLM 不可用时回退规则引擎，不影响业务 |

---

## 📊 Dashboard 仪表盘

```
┌───────────────────────────────────────────────────────────┐
│  🛡️ 风控仪表盘  RiskGuard 实时风险监控  [自动刷新·60s]  │
├───────────────────────────────────────────────────────────┤
│  ⚠️ 坏账率预警 — 当前 44% (展开详情)                      │
│  ⚠️ 逾期率过高 — 50%                                      │
├──────────┬──────────┬──────────┬──────────────────────────┤
│ 客户总数  │ 平均评分  │ 通过率    │ 坏账率(红色预警)         │
│   50 ↑   │  590.6   │  24%     │  44% ▲偏高               │
├──────────┼──────────┼──────────┼──────────────────────────┤
│ 逾期率    │ 今日新增  │ 总授信敞口│ 平均信用分               │
│  50% ⚠  │    0     │  ¥398万  │  658  ████████░░ 69%     │
├──────────┴──────────┼──────────┴──────────────────────────┤
│  🥧 风险等级环形图   │  📊 信用分直方图（红→绿渐变）       │
├─────────────────────┼─────────────────────────────────────┤
│  📈 月度风险趋势(12月)│  🔥 风险热力图(年龄×收入)           │
├─────────────────────┴─────────────────────────────────────┤
│  ⚠️ 高风险客户预警（10人，DTI/信用分/逾期标红）            │
│  📋 最近客户  ·  资产组合健康度（5等级占比 + 集中度风险）   │
└───────────────────────────────────────────────────────────┘
```

### 可视化组件

- **8 张 KPI 卡片** — Stripe 风格渐变 + 趋势指示 + 进度条 + 预警脉冲
- **3 级预警横幅** — 🔴 Critical / 🟡 Warning / 🔵 Info，可展开详情
- **4 种图表** — 环形图 / 直方图 / 折线柱状混合 / 热力图
- **骨架屏加载** — KPI / 图表 / 表格 / 预警 4 种占位
- **60s 自动刷新** — 开关可控

---

## 📡 API Docs API 文档

> Base URL: `http://localhost:5000/api`

### Authentication 认证

| Method | Endpoint | Description |
|:---|:---|:---|
| `POST` | `/auth/register` | 注册 `{username, password}` |
| `POST` | `/auth/login` | 登录 → 返回 JWT Token |
| `GET` | `/auth/me` | 当前用户信息 |

### Customers 客户管理

| Method | Endpoint | Auth | Description |
|:---|:---|:---|:---|
| `GET` | `/customers?page=&search=&risk_level=` | Bearer | 分页列表 |
| `GET` | `/customers/:id` | Bearer | 客户详情 + AI 报告 |
| `POST` | `/customers` | Bearer | 新增客户（自动计算评分） |
| `PUT` | `/customers/:id` | Bearer | 更新客户（重新评分） |
| `DELETE` | `/customers/:id` | Bearer | 删除客户 |
| `POST` | `/customers/:id/ai-analysis` | Bearer | 🤖 生成 AI 风控报告 |

### Statistics 数据统计

| Method | Endpoint | Description |
|:---|:---|:---|
| `GET` | `/statistics/overview` | KPI 概览（含坏账率/逾期率） |
| `GET` | `/statistics/charts` | 多维图表数据 |
| `GET` | `/statistics/heatmap` | 🔥 风险热力图 |
| `GET` | `/statistics/high-risk?limit=` | ⚠️ 高风险客户列表 |
| `GET` | `/statistics/portfolio` | 资产组合健康度 |
| `GET` | `/statistics/export` | 📥 数据导出 JSON |

### System 系统

| Method | Endpoint | Description |
|:---|:---|:---|
| `GET` | `/health` | 健康检查 + AI 提供商状态 |

### Unified Response 统一响应格式

```json
// Success
{ "code": 200, "data": {...}, "message": "ok" }

// Paginated
{ "code": 200, "data": [...], "pagination": { "total": 50, "page": 1, "per_page": 10, "pages": 5 }, "message": "ok" }

// Error
{ "code": 401, "data": null, "message": "请先登录" }
```

---

## 📁 Project Structure 项目结构

```
riskguard/
├── backend/                          # Flask REST API
│   ├── app/                          #   应用主包（分层架构）
│   │   ├── __init__.py               #     Flask 工厂 (create_app)
│   │   ├── config.py                 #     多环境配置 (Dev/Prod/Test)
│   │   ├── extensions.py             #     SQLAlchemy / Migrate / Limiter
│   │   ├── api/                      #     ── API 路由层 ──
│   │   │   ├── auth.py               #        认证 (JWT)
│   │   │   ├── customers.py          #        客户 CRUD
│   │   │   ├── ai_analysis.py        #        AI 风控分析
│   │   │   └── statistics.py         #        数据仪表盘
│   │   ├── services/                 #     ── 业务逻辑层 ──
│   │   │   ├── risk_engine.py        #        加权评分卡引擎
│   │   │   ├── ai_service.py         #        LLM 多提供商服务（单次模式）
│   │   │   ├── statistics_service.py #        统计分析服务
│   │   │   └── agent/                #        🆕 Agent 模块 (v2.2)
│   │   │       ├── orchestrator.py   #          Agent Tool Loop 编排器
│   │   │       ├── tools.py          #          4 工具定义+执行器
│   │   │       └── schemas.py        #          结构化输出 JSON Schema
│   │   ├── repository/               #     ── 数据访问层 ──
│   │   │   ├── customer_repo.py      #        客户仓储 (DAO)
│   │   │   └── user_repo.py          #        用户仓储 (DAO)
│   │   ├── models/                   #     ── ORM 实体层 ──
│   │   │   ├── customer.py           #        客户表定义
│   │   │   └── user.py               #        用户表定义
│   │   ├── middleware/auth.py        #     JWT 鉴权装饰器
│   │   └── utils/                    #     工具模块
│   │       ├── response.py           #        统一 JSON 响应
│   │       ├── errors.py             #        自定义异常类
│   │       ├── logger.py             #        结构化日志
│   │       └── validators.py         #        输入校验
│   ├── scripts/seed_data.py          #   假数据生成（50条）
│   ├── migrations/                   #   Flask-Migrate 迁移脚本
│   ├── tests/                        #   🆕 50条 Eval 评测集 (v2.2)
│   │   ├── eval_cases.json           #     人工标注测试用例
│   │   ├── run_eval.py               #     对比评测运行器
│   │   └── calibrate_cases.py        #     用例校准工具
│   ├── Dockerfile                    #   后端容器镜像
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py                        #   入口
│
├── frontend/                         # React SPA
│   ├── src/
│   │   ├── pages/                    #   页面
│   │   │   ├── Dashboard.jsx         #      FinTech 仪表盘
│   │   │   ├── Customers.jsx         #      客户管理
│   │   │   ├── RiskAnalysis.jsx      #      风控分析详情
│   │   │   ├── Statistics.jsx        #      数据统计
│   │   │   └── Login.jsx             #      登录
│   │   ├── components/               #   通用组件 (13个)
│   │   │   ├── KpiCard.jsx           #      KPI 卡片
│   │   │   ├── AlertBanner.jsx       #      预警横幅
│   │   │   ├── ErrorBoundary.jsx     #      错误边界
│   │   │   ├── Skeleton.jsx          #      骨架屏
│   │   │   └── ...                   #      更多
│   │   ├── hooks/useDashboard.js     #   自定义 Hook
│   │   ├── api/index.js              #   Axios 封装
│   │   └── context/AuthContext.jsx   #   认证状态
│   ├── Dockerfile                    #   多阶段构建
│   ├── nginx.conf                    #   Nginx SPA 配置
│   └── package.json
│
├── docker-compose.yml                # 一键编排 (backend + frontend)
└── README.md
```

---

## 🎬 Demo 演示

> *Screenshots / GIF demos — replace with actual screenshots*

```html
<!-- Demo GIF 占位 — 替换为实际截图链接 -->
<p align="center">
  <img src="./docs/dashboard-demo.gif" width="90%" alt="Dashboard Demo">
  <br>
  <em>Dashboard 仪表盘实时风险监控</em>
</p>
```

### 页面截图

| 仪表盘 | 客户管理 |
|:---:|:---:|
| ![Dashboard](./docs/screenshots/dashboard.png) | ![Customers](./docs/screenshots/customers.png) |
| **AI 风控报告** | **数据统计** |
| ![AI Report](./docs/screenshots/ai-report.png) | ![Statistics](./docs/screenshots/statistics.png) |

> 📸 运行项目后，使用浏览器截图工具截取以上页面，放入 `docs/screenshots/` 目录即可。

### 快速截图指南

```bash
# 1. 启动项目
cd backend && python run.py &
cd frontend && npm run dev &

# 2. 打开浏览器访问
# http://localhost:5173           → 仪表盘截图
# http://localhost:5173/customers → 客户管理截图
# http://localhost:5173/customers/1 → AI 风控详情截图
# http://localhost:5173/statistics → 数据统计截图

# 3. 截图保存至 docs/screenshots/
```

---

## 🗺️ Roadmap 未来规划

- [x] **Agent Tool Loop** — v2.2 4工具多轮对话 + 推理链审计
- [x] **Eval 评测体系** — v2.2 50条人工标注用例 + 对比报告
- [ ] **PostgreSQL 支持** — 替换 SQLite 为生产级数据库
- [ ] **Redis 缓存层** — 评分结果缓存 + 分布式限流
- [ ] **用户权限系统** — RBAC 角色（管理员/分析师/审核员）
- [ ] **报告导出 PDF** — AI 风控报告一键导出
- [ ] **实时消息推送** — WebSocket 高风险客户实时预警
- [ ] **模型监控面板** — 评分卡 KS/AUC 监控 + 漂移检测
- [ ] **批量导入** — Excel/CSV 客户数据批量导入
- [ ] **CI/CD Pipeline** — GitHub Actions 自动化测试与部署
- [ ] **单元测试覆盖** — Pytest ≥ 80% 覆盖率
- [ ] **i18n 国际化** — 中英文界面切换

---

## 🤝 Contributing 贡献指南

```bash
# 1. Fork 本仓库
# 2. 创建特性分支
git checkout -b feature/amazing-feature

# 3. 提交代码
git commit -m 'feat: add amazing feature'

# 4. 推送分支
git push origin feature/amazing-feature

# 5. 提交 Pull Request
```

---

## 📄 License 许可证

本项目采用 **MIT License**，仅供学习和展示用途。

---

<p align="center">
  <sub>Built with ❤️ | RiskGuard v2.2 | © 2026</sub>
  <br>
  <sub>Flask + React + AI/LLM | Full-Stack FinTech SaaS</sub>
</p>
