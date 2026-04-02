from pydantic import BaseModel, ConfigDict


class CacheKey(BaseModel):
    """缓存键定义模型"""

    model_config = ConfigDict(frozen=True)

    key: str
    remark: str
    tenant_aware: bool = False
    default_ttl: int | None = None
