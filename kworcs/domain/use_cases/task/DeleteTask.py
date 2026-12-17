from dataclasses import dataclass
from typing import Iterable

from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Exceptions.Exceptions import ValidationError
from kworcs.application.formatting.normalize_ids import normalize_ids
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultTaskTransform import VaultTaskTransform
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class DeleteTask:
    task_repo: TaskRepo
    vault_path_service: VaultPathService
    vault_task_transform : VaultTaskTransform
    app_query : AppQuery
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher

    def validate_deletable(self, task_id):
        if self.app_query.task_has_timeboxes(task_id):
            raise ValidationError(f"Task {task_id} cannot be deleted since it has associated timeboxes")

        # if self.app_query.task_has_subtasks(task_id):
        #     raise ValidationError(f"Task {task_id} cannot be deleted since it has sub-tasks")


    def execute(self, domain_id, task_ids: int | Iterable[int]) -> None:
        task_ids = normalize_ids(task_ids)
        for task_id_str in task_ids:
            task_id = int(task_id_str)
            self.validate_deletable(task_id)

            task_parent_id = self.task_repo.get_parent_id(task_id)
            # set descendents of task_id to have None parent_id
            child_ids = self.task_repo.get_child_ids(task_id)
            for child_id in child_ids:
                orig_logicalpath = self.vault_path_service.task_logicalpath(domain_id, child_id)
                self.task_repo.set_scalar_where_id("parent_id", task_parent_id, child_id)
                new_logicalpath = self.vault_path_service.task_logicalpath(domain_id, child_id)
                self.vault_task_transform.execute(orig_logicalpath, new_logicalpath)

            self.task_repo.delete_task(task_id)

        self.task_hierarchy_changed_publisher.publish()


