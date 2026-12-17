from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime
from datetime import datetime, timedelta, timezone

class Clock:
    def now(self) -> datetime: raise NotImplementedError

class RealClock(Clock):
    def now(self) -> datetime: return datetime.now(timezone.utc)

    def now_ms(self) -> datetime: return ZonedTime(self.now()).epoch_ms


class FakeClock(Clock):
    def __init__(self): self._now = utc_datetime(2026, 1, 1, 9, 00)
    def now(self) -> datetime: return self._now
    def now_ms(self) -> datetime: return ZonedTime(self._now).epoch_ms
    def advance_minutes(self, minutes: int): self._now += timedelta(minutes=minutes)
    def advance_seconds(self, seconds: int): self._now += timedelta(seconds=seconds)
    def advance_ms(self, milliseconds: int): self._now += timedelta(milliseconds=milliseconds)

    def set_datetime(self, dt: datetime):
        self._now = dt
        return self

    def advance_days(self, days: int):
        self._now += timedelta(days=days)
        return self

    def advance_logical_days(self, days: int = 1):
        next_date = (self._now + timedelta(days=days)).date()

        self._now = datetime(
            next_date.year,
            next_date.month,
            next_date.day,
            4,
            0,
            0,
            tzinfo=self._now.tzinfo,
        )

        return self
