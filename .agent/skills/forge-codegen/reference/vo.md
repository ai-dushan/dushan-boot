# VO 与 DTO 编写规范

**VO**: `controller/{client}/{entity}/vo/` — 前端交互

## 分类命名

- `SaveReqVO` — 创建+更新合并
- `PageReqVO` — 分页查询（继承 `PageParam`）
- `ReqVO` — 其他请求
- `RespVO` / `SimpleRespVO` — 响应

## Swagger examples 统一取值

- id/所有编号: `1024`
- name/username: `"dushan"`
- 中文名: `"渡山"`
- 时间: `"2020-05-20 05:20:00"`

## 约束

1. 所有 VO 继承 `BaseVO`，分页请求继承 `PageParam`
2. 字段必须用 `Annotated[类型, Field(..., description="")]`
3. 禁止直接返回 DO，必须通过 VO
4. 禁止手动赋值（`vo.a = do.a`），用 `model_validate`
5. 禁止在 VO 中写业务逻辑方法
6. RespVO 禁止包含密码、盐值等敏感字段
7. examples key 必须 camelCase，id 固定 `1024`
8. `model_config` 写在所有字段定义之后
9. 文件头 docstring 必须有（≤6 行）

## 活参考

> `module_demo/controller/admin/probe/vo/probe_resp_vo.py`
> `module_demo/controller/admin/probe/vo/probe_save_req_vo.py`
> `module_demo/controller/admin/probe/vo/probe_page_req_vo.py`
> `module_demo/controller/admin/playground/vo/playground_resp_vo.py`
