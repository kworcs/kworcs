from dataclasses import dataclass
from pathlib import Path

from kworcs.application.Events.publishers.KnowledgebaseSelectionChangedPublisher import KnowledgebaseSelectionChangedPublisher
from kworcs.application.Events.publishers.KnowledgebaseHierarchyChangedPublisher import KnowledgebaseHierarchyChangedPublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskDocumentLaunchService import ObsidianTaskDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultKnowledgebaseTransform import VaultKnowledgebaseTransform
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo


@dataclass(frozen=True)
class RenameKnowledgebaseFolder:
    app_state : AppStateRepo
    vault_path_service: VaultPathService
    knowledgebase_repo: KnowledgebaseFolderRepo
    vault_knowledgebase_transform: VaultKnowledgebaseTransform
    obsidian_launch_service : ObsidianTaskDocumentLaunchService
    knowledgebase_tree_changed_publisher: KnowledgebaseHierarchyChangedPublisher
    knowledgebase_selection_changed_publisher : KnowledgebaseSelectionChangedPublisher
    selection_manager : SelectionManager

    def execute(self, knowledgebase_folder_id, new_name):
        domain_id = self.app_state.get_selected_domain_id()
        orig_knowledgebase_folder_folder_in_vault = self.vault_path_service.knowledgebase_fspath(
            knowledgebase_folder_id
        )

        orig_logical_path = self.vault_path_service.knowledgebase_logicalpath(
            knowledgebase_folder_id
        )

        self.knowledgebase_repo.set_node_name(knowledgebase_folder_id, new_name)

        new_logical_path = self.vault_path_service.knowledgebase_logicalpath(
            knowledgebase_folder_id
        )

        if Path(orig_knowledgebase_folder_folder_in_vault).exists():
            self.vault_knowledgebase_transform.execute(
                orig_logical_path,
                new_logical_path
            )
            self.obsidian_launch_service.execute(domain_id, knowledgebase_folder_id)

        self.knowledgebase_tree_changed_publisher.publish()

        self.knowledgebase_selection_changed_publisher.publish(
            self.selection_manager.get_selected_task(domain_id)
        )