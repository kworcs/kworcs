from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.application.Events.ObsidianRestartRequired import ObsidianRestartRequired


@dataclass(frozen=True)
class ObsidianRestartRequiredPublisher:
    event_bus: EventBus

    def publish(self):
        self.event_bus.publish(
            ObsidianRestartRequired()
        )