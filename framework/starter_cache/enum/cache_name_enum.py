from framework.common.enums.base_enum import BaseEnum


class CacheNameEnum(BaseEnum):
    DEFAULT = ("default", "默认")
    CUSTOM = ("custom", "自定义")
    SESSIONS = ("sessions", "会话")
    TASK_QUEUE = ("task_queue", "任务队列")
    SERVER = ("server", "服务")
    TEST_CACHE = ("test_cache", "测试缓存")
