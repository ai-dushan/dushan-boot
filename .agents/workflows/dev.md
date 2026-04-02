---
description: 【工作流】开发辅助 — 加载规范 → 编写代码 → Lint 验收
scope: backend
author: 渡山源码
project: dushan-forge
---

# /dev — 开发辅助

> 用法：`/dev {文件或目录或描述}` — 按规范编写/修改后端代码。

```yaml
# ── 开发配置 ──
auto_lint: true       # 编写完成后自动运行 forge-lint Skill 验收
```

---

## Step 0: 复杂功能先写计划

如果开发任务涉及 **多文件改动** 或 **新增模块**，建议先执行 `/plan` 工作流：

```
/plan {功能描述}
```

计划文件将保存在 `.md/YYYYMMDD-{功能简写}-plan.md`，执行过程中留痕。

> 简单的单文件修改可跳过此步，直接进入 Step 1。

---

## Step 1: 识别任务和文件类型

分析用户的开发目标：

- **新建文件** → 需要识别文件类型 + 参考 module_demo 活代码
- **修改文件** → 需要加载该文件类型的编码规范

识别文件类型映射（按路径/命名自动判断）：

| 文件类型 | 识别特征 | 规范文件 |
|---------|---------|---------|
| Controller | `*_controller.py` / `controller/` | `reference/controller.md` |
| Service 接口 | `*_service.py` (Protocol) | `reference/service.md` |
| Service 实现 | `*_service_impl.py` | `reference/service.md` |
| Mapper | `*_mapper.py` / `dal/mysql/` | `reference/mapper.md` |
| DO | `*_do.py` / `dal/dataobject/` | `reference/do.md` |
| VO | `*_vo.py` / `vo/` | `reference/vo.md` |
| Enum | `*_enum.py` / `enums/` | `reference/enums.md` |
| ErrorCode | `error_code_constants.py` | `reference/error_code.md` |
| Convert | `*_convert.py` / `convert/` | `reference/convert.md` |
| Job | `*_job.py` / `job/` | `reference/job.md` |
| Router | `router.py` | `reference/router.md` |
| Framework | `framework/starter_*/` | `reference/framework.md` |
| SSR 前端 | `*.html.j2` / `*.css` / `*.js` | `reference/ssr_frontend.md` |

## Step 2: 加载编码规范（必须，不可跳过）

根据 Step 1 识别的文件类型，读取 `forge-codegen` Skill 的对应 reference 文档：

```
view_file .agent/skills/forge-codegen/reference/{文件类型}.md
```

**同时参考 module_demo 活代码**（每个 reference 底部有「活参考」指引）。

## Step 3: 编写/修改代码

根据 Step 2 加载的规范 + `.agents/rules/` 中的全局原则，编写代码。

编写要求：

1. 严格遵守 reference 规范文档的约束
2. 严格遵守 `.agents/rules/global.md` 的全局编码原则
3. 严格遵守 `.agents/rules/architecture.md` 的架构决策
4. 新建文件参考 `module_demo/` 对应文件的结构和风格
5. 修改文件保持现有代码风格一致

## Step 4: Lint 验收（仅 auto_lint=true 时）

编写完成后，运行 forge-lint Skill 检查规范：

// turbo

```bash
cd .agent/skills/forge-lint/scripts && python forge_lint.py {修改的文件} --format summary
```

- **0 issues** → ✅ 编写完成
- **有 ERROR** → 必须修复后再完成
- **有 WARNING** → 报告给用户，建议修复

> 注意：如果 forge-lint 尚未就绪，则跳过此步骤，手动审查规范合规性。
