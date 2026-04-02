# Controller 层编写规范

**职责**: 参数接收 + 调 Service + 返回结果，禁止业务逻辑

## 目录结构

```
module_xxx/controller/{client}/
├── {client}_router.py                   # 二级路由聚合
├── {entity}/
│   ├── {entity}_controller.py           # 控制器
│   └── vo/
│       ├── {entity}_resp_vo.py
│       ├── {entity}_save_req_vo.py
│       └── {entity}_page_req_vo.py
```

## 约束

1. Controller 只做参数接收 + 调 Service + 返回结果，禁止业务逻辑
2. 禁止直接调用 DAL/Mapper，只能调 Service
3. DO→VO 通过 `Convert.convert()` 或 `RespVO.model_validate(do)` 统一转换
4. `model_validate` 禁止传 `from_attributes=True`（BaseVO 已全局配置）
5. 禁止 `try-except`，由全局异常处理器处理
6. 所有路由函数必须 `async def`
7. 返回值必须 `Result[T]`（SSR 页面/流式除外）
8. VO 放 `controller/{client}/{entity}/vo/` 下
9. 分页转换用 `DataPaginator.get_paginated_response(page_result, model_class=XxxRespVO)`
10. POST/PUT Body 参数直接写类型注解，不加 `Depends()`
11. Service 注入用 `Depends(inject(XxxService))`
12. examples key 必须 camelCase（BaseVO 配了 `alias_generator=to_camel`）
13. 文件头 docstring 必须有（Role/Deps/Called-by，≤6 行）

## 活参考

> `module_demo/controller/admin/probe/probe_controller.py`
> `module_demo/controller/admin/playground/playground_controller.py`
