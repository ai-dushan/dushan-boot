import base64
from functools import lru_cache

from framework.starter_web.encrypt.core.crypto.encrypt_service import EncryptService
from framework.starter_web.encrypt.util.key_utils import (
    maybe_hexdecode,
    normalize_rsa_padding,
)


class RSAEncryptService(EncryptService):
    """RSA 加密服务"""

    def __init__(
        self, public_key: str, private_key: str = "", rsa_padding: str = "OAEP_SHA256"
    ):
        """初始化 RSA 加密服务"""
        self._public_key = self._load_rsa_public_key(public_key)
        self._private_key = (
            self._load_rsa_private_key(private_key) if private_key else None
        )
        self._rsa_padding = rsa_padding

    @lru_cache(maxsize=8)
    def _load_rsa_public_key(self, public_pem: str):
        """加载 RSA 公钥"""
        try:
            from cryptography.hazmat.primitives import serialization
        except Exception as e:
            raise RuntimeError("缺少 cryptography 依赖，无法使用 RSA") from e

        pem = public_pem.replace("\\n", "\n").encode("utf-8")
        return serialization.load_pem_public_key(pem)

    @lru_cache(maxsize=8)
    def _load_rsa_private_key(self, private_pem: str):
        """加载 RSA 私钥"""
        try:
            from cryptography.hazmat.primitives import serialization
        except Exception as e:
            raise RuntimeError("缺少 cryptography 依赖，无法使用 RSA") from e

        pem = private_pem.replace("\\n", "\n").encode("utf-8")
        return serialization.load_pem_private_key(pem, password=None)

    def _build_rsa_padding(self):
        """构建 RSA 填充"""
        try:
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.asymmetric import padding
        except Exception as e:
            raise RuntimeError("缺少 cryptography 依赖，无法使用 RSA 填充") from e

        mode = normalize_rsa_padding(self._rsa_padding)
        if mode in ("PKCS1V15", "PKCS1_V1_5", "PKCS1"):
            return padding.PKCS1v15()
        # 默认 OAEP-SHA256
        return padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        )

    def encrypt(self, data: bytes) -> str:
        """加密数据（使用公钥）"""
        if not self._public_key:
            raise RuntimeError("未设置 RSA 公钥，无法加密")

        pad = self._build_rsa_padding()
        encrypted = self._public_key.encrypt(data, pad)
        return base64.b64encode(encrypted).decode("ascii")

    def decrypt(self, encrypted_text: str) -> bytes:
        """解密数据（使用私钥）"""
        if not self._private_key:
            raise RuntimeError("未设置 RSA 私钥，无法解密")

        ct_text = encrypted_text.strip()
        encrypted = maybe_hexdecode(ct_text)
        if encrypted is None:
            encrypted = base64.b64decode(ct_text)
        pad = self._build_rsa_padding()
        return self._private_key.decrypt(encrypted, pad)
