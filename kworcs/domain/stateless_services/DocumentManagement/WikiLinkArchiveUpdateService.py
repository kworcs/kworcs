import os
import re
from dataclasses import dataclass

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkGeneralUpdateService import WikiLinkGeneralUpdateService
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.file_repository.ObsidianVaultRepository import ObsidianVaultRepository

"""
@CONTRACT DS001 LinkUpdateService
@USER_STORY
    When task documents are archived, all knowledge base links to the task documents are updated to resolve to the archived documents
@GUARANTEES
    G001 Links are updated to point to the archived task
@PRE_CONDITIONS
    PC001 A task has documents in the Vault
    PC002 The task is set to completed
@DOMAIN_POST_CONDITIONS
    DC001 References to archived documents resolve to their new location
@RISKS
    R001 The vault is modified concurrently while link updates are executing
    R002 A document cannot be written due to filesystem permissions
    R003 The archive operation completes but link rewriting is interrupted by process termination
    R004 The vault contains malformed wiki-link syntax that cannot be parsed reliably
@HAZARDS
    R001 Links become broken after archive
    R002 Unrelated documents are modified
    R003 Partial updates leave the vault inconsistent
"""

WIKI_LINK_PATTERN = re.compile(
    r"\[\[([^\]|#]+)(#[^\]|]+)?(\|[^\]]+)?\]\]"
)

@dataclass(frozen=True)
class WikiLinkArchiveUpdateService:
    obsidian_vault_repository : ObsidianVaultRepository
    vault_path_service : VaultPathService
    app_config : AppConfig
    general_wiki_link_update_service : WikiLinkGeneralUpdateService

    def update_links(self, old_root_relative, new_root_relative):
        self.general_wiki_link_update_service.update_links(old_root_relative, new_root_relative)

    def reverse_update_links(self, task_path):
        active_folder_in_obsidian_vault = self.app_config.active_folder_in_obsidian_vault

        task_root_relative = active_folder_in_obsidian_vault + os.sep + task_path

        archive_root_relative = "Completed" + os.sep + task_path

        self.general_wiki_link_update_service.update_links(archive_root_relative, task_root_relative)
