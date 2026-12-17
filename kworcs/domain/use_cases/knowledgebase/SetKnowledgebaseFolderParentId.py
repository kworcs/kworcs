from dataclasses import dataclass
from kworcs.application.Events.publishers.KnowledgebaseHierarchyChangedPublisher import KnowledgebaseHierarchyChangedPublisher
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultKnowledgebaseTransform import \
    VaultKnowledgebaseTransform
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo


@dataclass(frozen=True)
class SetKnowledgebaseFolderParentId:
    app_query : AppQuery
    vault_path_service : VaultPathService
    knowledgebase_folder_repository: KnowledgebaseFolderRepo
    vault_knowledgebase_transform : VaultKnowledgebaseTransform
    knowledgebase_folder_tree_changed_publisher: KnowledgebaseHierarchyChangedPublisher

    # get the task_path before and after
    # those are the move parameters

    def execute(self, knowledgebase_folder_ids, new_parent_id):
        if knowledgebase_folder_ids is None:
            raise ValueError("knowledgebase_folder_ids is None")
        if new_parent_id is None:
            raise ValueError("new_parent_id is None")

        for knowledgebase_folder_id in knowledgebase_folder_ids:
            orig_logicalpath = self.vault_path_service.knowledgebase_logicalpath(
                knowledgebase_folder_id
            )
            self.knowledgebase_folder_repository.set_node_parent(
                knowledgebase_folder_id, new_parent_id
            )
            new_logicalpath = self.vault_path_service.knowledgebase_logicalpath(
                knowledgebase_folder_id
            )
            self.vault_knowledgebase_transform.execute(
                orig_logicalpath, new_logicalpath
            )
        self.knowledgebase_folder_tree_changed_publisher.publish()