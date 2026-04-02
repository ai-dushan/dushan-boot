"""数据库状态键定义"""

from framework.starter_database.core.session.provider import SessionProvider
from framework.starter_di.core.state.state_key import StateKey
from framework.starter_di.enum.state_type import StateType

DATABASE_MANAGER_KEY = StateKey[SessionProvider]("database_manager", StateType.DATABASE, description="数据库管理器")

SESSION_PROVIDER_KEY = StateKey[SessionProvider]("session_provider", StateType.DATABASE, description="会话提供者")
