from typing import Any

from sqlalchemy import event

from framework.common.utils.date.date_utils import DateUtils
from framework.starter_database.core.model.base_do import BaseDO
from framework.starter_di.decorators.components import Inject, framework


@framework
class ModelEventListener:
    """模型事件监听器"""

    _date_utils: DateUtils = Inject()

    def __init__(self):
        self._initialized = False

    def init_listeners(self):
        if self._initialized:
            return
        event.listen(BaseDO, "before_insert", self._before_insert, propagate=True)
        event.listen(BaseDO, "before_update", self._before_update, propagate=True)
        self._initialized = True

    def _before_insert(self, mapper: Any, connection: Any, target: BaseDO):
        now = self._date_utils.now()
        if hasattr(target, "create_time"):
            target.create_time = now
        if hasattr(target, "update_time"):
            target.update_time = now

        user_id = self._get_current_user_id()
        if user_id:
            if hasattr(target, "creator"):
                target.creator = user_id
            if hasattr(target, "updater"):
                target.updater = user_id

    def _before_update(self, mapper: Any, connection: Any, target: BaseDO):
        if hasattr(target, "update_time"):
            target.update_time = self._date_utils.now()

        user_id = self._get_current_user_id()
        if user_id and hasattr(target, "updater"):
            target.updater = user_id

    def _get_current_user_id(self) -> str:
        """委托给统一用户上下文处理"""
        from framework.starter_database.core.audit.user_context import UserContext

        return UserContext.get_user_id()
