"""
流式响应工具
===========
Role: SSE 和通用流式响应快捷构造
Deps: StreamingResponse
Called-by: AI Chat / 大文件传输 Controller
"""

from typing import AsyncGenerator

from fastapi.responses import StreamingResponse


class StreamingResult:
    """流式响应工具类"""

    @staticmethod
    def sse(
        generator: AsyncGenerator[str, None], media_type: str = "text/event-stream"
    ) -> StreamingResponse:
        """创建 SSE (Server-Sent Events) 响应"""
        return StreamingResponse(
            content=generator,
            media_type=media_type,
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            },
        )

    @staticmethod
    def stream(
        generator: AsyncGenerator[bytes, None],
        media_type: str = "application/octet-stream",
    ) -> StreamingResponse:
        """创建流式响应"""
        return StreamingResponse(content=generator, media_type=media_type)
