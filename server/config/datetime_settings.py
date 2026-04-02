"""日期时间配置 — 从环境变量加载

职责：管理时区、日期格式等配置
依赖：pydantic-settings
被调用：DateUtils
"""

from pydantic import Field
from pydantic_settings import BaseSettings


class DateTimeSettings(BaseSettings):
    """日期时间配置"""

    timezone: str = Field(default="Asia/Shanghai", description="时区")
    format: str = Field(default="%Y-%m-%d %H:%M:%S", description="日期时间格式")
    date_format: str = Field(default="%Y-%m-%d", description="日期格式")
    month_format: str = Field(default="%Y-%m", description="月份格式")
    year_format: str = Field(default="%Y", description="年份格式")

    model_config = {"env_prefix": "DATETIME_"}
