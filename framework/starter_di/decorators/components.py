from framework.starter_di.decorators.component_registry import ComponentRegistry
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_di.decorators.inject_utils import _auto_inject_annotated_fields
from framework.starter_scanner.annotation.decorators import ComponentScanner

__all__ = [
    "Inject",
    "ComponentRegistry",
    "service",
    "mapper",
    "dao",
    "framework",
    "util",
    "websocket",
    "redis",
    "config_builder",
    "bootstrap",
]
_create = ComponentScanner.create_component_decorator

# 原始装饰器
_original_service = _create("service", system="di")
_original_mapper = _create("mapper", system="di")
_original_dao = _create("dao", system="di")
_original_framework = _create("framework", system="di")
_original_util = _create("util", system="di")
_original_websocket = _create("websocket", system="di")
_original_redis = _create("redis", system="di")
_original_config_builder = _create("config_builder", system="di")
_original_bootstrap = _create("bootstrap", system="di")


def _create_annotated_aware_decorator(original_decorator):
    """创建支持Annotated类型注解的装饰器"""

    def enhanced_decorator(_cls=None, **kwargs):
        def wrapper(cls):
            # 首先应用原始装饰器
            decorated_cls = original_decorator(cls, **kwargs)
            # 然后自动处理Annotated字段
            return _auto_inject_annotated_fields(decorated_cls)

        if _cls is None:
            return wrapper
        return wrapper(_cls)

    return enhanced_decorator


# 创建增强版装饰器
service = _create_annotated_aware_decorator(_original_service)
mapper = _create_annotated_aware_decorator(_original_mapper)
dao = _create_annotated_aware_decorator(_original_dao)
framework = _create_annotated_aware_decorator(_original_framework)
util = _create_annotated_aware_decorator(_original_util)
websocket = _create_annotated_aware_decorator(_original_websocket)
redis = _create_annotated_aware_decorator(_original_redis)
config_builder = _create_annotated_aware_decorator(_original_config_builder)
bootstrap = _create_annotated_aware_decorator(_original_bootstrap)
