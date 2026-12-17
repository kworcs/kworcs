from dataclasses import dataclass

from kworcs.application.Events.publishers.KnowledgebaseSelectionChangedPublisher import \
    KnowledgebaseSelectionChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.application.Events.publishers.AppDimensionsChangePublisher import AppDimensionsChangePublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class InitialiseDomainData:
    task_hierarchy_change_publisher: TaskHierarchyChangedPublisher
    task_selection_changed_publisher: TaskSelectionChangedPublisher
    app_dimensions_change_publisher : AppDimensionsChangePublisher
    task_selection_manager : SelectionManager
    app_state_repo : AppStateRepo
    knowledgebase_selection_changed_publisher: KnowledgebaseSelectionChangedPublisher

    def execute(self):
        self.task_hierarchy_change_publisher.publish()
        domain_id = self.app_state_repo.get_selected_domain_id()
        selected_task_id = self.task_selection_manager.get_selected_task(domain_id)
        selected_knowledgebase_folder_id = self.task_selection_manager.get_selected_knowledgebase_folder()
        self.task_selection_changed_publisher.publish(selected_task_id)
        self.knowledgebase_selection_changed_publisher.publish(selected_knowledgebase_folder_id, domain_id)
        self.app_dimensions_change_publisher.publish()
