---
description: 【规则】全局编码原则 — 12 条基准规范
trigger: always_on
scope: backend
author: 渡山源码
project: dushan-forge
---

# 全局编码原则

1. 面向对象优先，一个文件一个核心类，单文件 ≤ 500 行，单方法 ≤ 100 行
2. 完整路径导入（`from framework.xxx` / `from module_demo.xxx`），禁止相对导入
3. 类型注解用内置类型，`X | None` 替代 Optional，禁止 `dict[str, Any]` 作参数
4. 禁止硬编码字符串/枚举值，使用枚举、常量、配置
5. 异常用 `ServiceException` + `ErrorCodeConstants`，禁止 `except Exception: pass`
6. 所有方法 `async def`，禁止 async 中阻塞调用
7. 文件头 docstring 必须有（Role/Deps/Called-by，≤6 行）
8. 禁止向后兼容代码、防御性获取（getattr 默认值 / dict.get 默认值 / hasattr 判断）、死代码、孤岛代码
9. 禁止硬编码默认值，配置通过 Settings（pydantic-settings）获取
10. 禁止创建 `__init__.py`
11. 跨平台路径用 `pathlib.Path`，文件读写指定 `encoding="utf-8"`
12. 参考 `module_demo/` 目录结构作为模块开发标准模板
