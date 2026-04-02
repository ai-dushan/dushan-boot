"""
错误码注册中心
=============
Role: 收集 @error_code 类的 ErrorCode 实例，启动时冲突检测
Deps: ErrorCode
Called-by: scanner 回调 / ExceptionThrower
"""

from loguru import logger

__all__ = ["ErrorCodeRegistry"]

from framework.common.exception.core.error_code import ErrorCode


class ErrorCodeRegistry:
    """
    错误码注册中心。

    在 scanner 扫描完成后，遍历所有带 @error_code 装饰器的常量类，
    收集所有 ErrorCode 实例并进行冲突检测。

    用途：
        1. 启动时冲突检测（fail-fast）
        2. 运行时通过 code 查找 ErrorCode
        3. 支持自动生成错误码文档
    """

    # code → (class_name, attr_name, ErrorCode)
    _registry: dict[int, tuple[str, str, ErrorCode]] = {}
    _initialized: bool = False

    @classmethod
    def register_class(cls, source_class: type) -> int:
        """扫描一个错误码常量类，注册所有 ErrorCode 属性"""
        count = 0
        class_name = source_class.__name__

        for name in dir(source_class):
            if name.startswith("_"):
                continue
            value = getattr(source_class, name, None)
            if not isinstance(value, ErrorCode):
                continue

            existing = cls._registry.get(value.code)
            if existing is not None and existing[0] != class_name:
                # 延迟导入避免循环依赖
                from framework.common.exception.exceptions.configuration_exception import (
                    ConfigurationException,
                )

                raise ConfigurationException(
                    msg=(
                        f"错误码冲突: {value.code} 被 "
                        f"{existing[0]}.{existing[1]} 和 "
                        f"{class_name}.{name} 同时使用"
                    )
                )

            cls._registry[value.code] = (class_name, name, value)
            count += 1

        if count > 0:
            cls._initialized = True
        return count

    @classmethod
    def register_all(cls, classes: list) -> None:
        """批量注册错误码常量类（通常由 scanner 回调调用）。"""
        total = 0
        for klass in classes:
            total += cls.register_class(klass)
        cls._initialized = True
        logger.info(
            f"【ErrorCodeRegistry】初始化完成，共注册 {total} 个错误码，来自 {len(classes)} 个常量类"
        )

    @classmethod
    def get_by_code(cls, code: int) -> ErrorCode | None:
        """通过错误码数值查找 ErrorCode 实例"""
        entry = cls._registry.get(code)
        return entry[2] if entry else None

    @classmethod
    def get_all(cls) -> dict[int, ErrorCode]:
        """获取所有已注册的错误码"""
        return {code: entry[2] for code, entry in cls._registry.items()}

    @classmethod
    def get_all_detail(cls) -> dict[int, tuple[str, str, ErrorCode]]:
        """获取所有已注册的错误码详情（含来源信息）"""
        return dict(cls._registry)

    @classmethod
    def is_initialized(cls) -> bool:
        """注册中心是否已初始化"""
        return cls._initialized

    @classmethod
    def reset(cls) -> None:
        """重置注册中心（仅用于测试）"""
        cls._registry.clear()
        cls._initialized = False
