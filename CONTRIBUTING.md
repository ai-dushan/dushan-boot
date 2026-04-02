# 贡献指南

感谢你对 **渡山 Boot (DuShan Boot)** 的关注！

## 🚀 快速开始

```bash
git clone https://github.com/ai-dushan/dushan-boot.git
cd dushan-boot
pip install poetry
poetry install -E module --with core
python app.py
```

## 📏 代码规范

本项目内置了完整的 AI Agent 开发资产体系，所有代码变更必须遵守：

### Rules（始终生效）

| 文件 | 职责 |
|------|------|
| `.agents/rules/global.md` | 12 条全局编码原则 |
| `.agents/rules/architecture.md` | 8 条架构分层决策 |
| `.agents/rules/frontend.md` | 9 条 SSR 前端规范 |

### 编码规范速查

1. **面向对象优先**，一文件一核心类，单文件 ≤ 500 行，单方法 ≤ 100 行
2. **完整路径导入**，禁止相对导入，禁止 `__init__.py`
3. **类型注解**用内置类型，`X | None` 替代 `Optional`
4. **禁止硬编码**字符串/枚举值，使用枚举、常量、配置
5. **所有方法** `async def`，禁止 async 中阻塞调用
6. **文件头 docstring** 必须有（Role / Deps / Called-by）
7. **禁止防御性编程**（`dict.get()` 默认值、`getattr` 默认值）
8. **严格分层**：Controller → Service → Mapper → DO

### Lint 检查

提交前请运行 forge-lint 确保零 ERROR：

```bash
cd .agent/skills/forge-lint/scripts
python forge_lint.py ../../../../{你修改的模块} --format summary
```

## 🔄 提交流程

### 1. Fork & Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. 开发

参考 `module_demo/` 作为标准模板，按照规范开发。

### 3. 自检

- [ ] forge-lint 零 ERROR
- [ ] 遵循 `.agents/rules/` 中的编码规则
- [ ] 新文件有完整的 docstring
- [ ] 无硬编码字符串
- [ ] 无防御性编程

### 4. 提交

```bash
git commit -m "feat(module_xxx): 简明描述"
```

提交信息格式：`{type}({scope}): {description}`

| type | 说明 |
|------|------|
| `feat` | 新功能 |
| `fix` | Bug 修复 |
| `refactor` | 重构 |
| `docs` | 文档 |
| `style` | 格式调整 |
| `perf` | 性能优化 |
| `chore` | 构建/工具 |

### 5. Pull Request

- 标题清晰描述改动
- 关联相关 Issue（如有）
- 确保 CI 检查通过

## 📁 项目结构参考

```
dushan-forge/
├── framework/         ← 框架层（Starter 组件）
├── module_demo/       ← 标准业务模块模板（参考此目录开发）
├── server/            ← 服务层（启动、路由、中间件）
├── static/            ← 静态资源
├── templates/         ← Jinja2 模板
├── .agent/skills/     ← AI 技能（forge-codegen / forge-lint）
└── .agents/           ← AI 资产（rules / workflows）
```

## 💬 交流

- GitHub Issues: [提交问题](https://github.com/ai-dushan/dushan-boot/issues)
- 邮箱: 729227973@qq.com

## 📝 License

[MIT License](LICENSE) © 2024-2026 渡山 (DuShan)
