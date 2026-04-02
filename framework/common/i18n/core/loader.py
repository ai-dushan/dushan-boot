"""
i18n 资源加载器
==============
Role: 递归扫描 locales/ 目录下 JSON 文件并组装 I18nCatalog
Deps: I18nCatalog
Called-by: build_i18n_translator / I18nStarter
"""

import json
from pathlib import Path
from typing import Any, Iterable

from framework.common.i18n.core.catalog import I18nCatalog


class I18nLoader:
    """i18n 资源加载器（JSON）"""

    def __init__(
        self,
        locales_root: Path,
        *,
        enabled: bool = True,
        scopes: Iterable[str] | None = None,
    ):
        self.locales_root = locales_root
        self.enabled = enabled
        self.scopes: tuple[str, ...] | None = tuple(scopes) if scopes else None

    def load(self) -> I18nCatalog:
        if not self.enabled:
            return I18nCatalog(bundles={}, enabled=False)

        bundles: dict[str, dict[str, Any]] = {}
        for scope, lang, data in self._iter_locale_files():
            bundles.setdefault(lang, {})
            bundles[lang].setdefault(scope, {})
            self._deep_merge(bundles[lang][scope], data)

        return I18nCatalog(bundles=bundles, enabled=True)

    def _iter_locale_files(self):
        if not self.locales_root.exists():
            return

        wanted_scopes: set[str] | None = set(self.scopes) if self.scopes else None

        # 递归扫描所有 *.json，scope = 相对路径（去掉文件名）
        for fp in self.locales_root.rglob("*.json"):
            if not fp.is_file():
                continue

            # scope 是 locales_root 下的相对目录（可能多级）
            rel_parent = fp.parent.relative_to(self.locales_root)
            scope = rel_parent.as_posix()
            if not scope:
                # 禁止把 lang.json 直接放在 locales_root（必须至少有 scope 目录）
                continue

            if wanted_scopes is not None and not self._scope_enabled(
                scope, wanted_scopes
            ):
                continue

            lang = fp.stem
            data = self._safe_load_json(fp)
            if isinstance(data, dict):
                yield scope, lang, data

    @staticmethod
    def _scope_enabled(scope: str, wanted_scopes: set[str]) -> bool:
        # 支持精确匹配与前缀匹配（启用父 scope 即启用子 scope）
        if scope in wanted_scopes:
            return True
        for s in wanted_scopes:
            if scope.startswith(s.rstrip("/") + "/"):
                return True
        return False

    @staticmethod
    def _safe_load_json(fp: Path) -> dict[str, Any]:
        try:
            return json.loads(fp.read_text(encoding="utf-8"))
        except Exception:
            return {}

    @staticmethod
    def _deep_merge(dst: dict[str, Any], src: dict[str, Any]) -> None:
        for k, v in src.items():
            if isinstance(v, dict) and isinstance(dst.get(k), dict):
                I18nLoader._deep_merge(dst[k], v)  # type: ignore[index]
            else:
                dst[k] = v
