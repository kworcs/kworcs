from dataclasses import dataclass
from pathlib import Path
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService


@dataclass(frozen=True)
class CreateIdFileService:
    vault_path_service : VaultPathService

    def ensure_exists(self, domain_id, task_id: int):
        id_fspath = self.vault_path_service.task_id_fspath(domain_id, task_id)
        self._create_id_file(task_id, id_fspath)

    def _create_id_file(self, task_id : int, filepath: Path):
        try:
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, "x", encoding="utf-8") as file:
                file.write(f"{task_id}\n")
        except FileExistsError:
            pass