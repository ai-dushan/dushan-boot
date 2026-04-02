# Convert 层编写规范

**路径**: `module_xxx/convert/{子业务}/{entity}_convert.py`
**职责**: 不同数据对象之间的纯转换，禁止业务逻辑/DB 操作/外部调用

## 何时需要 Convert

- 单 DO→VO 字段完全对应 → 直接 `model_validate`，不需要 Convert
- 列表 DO→VO → `Convert.convert_list`
- 分页 DO→VO → `DataPaginator.get_paginated_response`
- 多 DO 组合 / model_validate+手补字段 → **需要 Convert**

## 约束

1. 所有方法 `@staticmethod`，禁止实例状态
2. 只做数据映射，禁止业务逻辑/DB 操作/外部调用
3. 类名 `{Entity}Convert`，一个 Convert 对应一个业务域
4. 列表转换用列表推导 + 单元素 convert
5. 私有辅助方法前缀 `_`
6. 方法命名：`convert` / `convert_list` / `convert_{语义}`
7. 简单场景禁止写 Convert，直接用 `model_validate` / `DataPaginator`
8. 文件头 docstring 必须有（≤6 行）

## 活参考

> `module_demo/convert/probe/probe_convert.py`
