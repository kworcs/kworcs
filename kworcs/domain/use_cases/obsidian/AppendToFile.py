from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.use_case_facades.AppQuery import AppQuery


@dataclass(frozen=True)
class AppendToFile:
    app_query: AppQuery
    filesystem_service : VaultFilesystemService

    # TODO: add safeguards so that this write can only occur within the vault
    def execute(self, filepath: Path, text : str):
        self.filesystem_service.append(filepath, text)

