from dataclasses import dataclass

from kworcs.domain.events.DomainExplorerVisibleChanged import DomainExplorerVisibleChanged
from kworcs.infrastructure.events.EventBus import EventBus

@dataclass(frozen=True)
class DomainExplorerPublisher:
    event_bus: EventBus
    def publish(self, new_value : bool):
        self.event_bus.publish(
            DomainExplorerVisibleChanged(new_value)
        )