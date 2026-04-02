"""
探针 DO
======
Role: 映射 demo_probe 表结构，记录每次框架能力测试结果
Deps: BaseDO
Called-by: ProbeMapper
"""

from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from framework.common.enums.common_status_enum import CommonStatusEnum
from framework.starter_database.core.model.base_do import BaseDO


class ProbeDO(BaseDO):
    """探针数据对象"""

    __tablename__ = "demo_probe"
    __table_args__ = {"comment": "Demo - 探针测试记录表"}

    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="探针名称")
    probe_type: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="探针类型【ProbeTypeEnum】"
    )
    status: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=CommonStatusEnum.ENABLE.code,
        comment="状态【CommonStatusEnum】",
    )
    result: Mapped[str | None] = mapped_column(
        Text, nullable=True, default=None, comment="测试结果（JSON 格式）"
    )
    duration_ms: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="执行耗时（毫秒）"
    )
    sort: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="排序值"
    )
