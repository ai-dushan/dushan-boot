"""
i18n 翻译器
==========
Role: 运行时翻译入口，支持 scope 匹配 + 参数化 + debug 热重载
Deps: I18nCatalog / I18nLoader / AcceptLanguageParser
Called-by: ExceptionI18n / Controller / Service
"""

import time
from pathlib import Path
from typing import Any, Sequence

from framework.common.i18n.core.catalog import I18nCatalog
from framework.common.i18n.core.loader import I18nLoader
from framework.common.i18n.core.parser import AcceptLanguageParser


class I18nTranslator:
    """i18n 翻译器"""

    def __init__(
        self,
        catalog: I18nCatalog,
        parser: AcceptLanguageParser,
        *,
        debug: bool = False,
        loader: I18nLoader | None = None,
    ):
        self._catalog = catalog
        self._parser = parser
        self._debug = debug
        self._loader = loader  # 热重载需要
        self._last_reload_check: float = 0.0
        self._locale_mtimes: dict[str, float] = {}
        # 初始化文件修改时间记录
        if debug and loader:
            self._snapshot_mtimes()

    def translate(
        self,
        key: str | None,
        accept_language: str | None,
        *,
        default: str | None = None,
        scope: str,
        args: Sequence[Any] | None = None,
    ) -> str:
        # debug 模式热重载
        if self._debug:
            self._hot_reload_if_needed()

        lang = self._parser.detect_lang(accept_language)
        raw = self._catalog.translate(key, lang, default=default, scope=scope)

        # 参数化替换
        if args:
            try:
                return raw.format(*args)
            except (IndexError, KeyError):
                return raw

        return raw

    def translate_any_scope(
        self,
        key: str | None,
        accept_language: str | None,
        *,
        default: str | None = None,
        args: Sequence[Any] | None = None,
    ) -> str:
        """
        自动 scope 翻译：遍历所有已加载的 scope 查找 key。

        与 translate() 的区别是不需要指定 scope，
        会静默检查所有 scope，避免产生不必要的 missing warning。
        """
        if not self._catalog.enabled or not key:
            return default or (key or "")

        # debug 模式热重载
        if self._debug:
            self._hot_reload_if_needed()

        lang = self._parser.detect_lang(accept_language)

        # 收集所有已加载的 scope
        all_scopes: set[str] = set()
        for lang_bundle in self._catalog.bundles.values():
            all_scopes.update(lang_bundle.keys())

        # 静默检查哪个 scope 包含该 key
        for scope in sorted(all_scopes):
            for candidate_lang in (lang, self._catalog.default_lang):
                scoped_bundle = self._catalog.bundles.get(candidate_lang, {}).get(
                    scope, {}
                )
                val = self._catalog._resolve_key(scoped_bundle, key)
                if isinstance(val, str) and val:
                    # 命中后走正常翻译流程（含缓存 + 参数化）
                    return self.translate(
                        key,
                        accept_language,
                        default=default,
                        scope=scope,
                        args=args,
                    )

        return default or key

    @property
    def catalog(self) -> I18nCatalog:
        """获取当前 catalog（供校验器等外部组件使用）"""
        return self._catalog

    # ---- 热重载 ----

    _RELOAD_CHECK_INTERVAL: float = 2.0  # 最多 2 秒检查一次

    def _hot_reload_if_needed(self) -> None:
        """debug 模式下检查语言包文件变更，自动热重载"""
        now = time.monotonic()
        if now - self._last_reload_check < self._RELOAD_CHECK_INTERVAL:
            return
        self._last_reload_check = now

        if not self._loader:
            return

        if self._files_changed():
            from loguru import logger

            logger.info("i18n 语言包变更检测到，正在热重载...")
            new_catalog = self._loader.load()
            new_catalog.default_lang = self._catalog.default_lang
            self._catalog = new_catalog
            self._snapshot_mtimes()

    def _snapshot_mtimes(self) -> None:
        """记录所有语言包文件的修改时间"""
        self._locale_mtimes.clear()
        if not self._loader:
            return
        root = self._loader.locales_root
        if root.exists():
            for fp in root.rglob("*.json"):
                try:
                    self._locale_mtimes[str(fp)] = fp.stat().st_mtime
                except OSError:
                    pass

    def _files_changed(self) -> bool:
        """检查语言包文件是否有变更"""
        if not self._loader:
            return False
        root = self._loader.locales_root
        if not root.exists():
            return False
        for fp in root.rglob("*.json"):
            key = str(fp)
            try:
                mtime = fp.stat().st_mtime
            except OSError:
                continue
            if key not in self._locale_mtimes or self._locale_mtimes[key] != mtime:
                return True
        return False


def build_i18n_translator(
    *,
    locales_root: Path,
    enabled: bool,
    default_lang: str,
    scopes: tuple[str, ...] | None = None,
    debug: bool = False,
) -> I18nTranslator:
    """构建翻译器（供 Starter 在生命周期启动阶段调用）"""
    loader = I18nLoader(locales_root, enabled=enabled, scopes=scopes)
    catalog = loader.load()
    catalog.default_lang = default_lang
    parser = AcceptLanguageParser(default_lang=default_lang)
    return I18nTranslator(
        catalog=catalog,
        parser=parser,
        debug=debug,
        loader=loader if debug else None,
    )
