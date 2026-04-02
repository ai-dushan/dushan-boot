"""
探针类型枚举
==========
Role: 定义探针测试的 framework starter 类型及其元数据
Deps: BaseEnum
Called-by: ProbeDO / PlaygroundController / PlaygroundServiceImpl
"""

from framework.common.enums.base_enum import BaseEnum


class ProbeTypeEnum(BaseEnum):
    """
    探针类型枚举（code, label, method_name, icon）

    extra[0] = Service 方法名（PlaygroundServiceImpl.test_xxx）
    extra[1] = 图标
    """

    DI = (1, "DI 容器", "test_di", "💉")
    DATABASE = (2, "数据库", "test_database", "🗄️")
    CACHE = (3, "缓存", "test_cache", "⚡")
    EVENT = (4, "事件总线", "test_event", "📢")
    WEBSOCKET = (5, "WebSocket", "test_websocket", "🌐")
    SECURITY = (6, "安全", "test_security", "🔐")
    JOB = (7, "定时任务", "test_job", "⏰")
    I18N = (8, "国际化", "test_i18n", "🌍")
    SCANNER = (9, "组件扫描", "test_scanner", "📦")

    @property
    def method_name(self) -> str:
        """获取对应的 Service 方法名"""
        return self.get_arg(0)

    @property
    def icon(self) -> str:
        """获取图标"""
        return self.get_arg(1)

    @classmethod
    def get_starter_list(cls) -> list[dict[str, str]]:
        """获取所有 starter 的展示列表（key, label, icon）"""
        return [
            {"key": member.name.lower(), "label": member.label, "icon": member.icon}
            for member in cls
        ]

    @classmethod
    def get_by_key(cls, starter_key: str) -> "ProbeTypeEnum":
        """通过 starter key（小写名称）获取枚举成员"""
        return cls[starter_key.upper()]
