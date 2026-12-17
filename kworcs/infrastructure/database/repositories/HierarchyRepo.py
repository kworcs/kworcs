import re
from dataclasses import dataclass
from pathlib import Path

from kworcs.infrastructure.database.repositories.Repository import Repository


@dataclass
class HierarchyRepo(Repository):

    def get_name_from_id(self, node_id):
        return self.get_scalar_where_id("name", node_id)

    def is_node_at_root(self, node_id):
        parent_id = self.get_scalar_where_id("parent_id", node_id)
        return parent_id is None

    def set_domain_on_hierarchy(self, node_id, domain_id):
        self.execute(
            f"""
            WITH RECURSIVE hierarchy AS (
                SELECT id
                FROM {self.table_name}
                WHERE id = ?

                UNION ALL

                SELECT t.id
                FROM {self.table_name} t
                INNER JOIN hierarchy h
                    ON t.parent_id = h.id
            )
            UPDATE {self.table_name}
            SET projection_id = ?
            WHERE id IN (
                SELECT id FROM hierarchy
            )
            """,
            (node_id, domain_id),
        )

        # The selected task becomes the root of the hierarchy
        #self.set_node_parent(task_id, None)



    def set_node_name(self, task_id, value):
        self.db_connection.cursor.execute(
            f"UPDATE {self.table_name} SET name = ? WHERE id = ?",
            (value, task_id)
        )

    def get_parent_id(self, node_id):
        if node_id is None:
            return None
        result = self.db_connection.cursor.execute(
            f"SELECT parent_id FROM {self.table_name} WHERE id = ?",
            (node_id,)
        )
        row = result.fetchone()
        if row is None: return None
        result = row['parent_id']
        if result is None: return None
        if result == "": return None
        return int(result)

    def set_node_parent(self, node_id, new_parent_id):
        self.db_connection.cursor.execute(
            f"UPDATE {self.table_name} SET parent_id = ? WHERE id = ?",
            (new_parent_id, node_id)
        )

    def get_node_path(self, node_id, join_str="/"):
        query = f"""
        WITH RECURSIVE ancestors AS (
            -- Start at the active task
            SELECT id, parent_id, name, 0 AS depth
            FROM {self.table_name}
            WHERE id = ?

            UNION ALL

            -- Walk upward
            SELECT t.id, t.parent_id, t.name, a.depth + 1
            FROM {self.table_name} t
            JOIN ancestors a ON t.id = a.parent_id
        )
        SELECT id, name, depth
        FROM ancestors
        ORDER BY depth DESC;
        """
        rows = self.db_connection.cursor.execute(query, (node_id,)).fetchall()
        path_parts = []
        for row in rows:
            name = row["name"]
            # sanitize
            name = name.replace("/", "_")
            name = name.replace("\\", "_")
            name = name.replace(".", "_")
            # Keep only allowed characters
            name = "".join(c for c in name if c.isalnum() or c in " -_()")
            # Collapse multiple spaces into one
            name = re.sub(r"\s+", " ", name)
            # Strip leading/trailing whitespace
            sanitized_name = name.strip()
            path_parts.append(f"{sanitized_name}")
        task_path = join_str.join(path_parts)
        return Path(task_path)

    def has_open_descendants(self, task_id):
        result = self.db_connection.connection.execute(
            """
            WITH RECURSIVE descendants AS (
                SELECT id
                FROM tasks
                WHERE parent_id = ?

                UNION ALL

                SELECT t.id
                FROM tasks t
                INNER JOIN descendants d
                    ON t.parent_id = d.id
            )
            SELECT EXISTS (
                SELECT 1
                FROM tasks t
                INNER JOIN descendants d
                    ON t.id = d.id
                WHERE t.completed_at_ms IS NULL
            )
            """,
            (task_id,),
        ).fetchone()

        return bool(result[0])

    def get_open_descendants(self, task_id):
        result = self.db_connection.connection.execute(
            """
            WITH RECURSIVE descendants AS (
                SELECT id
                FROM tasks
                WHERE parent_id = ?

                UNION ALL

                SELECT t.id
                FROM tasks t
                INNER JOIN descendants d
                    ON t.parent_id = d.id
            )
            SELECT t.id
            FROM tasks t
            INNER JOIN descendants d
                ON t.id = d.id
            WHERE t.completed_at_ms IS NULL
            """,
            (task_id,),
        ).fetchall()

        return [row[0] for row in result]

    def get_descendant_ids(self, node_id) -> list[int]:
        rows = self.execute(
            f"""
            WITH RECURSIVE descendants AS (
                SELECT id
                FROM {self.table_name}
                WHERE parent_id = ?

                UNION ALL

                SELECT child.id
                FROM {self.table_name} child
                INNER JOIN descendants d
                    ON child.parent_id = d.id
            )
            SELECT id
            FROM descendants
            """,
            (node_id,),
        ).fetchall()

        return [row["id"] for row in rows]

    def get_child_ids(self, task_id):
        return self.get_vector_where("id", "parent_id", task_id)

    def has_sub_tasks(self, task_id):
        sub_task_ids = self.get_vector_where("id", "parent_id", task_id)
        return len(sub_task_ids) > 0