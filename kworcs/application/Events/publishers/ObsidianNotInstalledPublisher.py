from dataclasses import dataclass

from kworcs.application.Events.ObsidianNotInstalled import ObsidianNotInstalled
from kworcs.infrastructure.events.EventBus import EventBus



@dataclass(frozen=True)
class ObsidianNotInstalledPublisher:
    event_bus: EventBus
    def publish(self): self.event_bus.publish(ObsidianNotInstalled())