"""
数据分页器
=========
Role: 对 SQLAlchemy Select 执行 count + limit/offset 分页
Deps: PageParam / PageResult / ReadMapper
Called-by: Service 层分页查询
"""

from typing import Any, TypeVar

from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from framework.common.exception.exceptions.illegal_argument_exception import (
    IllegalArgumentException,
)
from framework.common.page.constants.page_size_constants import PAGE_SIZE_MAX
from framework.common.page.dto.page_param import PageParam
from framework.common.page.dto.page_result import PageResult
from framework.common.page.protocol.read_mapper import ReadMapper

T = TypeVar("T")


class DataPaginator:
    """数据分页器"""

    @classmethod
    async def paginate_query(
        cls,
        session: AsyncSession,
        base_query: Select,
        page_no: int | None = None,
        page_size: int | None = None,
        page_param: PageParam | None = None,
        mapper: ReadMapper[T] | None = None,
    ) -> PageResult[T]:
        """对 SQLAlchemy Select 进行分页，page_size=0 时不分页返回全部"""

        if page_param is not None:
            page_no = page_param.page_no if page_no is None else page_no
            page_size = page_param.page_size if page_size is None else page_size

        if page_no is None:
            page_no = 1
        if page_size is None:
            page_size = 10

        if page_no < 1:
            raise IllegalArgumentException(msg="page_no 必须 >= 1")
        if page_size < 0:
            raise IllegalArgumentException(msg="page_size 必须 >= 0（0 表示不分页）")
        if page_size > PAGE_SIZE_MAX:
            raise IllegalArgumentException(msg=f"page_size 最大为 {PAGE_SIZE_MAX}")

        fetch_all = page_size == 0

        # 1) count
        count_query = base_query.with_only_columns(func.count()).order_by(None)
        total_val = await session.scalar(count_query)
        total = int(total_val or 0)

        if total <= 0:
            return PageResult.empty(total=0)

        # 2) list
        records: list[T] = []
        if fetch_all:
            if mapper is not None:
                records = await mapper.read(base_query)
            else:
                records = list((await session.scalars(base_query)).all())
            return PageResult(list=records, total=total)

        if page_size > 0:
            offset = cls._calc_offset(page_no, page_size)
            paginated_query = base_query.limit(page_size).offset(offset)
            if mapper is not None:
                records = await mapper.read(paginated_query)
            else:
                records = list((await session.scalars(paginated_query)).all())

        return PageResult(list=records, total=total)

    @classmethod
    def get_paginated_response(
        cls,
        page_result: PageResult[Any],
        model_class: type[T],
    ) -> PageResult[T]:
        """将 PageResult 的元素转成指定 Pydantic 模型"""
        converted_list = [model_class.model_validate(item) for item in page_result.list]
        return PageResult[model_class](list=converted_list, total=page_result.total)

    @classmethod
    def build_page_result_response(
        cls, data_list: list[Any], total: int
    ) -> PageResult[Any]:
        return PageResult(list=data_list, total=total)

    @staticmethod
    def _calc_offset(page_no: int, page_size: int) -> int:
        """计算分页 offset"""
        return (page_no - 1) * page_size
