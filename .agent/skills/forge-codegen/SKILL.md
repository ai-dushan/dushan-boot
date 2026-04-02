---
name: forge-codegen
description: >
  【技能】代码生成指南 — 12 种文件类型的编写规范与架构参考。
  替代 MCP 的 get_rules_for_file，通过本地 reference/ 知识库提供编码规范。
scope: backend
author: 渡山源码
project: dushan-forge
---

# Forge Codegen — 代码生成指南

基于本地 MD 知识库的零依赖编码规范引擎，替代 `dushan-codegen-mcp` 的 `get_rules_for_file` 功能。

## 何时使用

- 编写/修改**任何后端代码**前，先读对应的 reference 规范
- 新建 `module_xxx/` 时，参考 `module_demo/` 活代码 + reference
- 不确定文件应该怎么写时

## 何时不使用

- 仅讨论设计方案或架构（此时读 Rules 即可）
- 前端 SSR 代码（此时读 `.agents/rules/frontend.md`）

## 文件类型 → 规范映射

编写代码前，根据文件类型 `view_file` 读取对应的 reference 文档：

| 文件类型 | 识别特征 | 规范文件 | 活参考（module_demo） |
|---------|---------|---------|---------------------|
| **Controller** | `*_controller.py` / `controller/` | [controller.md](reference/controller.md) | `controller/admin/probe/probe_controller.py` |
| **Service 接口** | `*_service.py` (Protocol) | [service.md](reference/service.md) | `service/probe/probe_service.py` |
| **Service 实现** | `*_service_impl.py` | [service.md](reference/service.md) | `service/probe/probe_service_impl.py` |
| **Mapper** | `*_mapper.py` / `dal/mysql/` | [mapper.md](reference/mapper.md) | `dal/mysql/probe/probe_mapper.py` |
| **DO** | `*_do.py` / `dal/dataobject/` | [do.md](reference/do.md) | `dal/dataobject/probe/probe_do.py` |
| **VO / DTO** | `*_vo.py` / `vo/` | [vo.md](reference/vo.md) | `controller/admin/probe/vo/*.py` |
| **Enum** | `*_enum.py` / `enums/` | [enums.md](reference/enums.md) | `enums/probe/probe_type_enum.py` |
| **ErrorCode** | `error_code_constants.py` | [error_code.md](reference/error_code.md) | `enums/error_code_constants.py` |
| **Convert** | `*_convert.py` / `convert/` | [convert.md](reference/convert.md) | `convert/probe/probe_convert.py` |
| **Job** | `*_job.py` / `job/` | [job.md](reference/job.md) | `job/probe/probe_cleanup_job.py` |
| **Router** | `router.py` / `*_router.py` | [router.md](reference/router.md) | `router.py` + `controller/admin/admin_router.py` |
| **Framework** | `framework/starter_*/` | [framework.md](reference/framework.md) | — |

## 工作流

### 1. 编写代码前 — 加载规范

```
# 识别文件类型 → view_file 对应 reference
view_file .agent/skills/forge-codegen/reference/controller.md

# 同时参考活代码
view_file module_demo/controller/admin/probe/probe_controller.py
```

### 2. 编写代码后 — Lint 验收

```
# 使用 forge-lint Skill 验收
cd .agent/skills/forge-lint/scripts && python forge_lint.py {修改的文件}
```

## 注意事项

- reference/ 中的规范从 `dushan-codegen-mcp` 知识库精简而来，针对 forge 轻量化场景
- 每个 reference 文件底部都有「活参考」指引，指向 `module_demo/` 的对应文件
- 规范有冲突时，以 `.agents/rules/` 中的 always_on 规则为准
