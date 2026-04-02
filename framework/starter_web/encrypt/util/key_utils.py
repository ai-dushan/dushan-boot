import base64
import binascii


def normalize_alg(alg: str) -> str:
    """标准化算法名称"""
    return (alg or "").strip().upper()


def normalize_rsa_padding(padding_mode: str) -> str:
    """标准化 RSA 填充模式"""
    return (padding_mode or "").strip().upper()


def maybe_b64decode(text: str) -> bytes | None:
    """尝试 base64 解码"""
    s = (text or "").strip()
    if not s:
        return None
    try:
        return base64.b64decode(s, validate=True)
    except Exception:
        return None


def maybe_hexdecode(text: str) -> bytes | None:
    """尝试十六进制解码"""
    s = (text or "").strip()
    if not s:
        return None
    try:
        return binascii.unhexlify(s)
    except Exception:
        return None


def load_key_bytes(key: str) -> bytes:
    """加载密钥字节"""
    # 尝试十六进制解码
    b = maybe_hexdecode(key)
    if b is not None:
        return b
    # 尝试 base64 解码
    b = maybe_b64decode(key)
    if b is not None:
        return b
    # 默认使用 UTF-8 编码
    return (key or "").strip().encode("utf-8")
