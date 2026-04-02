from loguru import logger

from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiRegistrationException


class ComponentRegistry:
    """组件注册表"""

    def __init__(self):
        self._registry: list[tuple[str, type, type, str | None]] = []

    def register(self, category: str, key: type, cls: type, scope: str | None = None):
        """注册组件到容器"""
        existing_entries = [entry for entry in self._registry if entry[1] == key]

        if existing_entries:
            existing_entry = existing_entries[0]
            existing_cls = existing_entry[2]

            new_has_conditions = hasattr(cls, "__di_conditions__") and cls.__di_conditions__
            existing_has_conditions = hasattr(existing_cls, "__di_conditions__") and existing_cls.__di_conditions__

            if new_has_conditions:
                logger.info(f"【ComponentRegistry】条件注册覆盖: {key.__name__} -> {cls.__name__}")
                self._registry = [entry for entry in self._registry if entry[1] != key]
            elif existing_has_conditions:
                logger.info(f"【ComponentRegistry】无条件注册覆盖条件注册: {key.__name__} -> {cls.__name__}")
                self._registry = [entry for entry in self._registry if entry[1] != key]
            else:
                logger.warning(f"【ComponentRegistry】重复注册接口: {key.__name__}")
                raise DiRegistrationException(
                    error_code=DiErrorCodeConstants.DI_DUPLICATE_REGISTRATION,
                    msg=f"Interface {key.__name__} is already registered with {existing_cls.__name__}",
                )

        component_info = (category, key, cls, scope)
        self._registry.append(component_info)

    def get_all(self) -> list[tuple[str, type, type, str | None]]:
        """获取所有注册组件"""
        return self._registry

    def clear(self):
        """清空注册表"""
        self._registry.clear()
