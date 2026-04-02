"""
Playground Service 接口
=====================
Role: 定义 framework 各 starter 的调试测试接口
Deps: 无
Called-by: PlaygroundController
"""

from typing import Protocol, runtime_checkable

from module_demo.controller.admin.playground.vo.playground_resp_vo import (
    PlaygroundRespVO,
)


@runtime_checkable
class PlaygroundService(Protocol):
    """Playground Service 接口"""

    async def test_di(self) -> PlaygroundRespVO:
        """测试 DI 容器"""
        ...

    async def test_database(self) -> PlaygroundRespVO:
        """测试数据库连接"""
        ...

    async def test_cache(self) -> PlaygroundRespVO:
        """测试缓存"""
        ...

    async def test_event(self) -> PlaygroundRespVO:
        """测试事件总线"""
        ...

    async def test_websocket(self) -> PlaygroundRespVO:
        """测试 WebSocket"""
        ...

    async def test_security(self) -> PlaygroundRespVO:
        """测试安全加解密"""
        ...

    async def test_job(self) -> PlaygroundRespVO:
        """测试定时任务"""
        ...

    async def test_i18n(self) -> PlaygroundRespVO:
        """测试国际化"""
        ...

    async def test_scanner(self) -> PlaygroundRespVO:
        """测试组件扫描"""
        ...
