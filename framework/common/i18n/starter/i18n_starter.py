"""
i18n 启动器
==========
Role: 应用启动时加载 i18n 资源、构建翻译器、校验翻译完整性
Deps: build_i18n_translator / I18nValidator
Called-by: AutoConfiguration 启动阶段
"""

from dataclasses import dataclass
from pathlib import Path

from fastapi import FastAPI
from loguru import logger

from framework.common.i18n.core.translator import (
    I18nTranslator,
    build_i18n_translator,
)
from framework.common.i18n.core.validator import I18nValidator


@dataclass(slots=True)
class I18nStarter:
    """
    i18n 启动器

    目标：
    - 仅在应用启动时加载 i18n 资源（JSON）
    - 运行期只做翻译，不再重复扫描/加载
    - debug 模式下支持热重载
    - 启动时校验翻译完整性
    - 根据启用的模块自动加载对应的 i18n scope
    """

    @staticmethod
    def _default_locales_root() -> Path:
        return Path(__file__).resolve().parent.parent / "locales"

    def initialize(
        self,
        app: FastAPI,
        settings: object,
        modules_enabled: list[str] | None = None,
    ) -> None:
        enabled = bool(getattr(settings, "i18n_enabled", True))
        default_lang = str(getattr(settings, "i18n_default_lang", "zh-CN"))
        debug = bool(getattr(settings, "debug", False))

        # scope 推导：framework（固定） + 已启用的模块
        scopes_set: set[str] = {"framework"}
        if modules_enabled:
            for module_name in modules_enabled:
                scope_name = module_name.strip()
                if scope_name:
                    scopes_set.add(scope_name)

        scopes: tuple[str, ...] = tuple(sorted(scopes_set))

        translator: I18nTranslator = build_i18n_translator(
            locales_root=self._default_locales_root(),
            enabled=enabled,
            default_lang=default_lang,
            scopes=scopes,
            debug=debug,
        )
        app.state.i18n_translator = translator

        # 启动时翻译完整性校验
        if enabled:
            I18nValidator.validate_error_codes(translator.catalog)

        if debug:
            logger.info("【I18n】i18n 热重载已启用（debug 模式）")

        logger.info(f"【I18n】已加载 scope: {', '.join(scopes)}")
