from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.domain.events.AdminModeChanged import AdminModeChanged


@dataclass(frozen=True)
class AdminModeChangedEventPublisher:
    event_bus: EventBus
    def publish(self, new_value : bool):
        self.event_bus.publish(
            AdminModeChanged(new_value)
        )