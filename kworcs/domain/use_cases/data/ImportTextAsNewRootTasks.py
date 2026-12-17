from dataclasses import dataclass

from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.domain.stateless_services.ImporterService import TabIndentedTasksOutlineImporter
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class ImportTextAsNewRootTasks:
    task_hierarchy_changed_publisher : TaskHierarchyChangedPublisher
    task_repo : TaskRepo
    app_query : AppQuery

    def execute(self, text):
        selected_domain_id = self.app_query.get_selected_domain_id()
        TabIndentedTasksOutlineImporter.parse_tasks_text_to_tasks(text, self.task_repo, selected_domain_id)
        self.task_hierarchy_changed_publisher.publish()
