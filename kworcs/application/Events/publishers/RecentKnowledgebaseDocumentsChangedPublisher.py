from dataclasses import dataclass

from kworcs.application.Events.RecentKnowledgebaseDocumentsChanged import RecentKnowledgebaseDocumentsChanged
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class RecentKnowledgebaseDocumentsChangedPublisher:
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(RecentKnowledgebaseDocumentsChanged())