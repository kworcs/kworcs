import logging
import pytest

from kworcs.domain.entities.Clock import RealClock
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.infrastructure.events.TemporalEventScheduler import TemporalEventScheduler

import threading
import time

class TestEvent: pass

@pytest.fixture
def event_bus(): return EventBus()

@pytest.fixture
def scheduler(event_bus): return TemporalEventScheduler(clock=RealClock(), event_bus=event_bus, logger=logging.getLogger("test"))

"""start() starts the thread"""
def test1_start_creates_thread(scheduler):
    scheduler.start()
    try:
        assert scheduler._thread is not None
        assert scheduler._thread.is_alive()
    finally:
        scheduler.stop()

"""stop() terminates the thread"""
def test2_stop_terminates_thread(scheduler):
    scheduler.start()
    scheduler.stop()
    assert scheduler._thread is None

"""scheduler publishes events automatically"""
def test3_background_thread_publishes_events(event_bus):
    received = threading.Event()
    def handler(event): received.set()
    event_bus.subscribe(TestEvent, handler)
    scheduler = TemporalEventScheduler(clock=RealClock(), event_bus=event_bus, logger=logging.getLogger("test"))
    scheduler.schedule(TestEvent(), interval_ms=100, start_immediately=False)
    scheduler.start()
    try:
        assert received.wait(timeout=1)
    finally:
        scheduler.stop()

"""background thread repeatedly publishes"""
def test4_background_thread_repeatedly_publishes(scheduler, event_bus):
    counter = 0
    lock = threading.Lock()
    def handler(event):
        nonlocal counter
        with lock: counter += 1
    event_bus.subscribe(TestEvent, handler)
    scheduler.schedule(TestEvent(), interval_ms=100)
    scheduler.start()
    try:
        time.sleep(0.55)
    finally:
        scheduler.stop()
    assert counter >= 5

"""unschedule while running"""
def test5_unschedule_stops_future_publications(scheduler, event_bus):
    counter = 0
    lock = threading.Lock()
    def handler(event):
        nonlocal counter
        with lock: counter += 1
    event_bus.subscribe(TestEvent, handler)
    scheduled = scheduler.schedule(TestEvent(), interval_ms=100)
    scheduler.start()
    try:
        time.sleep(0.35)
        scheduler.unschedule(scheduled)
        with lock: count_after_unschedule = counter
        time.sleep(0.35)
    finally:
        scheduler.stop()
    assert counter == count_after_unschedule

"""stop interrupts waiting"""
def test6_stop_interrupts_wait(scheduler):
    scheduler.schedule(TestEvent(), interval_ms=60000)
    scheduler.start()
    start = time.perf_counter()
    scheduler.stop()
    elapsed = time.perf_counter() - start
    assert elapsed < 0.5

"""catches a subtle regression"""
def test7_multiple_events_run_independently(scheduler, event_bus):
    fast = 0
    slow = 0
    lock = threading.Lock()
    class FastEvent: pass
    class SlowEvent: pass
    def fast_handler(event):
        nonlocal fast
        with lock: fast += 1
    def slow_handler(event):
        nonlocal slow
        with lock: slow += 1
    event_bus.subscribe(FastEvent, fast_handler)
    event_bus.subscribe(SlowEvent, slow_handler)
    scheduler.schedule(FastEvent(), interval_ms=100)
    scheduler.schedule(SlowEvent(), interval_ms=250)
    scheduler.start()
    try:
        time.sleep(0.65)
    finally:
        scheduler.stop()
    assert fast >= 6
    assert slow >= 2