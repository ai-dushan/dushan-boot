---
description: 【工作流】新增业务模块 — 脚手架生成 → 全链路编码 → 验收
scope: backend
author: 渡山源码
project: dushan-forge
---

# /module — 新增业务模块

> 用法：`/module {模块名} {实体名}` — 创建完整的业务模块骨架。

---

## Step 1: 确认模块信息

收集以下信息：

- **模块名**：`module_{name}`（如 `module_blog`）
- **实体名**：核心实体（如 `article`）
- **表名**：`{module}_{entity}`（如 `blog_article`）
- **模块编号**：10 位错误码的模块段（如 `1_200_001_xxx`）

## Step 2: 参考 module_demo 目录结构

```
module_{name}/
├── router.py                                    # 一级路由
├── controller/admin/
│   ├── admin_router.py                          # 二级路由
│   └── {entity}/
│       ├── {entity}_controller.py               # 控制器
│       └── vo/
│           ├── {entity}_resp_vo.py              # 响应 VO
│           ├── {entity}_save_req_vo.py          # 保存 VO
│           └── {entity}_page_req_vo.py          # 分页 VO
├── service/{entity}/
│   ├── {entity}_service.py                      # Service 接口
│   └── {entity}_service_impl.py                 # Service 实现
├── dal/
│   ├── dataobject/{entity}/
│   │   └── {entity}_do.py                       # DO
│   └── mysql/{entity}/
│       └── {entity}_mapper.py                   # Mapper
├── convert/{entity}/
│   └── {entity}_convert.py                      # Convert
├── enums/
│   ├── {entity}/{entity}_type_enum.py           # 枚举
│   └── error_code_constants.py                  # 错误码
└── job/{entity}/
    └── {entity}_cleanup_job.py                  # 定时任务（可选）
```

## Step 3: 按顺序创建文件

推荐创建顺序（依赖关系从底向上）：

1. `enums/error_code_constants.py` — 错误码
2. `enums/{entity}/{entity}_type_enum.py` — 枚举
3. `dal/dataobject/{entity}/{entity}_do.py` — DO
4. `dal/mysql/{entity}/{entity}_mapper.py` — Mapper
5. `controller/admin/{entity}/vo/*.py` — VO（3 个）
6. `convert/{entity}/{entity}_convert.py` — Convert
7. `service/{entity}/{entity}_service.py` — Service 接口
8. `service/{entity}/{entity}_service_impl.py` — Service 实现
9. `controller/admin/{entity}/{entity}_controller.py` — Controller
10. `controller/admin/admin_router.py` — 二级路由
11. `router.py` — 一级路由

**每创建一个文件前**，先读对应的 reference 规范（/dev Step 2）。

## Step 4: 启用模块

在 `.env` 中添加模块：

```
MODULE_MODULES_ENABLED=["module_{name}"]
```

## Step 5: 验收

重启服务验证：

```bash
.\.venv\Scripts\python app.py
```

检查：
- 启动无报错
- `/docs` 中能看到新模块的 API
- CRUD 接口可正常调用
