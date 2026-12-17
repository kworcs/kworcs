from __future__ import annotations

import threading
from dataclasses import dataclass, field
from logging import Logger
from typing import Any

from .EventBus import EventBus
from .TemporalEvent import TemporalEvent
from ...domain.entities.Clock import Clock


@dataclass
class TemporalEventScheduler:
    clock: Clock
    event_bus: EventBus
    logger: Logger
    _scheduled_events: list[TemporalEvent] = field(default_factory=list, init=False)
    _lock: threading.RLock = field(default_factory=threading.RLock, init=False)
    _stop_event: threading.Event = field(default_factory=threading.Event, init=False)
    _thread: threading.Thread | None = field(default=None, init=False)

    def start(self) -> None:
        """Starts the scheduler thread."""
        with self._lock:
            if self._thread is not None: return
            self._stop_event.clear()
            thread = threading.Thread(target=self._run, name="TemporalEventScheduler", daemon=True)
            self._thread = thread
        thread.start()

    def stop(self) -> None:
        """Stops the scheduler."""
        with self._lock:
            thread = self._thread
            if thread is None: return
            self.logger.info("Stopping TemporalEventScheduler")
            self._stop_event.set()
        thread.join()
        with self._lock:
            if self._thread is thread:
                self._thread = None

    def schedule(self, event:Any, interval_ms:int, start_immediately:bool=False) -> TemporalEvent:
        now = self.clock.now_ms()
        scheduled = TemporalEvent(
            event=event,
            interval_ms=interval_ms,
            next_run_ms=( now if start_immediately else now + interval_ms ),
        )
        with self._lock: self._scheduled_events.append(scheduled)
        return scheduled

    def unschedule(self, scheduled_event:TemporalEvent) -> None:
        with self._lock:
            if scheduled_event in self._scheduled_events: self._scheduled_events.remove(scheduled_event)

    def _run(self) -> None:
        """_run() has one responsibility: Keep processing alive."""
        while not self._stop_event.is_set():
            self.process()
            timeout = self._calculate_sleep_time()
            self._stop_event.wait(timeout / 1000.0)

    def process(self) -> None:
        now = self.clock.now_ms()
        with self._lock:
            due_events = [
                e
                for e in self._scheduled_events
                if e.enabled and e.next_run_ms <= now
            ]
        for scheduled in due_events:
            try:
                self.event_bus.publish(scheduled.event)
            except Exception:
                self.logger.exception("Scheduled event failed: %s", type(scheduled.event).__name__)
            finally:
                scheduled.schedule_next()

    def _calculate_sleep_time(self) -> int:
        with self._lock:
            if not self._scheduled_events: return 1000
            now = self.clock.now_ms()
            next_run = min(
                e.next_run_ms
                for e in self._scheduled_events
                if e.enabled
            )
        return max(1, next_run - now)

