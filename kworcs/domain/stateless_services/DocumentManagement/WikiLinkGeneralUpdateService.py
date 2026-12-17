import re
from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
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
class WikiLinkGeneralUpdateService:
    obsidian_vault_repository : ObsidianVaultRepository
    vault_path_service : VaultPathService
    app_config : AppConfig

    def update_links(self, old_root_relative: Path, new_root_relative: Path):
        documents = self.obsidian_vault_repository.get_all_markdown_documents()
        for document in documents:
            content = self.obsidian_vault_repository.read_markdown_document(document)
            updated = self._rewrite_links(
                content,
                str(old_root_relative),
                str(new_root_relative)
            )
            if updated != content:
                self.obsidian_vault_repository.write_markdown_document(document, updated)

    def _rewrite_links(self, text, old_root, new_root):
        def replace(match):
            target = match.group(1)
            heading = match.group(2) or ""
            alias = match.group(3) or ""
            if target.startswith(old_root): target = target.replace(old_root, new_root, 1)
            return f"[[{target}{heading}{alias}]]"
        return WIKI_LINK_PATTERN.sub(replace, text)

