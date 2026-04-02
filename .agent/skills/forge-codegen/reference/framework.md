# Framework Starter 组件编写规范

## 目录骨架

```
starter_xxx/
├── config/           # 配置类（必须有）
│   ├── {xxx}_config_builder.py
│   └── {xxx}_settings.py
├── starter/          # 自动装配入口（必须有）
│   └── {xxx}_starter.py
├── spi/              # SPI Protocol（供 module 实现）
├── handler/          # 核心处理器
├── decorator/        # 装饰器
├── service/          # 组件内部服务
├── exception/        # 自定义异常 + error_code_constants
├── model/            # 内部数据模型
├── enum/             # 组件内部枚举
├── constant/         # 常量定义
├── state/            # 运行时状态管理
└── utils/            # 工具函数
```

## 约束

1. 单一职责：每个文件只包含一个 public class（工具类除外）
2. 目录结构：必须包含 `config/` + `starter/`，其余按需创建
3. SPI 暴露：对外 Protocol 放 `spi/`，使用 `@runtime_checkable`
4. 零业务依赖：禁止 `import module_xxx`（单向依赖原则）
5. 配置管理：使用 ConfigBuilder 模式，禁止硬编码默认值散落
6. 生命周期：`starter/` 的 AutoConfiguration 负责 init/shutdown
7. 异常封装：自定义异常 + `error_code_constants` 模式
8. 日志规范：使用 `loguru.logger`，禁止 `print`
9. 文件头 docstring 必须有（Role + Deps + Called-by，≤6 行）
10. 文件 ≤ 500 行，方法 ≤ 50 行
11. 类型注解完整：所有参数 + 返回值
12. 文件名 = `{starter前缀}_{角色后缀}.py`
13. 类名 = PascalCase(文件名)，一文件一类

## 活参考

> `framework/starter_di/`（DI 容器）
> `framework/starter_database/`（数据库）
> `framework/starter_job/`（定时任务）
> `framework/starter_scanner/`（组件扫描）
