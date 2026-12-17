from typing import ClassVar

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.repositories.HierarchyRepo import HierarchyRepo
from dataclasses import dataclass

@dataclass
class KnowledgebaseFolderRepo(HierarchyRepo):
    clock: Clock
    table_name: ClassVar[str] = "knowledgebase_folders"

    def set_domain_on_knowledgebase_folder_hierarchy(self, knowledgebase_folder_id, domain_id):
        self.set_domain_on_hierarchy(knowledgebase_folder_id, domain_id)

        # The selected task becomes the root of the hierarchy
        # self.set_node_parent(task_id, None)

    def add_knowledgebase_folder(self, element_name, parent_id):
        created_at_ms = ZonedTime(self.clock.now()).epoch_ms
        self.db_connection.cursor.execute(
            f"INSERT INTO {self.table_name} (name, parent_id, created_at_ms) VALUES(?, ?, ?)",
            (element_name, parent_id, created_at_ms)
        )
        return self.db_connection.cursor.lastrowid

    def get_row_count_where_domain_id(self, domain_id):
        return self.execute(f"SELECT COUNT(*) FROM {self.table_name} WHERE projection_id = ?", (domain_id,)).fetchone()[
            0]

    def get_last_opened_at_ms(self, document_id: int):
        return self.get_scalar_where_id("last_opened_at_ms", document_id)

    def delete_knowledgebase_folder(self, knowledgebase_folder_id):
        if knowledgebase_folder_id is None:
            return
        self.db_connection.cursor.execute(f"DELETE FROM {self.table_name} WHERE id = ?", (knowledgebase_folder_id,))

    def set_last_opened_at_ms(
            self,
            knowledgebase_folder_id,
            now_ms=ZonedTime().epoch_ms
    ):
        if knowledgebase_folder_id is None:
            return
        self.set_int_where_id("last_opened_at_ms", now_ms, knowledgebase_folder_id)

