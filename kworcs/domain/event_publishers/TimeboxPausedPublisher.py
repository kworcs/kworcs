from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.domain.events.TimeboxPaused import TimeboxPaused


@dataclass(frozen=True)
class TimeboxPausedPublisher:
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(TimeboxPaused())