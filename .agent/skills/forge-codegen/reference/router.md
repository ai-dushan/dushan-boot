# Router（路由）编写规范

## 三级路由结构

```
module_xxx/
├── router.py                          # 一级：模块总入口（前缀 + 导出 routers）
└── controller/
    ├── admin/
    │   ├── admin_router.py            # 二级：管理后台端（聚合控制器）
    │   └── {feature}/
    │       └── {feature}_controller.py # 三级：功能控制器
```

## 路由前缀

- Admin: `/admin-api/{module}`

## 约束

1. 严格遵循三级路由结构，不跳级
2. 一级路由文件必须导出 `routers` 列表
3. 路由文件仅做 `include_router`，禁止编写业务逻辑
4. 三级控制器禁止硬编码与一级路由冲突的绝对路径
5. 所有路由必须显式 `include_router`，禁止动态扫描加载
6. 防止循环 import（控制器导入使用绝对路径）
7. 路径资源名使用中划线（如 `/dict-data`）
8. 一级路由变量命名 `{type}_router_main`

## 活参考

> `module_demo/router.py`（一级）
> `module_demo/controller/admin/admin_router.py`（二级）
