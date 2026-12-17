from dataclasses import dataclass

from kworcs.application.Events.AppEnded import AppEnded
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class AppEndedPublisher:
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(
            AppEnded()
        )