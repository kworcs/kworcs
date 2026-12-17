import os
from dataclasses import dataclass

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_cases.obsidian.AppendToFile import AppendToFile


@dataclass(frozen=True)
class AppendToTaskFile:
    app_query: AppQuery
    append_to_file : AppendToFile
    vault_path_service: VaultPathService

    # TODO: add safeguards so that this write can only occur within the vault
    def execute(
            self,
            projection_id : int,
            task_id : int,
            filename: str,
            text : str
    ):
        document_dir = self.vault_path_service.task_fspath(projection_id, task_id)
        filepath = document_dir / filename
        self.append_to_file.execute(filepath, text)

