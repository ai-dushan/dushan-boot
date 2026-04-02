---
name: forge-lint
description: >
  【技能】Forge 代码规范检查 — Python 代码静态分析。
  基于 AST + 正则的零依赖检查引擎，精简自 backend-lint 的 25 条核心规则。
scope: backend
author: 渡山源码
project: dushan-forge
---

# Forge L0 Lint — 代码规范静态检查

基于 Python AST + 正则的零依赖、零 Token 消耗代码规范检查引擎。
从 backend-lint 的 53 条规则精简为 forge 适用的 25 条核心规则。

## 何时使用

- 用户要求 **代码审查 / review / scan**
- 用户修改代码后需要 **验证规范**
- 作为 `/review`、`/dev` 工作流的验收步骤
- 用户问 **"这个文件/模块有什么问题"**

## 何时不使用

- 用户仅在讨论设计方案或架构
- 用户要求生成新代码（生成后可用本 skill 验证）
- SSR 前端代码（`.html.j2` / `.css` / `.js`）

## 规则清单（25 条 / 3 组）

### [global] 全局规则 — 14 条

| 规则  | 级别    | 检查内容                              |
| ----- | ------- | ------------------------------------- |
| G-2a  | WARNING | 文件超过 500 行                       |
| G-2b  | WARNING | 方法超过 50 行                        |
| G-3   | WARNING | 禁止相对导入                          |
| G-4   | INFO    | typing 旧式类型（Optional/List/Dict） |
| G-5   | WARNING | 禁止 dict[str, Any]                   |
| G-7   | WARNING | except Exception 缺少 as e            |
| G-8   | WARNING | 文件缺少 docstring                    |
| G-14  | WARNING | 公开方法必须 async def                |
| G-34  | WARNING | 类级别可变属性                        |
| G-37  | WARNING | 非空 **init**.py                      |
| G-LOG | WARNING | logger 禁止 f-string                  |
| G-N1  | WARNING | 类名必须 PascalCase                   |
| G-N2  | WARNING | 方法名必须 snake_case                 |
| G-N3  | WARNING | 文件名必须 snake_case                 |

### [layer] 分层规则 — 5 条

| 规则 | 级别    | 检查内容                          |
| ---- | ------- | --------------------------------- |
| C-2  | ERROR   | Controller 禁止导入 Mapper        |
| C-5  | WARNING | Controller 禁止 try-except        |
| S-3  | ERROR   | Service 禁止直接操作 DB           |
| S-9  | ERROR   | Service 禁止导入 Request/Response |
| S-15 | WARNING | Service 实现层禁止定义 logger     |

### [security] 安全规则 — 5 条

| 规则  | 级别    | 检查内容                      |
| ----- | ------- | ----------------------------- |
| SEC-1 | ERROR   | 硬编码 API Key / 密码 / Token |
| SEC-2 | ERROR   | f-string SQL 拼接（注入风险） |
| SEC-3 | ERROR   | eval / exec / compile 调用    |
| SEC-4 | WARNING | 日志中泄露敏感变量            |
| SEC-5 | WARNING | os.system() 命令注入          |

### [model] 模型规则 — 1 条

| 规则 | 级别  | 检查内容             |
| ---- | ----- | -------------------- |
| DO-1 | ERROR | DO 类必须继承 BaseDO |

## 工作流

### 1. 全量扫描

```bash
cd .agent/skills/forge-lint/scripts
python forge_lint.py "../../.." --format summary
```

### 2. 指定目录 / 文件

```bash
python forge_lint.py ../../../module_demo --format summary
python forge_lint.py ../../../module_demo/service/probe/probe_service_impl.py
```

### 3. 按规则分类扫描

```bash
python forge_lint.py ../../../module_demo --category layer
python forge_lint.py ../../../module_demo --category security
# 可用分类：global | layer | security | model
```

### 4. Git 增量扫描

```bash
python forge_lint.py "../../.." --git-diff
```

### 5. 审查特定规则

```bash
python forge_lint.py "../../.." --rule G-8 --format markdown
python forge_lint.py "../../.." --severity error
```

## 输出格式

| 格式                | 用途             |
| ------------------- | ---------------- |
| `--format summary`  | 一行概要（默认） |
| `--format stats`    | 规则分布统计     |
| `--format json`     | 程序化消费       |
| `--format markdown` | 人类可读报告     |

## 注意事项

- 所有脚本必须在 `scripts/` 目录下执行（`from _base import` 依赖同目录）
- 扫描排除：`__pycache__`, `.venv`, `.git`, `.agent`
- 性能基准：零网络请求
