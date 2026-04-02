from typing import Any

from framework.common.config.env_loader import EnvLoader
from framework.starter_di.config.di_settings import DiSettings


class DiConfigBuilder:
    @classmethod
    def _get_config(cls) -> DiSettings:
        """获取DI配置实例"""
        return EnvLoader.get_config(DiSettings)

    @classmethod
    def get_property(cls, key: str, default_value: Any = None) -> Any:
        """获取自定义属性"""
        config = cls._get_config()
        return config.custom_properties.get(key, default_value)

    @classmethod
    def set_property(cls, key: str, value: Any) -> None:
        """设置自定义属性"""
        config = cls._get_config()
        config.custom_properties[key] = value

    @classmethod
    def is_profile_active(cls, profile: str) -> bool:
        """检查配置文件是否激活"""
        config = cls._get_config()
        return profile in config.active_profiles

    @classmethod
    def add_active_profile(cls, profile: str) -> None:
        """添加激活的配置文件"""
        config = cls._get_config()
        if profile not in config.active_profiles:
            config.active_profiles.append(profile)

    @classmethod
    def remove_active_profile(cls, profile: str) -> None:
        """移除激活的配置文件"""
        config = cls._get_config()
        if profile in config.active_profiles:
            config.active_profiles.remove(profile)
