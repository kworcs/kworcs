from dataclasses import dataclass

from kworcs.domain.event_publishers.AdminModeChangedEventPublisher import AdminModeChangedEventPublisher
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class ToggleAdminMode:
    app_state_repo : AppStateRepo
    admin_mode_changed_event_publisher : AdminModeChangedEventPublisher

    def execute(self):
        new_value = not self.app_state_repo.get_admin_mode()
        self.app_state_repo.set_admin_mode(new_value)
        self.admin_mode_changed_event_publisher.publish(new_value)
