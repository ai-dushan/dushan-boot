# Job（定时任务）编写规范

**路径**: `module_xxx/job/{子业务}/{entity}_job.py`
**职责**: 继承 `JobHandler`，使用 `@job` 装饰器注册，实现 `execute` 方法

## 生命周期方法

- `execute(param, context) -> Any` — 必须实现，任务主逻辑
- `pre_execute(context) -> bool` — 可选，返回 False 跳过本次
- `post_execute(result, context)` — 可选，成功后收尾
- `on_error(error, context) -> JobExecutionStatus` — 可选，异常钩子
- `get_timeout() -> int | None` — 可选，超时毫秒
- `get_retry_policy() -> dict` — 可选，覆盖重试策略

## 约束

1. 继承 `JobHandler`，使用 `@job(name="...")` 装饰器
2. 所有方法必须 `async def`，禁止同步阻塞
3. `execute` 禁止大量 DAL 逻辑，必须调用 Service 层
4. 任务必须幂等（多次执行结果一致）
5. 大数据分批处理（`limit` 限制单次条数）
6. `return` 返回字符串描述结果
7. 关键节点用 `logger` 记录日志，前缀 `【ClassName】`
8. 参数 `param` 建议 JSON 字符串，`execute` 中解析
9. Job 类放 `module_xxx/job/{子业务}/` 目录
10. 文件头 docstring 必须有（≤6 行）

## 活参考

> `module_demo/job/probe/probe_cleanup_job.py`
