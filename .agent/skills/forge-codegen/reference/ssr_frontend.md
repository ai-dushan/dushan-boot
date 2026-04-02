# SSR 前端编写规范

## 目录结构

```
templates/{module}/
├── {page}.html.j2               # Jinja2 模板

static/{module}/
├── css/{page}.css                # 页面样式
├── js/{page}.js                  # 页面脚本
└── img/                          # 图片资源
```

## Jinja2 模板约束

1. 使用 `.html.j2` 后缀
2. 数据由 Controller 通过上下文变量传递，禁止前端硬编码
3. JSON 数据用 `{{ data | tojson }}` 序列化
4. 引用静态资源必须带版本号 `?v=N`
5. 公共布局用 `{% extends "base.html.j2" %}`

## CSS 约束

1. 使用 CSS 变量主题系统（`:root` / `[data-theme="dark"]`）
2. 禁止硬编码颜色 `#hex` 或 `rgb()`
3. 暗色主题通过 CSS 变量适配，禁止 JS 控制切换
4. 按模块隔离：每个模块独立 CSS 文件

## JS 约束

1. 零框架，原生 DOM API
2. API 基地址定义为文件顶部常量
3. 所有交互元素必须有唯一 `id`
4. 事件绑定在 `DOMContentLoaded` 中执行
5. 所有 HTML 插值必须转义（XSS 防护）
6. 禁止在 JS 中硬编码后端路由路径

## 活参考

> `templates/module_demo/playground.html.j2`
> `static/module_demo/css/playground.css`
> `static/module_demo/js/playground.js`
> `templates/welcome/welcome.html.j2`（欢迎页）
