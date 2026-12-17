import logging
from dataclasses import dataclass

from kworcs.application.Events.AppEnded import AppEnded
from kworcs.application.Events.AppStarted import AppStarted
from kworcs.application.Events.PresenceDetected import PresenceDetected
from kworcs.application.Events.PresenceLost import PresenceLost
from kworcs.domain.events.HeartbeatEvent import HeartbeatEvent
from kworcs.domain.use_cases.domain.TimezoneMgr import TimezoneMgr
from kworcs.infrastructure.database.repositories.SessionRepo import SessionRepo
from kworcs.infrastructure.database.repositories.AbsenceRepo import AbsenceRepo


@dataclass
class SessionMgr:
    session_repo : SessionRepo
    absence_repo : AbsenceRepo
    timezone_mgr : TimezoneMgr

    def __post_init__(self):
        self.on_event = None
        self.timezone_id = self.timezone_mgr.get_configured_timezone_id()
        self.session_current_entry_id = None
        self.absence_current_entry_id = None
        self.logger = logging.getLogger(__name__)

    def handle_app_started(self, event : AppStarted|None=None):
        print(f"App started")
        self.session_current_entry_id = self.session_repo.do_start(
            self.timezone_mgr.get_configured_timezone_id()
        )

    def handle_app_ended(self, event : AppEnded|None=None):
        print(f"App ended")
        self.session_repo.do_stop(self.session_current_entry_id)
        self.session_current_entry_id = None

    def handle_heartbeat_event(self, event: HeartbeatEvent|None=None):
        self.session_repo.set_last_pulse(self.session_current_entry_id)
        self.absence_repo.set_last_pulse(self.absence_current_entry_id)

    def handle_presence_lost(self, event: PresenceLost|None=None):
        self.absence_current_entry_id = self.absence_repo.do_start(self.timezone_id)
        self.absence_repo.set_scalar_where_id(
            "session_id",
            self.session_current_entry_id,
            self.absence_current_entry_id
        )

    def handle_presence_detected(self, event: PresenceDetected|None=None):
        if self.absence_current_entry_id is not None:
            self.absence_repo.do_stop(self.absence_current_entry_id)
            self.absence_current_entry_id = None
