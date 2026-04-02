"""
Web 中间件顺序常量
=================
Role: 定义 Starlette 中间件加载优先级（数值越小越先执行）
Called-by: server/middleware 中间件注册
"""


class WebMiddlewareOrderEnum:
    """
    Web 中间件顺序枚举。
    数值越小，优先级越高（Starlette 逆序加载后，数值最小的最先执行）。
    """

    # 最高优先级 — CORS
    CORS_MIDDLEWARE = -2147483648

    # 请求上下文，保存请求信息
    REQUEST_CONTEXT_MIDDLEWARE = -105

    # 请求体缓存，确保 body 可多次读取
    REQUEST_BODY_CACHE_MIDDLEWARE = -103

    # GZIP 压缩
    GZIP_MIDDLEWARE = 0
