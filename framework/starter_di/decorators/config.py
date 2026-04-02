import os
from typing import Any, Type, get_type_hints

from loguru import logger

from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiConfigException


class ConfigInject:
    """
    配置注入描述符，从配置中读取值并注入到属性
    """

    def __init__(self, config_key: str, default: Any = None, required: bool = False):
        self.config_key = config_key
        self.default = default
        self.required = required
        self._cached_value = None
        self._loaded = False

    def __set_name__(self, owner, name):
        self.name = name
        self._private_name = f"_config_{name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self

        # 懒加载配置值
        if not self._loaded:
            self._load_config_value(owner)

        return getattr(instance, self._private_name, self._cached_value)

    def __set__(self, instance, value):
        setattr(instance, self._private_name, value)

    def _load_config_value(self, owner_class: Type):
        """从配置系统加载值"""
        try:
            # 获取类型提示
            type_hints = get_type_hints(owner_class)
            expected_type = type_hints.get(self.name, str)

            # 从环境变量读取（可以扩展为更复杂的配置系统）
            env_key = self.config_key.replace('.', '_').upper()
            raw_value = os.getenv(env_key)

            if raw_value is None:
                if self.required:
                    raise DiConfigException(
                        error_code=DiErrorCodeConstants.DI_CONFIG_NOT_FOUND,
                        msg=f"必需的配置项 {self.config_key} 未找到",
                    )
                self._cached_value = self.default
            else:
                # 类型转换
                self._cached_value = self._convert_value(raw_value, expected_type)

            self._loaded = True
            logger.debug(f"【ConfigInject】 加载配置 {self.config_key} = {self._cached_value}")

        except (ValueError, TypeError, OSError, KeyError):
            logger.error(f"【ConfigInject】加载配置 {self.config_key} 失败")
            if self.required:
                raise
            self._cached_value = self.default
            self._loaded = True

    def _convert_value(self, value: str, target_type: Type) -> Any:
        """类型转换"""
        if target_type == str:
            return value
        elif target_type == int:
            return int(value)
        elif target_type == float:
            return float(value)
        elif target_type == bool:
            return value.lower() in ('true', '1', 'yes', 'on')
        elif target_type == list:
            return value.split(',')
        else:
            # 对于复杂类型，返回字符串
            return value


def inject_config(config_key: str, default: Any = None, required: bool = False):
    """
    配置注入装饰器，用于方法参数注入
    """

    def decorator(method):
        def wrapper(self, *args, **kwargs):
            # 获取配置值
            env_key = config_key.replace('.', '_').upper()
            raw_value = os.getenv(env_key)

            if raw_value is None:
                if required:
                    raise DiConfigException(
                        error_code=DiErrorCodeConstants.DI_CONFIG_NOT_FOUND,
                        msg=f"必需的配置项 {config_key} 未找到",
                    )
                config_value = default
            else:
                # 简单的类型推断
                try:
                    # 尝试转换为数字
                    if '.' in raw_value:
                        config_value = float(raw_value)
                    else:
                        config_value = int(raw_value)
                except ValueError:
                    # 尝试转换为布尔值
                    if raw_value.lower() in ('true', 'false'):
                        config_value = raw_value.lower() == 'true'
                    else:
                        config_value = raw_value

            # 调用原方法，传入配置值
            return method(self, config_value, *args, **kwargs)

        return wrapper

    return decorator


class ConfigRegistry:
    """配置注册表，管理所有配置注入"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._config_cache = {}
        return cls._instance

    def get_config(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        if key in self._config_cache:
            return self._config_cache[key]

        env_key = key.replace('.', '_').upper()
        value = os.getenv(env_key, default)
        self._config_cache[key] = value
        return value

    def set_config(self, key: str, value: Any):
        """设置配置值（主要用于测试）"""
        self._config_cache[key] = value
        env_key = key.replace('.', '_').upper()
        os.environ[env_key] = str(value)

    def clear_cache(self):
        """清除配置缓存"""
        self._config_cache.clear()


config_registry = ConfigRegistry()
