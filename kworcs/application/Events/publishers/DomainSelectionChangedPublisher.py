from dataclasses import dataclass
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.application.Events.DomainSelectionChanged import DomainSelectionChanged


@dataclass(frozen=True)
class DomainSelectionChangedPublisher:
    event_bus: EventBus
    def publish(self, domain_id):
        self.event_bus.publish(
            DomainSelectionChanged(domain_id)
        )