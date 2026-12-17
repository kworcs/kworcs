from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainSelectionChangedPublisher import DomainSelectionChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.formatting.normalize_ids import normalize_ids
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultTaskTransform import VaultTaskTransform
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class MoveTaskUp:
    task_repo: TaskRepo
    domain_repo : DomainRepo
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher
    vault_task_transform : VaultTaskTransform
    app_state : AppStateRepo
    app_query : AppQuery
    domain_selection_changed_publisher: DomainSelectionChangedPublisher
    vault_path_service : VaultPathService
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher

    def execute(self, task_ids):
        task_ids = normalize_ids(task_ids)
        for task_id_str in task_ids:
            task_id = int(task_id_str)
            domain_id = self.app_query.get_task_domain_id(task_id)
            orig_logical_path = self.vault_path_service.task_logicalpath(domain_id, task_id)

            parent_id = self.task_repo.get_parent_id(task_id)
            if parent_id is None: continue # node is already root level, nowhere to go
            grand_parent_id = self.task_repo.get_parent_id(parent_id)

            self.task_repo.set_node_parent(task_id, grand_parent_id)

            new_logicalpath = self.vault_path_service.task_logicalpath(domain_id, task_id)

            self.vault_task_transform.execute(
                orig_logical_path,
                new_logicalpath
            )

        self.task_hierarchy_changed_publisher.publish()
