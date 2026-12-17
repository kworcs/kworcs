from __future__ import annotations
from datetime import datetime, timezone, timedelta, date
from zoneinfo import ZoneInfo
from kworcs.domain.Util.utc_datetime import utc_datetime


FOUR_HOURS_MS = 4 * 60 * 60 * 1000

class ZonedTime:


    #def __init__(
    #        self,
    #        value: int | str | datetime | ZonedTime | None = None,
    #        timezone_id: int | None = None,
    #):
    def __init__(
            self,
            value: int | str | datetime | ZonedTime | None = None,
            zoneinfo: ZoneInfo | None = None,
            time_zone: str | None = None,
    ):
        if time_zone is not None:
            zoneinfo=ZoneInfo(time_zone)

        if zoneinfo is None: zoneinfo = timezone.utc
        if value is None:
            self._dt = datetime.now(tz=zoneinfo)
        elif isinstance(value, int):
            self._dt = datetime.fromtimestamp(value / 1000, tz=zoneinfo)
        elif isinstance(value, datetime):
            if value.tzinfo is None:
                value = value.replace(tzinfo=zoneinfo)
            else:
                value = value.astimezone(zoneinfo)
            if value.tzinfo is None: raise ValueError("Naive datetime not allowed - must include timezone")
            self._dt = value # .astimezone(timezone.utc)
        elif isinstance(value, date):
            self._dt = utc_datetime(value.year, value.month, value.day)
        elif isinstance(value, str):
            value = value.strip()
            if value.isdigit():
                self._dt = datetime.fromtimestamp(int(value) / 1000, tz=ZoneInfo(zoneinfo))
            else:
                dt = datetime.fromisoformat(value)
                #dt.tzinfo = zoneinfo
                dt.replace(tzinfo=zoneinfo)
                if dt.tzinfo is None: raise ValueError("Naive datetime string not allowed - must include timezone")
                self._dt = dt # .astimezone(timezone.utc)
        elif isinstance(value, ZonedTime):
            self._dt = value._dt
            if self._dt.tzinfo is None:
                self._dt = self._dt.replace(tzinfo=zoneinfo)
            else:
                self._dt = self._dt.astimezone(zoneinfo)
            if self._dt.tzinfo is None: raise ValueError("Naive datetime not allowed - must include timezone")
        else: raise TypeError(f"Unsupported type: {type(value)}")

# Serialization Properties ---------------------------------------

    @property
    def year(self) -> int: return self._dt.year
    @property
    def month(self) -> int: return self._dt.month
    @property
    def day(self) -> int: return self._dt.day
    @property
    def hour(self) -> int: return self._dt.hour
    @property
    def minute(self) -> int: return self._dt.minute
    @property
    def second(self) -> int: return self._dt.second
    @property
    def epoch_ms(self) -> int: return int(self._dt.timestamp() * 1000)
    @property
    def datetime(self) -> datetime: return self._dt
    @property
    def iso(self) -> str: return self._dt.isoformat()
    @property
    def isoformat(self) -> str: return self._dt.isoformat()
    @property
    def sqlite(self) -> str: return self._dt.strftime("%Y-%m-%d %H:%M:%S%z")
    

# Timezone -------------------------------------------------------

    # def to_timezone(self, timezone_name: str):
    #     return ZonedTime(self._dt.astimezone(ZoneInfo(timezone_name)))

    def to_timezone(self, timezone_name: str):
        zoneinfo = ZoneInfo(timezone_name)
        return ZonedTime(self._dt, zoneinfo=zoneinfo)

# TIME BUCKETS ---------------------------------------------------

    def logical_day_start(self) -> "ZonedTime":
        DAY_BOUNDARY_HOUR = 4; DAY_OFFSET = timedelta(hours=DAY_BOUNDARY_HOUR)
        # if time is between midnight and 4:am then subtract one
        shifted = self._dt - DAY_OFFSET
        return ZonedTime( datetime(shifted.year, shifted.month, shifted.day, tzinfo=timezone.utc) )
    def logical_day_start_epoch_ms(self) -> int:
        return self.logical_day_start().epoch_ms

    # refactor and call from temporal normalisation


    # def logical_next_day_start(self):
    #     DAY_BOUNDARY_HOUR = 4
    #     DAY_OFFSET = timedelta(hours=DAY_BOUNDARY_HOUR)
    #     boundary = self._dt.replace(
    #         hour=DAY_BOUNDARY_HOUR,
    #         minute=0,
    #         second=0,
    #         microsecond=0,
    #     )

    # def next_timezone_4am_boundary_as_utc_datetime(epoch_ms: int, TIMEZONE: str) -> datetime:
    #     """
    #     Return the next 04:00 Europe/Berlin boundary strictly after dt.
    #
    #     dt must be timezone-aware and in UTC.
    #     Returns a timezone-aware UTC datetime.
    #     """
    #     if TIMEZONE is None: raise ValueError(
    #         "TIMEZONE must be specified to determine day boundary for Epoch_ms value")
    #     local_dt = ZonedTime(epoch_ms, tzinfo=ZoneInfo(TIMEZONE)).datetime
    #     boundary = local_dt.replace(
    #         hour=DAY_BOUNDARY_HOUR,
    #         minute=0,
    #         second=0,
    #         microsecond=0,
    #     )
    #     if local_dt >= boundary: boundary += timedelta(days=1)
    #     return boundary.astimezone(ZoneInfo("UTC"))
    #

    def logical_week_start(self) -> "ZonedTime":
        return ZonedTime( self._dt - timedelta(days=self._dt.weekday()) )
    def logical_month_start(self):
        return ZonedTime( datetime(year=self._dt.year, month=self._dt.month, day=1, hour=4, tzinfo=timezone.utc) )
    def logical_quarter_start(self):
        return ZonedTime( datetime(year=self._dt.year, month=((self._dt.month - 1) // 3) * 3 + 1, day=1, hour=4, tzinfo=timezone.utc) )
    def logical_year_start(self):
        return ZonedTime( datetime(year=self._dt.year, month=1, day=1, hour=4, tzinfo=timezone.utc) )

    def is_week_start(self) -> bool: return self.logical_week_start().datetime.date() == self._dt.date()
    def is_month_start(self) -> bool: return self.logical_month_start().datetime.date() == self._dt.date()
    def is_quarter_start(self) -> bool: return self.logical_quarter_start().datetime.date() == self._dt.date()
    def is_year_start(self) -> bool: return self._dt.month == 1 and self._dt.day == 1

    def get_period_start_date(self, period_type):
        match period_type:
            case "day": return self.logical_day_start()
            case "week": return self.logical_week_start()
            case "month": return self.logical_month_start()
            case "quarter": return self.logical_quarter_start()
            case "year": return self.logical_year_start()
