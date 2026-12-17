from dataclasses import dataclass
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultTaskTransform import VaultTaskTransform
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class ChangeTaskParentId:
    task_repository: TaskRepo
    vault_task_transform : VaultTaskTransform
    app_state : AppStateRepo
    vault_path_service : VaultPathService
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher

    def execute(self, task_ids, new_parent_id):
        domain_id = self.app_state.get_selected_domain_id()
        for task_id in task_ids:
            orig_logicalpath = self.vault_path_service.task_logicalpath(
               domain_id, task_id,
            )
            self.task_repository.set_node_parent(
                task_id, new_parent_id
            )
            new_logicalpath = self.vault_path_service.task_logicalpath(
               domain_id, task_id,
            )

            self.vault_task_transform.execute(
                orig_logicalpath, new_logicalpath
            )

        self.task_hierarchy_changed_publisher.publish()