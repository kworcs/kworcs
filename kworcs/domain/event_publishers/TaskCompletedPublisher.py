from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.domain.events.TaskCompleted import TaskCompleted


@dataclass(frozen=True)
class TaskCompletedPublisher:
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(TaskCompleted())