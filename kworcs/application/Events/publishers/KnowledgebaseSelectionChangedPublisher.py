from dataclasses import dataclass

from kworcs.application.Events.KnowledgebaseFolderSelectionChanged import KnowledgebaseFolderSelectionChanged
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class KnowledgebaseSelectionChangedPublisher:
    event_bus: EventBus
    app_query : AppQuery
    def publish(self, knowledgebase_folder_id=None, domain_id=None):

        if knowledgebase_folder_id is None:
            if domain_id is None:
                domain_id = self.app_query.get_selected_domain_id()
            knowledgebase_folder_id = self.app_query.get_selected_task(
                domain_id
            )
        else:
            if domain_id is None:
                domain_id = self.app_query.get_task_domain_id(knowledgebase_folder_id)
        self.event_bus.publish(
            KnowledgebaseFolderSelectionChanged(knowledgebase_folder_id)
        )