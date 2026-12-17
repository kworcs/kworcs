from dataclasses import dataclass
from typing import Iterable

from kworcs.application.Events.publishers.KnowledgebaseHierarchyChangedPublisher import \
    KnowledgebaseHierarchyChangedPublisher
from kworcs.application.Exceptions.Exceptions import ValidationError
from kworcs.application.formatting.normalize_ids import normalize_ids
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultKnowledgebaseTransform import \
    VaultKnowledgebaseTransform
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo


@dataclass(frozen=True)
class DeleteKnowledgebaseFolder:
    knowledgebase_repo : KnowledgebaseFolderRepo
    vault_path_service: VaultPathService
    vault_knowledgebase_transform : VaultKnowledgebaseTransform
    app_query : AppQuery
    knowledgebase_hierarchy_changed_publisher: KnowledgebaseHierarchyChangedPublisher

    def validate_deletable(self, knowledgebase_folder_id):
        if self.app_query.knowledgebase_folder_has_files(knowledgebase_folder_id):
            raise ValidationError(f"Knowledge element {knowledgebase_folder_id} cannot be deleted since it has associated files")

    def execute(self, knowledgebase_folder_ids: int | Iterable[int]) -> None:
        knowledgebase_folder_ids = normalize_ids(knowledgebase_folder_ids)
        for knowledgebase_folder_id_str in knowledgebase_folder_ids:
            knowledgebase_folder_id = int(knowledgebase_folder_id_str)
            self.validate_deletable(knowledgebase_folder_id)

            knowledgebase_folder_parent_id = self.knowledgebase_repo.get_parent_id(knowledgebase_folder_id)
            # set descendents of task_id to have None parent_id
            child_ids = self.knowledgebase_repo.get_child_ids(knowledgebase_folder_id)

            for child_id in child_ids:
                orig_logicalpath = self.vault_path_service.knowledgebase_logicalpath(child_id)
                self.knowledgebase_repo.set_scalar_where_id("parent_id", knowledgebase_folder_parent_id, child_id)
                new_logicalpath = self.vault_path_service.knowledgebase_logicalpath(child_id)

                self.vault_knowledgebase_transform.execute(orig_logicalpath, new_logicalpath)

            self.knowledgebase_repo.delete_knowledgebase_folder(knowledgebase_folder_id)

        self.knowledgebase_hierarchy_changed_publisher.publish()


