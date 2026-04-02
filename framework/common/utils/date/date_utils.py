"""
日期时间工具类
=============
Role: 时区感知的日期/时间操作（格式化/解析/区间/OAuth2 TTL）
Deps: DateTimeSettings / OAuth2ConfigBuilder / starter_di
Called-by: 全局 Service / Security / 报表
"""

import logging
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from framework.common.config.env_loader import EnvLoader
from framework.common.enums.data_interval_enum import DateIntervalEnum
from framework.starter_di.decorators.components import util
from server.config.datetime_settings import DateTimeSettings


@util
class DateUtils:
    """日期时间工具类"""

    def __init__(self):
        self._settings = EnvLoader.get_config(DateTimeSettings)
        self._cached_timezone: ZoneInfo | None = None

    def get_config(self) -> DateTimeSettings:
        """获取日期配置单例"""
        return self._settings

    def get_timezone_name(self) -> str:
        """获取配置的时区名称"""
        return self._settings.timezone

    def get_datetime_format(self) -> str:
        """获取配置的日期时间格式"""
        return self._settings.format

    def get_timezone(self) -> ZoneInfo:
        """获取配置的时区对象 (带缓存)"""
        if self._cached_timezone is None:
            try:
                self._cached_timezone = ZoneInfo(self.get_timezone_name())
            except Exception:
                logging.warning(
                    f"Invalid timezone '{self.get_timezone_name()}', falling back to UTC"
                )
                self._cached_timezone = ZoneInfo("UTC")
        return self._cached_timezone

    def get_timezone_offset(self) -> int:
        """获取当前时区相对于UTC的偏移量(小时)"""
        offset = datetime.now(self.get_timezone()).utcoffset()
        if offset is None:
            return 0
        return int(offset.total_seconds() // 3600)

    def now(self) -> datetime:
        """获取当前时区的当前时间（offset-aware，带时区信息）"""
        return datetime.now(self.get_timezone())

    @staticmethod
    def now_static() -> datetime:
        """获取当前时区的当前时间"""
        settings = EnvLoader.get_config(DateTimeSettings)
        try:
            tz = ZoneInfo(settings.timezone)
        except Exception:
            tz = ZoneInfo("Asia/Shanghai")
        return datetime.now(tz)

    def now_naive(self) -> datetime:
        """获取当前时区的当前时间（offset-naive，不带时区信息）

        专用于 MySQL DATETIME 列等不支持时区的数据库场景。
        返回值与数据库读出的 datetime 类型一致，可直接做算术运算。
        """
        return datetime.now(self.get_timezone()).replace(tzinfo=None)

    def build_time(
        self,
        year: int,
        month: int,
        day: int,
        hour: int = 0,
        minute: int = 0,
        second: int = 0,
    ) -> datetime:
        """创建带时区的datetime对象"""
        dt = datetime(year, month, day, hour, minute, second)
        return self.localize(dt)

    def get_empty(self) -> datetime:
        """返回一个空时间 (1970-01-01)"""
        return self.build_time(1970, 1, 1)

    def build_between_time(
        self, year1: int, month1: int, day1: int, year2: int, month2: int, day2: int
    ) -> list[datetime]:
        """创建两个时间点的列表"""
        return [
            self.build_time(year1, month1, day1),
            self.build_time(year2, month2, day2),
        ]

    def localize(self, dt: datetime | None) -> datetime | None:
        """为无时区的datetime对象添加配置的默认时区，不改变时间值"""
        if dt is None:
            return None
        if dt.tzinfo is None:
            return dt.replace(tzinfo=self.get_timezone())
        return dt

    def to_timezone(self, dt: datetime | None) -> datetime | None:
        """将任何datetime对象转换到配置的时区"""
        if dt is None:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=ZoneInfo("UTC"))
        return dt.astimezone(self.get_timezone())

    def to_utc(self, dt: datetime | None) -> datetime | None:
        """将datetime对象转换为UTC时区"""
        if dt is None:
            return None
        if dt.tzinfo is None:
            dt = self.localize(dt)
        return dt.astimezone(ZoneInfo("UTC"))

    def ensure_timezone_aware(self, dt: datetime | None) -> datetime | None:
        """确保datetime对象具有时区信息，如果没有则添加系统默认时区"""
        return self.localize(dt)

    def format_datetime(
        self, dt: datetime | None, format_str: str | None = None
    ) -> str | None:
        """将datetime格式化为字符串"""
        if dt is None:
            return None
        dt = self.to_timezone(dt)
        if format_str is None:
            format_str = self._settings.format
        return dt.strftime(format_str)

    def format_datetime_iso(self, dt: datetime | None) -> str | None:
        """将 datetime 格式化为 ISO 8601 字符串 (带时区)"""
        if dt is None:
            return None
        if dt.tzinfo is None:
            dt = self.localize(dt)
        return dt.isoformat()

    def parse_datetime(
        self, datetime_str: str, format_str: str | None = None
    ) -> datetime:
        """严格解析: 从字符串解析datetime对象"""
        if format_str is None:
            format_str = self._settings.format
        dt = datetime.strptime(datetime_str, format_str)
        return self.localize(dt)

    def parse_isoformat(self, dt_str: str | None) -> datetime | None:
        """从 ISO 8601 格式字符串解析"""
        if dt_str is None:
            return None
        try:
            dt = datetime.fromisoformat(dt_str)
            if dt.tzinfo is None:
                return self.localize(dt)
            return self.to_timezone(dt)
        except ValueError:
            return None

    def smart_parse(self, time_str: str) -> datetime | None:
        """智能解析: 尝试解析时间字符串"""
        if not time_str:
            return None

        try:
            return datetime.strptime(time_str, self._settings.format)
        except ValueError:
            try:
                return datetime.strptime(time_str, self._settings.date_format)
            except ValueError:
                pass

    def add_time(self, duration: timedelta) -> datetime:
        """获取当前时间加上指定时长后的时间"""
        return self.now() + duration

    def minus_time(self, duration: timedelta) -> datetime:
        """获取当前时间减去指定时长后的时间"""
        return self.now() - duration

    def now_plus_seconds(self, seconds: int) -> datetime:
        """返回当前时区时间加上指定秒数后的时间"""
        return self.now() + timedelta(seconds=seconds)

    def before_now(self, dt: datetime) -> bool:
        """判断指定时间是否在当前时间之前"""
        return dt < self.now()

    def after_now(self, dt: datetime) -> bool:
        """判断指定时间是否在当前时间之后"""
        return dt > self.now()

    def is_expired(self, expiry_time: datetime | None) -> bool:
        """检查给定的过期时间是否已经过去"""
        if expiry_time is None:
            return True
        return expiry_time < self.now()

    def is_same_day(self, dt1: datetime, dt2: datetime) -> bool:
        """判断两个时间是否在同一天"""
        dt1 = self.to_timezone(dt1)
        dt2 = self.to_timezone(dt2)
        return dt1.date() == dt2.date()

    def is_today(self, dt: datetime) -> bool:
        """判断指定日期是否是今天"""
        if dt is None:
            return False
        dt = self.to_timezone(dt)
        return dt.date() == self.now().date()

    def is_yesterday(self, dt: datetime) -> bool:
        """判断指定日期是否是昨天"""
        if dt is None:
            return False
        dt = self.to_timezone(dt)
        yesterday_date = (self.now() - timedelta(days=1)).date()
        return dt.date() == yesterday_date

    def is_between(
        self,
        start_time: datetime | None,
        end_time: datetime | None,
        time_str: str | None = None,
    ) -> bool:
        """判断指定时间(或当前时间)是否在范围内"""
        if start_time is None or end_time is None:
            return False

        target_time = self.smart_parse(time_str) if time_str else self.now()
        if target_time is None:
            return False

        if start_time.tzinfo:
            target_time = self.to_timezone(target_time)
            start_time = self.to_timezone(start_time)
            end_time = self.to_timezone(end_time)

        return start_time <= target_time <= end_time

    def is_between_str(self, start_time: str, end_time: str) -> bool:
        """判断当前时间是否在指定的时间范围内（只考虑时分秒）"""
        if not start_time or not end_time:
            return False

        today = date.today()
        current_now = self.now()

        try:
            t_start = datetime.strptime(start_time, "%H:%M:%S").time()
            t_end = datetime.strptime(end_time, "%H:%M:%S").time()

            start_dt = datetime.combine(today, t_start).replace(
                tzinfo=current_now.tzinfo
            )
            end_dt = datetime.combine(today, t_end).replace(tzinfo=current_now.tzinfo)

            return start_dt <= current_now <= end_dt
        except ValueError:
            return False

    def is_overlap(
        self, start_time1: time, end_time1: time, start_time2: time, end_time2: time
    ) -> bool:
        """判断两个时间段(time)是否重叠"""
        today = date.today()
        dt_start1 = datetime.combine(today, start_time1)
        dt_end1 = datetime.combine(today, end_time1)
        dt_start2 = datetime.combine(today, start_time2)
        dt_end2 = datetime.combine(today, end_time2)

        return dt_start1 <= dt_end2 and dt_start2 <= dt_end1

    def get_date_diff_days(self, date1: datetime, date2: datetime) -> int:
        """获取两个日期之间的天数差 (绝对值)"""
        date1 = self.to_timezone(date1).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        date2 = self.to_timezone(date2).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        return abs((date1 - date2).days)

    def days_between(self, dt: datetime | None) -> int | None:
        """获取指定日期到现在过了几天 (signed)"""
        if dt is None:
            return None
        delta = self.now().date() - self.to_timezone(dt).date()
        return delta.days

    def to_date(self, dt: datetime | None) -> date | None:
        """将datetime对象转换为date对象"""
        if dt is None:
            return None
        dt = self.to_timezone(dt)
        return dt.date()

    def to_timestamp_millis(self, dt: datetime | None) -> int | None:
        """将datetime转换为毫秒级时间戳"""
        if dt is None:
            return None
        if dt.tzinfo is None:
            dt = self.localize(dt)
        return int(dt.timestamp() * 1000)

    def from_timestamp_millis(self, timestamp_millis: str | int) -> datetime:
        """从毫秒级时间戳创建datetime对象"""
        if isinstance(timestamp_millis, str):
            timestamp_millis = int(timestamp_millis)
        timestamp_seconds = timestamp_millis / 1000
        return datetime.fromtimestamp(timestamp_seconds, tz=self.get_timezone())

    def to_timestamp_seconds(self, dt: datetime | None) -> int | None:
        """将datetime转换为秒级时间戳"""
        if dt is None:
            return None
        dt = self.to_timezone(dt)
        return int(dt.timestamp())

    def get_quarter_of_year(self, dt: datetime | None) -> int | None:
        """获取指定日期所在的季度"""
        if dt is None:
            return None
        return (dt.month - 1) // 3 + 1

    def week_of_year(self, dt: datetime | None) -> int | None:
        """获取一年中的第几周"""
        if dt is None:
            return None
        return dt.isocalendar()[1]

    def begin_of_day(self, dt: datetime | None) -> datetime | None:
        """获取一天的开始时间"""
        if dt is None:
            return None
        dt = self.to_timezone(dt)
        return datetime.combine(dt.date(), time.min, tzinfo=dt.tzinfo)

    def end_of_day(self, dt: datetime | None) -> datetime | None:
        """获取一天的结束时间"""
        if dt is None:
            return None
        dt = self.to_timezone(dt)
        return datetime.combine(dt.date(), time.max, tzinfo=dt.tzinfo)

    def today_start(self) -> datetime:
        """获取今天的开始时间"""
        return self.begin_of_day(self.now())

    def today_end(self) -> datetime:
        """获取今天的结束时间"""
        return self.end_of_day(self.now())

    def yesterday_start(self) -> datetime:
        """获取昨天的开始时间"""
        yesterday = self.now() - timedelta(days=1)
        return self.begin_of_day(yesterday)

    def begin_of_month(self, dt: datetime | None) -> datetime | None:
        """获取指定日期所在月份的开始时间"""
        if dt is None:
            return None
        dt = self.to_timezone(dt)
        return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    def get_month(self) -> datetime:
        """获取本月的开始时间"""
        return self.begin_of_month(self.now())

    def end_of_month(self, dt: datetime | None) -> datetime | None:
        """获取指定日期所在月份的结束时间"""
        if dt is None:
            return None
        dt = self.to_timezone(dt)

        if dt.month == 12:
            next_month = dt.replace(year=dt.year + 1, month=1, day=1)
        else:
            next_month = dt.replace(month=dt.month + 1, day=1)

        end = next_month - timedelta(microseconds=1)
        return end.replace(hour=23, minute=59, second=59, microsecond=999999)

    def get_month_start_end(self, dt: datetime) -> tuple[datetime, datetime]:
        """获取给定日期所在月份的开始和结束日期时间"""
        return self.begin_of_month(dt), self.end_of_month(dt)

    def get_year(self) -> datetime:
        """获取本年的开始时间"""
        n = self.now()
        return datetime(n.year, 1, 1, 0, 0, 0, tzinfo=self.get_timezone())

    def get_date_range_list(
        self, start_time: datetime, end_time: datetime, interval: int
    ) -> list[list[datetime]]:
        """按照指定的时间间隔，获取时间范围列表"""
        interval_enum = DateIntervalEnum.value_of(interval)
        if interval_enum is None:
            raise ValueError(f"Invalid interval: {interval}")

        start_time = self.begin_of_day(start_time)
        end_time = self.end_of_day(end_time)

        time_ranges: list[list[datetime]] = []
        current: datetime = start_time

        if interval_enum == DateIntervalEnum.DAY:
            while current < end_time:
                next_day = current + timedelta(days=1)
                time_ranges.append([current, next_day - timedelta(microseconds=1)])
                current = next_day

        elif interval_enum == DateIntervalEnum.WEEK:
            while current < end_time:
                days_to_sunday = 6 - current.weekday()
                end_of_week = current + timedelta(days=days_to_sunday)
                end_of_week = self.end_of_day(end_of_week)
                time_ranges.append([current, end_of_week])
                current = end_of_week + timedelta(microseconds=1)

        elif interval_enum == DateIntervalEnum.MONTH:
            while current < end_time:
                month_end = self.end_of_month(current)
                time_ranges.append([current, month_end])
                current = month_end + timedelta(microseconds=1)

        elif interval_enum == DateIntervalEnum.QUARTER:
            while current < end_time:
                quarter = self.get_quarter_of_year(current)
                if quarter == 4:
                    end_of_quarter = datetime(
                        current.year, 12, 31, 23, 59, 59, 999999, tzinfo=current.tzinfo
                    )
                else:
                    end_month = quarter * 3
                    next_q_start = datetime(
                        current.year, end_month + 1, 1, 0, 0, 0, tzinfo=current.tzinfo
                    )
                    end_of_quarter = next_q_start - timedelta(microseconds=1)

                time_ranges.append([current, end_of_quarter])
                current = end_of_quarter + timedelta(microseconds=1)

        elif interval_enum == DateIntervalEnum.YEAR:
            while current < end_time:
                end_of_year = datetime(
                    current.year, 12, 31, 23, 59, 59, 999999, tzinfo=current.tzinfo
                )
                time_ranges.append([current, end_of_year])
                current = end_of_year + timedelta(microseconds=1)

        if time_ranges:
            time_ranges[-1][1] = min(time_ranges[-1][1], end_time)

        return time_ranges

    def format_date_range(
        self, start_time: datetime, end_time: datetime, interval: int
    ) -> str:
        """格式化时间范围为字符串"""
        interval_enum = DateIntervalEnum.value_of(interval)
        if interval_enum is None:
            raise ValueError(f"Invalid interval: {interval}")

        date_fmt = self._settings.date_format
        month_fmt = self._settings.month_format
        year_fmt = self._settings.year_format

        if interval_enum == DateIntervalEnum.DAY:
            return start_time.strftime(date_fmt)

        elif interval_enum == DateIntervalEnum.WEEK:
            week = self.week_of_year(start_time)
            return f"{start_time.strftime(date_fmt)}(第 {week} 周)"

        elif interval_enum == DateIntervalEnum.MONTH:
            return start_time.strftime(month_fmt)

        elif interval_enum == DateIntervalEnum.QUARTER:
            quarter = self.get_quarter_of_year(start_time)
            return f"{start_time.year}-Q{quarter}"

        elif interval_enum == DateIntervalEnum.YEAR:
            return start_time.strftime(year_fmt)

        return start_time.strftime(date_fmt)

    def convert_timestamp_to_datetime(
        self, timestamp_millis: str | int | None
    ) -> datetime | None:
        """将毫秒时间戳转换为 datetime"""
        if timestamp_millis is None:
            return None
        return self.from_timestamp_millis(timestamp_millis)

    def convert_datetime_to_oauth2_data(self, dt: datetime | None) -> int | None:
        """将 datetime 转换为 OAuth2 时间戳"""
        return self.to_timestamp_millis(dt)

    def calculate_oauth2_ttl(self, expiry: datetime, with_buffer: bool = True) -> int:
        """计算 OAuth2 Token TTL"""
        expiry = self.ensure_timezone_aware(expiry)
        current = self.now()
        ttl = int((expiry - current).total_seconds())
        if with_buffer:
            ttl += self._oauth2_config.get_token_buffer_seconds()
        return max(ttl, 0)

    def is_oauth2_token_expired(self, expiry: datetime) -> bool:
        """判断 OAuth2 Token 是否过期"""
        expiry = self.ensure_timezone_aware(expiry)
        return expiry < self.now()

    def generate_oauth2_expiry(
        self, base_seconds: int, client_config_seconds: int | None = None
    ) -> datetime:
        """生成 OAuth2 Token 过期时间"""
        seconds = (
            client_config_seconds
            if client_config_seconds and client_config_seconds > 0
            else base_seconds
        )
        return self.now() + timedelta(seconds=seconds)
