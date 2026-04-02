from starlette.middleware.gzip import GZipMiddleware
from starlette.types import ASGIApp


class CustomGzipMiddleware(GZipMiddleware):
    """自定义GZIP压缩中间件，继承自Starlette的GZipMiddleware"""

    def __init__(self, app: ASGIApp):
        super().__init__(
            app=app,
            minimum_size=1000,  # 最小压缩大小
            compresslevel=9  # 压缩级别
        )
