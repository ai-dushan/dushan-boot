"""
中间件配置 — 定义 Starlette 中间件加载顺序。

职责：中间件注册 + 排序
依赖：WebMiddlewareOrderEnum
被调用：ServerBootstrap
"""

from starlette.middleware import Middleware

from framework.common.enums.web_middleware_order_enum import WebMiddlewareOrderEnum
from framework.starter_web.web.middleware.request_body_cache_middleware import RequestBodyCacheMiddleware
from framework.starter_web.web.middleware.request_context_middleware import RequestContextMiddleware
from server.middleware.middlewares.cors_middleware import CustomCorsMiddleware
from server.middleware.middlewares.gzip_middleware import CustomGzipMiddleware

MIDDLEWARE_CONFIG = [
    # 跨域中间件
    (WebMiddlewareOrderEnum.CORS_MIDDLEWARE, Middleware(CustomCorsMiddleware)),  # type: ignore
    # 请求上下文中间件
    (WebMiddlewareOrderEnum.REQUEST_CONTEXT_MIDDLEWARE, Middleware(RequestContextMiddleware)),  # type: ignore
    # 请求体缓存中间件
    (WebMiddlewareOrderEnum.REQUEST_BODY_CACHE_MIDDLEWARE, Middleware(RequestBodyCacheMiddleware)),  # type: ignore
    # GZIP 压缩
    (WebMiddlewareOrderEnum.GZIP_MIDDLEWARE, Middleware(CustomGzipMiddleware)),  # type: ignore
]
