from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService


@dataclass(frozen=True)
class ObsidianVaultRepository:
    vault_path_service: VaultPathService

    def get_all_markdown_documents(self) -> list[Path]:
        vault_base = Path(self.vault_path_service.vault_fspath())
        return sorted(
            path
            for path in vault_base.rglob("*.md")
            if path.is_file()
        )

    def read_markdown_document(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")

    def write_markdown_document(self, path: Path, content: str):
        path.write_text(content, encoding="utf-8")