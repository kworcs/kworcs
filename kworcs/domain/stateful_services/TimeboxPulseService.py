import logging
import threading
from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.application.Events.TimeboxPulseEvent import TimeboxPulseEvent
from kworcs.domain.entities.Clock import Clock
from kworcs.domain.events.TimeboxEnded import TimeboxEnded
from kworcs.domain.events.TimeboxPaused import TimeboxPaused
from kworcs.domain.events.TimeboxResumed import TimeboxResumed
from kworcs.domain.events.TimeboxStarted import TimeboxStarted


@dataclass
class TimeboxPulseService:
    event_bus: EventBus
    clock: Clock
    interval_seconds: int = 10

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

        self._thread = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()

        self._timebox_id = None
        self._active = False


    def on_timebox_started (self, event: TimeboxStarted):
        self.start(event.timebox_id)
    def on_timebox_ended   (self, event: TimeboxEnded):    self.stop()
    def on_timebox_paused  (self, event: TimeboxPaused):   self.pause()
    def on_timebox_resumed (self, event: TimeboxResumed):  self.resume()

    def _loop(self):
        self.logger.info("TimeboxPulseService started")

        try:
            while not self._stop_event.is_set():
                with self._lock:
                    active = self._active
                    timebox_id = self._timebox_id
                if active and timebox_id is not None:
                    self.event_bus.publish(
                        TimeboxPulseEvent(
                            timebox_id=timebox_id,
                            timestamp_ms=self.clock.now_ms()
                        )
                    )
                self._stop_event.wait(self.interval_seconds)

        except Exception:
            self.logger.exception("TimeboxPulseService crashed")
            raise

        finally:
            self.logger.info("TimeboxPulseService stopped")
            with self._lock:
                self._thread = None

    def start(self, timebox_id: int):
        with self._lock:
            self._timebox_id = timebox_id
            self._active = True
            if self._thread is not None and self._thread.is_alive(): return
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._loop, daemon=True, name="TimeboxPulseService")
            self._thread.start()

    def stop(self):
        with self._lock:
            thread = self._thread
            self._active = False
            self._timebox_id = None
        if thread is None: return
        self._stop_event.set()
        if threading.current_thread() != thread: thread.join()

    def pause(self):
        with self._lock: self._active = False
        self.logger.debug("TimeboxPulseService paused")

    def resume(self):
        with self._lock:
            if self._timebox_id is not None: self._active = True
        self.logger.debug("TimeboxPulseService resumed")

    def is_running(self) -> bool:
        with self._lock:
            return (
                self._thread is not None
                and self._thread.is_alive()
            )