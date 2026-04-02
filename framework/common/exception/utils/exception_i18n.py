"""
异常国际化翻译
=============
Role: 根据 Accept-Language 头翻译异常消息
Deps: I18nTranslator
Called-by: 全局异常处理器 register_exception_handlers
"""

from typing import Any, Sequence

from fastapi import FastAPI, Request

from framework.common.i18n.core.translator import I18nTranslator


class ExceptionI18n:
    """异常国际化翻译工具：从 app.state 获取翻译器，自动在所有 scope 中查找翻译。"""

    @staticmethod
    def translate(
        app: FastAPI,
        request: Request,
        message_key: str,
        default: str,
        args: Sequence[Any] | None = None,
    ) -> str:
        """翻译异常消息"""
        translator: I18nTranslator | None = getattr(app.state, "i18n_translator", None)
        if translator is None:
            return default
        return translator.translate_any_scope(
            message_key,
            request.headers.get("Accept-Language"),
            default=default,
            args=args,
        )
