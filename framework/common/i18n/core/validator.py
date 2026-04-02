"""
i18n 完整性校验器
================
Role: 校验所有 ErrorCode 的 message_key 在各语言下是否有翻译
Deps: I18nCatalog / ErrorCodeRegistry
Called-by: I18nStarter 启动时
"""

from loguru import logger

from framework.common.i18n.core.catalog import I18nCatalog


class I18nValidator:
    """i18n 完整性校验器"""

    @staticmethod
    def validate_error_codes(
        catalog: I18nCatalog,
    ) -> list[tuple[int, str, str]]:
        """校验所有已注册 ErrorCode 的 message_key 翻译完整性"""
        try:
            from framework.common.exception.registry.error_code_registry import (
                ErrorCodeRegistry,
            )
        except ImportError:
            logger.debug("【I18n】ErrorCodeRegistry 不可用，跳过 i18n 完整性校验")
            return []

        if not catalog.enabled:
            return []

        missing: list[tuple[int, str, str]] = []

        for code, error_code in ErrorCodeRegistry.get_all().items():
            if not error_code.message_key:
                continue

            for lang in catalog.bundles:
                # 尝试在所有已知 scope 中查找
                found = False
                for scope in catalog.bundles.get(lang, {}):
                    val = catalog._resolve_key(
                        catalog.bundles.get(lang, {}).get(scope, {}),
                        error_code.message_key,
                    )
                    if isinstance(val, str) and val:
                        found = True
                        break

                if not found:
                    missing.append((code, error_code.message_key, lang))

        if missing:
            logger.warning(
                f"【I18n】i18n 完整性校验: {len(missing)} 个 ErrorCode 缺失翻译:\n"
                + "\n".join(
                    f"  - code={code}, key={key}, lang={lang}"
                    for code, key, lang in missing[:20]  # 最多显示 20 条
                )
                + (
                    f"\n  ... 及 {len(missing) - 20} 条更多"
                    if len(missing) > 20
                    else ""
                )
            )
        else:
            logger.info(
                "【I18n】i18n 完整性校验通过，所有 ErrorCode 的 message_key 均有翻译"
            )

        return missing
