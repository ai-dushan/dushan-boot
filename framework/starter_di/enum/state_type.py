from enum import Enum


class StateType(Enum):
    """状态类型枚举"""
    APPLICATION = "application"
    MODULE = "module"
    INFRASTRUCTURE = "infrastructure"
    SERVICE = "service"
    CACHE = "cache"
    DATABASE = "database"
    REDIS = "redis"
    MESSAGE_QUEUE = "message_queue"
    WEBSOCKET = "websocket"
    CUSTOM = "custom"
    JOB = "scheduler"
    PROTECTION = "protection"
    BIZ_LOG = "biz_log"
    TENANT = "tenant"
    AUTH = "auth"
    AI = "ai"
