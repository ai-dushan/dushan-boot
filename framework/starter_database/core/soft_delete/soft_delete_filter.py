"""逻辑删除 SQL 自动过滤器。

监听 SQLAlchemy ``do_orm_execute`` 事件，对所有 SELECT 语句自动追加
``WHERE deleted = False``。与 TenantFilter 同一套机制，架构统一。

对于 UPDATE/DELETE(逻辑) 语句也会追加 ``WHERE deleted = False``，
确保不会操作到已删除的数据。
"""

from typing import cast

from loguru import logger
from sqlalchemy import event
from sqlalchemy.orm import ORMExecuteState, Session
from sqlalchemy.sql.expression import Select as SQLAlchemySelectObject, Update as SQLAlchemyUpdateObject

from framework.starter_database.core.soft_delete.soft_delete_context import SoftDeleteContext
from framework.starter_di.decorators.components import framework


@framework
class SoftDeleteFilter:
    """SQLAlchemy 逻辑删除自动过滤器"""

    def __init__(self):
        self._initialized: bool = False

    def init_filter(self) -> None:
        """初始化过滤器，注册 SQLAlchemy 事件监听"""
        if self._initialized:
            return

        event.listen(Session, "do_orm_execute", self._do_orm_execute_handler, propagate=True)
        self._initialized = True
        logger.info("【SoftDeleteFilter】逻辑删除过滤器初始化完成")

    def _do_orm_execute_handler(self, orm_execute_state: ORMExecuteState) -> None:
        """SQLAlchemy ORM 执行事件处理器"""
        # 如果上下文标记了忽略（@IncludeDeleted），直接放行
        if SoftDeleteContext.is_ignore():
            return

        stmt = orm_execute_state.statement

        if isinstance(stmt, SQLAlchemySelectObject):
            self._apply_select_filter(orm_execute_state)
        elif isinstance(stmt, SQLAlchemyUpdateObject):
            self._apply_update_filter(orm_execute_state)

    def _apply_select_filter(self, orm_execute_state: ORMExecuteState) -> None:
        """对 SELECT 语句追加 WHERE deleted = False"""
        original_stmt = cast(SQLAlchemySelectObject, orm_execute_state.statement)
        modified_stmt = original_stmt

        for entity_class in self._extract_entities_from_select(modified_stmt):
            if hasattr(entity_class, "deleted"):
                deleted_attr = getattr(entity_class, "deleted")
                modified_stmt = modified_stmt.where(deleted_attr.is_(False))

        if modified_stmt is not original_stmt:
            orm_execute_state.statement = modified_stmt

    def _apply_update_filter(self, orm_execute_state: ORMExecuteState) -> None:
        """对 UPDATE 语句追加 WHERE deleted = False（防止操作已删除数据）"""
        original_stmt = cast(SQLAlchemyUpdateObject, orm_execute_state.statement)

        # 从 UPDATE 语句提取目标实体
        entity = getattr(original_stmt, "entity_description", None)
        entity_class = entity.get("entity") if isinstance(entity, dict) else None

        if entity_class is None:
            table = getattr(original_stmt, "table", None)
            if table is not None and hasattr(table, "mapper"):
                entity_class = table.mapper.class_

        if entity_class is not None and hasattr(entity_class, "deleted"):
            deleted_attr = getattr(entity_class, "deleted")
            modified_stmt = original_stmt.where(deleted_attr.is_(False))
            orm_execute_state.statement = modified_stmt

    @staticmethod
    def _extract_entities_from_select(select_stmt: SQLAlchemySelectObject) -> set[type]:
        """从 SELECT 语句中提取 ORM 实体类"""
        entities: set[type] = set()

        # 从 column_descriptions 提取
        column_descriptions = getattr(select_stmt, "column_descriptions", [])
        for col in column_descriptions:
            entity = col.get("entity")
            if entity is not None and hasattr(entity, "__mapper__"):
                entities.add(entity)

        # 从 FROM 子句提取（JOIN 场景）
        get_final_froms = getattr(select_stmt, "get_final_froms", lambda: [])
        for from_clause in get_final_froms():
            if hasattr(from_clause, "mapper") and hasattr(from_clause.mapper, "class_"):
                entities.add(from_clause.mapper.class_)
            elif hasattr(from_clause, "left") and hasattr(from_clause, "right"):
                left = getattr(from_clause, "left", None)
                right = getattr(from_clause, "right", None)
                if left and hasattr(left, "mapper"):
                    entities.add(left.mapper.class_)
                if right and hasattr(right, "mapper"):
                    entities.add(right.mapper.class_)

        return entities
