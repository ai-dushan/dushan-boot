"""
i18n 资源目录
============
Role: 已加载的翻译资源集合，LRU 缓存 + 缺失 key 检测
Deps: 无
Called-by: I18nTranslator
"""

from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any

from loguru import logger


@dataclass(slots=True)
class I18nCatalog:
    """已加载的 i18n 资源集合"""

    bundles: dict[str, dict[str, Any]]
    enabled: bool = True
    default_lang: str = "zh-CN"
    _missing_keys: set[tuple[str, str, str]] = field(default_factory=set, repr=False)
    _resolve_cache: OrderedDict = field(default_factory=OrderedDict, repr=False)

    _CACHE_MAX_SIZE: int = field(default=4096, repr=False)

    def translate(
        self,
        key: str | None,
        lang: str,
        *,
        default: str | None = None,
        scope: str,
    ) -> str:
        if not self.enabled:
            return default or (key or "")
        if not key:
            return default or ""

        for candidate_lang in (lang, self.default_lang):
            cache_key = (scope, candidate_lang, key)

            # 缓存命中 → 移到末尾（标记为最近使用）
            cached = self._resolve_cache.get(cache_key)
            if cached is not None:
                self._resolve_cache.move_to_end(cache_key)
                return cached

            # 缓存未命中 → 查找
            scoped_bundle = self.bundles.get(candidate_lang, {}).get(scope, {})
            val = self._resolve_key(scoped_bundle, key)
            if isinstance(val, str) and val:
                self._put_cache(cache_key, val)
                return val

        # 缺失 key 检测
        self._record_missing(scope, lang, key)
        return default or key

    def _put_cache(self, cache_key: tuple[str, str, str], value: str) -> None:
        """写入缓存，超出容量时淘汰最久未使用的条目"""
        self._resolve_cache[cache_key] = value
        if len(self._resolve_cache) > self._CACHE_MAX_SIZE:
            self._resolve_cache.popitem(last=False)

    def _record_missing(self, scope: str, lang: str, key: str) -> None:
        """记录缺失的翻译 key（仅首次告警）"""
        entry = (scope, lang, key)
        if entry not in self._missing_keys:
            self._missing_keys.add(entry)
            logger.warning(
                f"【I18n】i18n 缺失翻译: scope={scope}, lang={lang}, key={key}"
            )

    def get_missing_keys(self) -> set[tuple[str, str, str]]:
        """获取所有缺失的翻译 key"""
        return set(self._missing_keys)

    def clear_cache(self) -> None:
        """清除翻译缓存（热重载后调用）"""
        self._resolve_cache.clear()

    @staticmethod
    def _resolve_key(bundle: dict[str, Any], key: str) -> Any | None:
        cur: Any = bundle
        for part in key.split("."):
            if not isinstance(cur, dict) or part not in cur:
                return None
            cur = cur.get(part)
        return cur
