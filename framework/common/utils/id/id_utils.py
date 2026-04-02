"""
ID 生成工具类
============
Role: NanoID / 时间戳 ID / UUID 生成
Deps: starter_di
Called-by: Service 层非雪花场景
"""

import random
import string
import time
import uuid

from framework.starter_di.decorators.components import util


@util
class IdUtils:
    """ID 生成工具类"""

    def __init__(self):
        self._nano_id_alphabet = string.ascii_letters + string.digits

    def get_timestamp(self) -> int:
        """获取当前毫秒级时间戳"""
        return int(time.time() * 1000)

    def nano_id(self, size: int = 21) -> str:
        """生成指定长度的随机字符串 (NanoID 风格)"""
        return "".join(random.choices(self._nano_id_alphabet, k=size))

    def time_based_id(self) -> str:
        """生成 '毫秒时间戳+3位随机数' 的ID (注意：高并发下有碰撞风险)"""
        return f"{int(time.time() * 1000)}{random.randint(0, 999):03d}"

    def simple_uuid(self) -> str:
        """生成32位无连字符的 UUID"""
        return uuid.uuid4().hex
