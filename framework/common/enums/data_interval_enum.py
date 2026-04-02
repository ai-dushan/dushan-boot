"""日期区间枚举

职责：定义日期区间类型（天/周/月/季度/年）
依赖：BaseEnum
被调用：DateUtils.get_date_range_list / format_date_range
"""

from framework.common.enums.base_enum import BaseEnum


class DateIntervalEnum(BaseEnum):
    """日期区间枚举"""

    DAY = (1, "天")
    WEEK = (2, "周")
    MONTH = (3, "月")
    QUARTER = (4, "季度")
    YEAR = (5, "年")
