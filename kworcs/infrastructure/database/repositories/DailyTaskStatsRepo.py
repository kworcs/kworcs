from typing import ClassVar

from kworcs.infrastructure.database.repositories.Repository import Repository

from dataclasses import dataclass
from kworcs.infrastructure.database.DbConnection import DbConnection


@dataclass#(frozen=True)
class DailyTaskStatsRepo(Repository):
    db_connection: DbConnection
    table_name: ClassVar[str] = "daily_task_stats"

    def delete(self):
        self.connection.execute(f"DELETE FROM {self.table_name}")
