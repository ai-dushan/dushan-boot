---
description: 【规则】SSR 前端规范 — Jinja2 + 原生 JS/CSS 编码约束
trigger: always_on
scope: frontend
author: 渡山源码
project: dushan-forge
---

# SSR 前端编码规范

1. 模板文件使用 `.html.j2` 后缀，放在 `templates/{module}/` 目录下
2. 静态资源放在 `static/{module}/css|js|img/` 目录下
3. CSS 使用 CSS 变量主题系统（`:root` / `[data-theme="dark"]`），禁止硬编码颜色 `#hex` 或 `rgb()`
4. JS 零框架，原生 DOM API，API 基地址定义为文件顶部常量
5. HTML 引用静态资源必须带版本号 `?v=N`，每次修改后递增版本号
6. 所有交互元素必须有唯一 `id`，供 JS 绑定事件
7. JSON 数据由 Controller 通过 Jinja2 模板上下文变量传递，禁止前端硬编码数据
8. 暗色主题通过 CSS 变量适配（`[data-theme="dark"]`），禁止 JS 控制样式切换
9. 图标优先使用 Emoji，需要 SVG 时集中管理
