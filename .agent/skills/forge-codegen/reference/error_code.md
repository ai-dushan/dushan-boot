# 错误码编写规范

**业务错误码**: `module_xxx/enums/error_code_constants.py`
**框架错误码**: `framework/starter_xxx/exception/xxx_error_code_constants.py`
**国际化目录**: `framework/common/i18n/locales/{scope}/{lang}.json`

## 编号规则

- **框架级（7 位）**: `1_XXX_YYY`（模块编号 + 序号）
- **业务级（10 位）**: `1_XXX_YYY_ZZZ`（模块编号 + 功能分组 + 序号）

## 异常类选择

- `ServiceException` — 业务校验失败
- `NotFoundException` — 资源不存在
- `IllegalArgumentException` — 请求参数错误

## 约束

1. 所有错误码常量类必须加 `@error_code` 装饰器
2. 所有 ErrorCode 必须同时提供 `msg` 和 `message_key`（关键字参数形式）
3. 错误码 code 全局唯一，`ErrorCodeRegistry` 启动时自动检测冲突
4. 常量名 `UPPER_SNAKE_CASE`，含义清晰
5. 占位符用 `{}`，`ServiceException` 内部自动 `format` 替换
6. msg 面向用户，简洁中文，不含堆栈或技术细节
7. 新增或修改错误码后，同步更新 i18n JSON（zh-CN + en）
8. 按功能分组，注释标明错误码区间
9. 新建模块时先申请模块编号，避免与已分配编号冲突

## 活参考

> `module_demo/enums/error_code_constants.py`
