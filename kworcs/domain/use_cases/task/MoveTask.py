from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.application.formatting.normalize_ids import normalize_ids
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskDocumentLaunchService import ObsidianTaskDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultTaskTransform import VaultTaskTransform
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class MoveTask:
    task_repo: TaskRepo
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher
    task_selection_changed_publisher : TaskSelectionChangedPublisher
    task_selection_manager : SelectionManager
    vault_task_transform : VaultTaskTransform
    vault_path_service: VaultPathService
    obsidian_launch_service : ObsidianTaskDocumentLaunchService
    app_state : AppStateRepo

    def execute(self, node_ids: int | Iterable[int], domain_id, parent_id) -> None:
        node_ids = normalize_ids(node_ids)
        for task_id in node_ids:
            orig_domain_id = self.task_repo.get_scalar_where_id("projection_id", task_id)

            orig_task_folder_in_vault = self.vault_path_service.task_fspath(orig_domain_id, task_id)
            orig_logicalpath = self.vault_path_service.task_logicalpath(orig_domain_id, task_id)

            self.task_repo.set_domain_id(task_id, domain_id)
            self.task_repo.set_node_parent(task_id, parent_id)
            Path(orig_task_folder_in_vault).mkdir(parents=True, exist_ok=True)

            new_logicalpath = self.vault_path_service.task_logicalpath(orig_domain_id, task_id)

            self.vault_task_transform.execute(
                orig_logicalpath, new_logicalpath
            )

        self.task_hierarchy_changed_publisher.publish()
        self.task_selection_changed_publisher.publish(
            self.task_selection_manager.get_selected_task(domain_id)
        )
        self.obsidian_launch_service.execute(domain_id, task_id)
