from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings


class DiSettings(BaseSettings):
    """
    依赖注入框架的配置模型
    """

    detect_circular_dependencies: bool = Field(default=True, description="是否检测循环依赖")
    enable_aop: bool = Field(default=True, description="是否启用AOP切面功能")
    enable_logging_aspect: bool = Field(default=True, description="是否启用日志切面")
    enable_lifecycle_management: bool = Field(default=True, description="是否启用组件生命周期管理")
    allow_async_post_construct: bool = Field(default=False, description="是否允许 async 的 post_construct")
    active_profiles: list[str] = Field(default_factory=lambda: ["default"], description="激活的配置文件")
    verbose_logging: bool = Field(default=False, description="是否启用详细日志记录")
    custom_properties: dict[str, Any] = Field(default_factory=dict, description="自定义配置属性")

    model_config = {"env_prefix": "DI_"}
