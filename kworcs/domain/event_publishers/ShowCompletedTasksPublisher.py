from dataclasses import dataclass

from kworcs.domain.events.ShowCompletedTasksChanged import ShowCompletedTasksChanged
from kworcs.infrastructure.events.EventBus import EventBus

@dataclass(frozen=True)
class ShowCompletedTasksPublisher:
    event_bus: EventBus
    def publish(self, new_value : bool):
        self.event_bus.publish(
            ShowCompletedTasksChanged(new_value)
        )