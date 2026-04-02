---
description: 【规则】架构分层决策 — 8 条不可违反规则
trigger: always_on
scope: backend
author: 渡山源码
project: dushan-forge
---

# 架构分层决策（绝对不能违反）

1. 严格分层：Controller → Service → Mapper → DO — 禁止层级穿透
2. VO 允许跨层穿透 — Service/Mapper 可直接使用 Controller 的 VO，不得误判为架构违规
3. BO 仅用于纯 Service 内部结构 — Controller 不使用的才需要 BO
4. Mapper 可接受 PageReqVO — 分页查询场景继承自 PageParam，合法
5. Service 层用 `Inject()` 注入依赖 — 禁止手动实例化或 `get_bean()` 动态获取
6. 纯方法约束用 `Protocol`，需 `__init__` 用 `ABC`，实现类 `class XxxImpl(XxxService)`
7. framework 层用 `@framework` 装饰器，业务层用 `@service` / `@mapper` / `@job` 装饰器
8. 静态资源按模块目录组织：`static/{module}/css|js|img` + `templates/{module}/`
