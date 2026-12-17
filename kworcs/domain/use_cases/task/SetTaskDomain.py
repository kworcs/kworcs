from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class SetTaskDomain:
    task_repo : TaskRepo
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher
    domain_hierarchy_changed_publisher: DomainHierarchyChangedPublisher
    def execute(self, task_id, domain_id):
        self.task_repo.set_domain_id(task_id, domain_id)
        self.task_hierarchy_changed_publisher.publish()
        self.domain_hierarchy_changed_publisher.publish()
