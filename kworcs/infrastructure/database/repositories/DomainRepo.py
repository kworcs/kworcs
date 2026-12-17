import logging
from dataclasses import dataclass
from typing import ClassVar

from kworcs.infrastructure.database.repositories.HierarchyRepo import HierarchyRepo


@dataclass
class DomainRepo(HierarchyRepo):
    table_name: ClassVar[str] = "projections"

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    def add_domain(self, name, parent_id):
        self.db_connection.cursor.execute(
            "INSERT INTO projections (name, parent_id) VALUES(?, ?)",
            (name, parent_id)
        )
        return self.db_connection.cursor.lastrowid

    def get_selected_task(self, domain_id):
        return self.get_scalar_where_id("selected_task_id", domain_id)

    def set_selected_task(self, selected_domain_id, task_id):
        return self.set_scalar_where_id("selected_task_id", task_id, selected_domain_id)

    def get_previously_selected_task(self, projection_id):
        return self.get_scalar_where_id("previously_selected_task_id", projection_id)

    def set_previously_selected_task(self, domain_id, previously_selected_task_id):
        return self.set_scalar_where_id("previously_selected_task_id", previously_selected_task_id, domain_id)

    def set_node_name(self, projection_id, new_name):
        self.set_scalar_where_id("name", new_name, projection_id)

    def get_domain_name(self, projection_id):
        return self.get_scalar_where_id("name", projection_id)



    def get_root_ids(self):
        return self.get_vector(
            f"SELECT id FROM {self.table_name} WHERE parent_id IS NULL"
        )

    def get_child_ids(self, parent_id):
        return self.get_vector_where(
            "id",
            "parent_id",
            parent_id
        )

    def get_ids_except(self, excluded_id):
        return self.get_vector(
            f"SELECT id FROM {self.table_name} WHERE id != ?",
            (excluded_id,)
        )

    def is_descendant(self, descendant_id: int, ancestor_id: int) -> bool:
        current_id = descendant_id

        while current_id is not None:
            current_id = self.get_parent_id(current_id)

            if current_id == ancestor_id:
                return True

        return False
