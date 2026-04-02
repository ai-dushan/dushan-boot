from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from framework.common.utils.date.date_utils import DateUtils
from framework.starter_database.core.model.base_class import Base

_date_utils = DateUtils()


class BaseDO(Base):
    """所有数据库模型的基类，包含审计字段和自增主键"""

    __abstract__ = True

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键ID (自增)")

    creator: Mapped[str] = mapped_column(String(64), default="", comment="创建者")

    create_time: Mapped[datetime] = mapped_column(DateTime, default=_date_utils.now, comment="创建时间")

    updater: Mapped[str] = mapped_column(String(64), default="", comment="更新者")

    update_time: Mapped[datetime] = mapped_column(
        DateTime, default=_date_utils.now, onupdate=_date_utils.now, comment="更新时间"
    )

    deleted: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否删除")
