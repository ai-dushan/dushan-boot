# 更新日志 (Changelog)

本项目遵循 [语义化版本](https://semver.org/lang/zh-CN/) 规范。

---

## [1.0.0] — 2026-04-02

### 🎉 首次发布

#### 框架核心

- **Bootstrap Pipeline** — 可插拔启动步骤编排（日志 → Banner → i18n → 扫描 → DI → 路由）
- **DI 容器** — 自动组件扫描 + 依赖注入（`@framework` / `@service` / `@mapper`）
- **ORM 集成** — SQLite 零配置即用，注释切换 MySQL/PostgreSQL
- **WebSocket** — 内置连接管理、心跳检测、连接限流
- **安全套件** — AES/RSA 加解密、API Key 安全存储
- **Jinja2 SSR** — 服务端渲染，CSS 变量主题系统
- **事件总线** — 异步事件发布/订阅
- **定时任务** — Cron 调度支持
- **i18n 国际化** — zh-CN / en-US 双语支持

#### AI 开发资产

- **Rules (3 套)** — `global.md`(12 条) + `architecture.md`(8 条) + `frontend.md`(9 条)
- **Skills (2 个)**
  - `forge-codegen` — 12 个 reference MD 编码规范指南
  - `forge-lint` — 25 条 AST 规则静态检查引擎（零依赖，0.03s/18 文件）
- **Workflows (4 条)** — `/plan` + `/dev` + `/review` + `/module`

#### 示例模块

- **module_demo** — 标准业务模块模板（Controller / Service / Mapper / DO / VO / Enum / Job / Router）

#### 架构决策

- Standalone-First：零登录、零租户、无 OAuth2
- SQLite 默认，无需外部数据库
- 移除企业级依赖（多租户 / 分布式消息 / 数据权限 / API 日志）
- i18n 精简至 8 个活跃分组（移除 12 个废弃分组，110 条冗余翻译）
