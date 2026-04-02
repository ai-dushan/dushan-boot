from fastapi.middleware.cors import CORSMiddleware
from starlette.types import ASGIApp


class CustomCorsMiddleware(CORSMiddleware):
    """自定义CORS中间件，继承自FastAPI的CORSMiddleware"""

    def __init__(self, app: ASGIApp):
        # 前端页面url
        origins = [
            "http://localhost",
            'http://localhost:80',
            'http://localhost:5777',
            'http://localhost:5666',
            'http://localhost:5888',
        ]

        super().__init__(
            app=app,
            allow_origins=origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
            expose_headers=["*"],
            max_age=86400,  # 预检请求缓存时间(秒)
        )
