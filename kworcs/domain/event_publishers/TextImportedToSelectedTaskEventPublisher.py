from dataclasses import dataclass

from kworcs.domain.events.TextImportedToSelectedTask import TextImportedToSelectedTask
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class TextImportedToSelectedTaskEventPublisher:
    event_bus: EventBus
    def publish(self, text : str):
        self.event_bus.publish(
            TextImportedToSelectedTask(text)
        )