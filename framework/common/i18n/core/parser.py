"""
Accept-Language 解析器
=====================
Role: 解析 HTTP Accept-Language 头，匹配支持的语言（zh-CN/en-US）
Deps: 无
Called-by: I18nTranslator
"""

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True, slots=True)
class AcceptLanguageParser:
    """Accept-Language 解析器"""

    default_lang: str = "zh-CN"
    supported_langs: tuple[str, ...] = ("zh-CN", "en-US")

    def detect_lang(self, accept_language: str | None) -> str:
        if not accept_language:
            return self.default_lang

        # 简化支持：按 Accept-Language 顺序选择第一个可映射到 supported_langs 的语言
        for candidate in self._iter_candidates(accept_language):
            if candidate.lower().startswith("zh") and "zh-CN" in self.supported_langs:
                return "zh-CN"
            if candidate.lower().startswith("en") and "en-US" in self.supported_langs:
                return "en-US"

        return self.default_lang

    @staticmethod
    def _iter_candidates(accept_language: str) -> Iterable[str]:
        # 忽略 q 权重，按顺序取语言标签
        for part in accept_language.split(","):
            lang = part.strip().split(";")[0].strip()
            if lang:
                yield lang
