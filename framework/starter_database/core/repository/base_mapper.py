"""
基础 Mapper — 通用 CRUD 操作。

职责：封装 SQLAlchemy 会话管理 + 提供标准增删改查
"""

from contextlib import asynccontextmanager
from typing import Collection, Generic, TypeVar

from sqlalchemy import Delete, Insert, TextClause, Update, func, inspect, select, update
from sqlalchemy.sql import Select

from framework.common.page.core.data_paginator import DataPaginator
from framework.common.page.dto.page_result import PageResult
from framework.starter_database.core.session.provider import SessionProvider
from framework.starter_database.core.session.session_pool import SessionPool
from framework.starter_di.decorators.components import Inject, framework

T = TypeVar("T")


@framework
class BaseMapper(Generic[T]):
    """基础 Mapper 类"""

    session_provider: SessionProvider = Inject()
    _session_pool: SessionPool = Inject()

    def __init__(self, model: type[T]):
        self.model = model

    @asynccontextmanager
    async def _get_session_scope(self, for_write: bool = False):
        """自动管理 Session 生命周期"""
        session, should_close = self.session_provider.get_session_context(readonly=not for_write)
        try:
            yield session
            if should_close and for_write:
                await session.commit()
        except Exception:
            if should_close:
                await session.rollback()
            raise
        finally:
            if should_close:
                await self._session_pool.release(session, readonly=not for_write)

    async def insert(self, obj: T) -> T:
        async with self._get_session_scope(for_write=True) as session:
            session.add(obj)
            await session.flush()
            return obj

    async def insert_batch(self, objs: list[T]) -> list[T]:
        """批量插入"""
        if not objs:
            return []
        async with self._get_session_scope(for_write=True) as session:
            session.add_all(objs)
            await session.flush()
            return objs

    async def update_by_id(self, obj: T) -> T:
        async with self._get_session_scope(for_write=True) as session:
            merged = await session.merge(obj)
            await session.flush()
            return merged

    async def update_by_condition(self, update_obj: T, *conditions) -> int:
        async with self._get_session_scope(for_write=True) as session:
            mapper = inspect(self.model)
            update_values = {}
            for c in mapper.columns:
                key = c.key
                if key in ("id", "creator", "create_time", "updater", "update_time", "deleted"):
                    continue
                if hasattr(update_obj, key):
                    val = getattr(update_obj, key)
                    if val is not None:
                        update_values[key] = val
            if not update_values:
                return 0
            stmt = (
                update(self.model)
                .where(*conditions)
                .values(**update_values)
                .execution_options(synchronize_session=False)
            )
            result = await session.execute(stmt)
            return result.rowcount

    async def delete_by_id(self, obj_id: int | str) -> int:
        async with self._get_session_scope(for_write=True) as session:
            if hasattr(self.model, "deleted"):
                stmt = update(self.model).where(self.model.id == obj_id).values(deleted=True)
            else:
                from sqlalchemy import delete

                stmt = delete(self.model).where(self.model.id == obj_id)
            result = await session.execute(stmt)
            return result.rowcount

    async def delete_by_ids(self, obj_ids: Collection[int | str]) -> int:
        if not obj_ids:
            return 0
        async with self._get_session_scope(for_write=True) as session:
            if hasattr(self.model, "deleted"):
                stmt = update(self.model).where(self.model.id.in_(obj_ids)).values(deleted=True)
            else:
                from sqlalchemy import delete

                stmt = delete(self.model).where(self.model.id.in_(obj_ids))
            result = await session.execute(stmt)
            return result.rowcount

    async def select_by_id(self, obj_id: int | str) -> T | None:
        async with self._get_session_scope(for_write=False) as session:
            stmt = select(self.model).where(self.model.id == obj_id)
            result = await session.execute(stmt)
            return result.scalars().first()

    async def select_by_ids(self, obj_ids: Collection[int | str]) -> list[T]:
        if not obj_ids:
            return []
        async with self._get_session_scope(for_write=False) as session:
            stmt = select(self.model).where(self.model.id.in_(obj_ids))
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def select_list(self) -> list[T]:
        """查询所有未逻辑删除的记录"""
        async with self._get_session_scope(for_write=False) as session:
            stmt = select(self.model)
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def count(self, *conditions) -> int:
        async with self._get_session_scope(for_write=False) as session:
            stmt = select(func.count()).select_from(self.model)
            if conditions:
                stmt = stmt.where(*conditions)
            result = await session.execute(stmt)
            return result.scalar() or 0

    async def paginate_query(self, stmt: Select, page_no: int, page_size: int) -> PageResult[T]:
        async with self._get_session_scope(for_write=False) as session:
            return await DataPaginator.paginate_query(
                session=session, base_query=stmt, page_no=page_no, page_size=page_size
            )

    async def read(self, stmt):
        """读操作快捷方法"""
        async with self._get_session_scope(for_write=False) as session:
            return await session.execute(stmt)

    async def write(self, stmt):
        """写操作快捷方法"""
        async with self._get_session_scope(for_write=True) as session:
            return await session.execute(stmt)

    async def execute(self, stmt):
        """通用执行（自动判断读写）"""
        is_readonly = not isinstance(stmt, (Insert, Update, Delete))
        if is_readonly and isinstance(stmt, TextClause):
            sql_str = str(stmt).strip().upper()
            is_readonly = sql_str.startswith("SELECT") or sql_str.startswith("WITH")
        async with self._get_session_scope(for_write=not is_readonly) as session:
            return await session.execute(stmt)
