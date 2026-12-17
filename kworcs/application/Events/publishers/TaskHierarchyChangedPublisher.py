from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.application.Events.TaskHierarchyChanged import TaskHierarchyChanged


@dataclass(frozen=True)
class TaskHierarchyChangedPublisher:
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(
            TaskHierarchyChanged()
        )