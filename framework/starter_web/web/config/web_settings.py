"""
Web 应用配置 — 定义 API 端点和前端 UI 配置。

职责：API 前缀配置 / 前端 URL 配置
依赖：pydantic-settings
被调用：WebConfigBuilder
"""

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class ApiConfig(BaseSettings):
    """单个API端点配置"""

    prefix: str = Field(..., min_length=1, description="API 路径前缀")
    controller: str = Field(..., min_length=1, description="Controller 扫描包路径")

    @field_validator("prefix")
    @classmethod
    def validate_prefix(cls, v: str) -> str:
        """确保 prefix 以 / 开头"""
        v = v.strip()
        if not v:
            raise ValueError("API prefix 不能为空")
        if not v.startswith("/"):
            v = f"/{v}"
        return v

    @field_validator("controller")
    @classmethod
    def validate_controller(cls, v: str) -> str:
        """确保 controller 不为空"""
        v = v.strip()
        if not v:
            raise ValueError("Controller 路径不能为空")
        return v


class UiConfig(BaseSettings):
    """前端UI配置"""

    url: str | None = Field(default="", description="前端访问URL")


class WebSettings(BaseSettings):
    """Web应用配置"""

    admin_api: ApiConfig = Field(
        default_factory=lambda: ApiConfig(prefix="/admin-api", controller="**.controller.admin.**"),
        description="管理后台API配置",
    )

    admin_ui: UiConfig = Field(default_factory=lambda: UiConfig(url=""), description="管理后台前端配置")

    model_config = {"env_prefix": "WEB_"}

    def get_api_prefixes(self) -> list[str]:
        """获取所有API前缀列表"""
        return [self.admin_api.prefix]
