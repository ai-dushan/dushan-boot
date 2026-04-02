# 枚举类编写规范

**通用枚举**: `framework/common/enums/`（跨模块共用）
**业务枚举**: `module_xxx/enums/{子业务}/{entity}_enum.py`（模块内使用）

## 目录结构

```
module_xxx/enums/
├── {子业务}/
│   └── {entity}_enum.py
└── error_code_constants.py
```

## 约束

1. 继承 `BaseEnum`，不直接继承 `Enum` 或 `IntEnum`
2. 枚举项至少包含 `(code, label)` 两个参数
3. 类名以 `Enum` 结尾
4. 枚举项名称 `UPPER_SNAKE_CASE`
5. 额外参数用 `@property` 封装，通过 `self.get_arg(index)` 访问
6. 业务判断用 `@classmethod`，命名 `is_xxx` / `get_xxx`
7. 不要在枚举类中写业务逻辑
8. 内置方法（`get_by_code`/`code_to_label` 等）直接用，不要重复实现
9. 含额外参数的枚举必须有 docstring 说明参数格式
10. 文件头 docstring 必须有（≤6 行）

## 活参考

> `module_demo/enums/probe/probe_type_enum.py`
