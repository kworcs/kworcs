from dataclasses import dataclass

from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.stateless_services.ImporterService import TabIndentedTasksOutlineImporter
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class ImportTextAsNewTasksToSelectedTask:
    task_hierarchy_changed_publisher : TaskHierarchyChangedPublisher
    task_repo : TaskRepo
    selection_manager: SelectionManager

    def execute(self, text):
        domain_id = self.selection_manager.get_selected_domain()
        parent_id = self.selection_manager.get_selected_task(domain_id)
        TabIndentedTasksOutlineImporter.parse_tasks_text_to_tasks(text, self.task_repo, domain_id, parent_id)
        self.task_hierarchy_changed_publisher.publish()
