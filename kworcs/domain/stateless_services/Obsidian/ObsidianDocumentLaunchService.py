import shutil
import subprocess
import urllib.parse
from dataclasses import dataclass

from kworcs.application.Events.publishers.ObsidianNotInstalledPublisher import ObsidianNotInstalledPublisher
from kworcs.application.Events.publishers.ObsidianRestartRequiredPublisher import ObsidianRestartRequiredPublisher
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentCreationService import KnowledgebaseDocumentCreationService
# from kworcs.domain.stateless_services.DocumentManagement.MarkdownDocumentCreationAndAppendService import MarkdownDocumentCreationAndAppendService
from kworcs.domain.stateless_services.Obsidian.ObsidianConfigurationService import ObsidianConfigurationService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DocumentRepo import DocumentRepo


@dataclass(frozen=True)
class ObsidianDocumentLaunchService:
    config: AppConfig
    app_state_repo: AppStateRepo
    obsidian_not_installed_publisher: ObsidianNotInstalledPublisher
    obsidian_restart_required_publisher: ObsidianRestartRequiredPublisher
    vault_path_service: VaultPathService
    obsidian_configuration_service: ObsidianConfigurationService
    #markdown_document_creation_and_append_service: MarkdownDocumentCreationAndAppendService
    knowledgebase_document_creation_service: KnowledgebaseDocumentCreationService
    document_repo: DocumentRepo

    def execute_task_document(
        self,
        domain_id,
        task_id: str,
        create_if_not_exist: bool = False,
    ):
        if not self._prepare_launch():
            return

        document_path = self.vault_path_service.task_workbook_vaultpath(
            domain_id,
            task_id,
        )

        self.launch_document_in_obsidian(document_path)

    def execute_knowledgebase_document(
        self,
        knowledgebase_folder_id: int,
        document_id: str,
    ):
        if not self._prepare_launch(): return
        documentDto = self.document_repo.get_dto_by_id(document_id)
        document_name = documentDto.filename

        # FS PATH FOR FILE MARKDOWN CREATION
        folder_path_fspath = self.vault_path_service.knowledgebase_fspath(
            knowledgebase_folder_id,
        )

        document_fspath = folder_path_fspath / document_name

        # this performs the filename check for workbook handling
        self.knowledgebase_document_creation_service.execute(
            knowledgebase_folder_id, document_fspath
        )

        # VAULT PATH FOR OBSIDIAN LAUNCH
        folder_path_vaultpath = self.vault_path_service.knowledgebase_vaultpath(
            knowledgebase_folder_id,
        )
        document_fspath = folder_path_vaultpath / documentDto.filename

        self.launch_document_in_obsidian(document_fspath)

    def _prepare_launch(self) -> bool:
        if not self.config.update_obsidian:
            return False

        if not self.app_state_repo.get_obsidian_service_active():
            return False

        if not self.is_obsidian_installed():
            self.obsidian_not_installed_publisher.publish()
            return False

        if not self.obsidian_configuration_service.vault_registered():
            self.obsidian_configuration_service.register_vault()

            if self.obsidian_running():
                self.obsidian_restart_required_publisher.publish()
                return False

        return not self.config.no_obsidian_document_load

    @staticmethod
    def is_obsidian_installed() -> bool:
        return shutil.which("obsidian") is not None

    @staticmethod
    def obsidian_running() -> bool:
        return (
            subprocess.run(
                ["pgrep", "-x", "obsidian"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            ).returncode
            == 0
        )

    @staticmethod
    def uri_encode(value: str, *args, **kwargs) -> str:
        return urllib.parse.quote(value, *args, **kwargs)

    def launch_document_in_obsidian(self, vault_path):
        if not self.config.obsidian_vault_name:
            raise RuntimeError("No vault name specified")

        if not vault_path:
            raise RuntimeError("No path within vault specified")

        encoded_vault_name = self.uri_encode(
            self.config.obsidian_vault_name
        )
        encoded_path = self.uri_encode(
            str(vault_path),
            safe="",
        )

        uri = (
            f"obsidian://open?vault={encoded_vault_name}"
            f"&file={encoded_path}&paneType=tab"
        )

        subprocess.run(["xdg-open", uri])

        # ###########
        # params = {
        #     "vault": vault_name,
        #     "file": relative_document_path,
        #     "paneType": "tab",
        # }
        #
        # uri = f"obsidian://open?{urllib.urlencode(params)}"