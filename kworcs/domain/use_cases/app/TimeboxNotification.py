from dataclasses import dataclass

from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateless_services.SystemNotifierService import SystemNotifierService
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class TimeboxNotification:
    timebox_manager : TimeboxManager
    system_notifier : SystemNotifierService
    misc_state_manager: SystemServiceCallStateManager
    app_state_repo : AppStateRepo

    def execute(self):
        task_name = self.timebox_manager.get_active_task_name()
        if task_name is None: return
        if self.app_state_repo.get_system_notification_service_active():
            self.system_notifier.notify(
                title="Timebox Notification",
                message=f"Timebox Notification for task: '{task_name}'.",
                urgency="critical"
            )
            self.system_notifier.play_sound()
        self.misc_state_manager.system_notification_service_called = True
