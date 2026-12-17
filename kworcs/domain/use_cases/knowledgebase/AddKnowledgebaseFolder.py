from dataclasses import dataclass
from kworcs.application.Events.publishers.KnowledgebaseHierarchyChangedPublisher import KnowledgebaseHierarchyChangedPublisher
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo


@dataclass(frozen=True)
class AddKnowledgebaseFolder:
    knowledge_repo : KnowledgebaseFolderRepo
    vault_path_service : VaultPathService
    filesystem_service : VaultFilesystemService
    knowledgebase_hierarchy_changed_publisher : KnowledgebaseHierarchyChangedPublisher

    def execute(self, name : str, parent_id : int):
        knowledgebase_folder_id = self.knowledge_repo.add_knowledgebase_folder(
            name, parent_id
        )
        document_dir = self.vault_path_service.knowledgebase_fspath(
            knowledgebase_folder_id
        )
        self.filesystem_service.create_directory(document_dir)
        # self.obsidian_knowledgebase_folder_document_creation_service.execute(domain_id, knowledgebase_folder_id)
        self.knowledgebase_hierarchy_changed_publisher.publish()
