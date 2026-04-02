# DO 编写规范

**路径**: `module_xxx/dal/dataobject/{子业务}/{entity}_do.py`

## 继承选择

- `BaseDO` — 不需要租户隔离（全局表）

> BaseDO 预置字段（id/creator/create_time/updater/update_time/deleted）由框架自动填充，禁止重复定义

## 目录结构

```
module_xxx/dal/dataobject/
├── {entity}/
│   └── {entity}_do.py
```

## 约束

1. 继承 `BaseDO`，禁止直接继承 `Base`
2. 禁止重复定义 BaseDO 预置字段（id/creator/create_time/updater/update_time/deleted）
3. `__tablename__` 使用 `模块_表名` 蛇形命名
4. `__table_args__` 必须包含 `comment`
5. 每个字段必须有 `comment`，枚举字段标注 `【XxxEnum】`
6. 使用 SQLAlchemy 2.0 风格：`Mapped[类型]` + `mapped_column()`
7. DO 只做表结构映射，禁止包含业务逻辑方法
8. status 字段用 `default=CommonStatusEnum.ENABLE.code`，禁止硬编码 `0`
9. nullable=True 的字段，Mapped 类型标注为 `Mapped[str | None]`，default 用 `None`
10. 文件头 docstring 必须有（≤6 行含职责/依赖/被调用）

## 活参考

> `module_demo/dal/dataobject/probe/probe_do.py`
