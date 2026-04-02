import base64
import os
from functools import lru_cache

from framework.starter_web.encrypt.core.crypto.encrypt_service import EncryptService
from framework.starter_web.encrypt.util.key_utils import load_key_bytes, maybe_hexdecode


class AESEncryptService(EncryptService):
    """AES-GCM 加密服务"""

    def __init__(self, key: str):
        self._aesgcm = self._get_aesgcm(key)

    @lru_cache(maxsize=8)
    def _get_aesgcm(self, key_str: str):
        """获取缓存的 AESGCM 实例"""
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        except Exception as e:
            raise RuntimeError("缺少 cryptography 依赖，无法使用 AES") from e

        key = load_key_bytes(key_str)
        if len(key) not in (16, 24, 32):
            raise ValueError("AES key 长度必须为 16/24/32 bytes（支持 hex/base64/utf-8）")
        return AESGCM(key)

    def encrypt(self, data: bytes) -> str:
        """加密数据"""
        nonce = os.urandom(12)
        ct = self._aesgcm.encrypt(nonce, data, None)
        return base64.b64encode(nonce + ct).decode("ascii")

    def decrypt(self, encrypted_text: str) -> bytes:
        """解密数据"""
        ct_text = encrypted_text.strip()
        raw = maybe_hexdecode(ct_text)
        if raw is None:
            raw = base64.b64decode(ct_text)
        if len(raw) < 13:
            raise ValueError("AES 密文格式错误（nonce + ciphertext）")
        nonce, ct = raw[:12], raw[12:]
        return self._aesgcm.decrypt(nonce, ct, None)
