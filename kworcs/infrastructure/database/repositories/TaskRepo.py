from typing import ClassVar

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.dto.node import TaskRow
from kworcs.infrastructure.database.repositories.HierarchyRepo import HierarchyRepo
from dataclasses import dataclass

@dataclass
class TaskRepo(HierarchyRepo):
    clock : Clock
    table_name: ClassVar[str] = "tasks"

    def set_domain_on_task_hierarchy(self, task_id, domain_id):
        self.set_domain_on_hierarchy(task_id, domain_id)

        # The selected task becomes the root of the hierarchy
        # self.set_node_parent(task_id, None)

    def get_all_tasks(self) -> list[TaskRow]:
        rows = self.db_connection.cursor.execute("""
            SELECT * FROM tasks WHERE completed_at_ms IS NULL
        """)
        return [TaskRow.from_row(row) for row in rows]

    def get_all_root_level_tasks_where_domain(self, domain_id) -> list[int]:
        rows = self.db_connection.cursor.execute("""
            SELECT id
            FROM tasks AS t
            WHERE
                t.completed_at_ms IS NULL
                AND t.projection_id = ?
                AND (
                    t.parent_id IS NULL
                    OR NOT EXISTS (
                        SELECT 1
                        FROM tasks AS p
                        WHERE p.id = t.parent_id
                    )
                )
        """, (domain_id,))

        return [row[0] for row in rows]

    # def get_all_root_level_tasks_where_domain(self, domain_id) -> list[int]:
    #     rows = self.db_connection.cursor.execute("""
    #         SELECT id FROM tasks
    #         WHERE
    #             completed_at_ms IS NULL
    #             AND parent_id IS NULL
    #             AND projection_id = ?
    #     """, (domain_id,))
    #     return [row[0] for row in rows]
        #return [TaskRow.from_row(row) for row in rows]

    def end_task(self, selected_task_id):
        completed_at_ms = ZonedTime(self.clock.now()).epoch_ms
        self.db_connection.cursor.execute("UPDATE tasks SET completed_at_ms = ? WHERE id = ?", (completed_at_ms, selected_task_id))

    def add_task(self, name, parent_id, domain_id):
        created_at_ms = ZonedTime(self.clock.now()).epoch_ms
        self.db_connection.cursor.execute(
            "INSERT INTO tasks (name, parent_id, projection_id, created_at_ms) VALUES(?, ?, ?, ?)",
            (name, parent_id, domain_id, created_at_ms)
        )
        return self.db_connection.cursor.lastrowid

    def set_domain_id(self, task_id, projection_id):
        self.db_connection.cursor.execute("UPDATE tasks SET projection_id = ? WHERE id = ?", (projection_id, task_id))

    def set_absence_detection_enabled(self, task_id, enable_absence_detection):
        self.db_connection.cursor.execute("UPDATE tasks SET enable_absence_detection = ? WHERE id = ?", (enable_absence_detection, task_id))

    def get_absence_detection_enabled(self, task_id):
        return self.get_bool_where_id("enable_absence_detection", task_id)

    def get_task_name(self, id):
        if id is None:
            return None
        return self.get_bool_where_id("enable_absence_detection", id)

    def node_name_exists(self, name:str):
        self.db_connection.cursor.execute("""
            SELECT EXISTS(
                SELECT 1 FROM tasks WHERE name = ?
            )
        """, (name,))
        exists = self.db_connection.cursor.fetchone()[0]  # 1 if exists, 0 if not
        return (exists == 1)

    def node_id_exists(self, id:str):
        self.db_connection.cursor.execute("""
            SELECT EXISTS(
                SELECT 1 FROM tasks WHERE id = ?
            )
        """, (id,))
        exists = self.db_connection.cursor.fetchone()[0]  # 1 if exists, 0 if not
        return (exists == 1)

    def uncomplete_task(self, id):
        if id is None:
            return None
        result = self.db_connection.cursor.execute("""
            UPDATE tasks
            SET completed_at_ms = NULL
            WHERE id = ?""",
        (id,))
        self.db_connection.connection.commit()

    def get_task_name(self, id):
        if id is None:
            return None
        row = self.db_connection.cursor.execute("""
            SELECT name
            FROM tasks 
            WHERE id = ?""",
        (id,)
        ).fetchone()  # fetchone() returns None if no row matches

        if row is None:
            return None  # no task found

        return row['name']



    def get_task_names_by_ids(self, all_ids):
        """
        Returns a dict[str, str] mapping id -> name.

        all_ids must be a non-empty iterable of IDs.
        Fails hard if any ID does not exist.
        """

        if not all_ids:
            return {}

        # Normalize to list of unique IDs and remove empty strings
        ids = [i for i in set(all_ids) if i]

        if not ids:
            return {}

        # Normalize to list of unique IDs
        #ids = list(set(all_ids))

        # Build placeholder string (?, ?, ?, ...)
        placeholders = ",".join(["?"] * len(ids))

        query = f"""
            SELECT id, name
            FROM tasks
            WHERE id IN ({placeholders})
        """

        rows = self.db_connection.cursor.execute(query, ids).fetchall()

        result = {row["name"] for row in rows}

        # Strict integrity check: fail if any ID missing
        if len(result) != len(ids):
            missing = set(map(str, ids)) - set(result.keys())
            raise ValueError(f"Tasks not found for IDs: {missing}")

        return result

    def delete_task(self, task_id):
        if task_id is None:
            return
        self.db_connection.cursor.execute("""
            DELETE
            FROM tasks 
            WHERE id = ?""",
        (task_id,))



    def get_unique_node_types(self) -> list[str]:
        rows = self.db_connection.connection.execute("""
            SELECT
                t.node_type,
                MAX(tb.started_at_ms) AS last_used
            FROM tasks t
            LEFT JOIN timeboxes tb
                ON tb.task_id = t.id
            WHERE t.node_type IS NOT NULL
            GROUP BY t.node_type
            ORDER BY
                last_used IS NULL,
                last_used DESC,
                t.node_type ASC
        """).fetchall()

        return [r["node_type"] for r in rows]

    def get_task_created_at(self, task_id):
        return self.get_epoch_ms_where_id("created_at_ms", task_id)

    def get_task_completed_at_ms(self, task_id):
        return self.get_epoch_ms_where_id("completed_at_ms", task_id)

    def get_task_type(self, task_id):
        return self.get_scalar_where_id("node_type", task_id)

    # CREATE TABLE IF NOT EXISTS tasks (
    #     id INTEGER PRIMARY KEY,
    #     name TEXT,
    #     parent_id INTEGER,
    #     projection_id INTEGER,
    #     created_at_ms INTEGER,
    #     completed_at_ms INTEGER,
    #     enable_absence_detection INTEGER NOT NULL DEFAULT 1
    # );

    def get_projection_open_task_count(self, projection_id):
        return self.execute( 
            f"""
                SELECT COUNT(*) FROM {self.table_name}
                WHERE projection_id = ? 
                    AND completed_at_ms IS NOT NULL
            """, (projection_id,)
        ).fetchone()[0]

    def get_projection_closed_task_count(self, projection_id):
        return self.execute(
            f"""
                    SELECT COUNT(*) FROM {self.table_name}
                    WHERE projection_id = ? 
                        AND completed_at_ms IS NULL
                """, (projection_id,)
        ).fetchone()[0]

    def get_projection_task_count(self, projection_id):
        return self.execute(
            f"""
                    SELECT COUNT(*) FROM {self.table_name}
                    WHERE projection_id = ?
                """, (projection_id,)
        ).fetchone()[0]

    def is_task_completed(self, task_id):
        return self.get_task_completed_at_ms(task_id) is not None

    def move_domain_tasks(self, projection_id, new_projection_id, new_parent_id):
        self.execute(
            """
            UPDATE tasks
            SET
                projection_id = ?,
                parent_id = ?
            WHERE projection_id = ?
              AND parent_id IS NULL
            """,
            (
                new_projection_id,
                new_parent_id,
                projection_id,
            )
        )

    def set_domain_id_for_domain(
            self,
            old_projection_id,
            new_projection_id
    ):
        self.execute(
            """
            UPDATE tasks
            SET projection_id = ?
            WHERE projection_id = ?
            """,
            (
                new_projection_id,
                old_projection_id,
            )
        )

    def get_row_count_where_domain_id(self, domain_id):
        return self.execute( f"SELECT COUNT(*) FROM {self.table_name} WHERE projection_id = ?", (domain_id,)).fetchone()[0]


    
    
    # detect orphan records
    # SELECT t.id
    # FROM tasks t
    # LEFT JOIN tasks p ON p.id = t.parent_id
    # WHERE t.parent_id IS NOT NULL
    # AND p.id IS NULL;