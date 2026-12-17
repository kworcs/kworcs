from dataclasses import dataclass
from pathlib import Path

from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskDocumentLaunchService import ObsidianTaskDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultTaskTransform import VaultTaskTransform
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class RenameTask:
    app_state : AppStateRepo
    vault_path_service: VaultPathService
    task_repo: TaskRepo
    vault_task_transform: VaultTaskTransform
    obsidian_launch_service : ObsidianTaskDocumentLaunchService
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher
    task_selection_changed_publisher : TaskSelectionChangedPublisher
    task_selection_manager : SelectionManager

    def execute(self, task_id, new_name):
        domain_id = self.app_state.get_selected_domain_id()
        orig_task_folder_in_vault = self.vault_path_service.task_fspath(domain_id, task_id)

        orig_logical_path = self.vault_path_service.task_logicalpath(
            domain_id, task_id
        )

        self.task_repo.set_node_name(task_id, new_name)

        new_logical_path = self.vault_path_service.task_logicalpath(
            domain_id, task_id
        )

        if Path(orig_task_folder_in_vault).exists():
            self.vault_task_transform.execute(
                orig_logical_path,
                new_logical_path
            )
            self.obsidian_launch_service.execute(domain_id, task_id)

        self.task_hierarchy_changed_publisher.publish()

        self.task_selection_changed_publisher.publish(
            self.task_selection_manager.get_selected_task(domain_id)
        )