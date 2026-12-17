from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateless_services.file_system.FilesystemService import FilesystemService


@dataclass
class VaultFilesystemService(FilesystemService):
    vault_dir: Path

    def __post_init__(self):
        if self.vault_dir is None:
            raise ValueError(
                "Obsidian vault directory must not be None"
            )

        self.vault_dir = (
            Path(self.vault_dir).resolve()
        )

    @property
    def allowed_root(self) -> Path:
        return self.vault_dir

    def remove_empty_directories(self) -> None:
        directories = sorted(
            (
                path
                for path in self.vault_dir.rglob("*")
                if path.is_dir()
            ),
            key=lambda path: len(path.parts),
            reverse=True,
        )

        for directory in directories:
            try:
                directory.rmdir()
            except OSError:
                pass