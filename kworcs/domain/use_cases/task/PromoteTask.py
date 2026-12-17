from dataclasses import dataclass
from typing import Iterable

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Exceptions.Exceptions import ValidationError
from kworcs.application.formatting.normalize_ids import normalize_ids
from kworcs.domain.stateless_services.Obsidian.ObsidianMoveTaskDirService import ObsidianMoveTaskDirService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_cases.domain.AddDomain import AddDomain
from kworcs.domain.use_cases.domain.SetDomainOnTaskHierarchy import SetDomainOnTaskHierarchy
from kworcs.domain.use_cases.task.DeleteTask import DeleteTask
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class PromoteTask:
    task_repo: TaskRepo
    domain_repo : DomainRepo
    vault_path_service: VaultPathService
    obsidian_move_task_dir_service : ObsidianMoveTaskDirService
    app_query : AppQuery
    add_domain : AddDomain
    set_domain_on_task_hierarchy : SetDomainOnTaskHierarchy
    delete_task : DeleteTask
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher
    projection_tree_changed_publisher: DomainHierarchyChangedPublisher


    def validate_promoteable(self, task_id):
        task_name = self.app_query.get_task_name(task_id)
        if self.app_query.task_has_timeboxes(task_id):
            raise ValidationError(f"Task {task_name} ({task_id}) cannot be promoted to domain since it has associated timeboxes")
        if self.app_query.task_has_documents(task_id):
            raise ValidationError(
                f"Task {task_name} ({task_id}) cannot be promoted to domain "
                "since it has associated documents"
            )
    def execute(self, domain_id, task_ids: int | Iterable[int]) -> None:
        task_ids = normalize_ids(task_ids)
        for task_id_str in task_ids:
            task_id = int(task_id_str)
            self.validate_promoteable(task_id)

            task_name = self.app_query.get_task_name(task_id)
            parent_domain = self.domain_repo.get_parent_id(domain_id)
            self.add_domain.execute(parent_domain, task_name)
            domain_name = task_name
            domain_id = self.app_query.get_domain_id_from_name(domain_name)
            self.set_domain_on_task_hierarchy.execute(task_id, domain_id)
            # delete the root task, effectively converting the task to a domain
            self.delete_task.execute(domain_id, [task_id])

        self.task_hierarchy_changed_publisher.publish()
        self.projection_tree_changed_publisher.publish()


