from typing import Generic, TypeVar

from framework.starter_di.core.state.state_key import StateKey
from framework.starter_di.core.state.state_manager import StateManager
from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiStateException

T = TypeVar("T")


class StateInject(Generic[T]):
    """状态注入描述符"""

    def __init__(self, state_key: StateKey[T]):
        self.state_key = state_key
        self._state_manager = None

    def __set_name__(self, owner, name):
        self.name = name
        self._private_name = f"_{name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self

        if not hasattr(instance, self._private_name) or getattr(instance, self._private_name) is None:
            if self._state_manager is None:
                from framework.starter_di.core.container.container_utils import get_application_context

                app_context = get_application_context()
                self._state_manager = app_context.get_bean(bean_type=StateManager)

            if self._state_manager:
                state_value = self._state_manager.get_state(self.state_key)
                setattr(instance, self._private_name, state_value)
            else:
                if getattr(self.state_key, "required", True):
                    raise DiStateException(
                        error_code=DiErrorCodeConstants.DI_STATE_MANAGER_NOT_READY,
                        msg=f"StateManager 未就绪，无法注入必需状态: {self.state_key}",
                    )
                return None

        return getattr(instance, self._private_name)
