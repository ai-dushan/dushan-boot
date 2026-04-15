# Mapper 编写规范

**DO 路径**: `module_xxx/dal/dataobject/{entity}/{entity}_do.py`
**Mapper 路径**: `module_xxx/dal/mysql/{entity}/{entity}_mapper.py`

## 目录结构

```
module_xxx/dal/
├── dataobject/{entity}/
│   └── {entity}_do.py
└── mysql/{entity}/
    └── {entity}_mapper.py
```

## 约束

1. 三件套：`@mapper(model=XxxDO)` + `BaseMapper[XxxDO]` + `super().__init__(XxxDO)`
2. `@mapper` 从 DI 导入：`from framework.starter_di.decorators.components import mapper`
3. 自定义读用 `self.read(stmt)`，写用 `self.write(stmt)`
4. 模糊搜索推荐 `.contains(value)`
5. 事务由 Service 层 `@transactional` 控制，Mapper 层禁止添加
6. 禁止 raw SQL 拼接，使用 SQLAlchemy 参数化查询
7. 返回列表 `list(result.scalars().all())`，单条 `result.scalar_one_or_none()`
8. 禁止散装参数：多条件查询必须接收 VO/BO，单一条件除外
9. 禁止使用 `self.model`，自定义查询中直接使用 DO 类名
10. 单条查询统一 `scalar_one_or_none()`，禁止 `.scalars().first()`
11. 文件头 docstring 必须有（≤6 行）
12. **禁止手写 `deleted` 过滤** — `BaseDO.deleted` 由框架 DB 层（Session/BaseMapper）自动处理逻辑删除过滤，Mapper 层 **禁止** 出现 `.where(XxxDO.deleted == False)`
13. **禁止手写 `== True` / `== False` 在业务条件中** — 布尔字段使用 `.is_(True)` / `.is_(False)`（SQLAlchemy 惯例），但 `deleted` 字段完全不需要写

## 活参考

> `module_demo/dal/mysql/probe/probe_mapper.py` — 基础 CRUD
