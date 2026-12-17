from kworcs.domain.Util.ZonedTime import ZonedTime
from datetime import datetime, timezone

def test_equivalent_times_specified_in_different_timezones_product_the_same_epoch_ms():
    utc = ZonedTime(datetime(2026, 1, 1, 9, 00)).epoch_ms
    berlin = ZonedTime(datetime(2026, 1, 1, 10, 00), time_zone="Europe/Berlin").epoch_ms
    assert utc == berlin

def test_utc_time_can_be_converted_to_europe_berlin():
    utc = ZonedTime(datetime(2026, 1, 1, 9, 00))
    berlin = utc.to_timezone("Europe/Berlin")
    assert berlin.hour == 10

def test_12am_until_0359am_count_as_previous_logical_day():
    zt = ZonedTime(datetime(2026, 1, 2, 3, 55), time_zone="Europe/Berlin")
    assert zt.logical_day_start().day == 1

def test_past_4am_counts_as_current_logical_day():
    zt = ZonedTime(datetime(2026, 1, 2, 4, 5), time_zone="Europe/Berlin")
    assert zt.logical_day_start().day == 2
