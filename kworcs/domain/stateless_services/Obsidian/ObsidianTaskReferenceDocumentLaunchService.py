import shutil
from dataclasses import dataclass
import subprocess
import urllib

from kworcs.application.Events.publishers.ObsidianNotInstalledPublisher import ObsidianNotInstalledPublisher
from kworcs.application.Events.publishers.ObsidianRestartRequiredPublisher import ObsidianRestartRequiredPublisher
from kworcs.domain.stateless_services.DocumentManagement.TaskTripleDocumentCreationAndAppendService import \
    TaskTripleDocumentCreationAndAppendService
from kworcs.domain.stateless_services.Obsidian.ObsidianConfigurationService import ObsidianConfigurationService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class ObsidianTaskReferenceDocumentLaunchService:
    app_config: AppConfig
    app_state_repo: AppStateRepo
    obsidian_not_installed_publisher: ObsidianNotInstalledPublisher
    obsidian_restart_required_publisher: ObsidianRestartRequiredPublisher
    obsidian_configuration_service: ObsidianConfigurationService
    vault_path_service: VaultPathService
    app_query: AppQuery
    task_triple_document_creation_and_append_service : TaskTripleDocumentCreationAndAppendService

    def execute(self, domain_id : int | None = None, task_id : int | None = None):
        if not self.app_config.update_obsidian:
            return

        if not self.app_state_repo.get_obsidian_service_active():
            return

        if not self.is_obsidian_installed():
            self.obsidian_not_installed_publisher.publish()
            return

        if not self.obsidian_configuration_service.vault_registered():
            self.obsidian_configuration_service.register_vault()
            if self.obsidian_running():
                self.obsidian_restart_required_publisher.publish()
                return

        if not domain_id:
            domain_id = self.app_query.get_selected_domain_id()

        if not task_id:
            task_id = self.app_query.get_selected_task()

        reference_fspath = self.vault_path_service.task_reference_fspath(domain_id, task_id)
        if not reference_fspath.exists():
            self.task_triple_document_creation_and_append_service.create_reference(domain_id, task_id)

        #if not self.app_config.no_obsidian_document_load:
        self.launch_document_in_obsidian(
            self.app_config.obsidian_vault_name,
            self.vault_path_service.task_reference_vaultpath(domain_id, task_id),
        )

    def is_obsidian_installed(self) -> bool:
        #return self.vault_path_service.obsidian_json().exists()
        return shutil.which("obsidian") is not None

    def obsidian_running(self) -> bool:
        return subprocess.run(
            ["pgrep", "-x", "obsidian"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).returncode == 0

    def uri_encode(self, value: str, *args, **kwargs):
        return urllib.parse.quote(value, *args, **kwargs)

    def launch_document_in_obsidian(
        self,
        obsidian_vault_name: str,
        obsidian_path_within_vault: str,
    ):
        if not obsidian_vault_name:
            raise RuntimeError("No vault name specified")

        if not obsidian_path_within_vault:
            raise RuntimeError("No path within vault specified")

        encoded_vault_name = self.uri_encode(obsidian_vault_name)
        obsidian_vault_uri = f"obsidian://open?vault={encoded_vault_name}"
        encoded_path = self.uri_encode(str(obsidian_path_within_vault), safe='')
        uri = f"{obsidian_vault_uri}&file={encoded_path}&paneType=tab"
        subprocess.run(["xdg-open", uri])
