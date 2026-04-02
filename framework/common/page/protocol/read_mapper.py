"""读取映射器协议

职责：定义分页查询的读取映射器接口
依赖：SQLAlchemy Select
被调用：DataPaginator
"""

from typing import Generic, TypeVar

from sqlalchemy.sql import Select

T = TypeVar("T")


class ReadMapper(Generic[T]):
    """读取映射器协议 — 用于将 SQLAlchemy Select 结果映射为业务对象"""

    async def read(self, query: Select) -> list[T]:
        """执行查询并返回映射后的对象列表"""
        ...
