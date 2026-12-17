from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.domain.events.TimeboxEnded import TimeboxEnded


@dataclass(frozen=True)
class TimeboxEndedPublisher:
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(TimeboxEnded())