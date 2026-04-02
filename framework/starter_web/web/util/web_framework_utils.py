"""
Web 框架工具类 — 提供请求级上下文工具方法。

职责：请求对象获取 / 终端类型判断 / API 路径构建
依赖：RequestContext / WebConfigBuilder
被调用：api_log / 中间件 / Controller
"""

from typing import Any

from fastapi import Request

from framework.common.enums.terminal_enum import TerminalEnum
from framework.starter_web.web.config.web_config_builder import WebConfigBuilder
from framework.starter_web.web.context.request_context import RequestContext


class WebFrameworkUtils:
    """Web框架工具类"""

    HEADER_TERMINAL = "terminal"
    ATTR_COMMON_RESULT = "common_result"

    @staticmethod
    def _get_request(request: Request | None = None) -> Request | None:
        """获取请求对象"""
        return request if request is not None else RequestContext.get()

    @staticmethod
    def get_terminal(request: Request | None = None) -> int:
        """获取终端类型（从请求头 terminal）"""
        req = WebFrameworkUtils._get_request(request)
        if not req:
            return TerminalEnum.UNKNOWN.code
        terminal_str = req.headers.get(WebFrameworkUtils.HEADER_TERMINAL)
        if terminal_str and terminal_str.isdigit():
            return int(terminal_str)
        return TerminalEnum.UNKNOWN.code

    @staticmethod
    def set_common_result(result: Any, request: Request | None = None) -> None:
        """设置公共结果到请求状态"""
        req = WebFrameworkUtils._get_request(request)
        if req:
            req.state.common_result = result

    @staticmethod
    def get_common_result(request: Request | None = None) -> Any | None:
        """获取公共结果"""
        req = WebFrameworkUtils._get_request(request)
        if not req:
            return None
        return getattr(req.state, WebFrameworkUtils.ATTR_COMMON_RESULT, None)

    @staticmethod
    def build_admin_api(url: str) -> str:
        """构建管理后台API完整URL"""
        web_settings = WebConfigBuilder.get_config()
        return f"{web_settings.admin_api.prefix}{url}"
