from dataclasses import dataclass
from pathlib import Path

from kworcs.infrastructure.file_repository.TimeboxDocumentRevertRepository import TimeboxDocumentRevertRepository


@dataclass(frozen=True)
class TimeboxStatePathUpdateService:
    timebox_document_state_repository: TimeboxDocumentRevertRepository

    def update_domain_path(
        self,
        task_id: int,
        timebox_id: int,
        source_path: Path,
        dest_path: Path,
        vault_root_dir: Path,
    ):
        state = self.timebox_document_state_repository.read(
            task_id,
            timebox_id
        )

        if not state:
            return

        self._update_document_path(
            state.workbook,
            source_path,
            dest_path,
            vault_root_dir
        )

        self._update_document_path(
            state.journal,
            source_path,
            dest_path,
            vault_root_dir
        )

        self._update_document_path(
            state.reference,
            source_path,
            dest_path,
            vault_root_dir
        )

        self.timebox_document_state_repository.write(
            task_id,
            timebox_id,
            state
        )

    def _update_document_path(
        self,
        document_state,
        param_old_path: Path,
        param_new_path: Path,
        vault_root_dir: Path
    ):
        if document_state.orig_path is None:
            return

        old_path = vault_root_dir / param_old_path
        new_path = vault_root_dir / param_new_path
        orig_path = Path(document_state.orig_path)

        try:
            relative = orig_path.relative_to(old_path)
        except ValueError:
            return

        document_state.orig_path = str(new_path / relative)
