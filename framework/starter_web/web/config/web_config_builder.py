"""Web 配置构建器"""

from functools import lru_cache

from loguru import logger

from framework.common.config.env_loader import EnvLoader
from framework.starter_di.decorators.components import service
from framework.starter_web.web.config.web_settings import WebSettings


@service
class WebConfigBuilder:
    """Web 配置构建器"""

    @staticmethod
    @lru_cache(maxsize=1)
    def get_config() -> WebSettings:
        """获取 Web 配置实例（单例缓存）"""
        try:
            return EnvLoader.get_config(WebSettings)
        except Exception as e:
            logger.warning(f"【WebConfigBuilder】加载Web配置失败，使用默认配置: {e}")
            return WebSettings()
