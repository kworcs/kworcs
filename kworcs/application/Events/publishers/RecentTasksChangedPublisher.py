from dataclasses import dataclass

from kworcs.application.Events.RecentTasksChanged import RecentTasksChanged
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class RecentTasksChangedPublisher:
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(RecentTasksChanged())