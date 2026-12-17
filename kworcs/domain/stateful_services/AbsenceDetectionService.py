from dataclasses import dataclass
import logging
import subprocess
import threading

from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.application.Events.AppEnded import AppEnded
from kworcs.application.Events.AppStarted import AppStarted
from kworcs.application.Events.PresenceDetected import PresenceDetected
from kworcs.application.Events.PresenceLost import PresenceLost
from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass
class AbsenceDetectionService:
    app_config: AppConfig
    task_repo: TaskRepo
    timebox_manager: TimeboxManager
    misc_state_manager : SystemServiceCallStateManager
    env : Environment
    event_bus: EventBus

    def handle_app_ended(self, event: AppEnded):
        self.stop()

    def handle_app_started(self, event: AppStarted):
        self.start()

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)
        self.threshold = self.app_config.absence_detection_service_threshold_seconds
        self.poll_interval = self.app_config.absence_detection_service_poll_interval_seconds
        self._presence_state = "PRESENT"
        self._thread = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self.on_event = None

    def set_on_event(self, on_event):
        self.on_event = on_event

    def _get_idle_seconds(self):
        result = subprocess.run(
            ["xprintidle"],
            capture_output=True, text=True, check=True
        )
        return int(result.stdout.strip()) // 1000

    def _loop(self):
        #self.logger.info("AbsenceDetectionService started")
        try:
            while not self._stop_event.is_set():
                idle_seconds = self._get_idle_seconds()
                if idle_seconds >= self.threshold and self._presence_state == "PRESENT":
                    #self.logger.info("EVENT presence_lost")
                    self._presence_state = "ABSENT"
                    #if self.on_event: self.on_event("presence_lost")
                    self.event_bus.publish(PresenceLost())
                elif idle_seconds < self.threshold and self._presence_state == "ABSENT":
                    #self.logger.info("EVENT presence_detected")
                    self._presence_state = "PRESENT"
                    #if self.on_event: self.on_event("presence_detected")
                    self.event_bus.publish(PresenceDetected())
                #
                # Wait for either:
                #
                # 1) stop requested
                # 2) poll interval elapsed
                #
                self._stop_event.wait(self.poll_interval)

        except Exception:
            self.logger.exception("AbsenceDetectionService crashed")
            raise

        finally:
            #self.logger.info("AbsenceDetectionService stopped")
            with self._lock:
                self._thread = None

    def start(self):
        #active_task_id = self.timebox_manager.get_active_task_id()
        #task_absence_detection_enabled = self.task_repo.get_absence_detection_enabled(active_task_id)
        #if not task_absence_detection_enabled: return
        self.misc_state_manager.absence_detection_service_called = True
        if self.env == Environment.TEST: return

        # if self.app_state_repo.get_absence_detection_service_active() and self.absence_detection_service.should_run_for_task(
        #         selected_task_id):

        with self._lock:
            if self._thread is not None and self._thread.is_alive(): return
            self._stop_event.clear()
            self._thread = threading.Thread(
                target=self._loop,
                daemon=True,
                name="AbsenceDetectionService"
            )
            self._thread.start()

    def stop(self):
        with self._lock: thread = self._thread
        if thread is None: return
        self._stop_event.set()
        if threading.current_thread() != thread: thread.join()

    def should_run_for_task(self, task_id):
        enabled = self.task_repo.get_absence_detection_enabled(task_id)
        return enabled

    def is_running(self) -> bool:
        with self._lock:
            return self._thread is not None and self._thread.is_alive()
