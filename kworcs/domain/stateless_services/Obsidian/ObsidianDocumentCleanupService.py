import shutil
from dataclasses import dataclass
from pathlib import Path

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.file_system.TimeboxDocumentStateFilesystemService import \
    TimeboxDocumentStateFilesystemService
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.infrastructure.file_repository.TimeboxDocumentRevertRepository import TimeboxDocumentRevertRepository
from kworcs.infrastructure.filesystem.FileHash import sha256_file


# End timebox
# - if MODIFIED: do nothing
# - else:
# 	- if PRIOR_EXISTS: reinstate backup
# 	- else: delete file


# {
#     "workbook": {
#         "prior_exists": false,
#         "backup_path": "None",
#         "orig_path": "/tmp/Kworcs/test_170/test_vault/task 1/task 1a/Workbook.md",
#         "y_sha256": "4d68ce98038b71e796561e25c60a4d56aa5274cae6fad443ec0fcb97fa815390"
#     },
#     "journal": {
#         "prior_exists": false,
#         "backup_path": "None",
#         "orig_path": "/tmp/Kworcs/test_170/test_vault/task 1/task 1a/Journal.md",
#         "y_sha256": "4d68ce98038b71e796561e25c60a4d56aa5274cae6fad443ec0fcb97fa815391"
#     },
#     "reference": {
#         "prior_exists": false,
#         "backup_path": "None",
#         "orig_path": "/tmp/Kworcs/test_170/test_vault/task 1/task 1a/Reference.md",
#         "y_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
#     }
# }


@dataclass(frozen=True)
class ObsidianDocumentCleanupService:
    timebox_document_state_repository: TimeboxDocumentRevertRepository
    vault_path_service: VaultPathService
    environment_paths : EnvironmentPaths
    obsidian_filesystem_service : VaultFilesystemService
    timebox_document_filesystem_service: TimeboxDocumentStateFilesystemService
    app_state_repo : AppStateRepo
    task_repo : TaskRepo

    def execute(self, task_id, timebox_id):
        task_projection_id = self.task_repo.get_scalar_where_id("projection_id", task_id)
        timebox_document_state = self.timebox_document_state_repository.read(task_id, timebox_id)
        if not timebox_document_state:
            return
        self.do_workbook_logic(timebox_document_state.workbook, task_projection_id, task_id)
        self.do_journal_logic(timebox_document_state.journal, task_projection_id, task_id)
        self.do_reference_logic(timebox_document_state.reference, task_projection_id, task_id)
        self.delete_timebox_document_state(task_id, timebox_id)

    def do_workbook_logic(self, workbook_document_state, domain_id, task_id):
        workbook_file_path = Path(self.vault_path_service.task_workbook_fspath(domain_id, task_id))
        self.do_time_entry_file_logic(workbook_document_state, workbook_file_path)

    def do_journal_logic(self, journal_document_state, domain_id, task_id):
        journal_file_path = Path(self.vault_path_service.task_journal_fspath(domain_id, task_id))
        self.do_time_entry_file_logic(journal_document_state, journal_file_path)

    def do_time_entry_file_logic(self, time_entry_file_document_state, time_entry_file_fs_path):
        z_sha256 = sha256_file(time_entry_file_fs_path)
        file_changed_during_timebox = time_entry_file_document_state.y_sha256 != z_sha256
        if time_entry_file_document_state.prior_exists:
            if file_changed_during_timebox:
                # do nothing, keep the changes
                pass
            else:
                # revert to the backup, prior to when the timebox title was added
                self.obsidian_filesystem_service.delete_file(
                    time_entry_file_document_state.orig_path
                )
                shutil.copy(
                    time_entry_file_document_state.backup_path,
                    time_entry_file_document_state.orig_path
                )
                
        else:
            if file_changed_during_timebox:
                # do nothing, keep the changes
                pass
            else:
                # delete the file, it was newly created and contains only an empty entry
                self.obsidian_filesystem_service.delete_file(
                    time_entry_file_document_state.orig_path
                )

    def do_reference_logic(self, reference_document_state, domain_id, task_id):
        reference_fs_path = Path(self.vault_path_service.task_reference_fspath(domain_id, task_id))
        z_sha256 = sha256_file(reference_fs_path)
        file_changed_during_timebox = reference_document_state.y_sha256 != z_sha256
        if reference_document_state.prior_exists:
            pass
        else:
            if file_changed_during_timebox:
                # do nothing, keep the changes
                pass
            else:
                # delete the file, it was newly created and contains only an empty entry
                self.obsidian_filesystem_service.delete_file(
                    reference_document_state.orig_path
                )

    def delete_timebox_document_state(self, task_id, timebox_id):
        log_backup_dir = Path(
            f"{self.environment_paths.timebox_document_state_dir}/{task_id}/{timebox_id}"
        )
        self.timebox_document_filesystem_service.delete_directory(log_backup_dir)

