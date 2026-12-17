import logging
from dataclasses import dataclass

from kworcs.application.Events.PresenceDetected import PresenceDetected
from kworcs.application.Events.PresenceLost import PresenceLost
from kworcs.domain.fsm.TaskManagerFSM import TaskManagerFSM
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager


@dataclass
class TaskManagerFSMDispatcher:
    fsm: TaskManagerFSM
    timebox_manager : TimeboxManager

    def __post_init__(self): #, fsm : TaskManagerFSM):
        self.logger = logging.getLogger(__name__)
        #self.fsm = fsm

    def handle_presence_lost(self, event : PresenceLost):
        if self.timebox_manager.get_active_task() is None:
            return
        self.fsm.absent()

    def handle_presence_detected(self, event : PresenceDetected):
        if self.timebox_manager.get_active_task() is None:
            return
        self.fsm.present()

    # def on_absence_detection_event(self, event_name):
    #     if event_name == "presence_lost": self.fsm.absent()
    #     elif event_name == "presence_detected": self.fsm.present()

    def start_selected_timebox(self): self.fsm.start_selected_timebox()
    def end_current_timebox_and_Start_selected(self): self.fsm.end_current_timebox_and_Start_selected()
    def end_timebox(self): self.fsm.end_timebox()
    def absent(self): self.fsm.absent()
    def resume_from_absent(self): self.fsm.present()
    def complete_current_task(self): self.fsm.complete_current_task()
    def expire_timebox(self):  self.fsm.expire_timebox()
