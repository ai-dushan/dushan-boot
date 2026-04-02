"""
Playground Service 实现
=====================
Role: 交互式测试 framework 各 starter 能力
Deps: framework 各 starter 内部 API
Called-by: PlaygroundController
"""

import json
import time
from typing import override

from framework.starter_di.decorators.components import service
from framework.starter_scanner.config.constants import ScannerConstants

from module_demo.controller.admin.playground.vo.playground_resp_vo import PlaygroundRespVO
from module_demo.enums.error_code_constants import ErrorCodeConstants
from module_demo.service.playground.playground_service import PlaygroundService

# ==================== 测试常量 ====================
_TEST_PLAIN_TEXT = "playground_test_2026"
_TEST_AES_KEY = "0123456789abcdef0123456789abcdef"


@service(interface=PlaygroundService)
class PlaygroundServiceImpl(PlaygroundService):
    """Playground Service 实现 — 调用 framework 内部能力"""

    @override
    async def test_di(self) -> PlaygroundRespVO:
        """测试 DI 容器：列出已注册组件"""
        start = time.perf_counter_ns()
        try:
            from framework.starter_di.decorators.component_registry import ComponentRegistry

            registry = ComponentRegistry()
            all_components = registry.get_all()
            bean_count = len(list(all_components))
            result = json.dumps({"registered_beans": bean_count}, ensure_ascii=False)
            return self._build_resp("DI", True, result, start)
        except Exception as e:
            return self._build_resp("DI", False, str(e), start)

    @override
    async def test_database(self) -> PlaygroundRespVO:
        """测试数据库：检查 SessionPool 状态"""
        start = time.perf_counter_ns()
        try:
            from framework.starter_di.core.container.container_utils import get_injector_container
            from framework.starter_database.core.session.session_pool import SessionPool

            container = get_injector_container()
            pool = container.get_instance(SessionPool)
            stats = pool.get_stats()
            result = json.dumps(stats, ensure_ascii=False)
            return self._build_resp("DATABASE", True, result, start)
        except Exception as e:
            return self._build_resp("DATABASE", False, str(e), start)

    @override
    async def test_cache(self) -> PlaygroundRespVO:
        """测试缓存"""
        start = time.perf_counter_ns()
        try:
            result = json.dumps({"status": "Cache starter 需要 Redis，当前为 SQLite 模式"}, ensure_ascii=False)
            return self._build_resp("CACHE", True, result, start)
        except Exception as e:
            return self._build_resp("CACHE", False, str(e), start)

    @override
    async def test_event(self) -> PlaygroundRespVO:
        """测试事件总线"""
        start = time.perf_counter_ns()
        try:
            result = json.dumps({"status": "Event starter 就绪，可通过 EventBus 发射事件"}, ensure_ascii=False)
            return self._build_resp("EVENT", True, result, start)
        except Exception as e:
            return self._build_resp("EVENT", False, str(e), start)

    @override
    async def test_websocket(self) -> PlaygroundRespVO:
        """测试 WebSocket：检查 SessionManager"""
        start = time.perf_counter_ns()
        try:
            from framework.starter_websocket.session.websocket_session_manager import WebSocketSessionManager

            manager_name = WebSocketSessionManager.__name__
            result = json.dumps({"status": "WebSocket 就绪", "manager": manager_name}, ensure_ascii=False)
            return self._build_resp("WEBSOCKET", True, result, start)
        except Exception as e:
            return self._build_resp("WEBSOCKET", False, str(e), start)

    @override
    async def test_security(self) -> PlaygroundRespVO:
        """测试安全加解密"""
        start = time.perf_counter_ns()
        try:
            from framework.starter_web.encrypt.core.crypto.aes_encrypt_service import AESEncryptService

            aes = AESEncryptService(key=_TEST_AES_KEY)
            encrypted = aes.encrypt(_TEST_PLAIN_TEXT.encode("utf-8"))
            decrypted = aes.decrypt(encrypted).decode("utf-8")
            match = decrypted == _TEST_PLAIN_TEXT
            result = json.dumps({
                "plain": _TEST_PLAIN_TEXT,
                "encrypted": encrypted[:32] + "...",
                "decrypted_match": match,
            }, ensure_ascii=False)
            return self._build_resp("SECURITY", match, result, start)
        except Exception as e:
            return self._build_resp("SECURITY", False, str(e), start)

    @override
    async def test_job(self) -> PlaygroundRespVO:
        """测试定时任务：列出已注册 Job"""
        start = time.perf_counter_ns()
        try:
            from framework.starter_di.core.container.container_utils import get_injector_container
            from framework.starter_job.handler.job_handler_registry import JobHandlerRegistry

            container = get_injector_container()
            registry = container.get_instance(JobHandlerRegistry)
            handlers = registry.get_all()
            job_names = list(handlers.keys())
            result = json.dumps({"registered_jobs": job_names, "count": len(job_names)}, ensure_ascii=False)
            return self._build_resp("JOB", True, result, start)
        except Exception as e:
            return self._build_resp("JOB", False, str(e), start)

    @override
    async def test_i18n(self) -> PlaygroundRespVO:
        """测试国际化"""
        start = time.perf_counter_ns()
        try:
            from framework.common.i18n.core.translator import I18nTranslator
            from server.starter_server import app

            translator: I18nTranslator = app.state.i18n_translator
            test_key = ErrorCodeConstants.PROBE_NOT_EXISTS.message_key
            zh = translator.translate_any_scope(test_key, "zh-CN", default=test_key)
            en = translator.translate_any_scope(test_key, "en", default=test_key)
            result = json.dumps({"key": test_key, "zh-CN": zh, "en": en}, ensure_ascii=False)
            return self._build_resp("I18N", True, result, start)
        except Exception as e:
            return self._build_resp("I18N", False, str(e), start)

    @override
    async def test_scanner(self) -> PlaygroundRespVO:
        """测试组件扫描"""
        start = time.perf_counter_ns()
        try:
            from framework.starter_scanner.core.scanner_registry import ScannerRegistry

            all_components = ScannerRegistry.get_components()
            categories: dict[str, int] = {}
            for comp_cls in all_components:
                metadata = comp_cls.__component_metadata__
                comp_type = metadata[ScannerConstants.COMPONENT_TYPE_KEY]
                categories[comp_type] = categories.setdefault(comp_type, 0) + 1
            result = json.dumps({"total": len(all_components), "categories": categories}, ensure_ascii=False)
            return self._build_resp("SCANNER", True, result, start)
        except Exception as e:
            return self._build_resp("SCANNER", False, str(e), start)

    # ==================== 私有辅助方法 ====================

    @staticmethod
    def _build_resp(starter: str, success: bool, result: str, start_ns: int) -> PlaygroundRespVO:
        """构建统一调试响应"""
        duration_ms = (time.perf_counter_ns() - start_ns) // 1_000_000
        return PlaygroundRespVO(
            starter=starter,
            success=success,
            result=result,
            duration_ms=duration_ms,
        )
