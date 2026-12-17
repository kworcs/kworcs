from dataclasses import dataclass
import logging

from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo

logger = logging.getLogger(__name__)


@dataclass
class DatabaseRecordDeletionService:
    timebox_repo: TimeboxRepo
    time_entry_repo: TimeEntryRepo

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    def execute(self) -> None:
        self.logger.info("Deleting marked records...")
        marked_te_ids = self.time_entry_repo.get_ids_by_scalar("marked_for_deletion", 1)
        marked_tb_ids = self.timebox_repo.get_ids_by_scalar("marked_for_deletion", 1)

        deleted_te_count = self.time_entry_repo.delete_records_by_id(marked_te_ids)
        deleted_tb_count = self.timebox_repo.delete_records_by_id(marked_tb_ids)

        self.logger.info(
            "Database repair complete. "
            "----------------------------"
            "deleted time_entries count: %d, "
            "deleted timebox count %d,",
            deleted_te_count, deleted_tb_count
        )