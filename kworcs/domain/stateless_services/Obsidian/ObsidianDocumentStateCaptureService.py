import os
import shutil
from dataclasses import dataclass
from pathlib import Path

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.infrastructure.file_repository.TimeboxDocumentRevertRepository import TimeboxDocumentRevertRepository, DocumentState, \
    TimeboxDocumentState
from kworcs.infrastructure.filesystem.FileHash import sha256_file


# store state before timebox starts
# - PRIOR_EXISTS: True or False
# - backup location and filename

# ## Start timebox
# if not PRIOR_EXISTS: create file
# else if Workbook: insert heading and line


@dataclass(frozen=True)
class ObsidianDocumentStateCaptureService:
    timebox_document_state_repository : TimeboxDocumentRevertRepository
    vault_path_service : VaultPathService
    environment_paths : EnvironmentPaths

    def phase1_backup(self, domain_id, task_id, timebox_id) -> TimeboxDocumentState:
        # workbook
        workbook_fs_path = Path(self.vault_path_service.task_workbook_fspath(domain_id, task_id))
        workbook_fs_filename = workbook_fs_path.name

        journal_fs_path = Path(self.vault_path_service.task_journal_fspath(domain_id, task_id))
        journal_fs_filename = journal_fs_path.name
        
        backup_dir = Path(
            f"{self.environment_paths.timebox_document_state_dir}/{task_id}/{timebox_id}"
        )
        backup_dir.mkdir(parents=True, exist_ok=True)

        prior_workbook_exists = os.path.exists(workbook_fs_path)
        if prior_workbook_exists:
            workbook_backup_path = Path(
                f"{backup_dir}/{workbook_fs_filename}"
            )
            backup_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy(workbook_fs_path, workbook_backup_path)
        else:
            workbook_backup_path = None
        orig_workbook_path = workbook_fs_path

        prior_journal_exists = os.path.exists(journal_fs_path)
        if prior_journal_exists:
            journal_backup_path = Path(
                f"{backup_dir}/{journal_fs_filename}"
            )
            backup_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy(journal_fs_path, journal_backup_path)
        else:
            journal_backup_path = None
        orig_journal_path = journal_fs_path

        workbook_document_state = DocumentState(
            prior_exists=prior_workbook_exists,
            backup_path=str(workbook_backup_path),
            orig_path=str(orig_workbook_path),
            y_sha256 = None
        )

        journal_document_state = DocumentState(
            prior_exists=prior_journal_exists,
            backup_path=str(journal_backup_path),
            orig_path=str(orig_journal_path),
            y_sha256=None
        )

        # reference
        reference_fs_path = Path(self.vault_path_service.task_reference_fspath(domain_id, task_id))
        reference_fs_filename = reference_fs_path.name

        prior_reference_exists = os.path.exists(reference_fs_path)
        if prior_reference_exists:
            reference_backup_dir = Path(
                f"{self.environment_paths.timebox_document_state_dir}/{task_id}/{timebox_id}"
            )
            reference_backup_path = Path(
                f"{reference_backup_dir}/{reference_fs_filename}"
            )
            reference_backup_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy(reference_fs_path, reference_backup_path)
        else:
            reference_backup_path = None
        orig_reference_path = reference_fs_path

        reference_document_state = DocumentState(
            prior_exists=prior_reference_exists,
            backup_path=str(reference_backup_path),
            orig_path=str(orig_reference_path),
            y_sha256=None
        )

        timebox_document_capture_state = TimeboxDocumentState(
            workbook_document_state,
            journal_document_state,
            reference_document_state
        )

        return timebox_document_capture_state

    def phase2_hash_title_inserted_version_and_write_json_state_document(self, domain_id, task_id, timebox_id, timebox_document_state):
        workbook_fs_path = Path(self.vault_path_service.task_workbook_fspath(domain_id, task_id))
        timebox_document_state.workbook.y_sha256 = sha256_file(workbook_fs_path)

        journal_fs_path = Path(self.vault_path_service.task_journal_fspath(domain_id, task_id))
        timebox_document_state.journal.y_sha256 = sha256_file(journal_fs_path)

        reference_fs_path = Path(self.vault_path_service.task_reference_fspath(domain_id, task_id))
        timebox_document_state.reference.y_sha256 = sha256_file(reference_fs_path)

        self.timebox_document_state_repository.write(task_id, timebox_id, timebox_document_state)
