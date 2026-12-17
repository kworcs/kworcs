from dataclasses import dataclass

from kworcs.application.Events.KnowledgebaseHierarchyChanged import KnowledgebaseHierarchyChanged
from kworcs.infrastructure.database.repositories.ReadModelService import ReadModelService
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class KnowledgebaseHierarchyChangedPublisher:
    read_model_service: ReadModelService
    event_bus: EventBus
    def publish(self):
        self.event_bus.publish(
            KnowledgebaseHierarchyChanged(
                self.read_model_service.get_domain_hierarchy()
            )
        )