from framework.starter_di.core.state.state_key import StateKey
from framework.starter_di.enum.state_type import StateType


class CoreStateKeys:
    """核心状态键定义"""

    # 应用管理器
    APP_MANAGER = StateKey[object]("app_manager", StateType.APPLICATION)
    APPLICATION_CONTAINER = StateKey[object]("application_container", StateType.APPLICATION)
