<div align="center">

# 🏔️ 渡山 Boot (DuShan Boot)

### 5 分钟启动的 FastAPI 原型基座

**拉取代码即可运行，提供开箱即用的底层框架能力**

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![SQLite](https://img.shields.io/badge/SQLite-即用-003B57?logo=sqlite&logoColor=white)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-blue)](LICENSE)

</div>

---

## ✨ 渡山 Boot是什么

大多数框架让你先花半天搭环境，渡山 Boot让你 **先开始写业务**。

它是一个轻量级、开箱即用的 FastAPI 底座。内置依赖注入、数据库集成、事件总线等核心基础设施，旨在为开发者提供一个**极速开发、快速验证**的后端脚手架。

### 三句话说清渡山 Boot

> 🚀 **极速启动** — `git clone → python app.py`，无繁琐配置，本地即跑  
> 🧩 **模块化组件** — 核心基础设施由可插拔的 Starter 构成，按需加载  
> 🛠️ **开箱即用** — 预置 DI 容器、ORM 挂载、自动化路由编排，无需重复造轮子

---

## 🎯 适用场景

| 场景              | 渡山 Boot能做什么                                 |
| ----------------- | ------------------------------------------------- |
| **本地开发工具**  | 快速搭建内部辅助服务，提供 WebSocket 实时通信能力 |
| **MVP 快速验证**  | 一条命令启动，SQLite 零配置，专注核心业务逻辑     |
| **Demo 原型展示** | 集成 Jinja2 SSR 无需前端构建，快速交付可交互原型  |
| **技术方案 PoC**  | 工具链齐备，Bootstrap Pipeline 随改随验           |

---

## 🚀 快速开始

### 1. 克隆 & 安装依赖

```bash
git clone https://github.com/ai-dushan/dushan-boot.git
cd dushan-boot
pip install poetry                       # 如已安装可跳过
poetry install -E module --with core     # 自动创建虚拟环境并安装全部依赖
```

### 2. 启动

```bash
python app.py
# → http://127.0.0.1:8080
```

### 3. 开始编写业务

在框架提供的基础设施上，直接进入业务模块开发目录，编写你的 Controller 和 Service，实现快速上线。

---

## ⚡ 框架核心能力

### 🔌 Bootstrap Pipeline

可插拔启动步骤，按需编排，每步允许失败跳过：

```
日志 → Banner → i18n → 组件扫描 → 错误码 → DI → 路由 → 完成
```

### 💉 DI 容器

自动组件扫描 + 依赖注入，零配置：

```python
@framework
class MyService:
    _repo: MyRepository = Inject()

    async def do_something(self):
        return await self._repo.find_all()
```

### 🗄️ 数据库

默认 SQLite 零配置，注释解开即可切换至 MySQL/PostgreSQL 常用配置。

### 🌐 WebSocket

内置连接管理、心跳检测、连接限流，适合本地实时推送及双向通信。

### 🔐 安全

集成了基础加解密及摘要等安全套件组件能力。

### 🎨 Jinja2 SSR

支持服务端渲染配置，无需前端构建工具链，快速交付可交互页面。

---

## 🤖 AI 开发资产

渡山 Boot 内置了完整的 AI Agent 开发资产体系，替代传统 MCP 架构，实现**零网络、零依赖**的代码规范保障。

### 📏 Rules（Always-On 规则）

在 `.agents/rules/` 目录下，3 套规则 **始终生效**，AI 编码时自动遵守：

| 规则文件            | 条数 | 职责                                 |
| ------------------- | :--: | ------------------------------------ |
| `global.md`         |  12  | 全局编码原则（命名/导入/类型/异常）  |
| `architecture.md`   |   8  | 架构分层决策（Controller→Service→Mapper） |
| `frontend.md`       |   9  | SSR 前端规范（Jinja2/CSS/JS）        |

### 🔧 Skills（按需加载技能）

在 `.agent/skills/` 目录下，2 个技能 **按需激活**：

#### forge-codegen — 代码生成指南

12 个 reference MD 文件，涵盖所有文件类型的编写规范，替代 MCP 的 `get_rules_for_file()`：

```
.agent/skills/forge-codegen/reference/
├── controller.md    ← Controller 13 条约束
├── service.md       ← Service 接口+实现 13 条
├── mapper.md        ← Mapper 11 条
├── do.md            ← DO 10 条
├── vo.md            ← VO/DTO 9 条
├── enums.md         ← 枚举 10 条
├── error_code.md    ← 错误码 9 条
├── convert.md       ← Convert 8 条
├── job.md           ← 定时任务 10 条
├── router.md        ← 路由 8 条
├── framework.md     ← Starter 13 条
└── ssr_frontend.md  ← SSR 前端规范
```

#### forge-lint — 代码规范静态检查

基于 Python AST + 正则的零依赖检查引擎，25 条规则 / 4 个分类：

```bash
# 扫描模块
cd .agent/skills/forge-lint/scripts
python forge_lint.py ../../../../module_demo --format summary
# → Forge Lint: 1 issues (0E/1W/0I) in 18 files, 0.03s

# 按分类扫描
python forge_lint.py ../../../../module_demo --category security
python forge_lint.py ../../../../module_demo --category layer

# Git 增量
python forge_lint.py ../../../.. --git-diff
```

### 🔄 Workflows（标准化流程）

在 `.agents/workflows/` 目录下，3 条工作流通过斜杠命令触发：

| 命令      | 职责                                         |
| --------- | -------------------------------------------- |
| `/dev`    | 开发辅助 — 加载规范 → 编写代码 → Lint 验收   |
| `/review` | 代码审查 — 规范检查 → 架构分析 → 评分报告    |
| `/module` | 新增模块 — 脚手架生成 → 全链路编码 → 验收    |

## 📦 业务模块加载

渡山 Boot通过 `RouterManager` 自动发现并挂载业务模块，在 `.env` 中声明即可：

```env
# 空模块（纯基座）
MODULE_MODULES_ENABLED=[]

# 单个模块
MODULE_MODULES_ENABLED=["module_demo"]

# 多个模块
MODULE_MODULES_ENABLED=["module_system","module_infra"]
```

每个业务模块只需遵循约定：

```
module_xxx/
├── router.py               ← 必须导出 routers = [...] 列表
└── controller/
    └── admin/
        ├── admin_router.py  ← 二级路由聚合
        └── {feature}/
            └── {feature}_controller.py
```

`RouterManager` 在启动时自动导入对应模块的 `router.py` 并挂载路由。

---

## ⚙️ 配置

所有配置收敛于一份 `.env` 文件：

```env
APP_NAME=dushan-boot
APP_VERSION=1.0.0
APP_HOST=127.0.0.1
APP_PORT=8080
APP_ENV=dev
```

支持环境覆盖链：`.env` → `.env.dev` → `.env.prod`

---

## 📁 项目结构

```
dushan-boot/
├── app.py                    ← 统一启动入口
├── .env                      ← 环境配置
├── .env.example              ← 配置示例（含模块加载说明）
├── .agent/skills/            ← AI 技能（按需加载）
│   ├── forge-codegen/        ← 代码生成指南（12 个 reference MD）
│   └── forge-lint/           ← 代码规范检查（25 条 AST 规则）
├── .agents/                  ← AI 资产（始终生效）
│   ├── rules/                ← 编码规则（global / architecture / frontend）
│   └── workflows/            ← 工作流（/dev / /review / /module）
├── server/                   ← 服务层
│   ├── starter_server.py     ← ASGI 入口
│   ├── bootstrap/            ← Bootstrap Pipeline
│   │   ├── bootstrapper.py   ← 启动编排器
│   │   ├── context.py        ← 上下文
│   │   └── steps/            ← 启动步骤（日志/Banner/i18n/扫描/DI/路由等）
│   ├── config/               ← 应用配置
│   ├── routes/               ← 欢迎页等静态路由
│   └── middleware/           ← 中间件
├── framework/                ← 框架层（可插拔 Starter）
│   ├── common/               ← 公共基础设施（异常/i18n/枚举/分页/工具等）
│   ├── starter_cache/        ← Redis 缓存
│   ├── starter_database/     ← ORM（SQLite/MySQL/PG）
│   ├── starter_di/           ← 依赖注入容器
│   ├── starter_event/        ← 事件总线
│   ├── starter_job/          ← 定时任务
│   ├── starter_scanner/      ← 组件扫描器
│   ├── starter_security/     ← 安全基础设施
│   ├── starter_web/          ← Web 核心（路由/JSON/Banner）
│   └── starter_websocket/    ← WebSocket
├── module_demo/              ← 标准业务模块模板
├── static/                   ← 静态资源（CSS/JS/图片）
└── templates/                ← Jinja2 模板
```

---

## 📝 License

[MIT License](LICENSE) © 2024-2026 渡山

---

<div align="center">

**渡山 Boot — 5 分钟启动的 FastAPI 原型基座** 🏔️

</div>

