from typing import Protocol, runtime_checkable


@runtime_checkable
class EncryptService(Protocol):
    """加密服务协议接口"""

    def encrypt(self, data: bytes) -> str:
        """加密数据"""
        ...

    def decrypt(self, encrypted_text: str) -> bytes:
        """解密数据"""
        ...
