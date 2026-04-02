from framework.starter_cache.model.cache_key_model import CacheKey
from framework.starter_scanner.annotation.decorators import ComponentScanner

__all__ = ["cache_key_container", "CacheKey"]

_create = ComponentScanner.create_component_decorator

cache_key_container = _create("cache_key_container", system="cache")
