from dataclasses import dataclass
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.config.AppConfig import AppConfig


@dataclass(frozen=True)
class KnowledgebaseReferenceDocumentCreationService:
    config : AppConfig
    vault_path_service : VaultPathService
    obsidian_vault_filesystem_service : VaultFilesystemService
    app_query: AppQuery

    def execute(self, knowledgebase_folder_id: str):
        knowledgebase_folder_name = self.app_query.get_knowledgebase_folder_name(knowledgebase_folder_id)
        self.create_reference_file(
            self.vault_path_service.knowledgebase_reference_fspath(knowledgebase_folder_id),
            knowledgebase_folder_name
        )

    def create_reference_file(self, filepath, knowledgebase_folder_name):
        self.obsidian_vault_filesystem_service.create_directory(filepath.parent)
        if not filepath.exists():
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"{knowledgebase_folder_name.upper()}\n")

