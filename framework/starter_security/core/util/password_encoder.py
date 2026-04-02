import asyncio

import bcrypt

from framework.starter_di.decorators.components import framework


@framework
class PasswordEncoder:
    """密码编码器 - 基于 bcrypt"""

    _rounds: int = 4

    async def verify(self, plain: str, hashed: str) -> bool:
        """验证密码"""
        return await asyncio.to_thread(
            bcrypt.checkpw,
            plain.encode("utf-8"),
            hashed.encode("utf-8")
        )

    async def hash(self, secret: str) -> str:
        """加密密码"""
        return await asyncio.to_thread(self._do_hash, secret)

    def _do_hash(self, secret: str) -> str:
        """同步加密"""
        salt = bcrypt.gensalt(rounds=self._rounds)
        return bcrypt.hashpw(secret.encode("utf-8"), salt).decode("utf-8")
