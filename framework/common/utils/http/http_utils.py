"""
HTTP 工具类
==========
Role: URL 操作 / Basic Auth 提取 / Cookie 解析 / 数组参数预处理
Deps: SecurityConstants / starter_di
Called-by: Controller / OAuth2 流程
"""

import base64
import binascii
import re
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from fastapi import Request

from framework.starter_di.decorators.components import util
from framework.starter_security.config.security_constants import SecurityConstants


@util
class HttpUtils:
    """HTTP 工具类"""

    def __init__(self):
        self._array_param_pattern = re.compile(r"^([a-zA-Z0-9_]+)\[(\d+)]$")

    def replace_url_query(self, url: str, key: str, value: str | int) -> str:
        """替换 URL 中的查询参数"""
        parsed = urlparse(url)
        query = parse_qs(parsed.query)
        query[key] = [str(value)]
        return urlunparse(
            (
                parsed.scheme,
                parsed.netloc,
                parsed.path,
                parsed.params,
                urlencode(query, doseq=True),
                parsed.fragment,
            )
        )

    def append_query(
        self,
        base: str,
        query: dict[str, str | int],
        keys_map: dict[str, str] | None = None,
        to_fragment: bool = False,
    ) -> str:
        """向 URL 添加查询参数，自动处理 ? 和 & 连接符，支持重映射 key"""
        if keys_map:
            query = {keys_map.get(k, k): v for k, v in query.items()}

        parts = list(urlparse(base))
        target_index = 5 if to_fragment else 4

        existing_params = parse_qs(parts[target_index])
        for k, v in query.items():
            existing_params[k] = [str(v)]

        parts[target_index] = urlencode(existing_params, doseq=True)
        return urlunparse(parts)

    def obtain_basic_authorization(self, request: Request) -> tuple[str, str] | None:
        """从 Header 或 Query 获取 Basic Auth 信息"""
        auth_header = request.headers.get(SecurityConstants.TOKEN_HEADER)
        if auth_header and auth_header.startswith("Basic "):
            try:
                decoded = base64.b64decode(auth_header[6:]).decode("utf-8")
                if ":" in decoded:
                    parts = decoded.split(":", 1)
                    return (parts[0], parts[1])
            except (binascii.Error, ValueError, UnicodeDecodeError):
                pass

        client_id = request.query_params.get("client_id")
        client_secret = request.query_params.get("client_secret")

        if client_id and client_secret:
            return client_id, client_secret

        return None

    def build_url(
        self, base: str, path: str = "", query_params: dict[str, Any] | None = None
    ) -> str:
        """构建完整 URL"""
        url = base.rstrip("/")
        if path:
            url += "/" + path.lstrip("/")

        if query_params:
            if "?" in url:
                url += "&" + urlencode(query_params)
            else:
                url += "?" + urlencode(query_params)
        return url

    def parse_cookie_string(self, cookie_str: str) -> dict[str, str]:
        """解析 Cookie 字符串"""
        if not cookie_str:
            return {}

        result = {}
        for item in cookie_str.split(";"):
            if "=" in item:
                k, v = item.split("=", 1)
                result[k.strip()] = v.strip()
        return result

    def preprocess_array_query_params(self, request: Request) -> dict[str, Any]:
        """预处理查询参数，将 ids[0]=1&ids[1]=2 转换为 ids=[1, 2]"""
        query_params = dict(request.query_params)
        array_params = {}
        keys_to_remove = []

        for key, value in query_params.items():
            match = self._array_param_pattern.match(key)
            if match:
                base_name, _ = match.groups()

                if base_name not in array_params:
                    array_params[base_name] = []

                if value:
                    array_params[base_name].append(value)

                keys_to_remove.append(key)

        for key in keys_to_remove:
            del query_params[key]

        query_params.update(array_params)
        return query_params
