from dataclasses import dataclass
from pathlib import Path

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.i18n.Localizer import VaultLocalizer
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.DocumentRepo import DocumentRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo

@dataclass(frozen=True)
class VaultPathService:
    task_repo: TaskRepo
    knowledgebase_repo : KnowledgebaseFolderRepo
    config: AppConfig
    localizer: VaultLocalizer
    environment_paths : EnvironmentPaths
    domain_repo : DomainRepo
    document_repo: DocumentRepo

    # -----------------------------------------------------------------------------------------------------------------
    # VAULT ROOTS
    # -----------------------------------------------------------------------------------------------------------------

    def tasks_active_root(self) -> Path:
        return Path("Tasks") / "Active"

    def tasks_completed_root(self) -> Path:
        return Path("Tasks") / "Completed"

    def knowledgebase_root(self) -> Path:
        return Path("Knowledgebase")

    # -----------------------------------------------------------------------------------------------------------------
    # VAULTROOT FSPATHS
    # -----------------------------------------------------------------------------------------------------------------

    def task_active_root_fspath(self) -> Path:
        return (
            self.vault_fspath() /
            self.tasks_active_root()
        )

    def task_completed_root_fspath(self) -> Path:
        return (
            self.vault_fspath() /
            self.tasks_completed_root()
        )

    def knowledgebase_root_fspath(self) -> Path:
        return (
            self.vault_fspath() /
            self.knowledgebase_root()
        )

    # -----------------------------------------------------------------------------------------------------------------
    # NODE PATHS
    # -----------------------------------------------------------------------------------------------------------------

    def task_logicalpath(self, domain_id: int, task_id: int) -> Path:
        task_id_postfix = (
            f"({task_id})"
            if self.task_repo.is_task_completed(task_id)
            else ""
        )
        return (
                Path(self.domain_repo.get_node_path(domain_id)) /
            f"{self.task_repo.get_node_path(task_id)}{task_id_postfix}"
        )

    def knowledgebase_logicalpath(self, knowledgebase_folder_id: int) -> Path:
        return (
            Path(self.knowledgebase_repo.get_node_path(knowledgebase_folder_id))
        )

    # -----------------------------------------------------------------------------------------------------------------
    # VAULT PATHS
    # -----------------------------------------------------------------------------------------------------------------

    def task_vaultpath(self, domain_id: int, task_id: int) -> Path:
        base_dir = (
            self.tasks_completed_root()
            if self.task_repo.is_task_completed(task_id)
            else self.tasks_active_root()
        )
        return (
            Path(base_dir) /
            self.task_logicalpath(domain_id, task_id)
        )

    def knowledgebase_vaultpath(self, knowledgebase_folder_id: int) -> Path:
        return (
            self.knowledgebase_root() /
            self.knowledgebase_logicalpath(knowledgebase_folder_id)
        )

    # -----------------------------------------------------------------------------------------------------------------
    # FILENAMES
    # -----------------------------------------------------------------------------------------------------------------

    def markdown_file_filename(self, localisation_string : str):
        workbook_filename = self.localizer.t(localisation_string)
        return f"{workbook_filename}.md"

    # -----------------------------------------------------------------------------------------------------------------
    # KNOWLEDGEBASE DOCUMENT PATHS
    # -----------------------------------------------------------------------------------------------------------------

    def knowledgebase_reference_vaultpath(self, knowledgebase_folder_id: int) -> Path:
        reference_filename = self.localizer.t("general_terms.reference_document")
        return (
            self.knowledgebase_vaultpath(knowledgebase_folder_id) /
            f"{reference_filename}.md"
        )

    def knowledgebase_journal_vaultpath(self, knowledgebase_folder_id: int) -> Path:
        return (
            self.knowledgebase_vaultpath(knowledgebase_folder_id) /
            self.markdown_file_filename("general_terms.journal_document")
        )

    def knowledgebase_workbook_vaultpath(self, knowledgebase_id: int) -> Path:
        return (
            self.knowledgebase_vaultpath(knowledgebase_id) /
            self.markdown_file_filename("general_terms.workbook_document")
        )

    # -----------------------------------------------------------------------------------------------------------------
    # TASK DOCUMENT PATHS
    # -----------------------------------------------------------------------------------------------------------------

    def task_reference_vaultpath(self, domain_id: int, task_id: int) -> Path:
        reference_filename = self.localizer.t("general_terms.reference_document")
        return (
            self.task_vaultpath(domain_id, task_id) /
            f"{reference_filename}.md"
        )

    def task_journal_vaultpath(self, domain_id: int, task_id: int) -> Path:
        return (
            self.task_vaultpath(domain_id, task_id) /
            self.markdown_file_filename("general_terms.journal_document")
        )

    def task_workbook_vaultpath(self, domain_id: int, task_id: int) -> Path:
        return (
            self.task_vaultpath(domain_id, task_id) /
            self.markdown_file_filename("general_terms.workbook_document")
        )


    # -----------------------------------------------------------------------------------------------------------------
    # FILE SYSTEM PATHS
    # -----------------------------------------------------------------------------------------------------------------

    def obsidian_json_fspath(self) -> Path:
        return Path.home() / ".config" / "obsidian" / "obsidian.json"

    def task_id_fspath(self, domain_id: int, task_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.task_vaultpath(domain_id, task_id) /
            ".id"
        )

    def knowledgebase_reference_fspath(self, knowledgebase_folder_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.knowledgebase_reference_vaultpath(knowledgebase_folder_id)
        )

    def task_reference_fspath(self, domain_id: int, task_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.task_reference_vaultpath(domain_id, task_id)
        )
    def task_workbook_fspath(self, domain_id: int, task_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.task_workbook_vaultpath(domain_id, task_id)
        )
    def knowledgebase_workbook_fspath(self, knowledgebase_folder_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.knowledgebase_workbook_vaultpath(knowledgebase_folder_id)
        )
    def knowledgebase_journal_fspath(self, knowledgebase_folder_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.knowledgebase_journal_vaultpath(knowledgebase_folder_id)
        )

    def task_journal_fspath(self, domain_id: int, task_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.task_journal_vaultpath(domain_id, task_id)
        )

    def task_fspath(self, domain_id : int, task_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.task_vaultpath(domain_id, task_id)
        )

    def knowledgebase_fspath(self, knowledgebase_folder_id: int) -> Path:
        return (
            self.vault_fspath() /
            self.knowledgebase_vaultpath(knowledgebase_folder_id)
        )

    def vault_fspath(self) -> Path:
        return (
            Path(self.environment_paths.application_data_dir) /
            self.config.obsidian_vault_name
        )

    def knowledgebase_document_fspath(self, knowledgebase_folder_id, document_id):
        filename = self.document_repo.get_filename(document_id)
        return (
            self.knowledgebase_fspath(knowledgebase_folder_id) /
            filename
        )