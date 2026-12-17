from dataclasses import dataclass

from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.domain.events.TimeboxStarted import TimeboxStarted


@dataclass(frozen=True)
class TimeboxStartedPublisher:
    event_bus: EventBus
    timebox_manager : TimeboxManager
    def publish(self):
        task_id = self.timebox_manager.get_active_task_id()
        self.event_bus.publish(TimeboxStarted(task_id))