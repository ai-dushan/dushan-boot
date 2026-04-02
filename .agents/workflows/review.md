---
description: 【工作流】代码审查 — 规范检查 → 架构分析 → 深度审查 → 评分报告
scope: backend
author: 渡山源码
project: dushan-forge
---

# /review — 代码审查

> 用法：`/review {文件或目录}` — 对指定代码进行多层审查。

---

## Step 1: 确定审查范围

- **单文件**：直接审查
- **目录**：列出所有 `.py` 文件，逐文件审查
- **Git 增量**：`git diff --name-only HEAD~1` 获取变更文件

## Step 2: L0 — 规范检查

运行 forge-lint（如已就绪）：

// turbo

```bash
cd .agent/skills/forge-lint/scripts && python forge_lint.py {目标} --format summary
```

> 如果 forge-lint 尚未就绪，手动逐项对照 `.agents/rules/global.md` 检查。

## Step 3: L1 — 架构分析

读取对应文件类型的 reference 规范，逐条对照：

```
view_file .agent/skills/forge-codegen/reference/{文件类型}.md
```

审查重点：

- 分层是否正确（Controller → Service → Mapper）
- 依赖注入方式是否规范
- 文件位置是否符合目录约定
- 导入路径是否使用绝对导入

## Step 4: L2 — 深度审查

关注以下维度：

| 维度 | 检查要点 |
|------|---------|
| **安全** | 硬编码密钥、SQL 注入、eval/exec |
| **规范** | 防御性获取、硬编码字符串、旧式类型注解 |
| **冗余** | 死代码、孤岛代码、向后兼容代码 |
| **性能** | N+1 查询、阻塞调用、不必要的全量加载 |
| **可维护** | 方法过长、类过大、循环依赖 |

## Step 5: 输出审查报告

使用 Artifact 输出 Markdown 报告，格式：

```markdown
# 代码审查报告

## 🔴 必须修复（违反规范）
| # | 文件 | 问题 | 规则 |
|---|------|------|------|
| 1 | xxx.py:L42 | 问题描述 | 违反的规则 |

## 🟡 建议优化
| # | 文件 | 建议 |
|---|------|------|

## ✅ 无问题文件
| 文件 | 状态 |
|------|------|

## 📊 评分
| 维度 | 分数 | 说明 |
|------|------|------|
| 规范合规 | /30 | |
| 架构合理 | /25 | |
| 安全性 | /20 | |
| 可维护性 | /15 | |
| 代码风格 | /10 | |
| **总分** | **/100** | |
```
