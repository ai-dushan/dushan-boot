"""
数字工具类
=========
Role: 安全转换 / Decimal 运算 / 经纬度距离 / 千分位
Deps: starter_di
Called-by: 全局 Service 层
"""
import math
from decimal import ROUND_HALF_UP, Decimal

from framework.starter_di.decorators.components import util


@util
class NumberUtils:
    """数字工具类"""

    EARTH_RADIUS_KM = 6378.137

    def safe_int(self, s: str | None) -> int | None:
        """安全地将字符串解析为 int"""
        if not s:
            return None
        try:
            return int(s)
        except ValueError:
            return None

    def calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """计算地球表面两点间的距离 (Haversine 公式，返回千米)"""
        rad_lat1, rad_lat2 = math.radians(lat1), math.radians(lat2)
        a = rad_lat1 - rad_lat2
        b = math.radians(lng1) - math.radians(lng2)

        s = math.sin(a / 2) ** 2 + math.cos(rad_lat1) * math.cos(rad_lat2) * math.sin(b / 2) ** 2
        distance = 2 * math.asin(math.sqrt(s)) * self.EARTH_RADIUS_KM

        return round(distance, 4)

    def decimal_mul(self, values: list[Decimal | None]) -> Decimal | None:
        """Decimal 连乘，包含 None 则返回 None"""
        if not values or None in values:
            return None

        result = Decimal(1)
        for value in values:
            result *= value
        return result

    def decimal_add(self, values: list[Decimal | None]) -> Decimal | None:
        """Decimal 连加，包含 None 则返回 None"""
        if not values or None in values:
            return None
        return sum(values, Decimal(0))

    def decimal_div(
            self,
            v1: Decimal,
            v2: Decimal,
            scale: int = 2,
            rounding: str = ROUND_HALF_UP,
    ) -> Decimal:
        """Decimal 精确除法"""
        if v2 == 0:
            raise ValueError("Division by zero")
        exp = Decimal(f"1e-{scale}")
        return (v1 / v2).quantize(exp, rounding=rounding)

    def format_thousands(self, number: int | float | Decimal) -> str:
        """格式化数字为千分位字符串 (例如: 1,234.56)"""
        return f"{number:,}"

    def clamp(self, value: int | float, min_val: int | float, max_val: int | float) -> int | float:
        """将值限制在 [min_val, max_val] 区间内"""
        if value < min_val:
            return min_val
        if value > max_val:
            return max_val
        return value
