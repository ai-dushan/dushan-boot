"""
VO 基类
======
Role: 全局 VO 基类，提供 camelCase 别名生成 + 脱敏字段拦截 + 跨表字段排除 + 序列化快捷方法
Deps: pydantic / loguru
Called-by: 所有业务 VO（ReqVO / RespVO / QueryVO）继承此类
"""
from typing import Any, ClassVar

from loguru import logger
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class BaseVO(BaseModel):
    """基础 VO 类"""

    model_config = ConfigDict(
        # 忽略 schema 生成
        arbitrary_types_allowed=True,
        # 设置为 True 时，Pydantic 会自动将模型转换为字典
        from_attributes=True,
        # 字符串类型自动去除前后空格
        str_strip_whitespace=True,
        # 添加以下配置以支持字段名映射
        populate_by_name=True,
        # 添加别名生成器，自动将snake_case转换为camelCase
        alias_generator=to_camel,
    )

    _desensitized_fields: ClassVar[dict[str, str]] = {}
    """
    声明式脱敏字段映射：{字段名: 脱敏标记字符}

    子类声明后，BaseVO 自动在 model_post_init 中：
    1. 检测字段值是否包含脱敏标记
    2. 将该字段值置为 None 并从 model_fields_set 中移除（标记为 unset）
    3. 使 to_update_dict() / model_dump(exclude_unset=True) 自然排除该字段

    用法示例::

        class ProviderUpdateReqVO(BaseVO):
            _desensitized_fields: ClassVar[dict[str, str]] = {"api_key": "****"}
    """

    _CROSS_TABLE_FIELDS: ClassVar[set[str]] = set()
    """
    声明式跨表字段集合（不属于主实体/DO 的字段）

    子类声明后，to_entity_dict() 自动排除这些字段，
    Service 层无需硬编码 exclude。

    用法示例::

        class ProviderCreateReqVO(BaseVO):
            api_keys: list[str] | None = None       # → ai_provider_key
            subscription: SubscriptionVO | None = None  # → ai_provider_subscription
            _CROSS_TABLE_FIELDS: ClassVar[set[str]] = {"api_keys", "subscription"}
    """

    def model_post_init(self, __context) -> None:
        super().model_post_init(__context)
        for field_name, mask_char in self._desensitized_fields.items():
            value = getattr(self, field_name, None)
            if isinstance(value, str) and mask_char in value:
                logger.debug(f"【BaseVO】拦截脱敏值回写：{self.__class__.__name__}.{field_name}")
                object.__setattr__(self, field_name, None)
                self.model_fields_set.discard(field_name)

    def to_entity_dict(self) -> dict[str, Any]:
        """提取属于主实体的字段（排除跨表字段 + 未提交字段）

        自动排除 _CROSS_TABLE_FIELDS 中声明的跨表字段，
        并使用 exclude_unset=True 排除前端未提交的字段。
        """
        return self.model_dump(exclude_unset=True, exclude=self._CROSS_TABLE_FIELDS or None)

    def to_update_dict(self) -> dict[str, Any]:
        """生成更新字典，仅包含前端实际提交的字段（排除未设置的字段）"""
        return self.model_dump(exclude_unset=True)

    def to_response(self) -> dict[str, Any]:
        """序列化为 camelCase dict，用于 Controller 层返回 Response"""
        return self.model_dump(by_alias=True)

    @classmethod
    def list_to_response(cls, items: list["BaseVO"]) -> list[dict[str, Any]]:
        """批量序列化为 camelCase dict 列表"""
        return [item.to_response() for item in items]
