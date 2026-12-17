from datetime import datetime, timezone

def utc_date(year, month, day): return datetime(year, month, day, tzinfo=timezone.utc)

def utc_datetime(year, month, day, hour=0, minute=0, second=0):
    return datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc)

def utc_datetime_now(): return datetime.now(tz=timezone.utc)

def datetime_str_to_epoch_ms(dt_str: str) -> int:
    return int(datetime.fromisoformat(dt_str).timestamp() * 1000)

def epoch_ms_to_datetime(epoch_ms : int) -> datetime:
    return datetime.fromtimestamp(epoch_ms / 1000, tz=timezone.utc)

def day_start_from_epoch_ms(epoch_ms: int) -> datetime:
    dt = epoch_ms_to_datetime(epoch_ms)
    day_start = datetime(
        year=dt.year,
        month=dt.month,
        day=dt.day,
        tzinfo=timezone.utc
    )
    return day_start

def current_date_and_time_to_string() -> str:
    return datetime.now(timezone.utc).isoformat()

def date_and_time_to_string(dt : datetime) -> str:
    return dt.isoformat()

def date_string_to_datetime(str):
    return datetime.fromisoformat(str)