from dataclasses import dataclass

from kworcs.application.Events.KnowledgebaseFolderSelectionChanged import KnowledgebaseFolderSelectionChanged
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class KnowledgebaseFolderSelectionChangedPublisher:
    event_bus: EventBus
    def publish(self, knowledgebase_folder_id):
        self.event_bus.publish(
            KnowledgebaseFolderSelectionChanged(knowledgebase_folder_id)
        )