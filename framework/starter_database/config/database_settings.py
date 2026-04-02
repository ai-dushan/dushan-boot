"""数据库配置 — 从 .env 加载，默认 SQLite"""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    """数据库配置"""

    db_type: Literal["sqlite", "mysql", "postgresql"] = Field(default="sqlite", description="数据库类型")

    # SQLite 默认路径（相对于项目根目录）
    sqlite_path: str = Field(default="server/data/app.db", description="SQLite 数据库文件路径")

    # 通用连接 URL（mysql/postgresql 时使用，SQLite 自动生成）
    url: str = Field(default="", description="数据库连接 URL（留空则根据 db_type 自动生成）")

    echo: bool = Field(default=False, description="SQL 日志输出")
    pool_size: int = Field(default=5, description="连接池大小")
    max_overflow: int = Field(default=10, description="最大溢出连接数")
    pool_recycle: int = Field(default=3600, description="连接复用时间(秒)")
    pool_timeout: int = Field(default=30, description="获取连接超时(秒)")

    slow_query_threshold_ms: int = Field(default=500, description="慢查询阈值（毫秒）")

    model_config = {"env_prefix": "DB_"}
