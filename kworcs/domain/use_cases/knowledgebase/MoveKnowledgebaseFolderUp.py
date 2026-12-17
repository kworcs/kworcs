from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainSelectionChangedPublisher import DomainSelectionChangedPublisher
from kworcs.application.Events.publishers.KnowledgebaseHierarchyChangedPublisher import KnowledgebaseHierarchyChangedPublisher
from kworcs.application.formatting.normalize_ids import normalize_ids
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultKnowledgebaseTransform import \
    VaultKnowledgebaseTransform
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo


@dataclass(frozen=True)
class MoveKnowledgebaseFolderUp:
    knowledgebase_folder_repo: KnowledgebaseFolderRepo
    domain_repo : DomainRepo
    knowledgebase_hierarchy_changed_publisher: KnowledgebaseHierarchyChangedPublisher
    vault_knowledgebase_transform : VaultKnowledgebaseTransform
    app_state : AppStateRepo
    app_query : AppQuery
    domain_selection_changed_publisher: DomainSelectionChangedPublisher
    vault_path_service : VaultPathService

    def execute(self, knowledgebase_folder_ids):
        knowledgebase_folder_ids = normalize_ids(knowledgebase_folder_ids)
        for knowledgebase_folder_id_str in knowledgebase_folder_ids:
            knowledgebase_folder_id = int(knowledgebase_folder_id_str)
            orig_logical_path = self.vault_path_service.knowledgebase_logicalpath(knowledgebase_folder_id)

            parent_id = self.knowledgebase_folder_repo.get_parent_id(knowledgebase_folder_id)
            if parent_id is None: continue # node is already root level, nowhere to go
            grand_parent_id = self.knowledgebase_folder_repo.get_parent_id(parent_id)

            self.knowledgebase_folder_repo.set_node_parent(knowledgebase_folder_id, grand_parent_id)

            new_logical_path = self.vault_path_service.knowledgebase_logicalpath(knowledgebase_folder_id)

            self.vault_knowledgebase_transform.execute(
                orig_logical_path,
                new_logical_path
            )

        self.knowledgebase_hierarchy_changed_publisher.publish()
