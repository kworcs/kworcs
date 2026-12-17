from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.domain.events.TimeboxResumed import TimeboxResumed


@dataclass(frozen=True)
class TimeboxResumedPublisher:
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(TimeboxResumed())