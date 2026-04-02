"""模块配置 — 控制启用的业务模块列表

职责：集中管理 dushan-forge 启用的业务模块
依赖：pydantic-settings
被调用：i18n_step / scanner_step / RouterManager / ModuleSettingsIntegration
"""

from pydantic import Field
from pydantic_settings import BaseSettings


class ModuleSettings(BaseSettings):
    """模块配置"""

    modules_enabled: list[str] = Field(
        default_factory=list,
        description="启用的业务模块列表（Python 包路径）",
    )

    model_config = {"env_prefix": "MODULE_"}
