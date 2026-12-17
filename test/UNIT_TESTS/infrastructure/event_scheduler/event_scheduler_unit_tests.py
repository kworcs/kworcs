"""test fixtures"""
import logging
import pytest

from kworcs.domain.entities.Clock import FakeClock
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.infrastructure.events.TemporalEventScheduler import TemporalEventScheduler
#from test.infrastructure.events.FakeClock import FakeClock


# from kworcs.infrastructure.events.EventBus import EventBus
# from kworcs.infrastructure.events.TemporalEventScheduler import TemporalEventScheduler
# from kworcs.domain.entities.Clock import FakeClock


class TestEvent:
    pass

@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def event_bus():
    return EventBus()


@pytest.fixture
def scheduler(clock, event_bus):
    return TemporalEventScheduler(
        clock=clock,
        event_bus=event_bus,
        logger=logging.getLogger("test"),
    )

"""schedule()"""
def test1_schedule_adds_event(scheduler):
    scheduled = scheduler.schedule( TestEvent(), interval_ms=1000 )
    assert scheduled in scheduler._scheduled_events
    assert scheduled.interval_ms == 1000

"""event not due"""
def test2_process_before_due_time_publishes_nothing(scheduler, clock, event_bus):
    received = []
    event_bus.subscribe( TestEvent, lambda e: received.append(e) )
    scheduler.schedule( TestEvent(), interval_ms=1000 )
    clock.advance_ms(999)
    scheduler.process()
    assert received == []

"""event due"""
def test3_process_when_due_publishes_event(scheduler, clock, event_bus):
    received = []
    event_bus.subscribe( TestEvent, lambda e: received.append(e) )
    scheduler.schedule( TestEvent(), interval_ms=1000 )
    clock.advance_ms(1000)
    scheduler.process()
    assert len(received) == 1

"""repeated execution"""
def test4_process_repeats_at_interval(scheduler, clock, event_bus):
    received = []
    event_bus.subscribe( TestEvent, lambda e: received.append(e) )
    scheduler.schedule( TestEvent(), interval_ms=1000 )
    for _ in range(5):
        clock.advance_ms(1000)
        scheduler.process()
    assert len(received) == 5

class FastEvent:
    pass

class SlowEvent:
    pass

"""multiple intervals"""
def test5_multiple_events_run_at_different_rates(scheduler, clock, event_bus):
    fast = []
    slow = []
    event_bus.subscribe( FastEvent, lambda e: fast.append(e) )
    event_bus.subscribe( SlowEvent, lambda e: slow.append(e) )
    scheduler.schedule( FastEvent(), interval_ms=1000 )
    scheduler.schedule( SlowEvent(), interval_ms=5000 )
    for _ in range(10):
        clock.advance_ms(1000)
        scheduler.process()
    assert len(fast) == 10
    assert len(slow) == 2

"""unschedule"""
def test6_unschedule_stops_future_execution(scheduler, clock, event_bus):
    received = []
    event_bus.subscribe( TestEvent, lambda e: received.append(e) )
    scheduled = scheduler.schedule( TestEvent(), interval_ms=1000 )
    scheduler.unschedule(scheduled)
    clock.advance_ms(5000)
    scheduler.process()
    assert received == []

"""disabled event"""
def test7_disabled_event_is_not_published(scheduler, clock, event_bus):
    received = []
    event_bus.subscribe( TestEvent, lambda e: received.append(e) )
    scheduled = scheduler.schedule( TestEvent(), interval_ms=1000 )
    scheduled.enabled = False
    clock.advance_ms(1000)
    scheduler.process()
    assert received == []

"""reschedules correctly"""
def test8_next_run_is_advanced_after_publish(scheduler, clock):
    start_ms = clock.now_ms()
    scheduled = scheduler.schedule( TestEvent(), interval_ms=1000 )
    clock.advance_ms(1000)
    scheduler.process()
    assert scheduled.next_run_ms == start_ms + 2000

"""exception isolation"""
def test9_exception_does_not_stop_scheduler(scheduler, clock, event_bus):
    def failing_handler(event): raise RuntimeError()
    counter = []
    event_bus.subscribe( TestEvent, failing_handler )
    event_bus.subscribe( TestEvent, lambda e: counter.append(e) )
    scheduler.schedule( TestEvent(), interval_ms=1000 )
    clock.advance_ms(1000)
    scheduler.process()
    assert len(counter) == 1

