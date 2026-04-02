# Service 编写规范

**接口路径**: `module_xxx/service/{子业务}/{entity}_service.py`
**实现路径**: `module_xxx/service/{子业务}/{entity}_service_impl.py`

## 目录结构

```
module_xxx/service/{子业务}/
├── {entity}_service.py          # 接口（Protocol）
└── {entity}_service_impl.py     # 实现
```

## 约束

1. 接口用 `Protocol` + `@runtime_checkable`，实现用 `@service(interface=...)` 注册
2. 使用 `Inject()` 声明式注入，禁止手动实例化
3. 禁止在 Service 中直接操作 DB（read/write），走 Mapper
4. 禁止循环依赖
5. 禁止硬编码魔法值，用 Enum 或常量类
6. 所有方法必须 `async def`
7. 异常用 `ServiceException` + `ErrorCodeConstants`，禁止捕获后丢弃
8. Service 禁止引入 HTTP 层 `Request`/`Response`
9. VO/DO 转换：字段一致时 `DO(**vo.model_dump())`，禁止逐字段映射
10. 禁止 `dict[str, Any]` 作为参数/返回类型，用 BaseVO 子类
11. 实现类重写接口方法必须加 `@override`
12. VO 跨层共享合法，仅当含 HTTP 层逻辑时才拆 BO
13. 文件头 docstring 必须有（Role/Deps/Called-by，≤6 行）

## 活参考

> `module_demo/service/probe/probe_service.py`（接口）
> `module_demo/service/probe/probe_service_impl.py`（实现）
> `module_demo/service/playground/playground_service.py`（接口）
> `module_demo/service/playground/playground_service_impl.py`（实现）
