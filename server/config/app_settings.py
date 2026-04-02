"""应用配置 — 从 .env 加载"""

from pydantic import Field
from pydantic_settings import BaseSettings


class AppSettings(BaseSettings):
    """应用配置"""

    name: str = Field(default="DUSHAN-BOOT", description="应用名称")
    version: str = Field(default="1.0.0", description="应用版本号")
    host: str = Field(default="127.0.0.1", description="主机地址")
    port: int = Field(default=8080, description="端口号")
    debug: bool = Field(default=False, description="调试模式")
    reload: bool = Field(default=True, description="热重载")
    env: str = Field(default="dev", description="环境（dev/prod）")
    auther: str = Field(default="渡山", description="作者")
    root_path: str = Field(default="", description="应用根路径")

    # i18n
    i18n_enabled: bool = Field(default=True, description="启用国际化")
    i18n_default_lang: str = Field(default="zh-CN", description="默认语言")

    model_config = {"env_prefix": "APP_"}
