from dataclasses import dataclass

from kworcs.domain.events.TextImportedToNewRoot import TextImportedToNewRoot
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class TextImportedToNewRootEventPublisher:
    event_bus: EventBus
    def publish(self, text : str):
        self.event_bus.publish(
            TextImportedToNewRoot(text)
        )