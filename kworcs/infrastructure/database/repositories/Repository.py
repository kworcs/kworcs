from dataclasses import dataclass
import logging
from typing import ClassVar

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.infrastructure.database.DbConnection import DbConnection

@dataclass
class Repository:
    db_connection: DbConnection
    table_name: ClassVar[str]

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    # --------------------------
    # GETTERS
    # --------------------------

    def get_kvp_int(self, key: str):
        value = self.get_kvp(key)
        if value is None: return None
        elif value == "": return None
        else: return int(value)

    def get_kvp_bool(self, key: str):
        value = self.get_kvp(key)
        if value is None: return None
        elif value == "": return None
        if int(value) == 0: return False
        elif int(value) == 1: return True
        else: raise RuntimeError(f"Invalid bool value: {value}")

    def get_flag(self, key: str) -> bool | None:
        return self.get_kvp_bool(key)

    """
    fetchone returns a sqlite3 row (<sqlite3.Row {'started_at_ms': 1754378890000}>), 
    not a value, so tuple unpacking is used.
    if there is more than one column, Python raises ValueError: too many values to unpack
    """
    def get_scalar(self, query: str, params: tuple = ()):
        row = self.execute(query, params).fetchone()
        if row is None: return None
        (value,) = row
        return value

    def get_scalar_where(self, field_to_get: str, where_field: str, value):
        if field_to_get is None: raise RuntimeError("field_to_get cannot be None")
        if where_field is None: raise RuntimeError("where_field cannot be None")
        if value is None: raise RuntimeError("value cannot be None")
        query = f"SELECT {field_to_get} FROM {self.table_name} WHERE {where_field} = ?"
        value = self.get_scalar(query, (value,))
        return value

    def get_scalar_where_id(self, field: str, id_value):
        return self.get_scalar_where(field, "id", id_value)

    def get_bool_where_id(self, field: str, id_value) -> bool | None:
        value = self.get_scalar_where_id(field, id_value)
        if value is None: return False
        if value not in (0, 1): raise RuntimeError(f"Invalid bool value: {value}")
        return bool(value)

    def get_int_where_id(self, field: str, id_value) -> int | None:
        value = self.get_scalar_where_id(field, id_value)
        if value is None: return None
        return int(value)

    def get_epoch_ms_where_id(self, field: str, id_value) -> int | None:
        value = self.get_scalar_where_id(field, id_value)
        if value is None: return None
        try:
            return ZonedTime(value).epoch_ms
        except ValueError as e:
            self.logger.exception(e)
            return None

    def get_all_field_values(self, field_to_get: str):
        if field_to_get is None:
            raise RuntimeError("field_to_get cannot be None")

        return self.get_vector(
            f"SELECT {field_to_get} FROM {self.table_name}"
        )

    def get_vector(self, query: str, params: tuple | None = None):
        rows = (
            self.execute(query, params).fetchall()
            if params
            else self.execute(query).fetchall()
        )
        return [row[0] for row in rows]

    def get_vector_where(self, field_to_get: str, where_field: str, value):
        if field_to_get is None: raise RuntimeError("field_to_get cannot be None")
        if where_field is None: raise RuntimeError("where_field cannot be None")
        if value is None: raise RuntimeError("value cannot be None")
        return self.get_vector(
            f"SELECT {field_to_get} FROM {self.table_name} WHERE {where_field} = ?",
            (value,)
        )

    def get_vector_where_gt(self, field_to_get: str, where_field: str, value):
        if field_to_get is None: raise RuntimeError("field_to_get cannot be None")
        if where_field is None: raise RuntimeError("where_field cannot be None")
        if value is None: raise RuntimeError("value cannot be None")
        return self.get_vector(
            f"SELECT {field_to_get} FROM {self.table_name} WHERE {where_field} > ?",
            (value,)
        )

    def get_vector_where_id(self, field_to_get: str, id_value):
        return self.get_vector_where(
            field_to_get=field_to_get,
            where_field="id",
            value=id_value
        )

    def get_vector_where_id_gt(self, field: str, id_value):
        return self.get_vector_where_gt(
            field_to_get=field,
            where_field="id",
            value=id_value
        )

    def get_ids_without_task_id(self):
        return self.get_missing_field_ids(
            missing_field="task_id"
        )

    def get_row_vector_where(self, where_field: str, value):
        if where_field is None: raise RuntimeError("where_field cannot be None")
        if value is None: raise RuntimeError("value cannot be None")
        rows = self.db_connection.cursor.execute(
            f"SELECT * FROM {self.table_name} WHERE {where_field} = ?",
            (value,)
        ).fetchall()
        return rows

    def get_row_vector_where_in(self, where_field: str, values: list):
        if where_field is None:
            raise RuntimeError("where_field cannot be None")
        if values is None:
            raise RuntimeError("values cannot be None")
        if not values:
            return []

        placeholders = ", ".join("?" for _ in values)
        rows = self.db_connection.cursor.execute(
            f"SELECT * FROM {self.table_name} WHERE {where_field} IN ({placeholders})",
            tuple(values),
        ).fetchall()

        return rows

    def get_row_vector(self):
        rows = self.db_connection.cursor.execute(
            f"SELECT * FROM {self.table_name}"
        ).fetchall()
        return rows

    # --------------------------
    # SETTERS
    # --------------------------
    def set_kvp_int(self, key: str, value: int):
        if value is None:
            self.set_kvp(key, None)
        else:
            self.set_kvp(key, int(value))
    def set_flag(self, key: str, value: bool):
        self.set_kvp_int(key, "1" if value else "0")

    def set_int_where_id(self, field_name: str, value: int | None, id_value: int):
        self.set_scalar_where_id(
            field_name,
            int(value) if value is not None else None,
            id_value
        )

    # --------------------------
    # primitive setters
    # --------------------------
    def set_scalar_where_id(self, field_name: str, value, id : int):
        self.execute(
            f"UPDATE {self.table_name} SET {field_name}=? WHERE id=?", (value, id)
        )
    def set_kvp(self, key: str, value: str):
        self.execute(
            f"INSERT OR REPLACE INTO {self.table_name} (key, value) VALUES (?, ?)",
            (key, value)
        )

    # --------------------------
    # primitive getters
    # --------------------------
    def get_ids_by_scalar(self, field_name, field_value):
        sql = f"SELECT id FROM {self.table_name} WHERE {field_name} = {field_value}"
        params = ()
        rows = self.execute(sql, params).fetchall()
        return [row["id"] for row in rows]

    def get_kvp(self, key: str):
        row = self.execute(
            f"SELECT value FROM {self.table_name} WHERE key = ?",
            (key,)
        ).fetchone()
        if row is None: raise KeyError(f"{key} missing from {self.table_name}")
        return row["value"]

    # --------------------------
    # functions
    # --------------------------
    def execute(self, sql: str, params=()):
        return self.db_connection.cursor.execute(sql, params)

    def _from_row(self, row):
        raise NotImplementedError

    def delete_records_by_id(self, ids):
        if not ids: return 0
        placeholders = ",".join("?" for _ in ids)
        sql = f"DELETE FROM {self.table_name} WHERE id IN ({placeholders})"
        self.execute(sql, tuple(ids))
        return self.db_connection.cursor.rowcount

    # TODO: refactor this using Generics
    def get_inactive_open_records(self, active_time_entry_id: int | None):
        if active_time_entry_id is None:
            sql = f"SELECT id, ended_at_ms, last_pulse_ms FROM {self.table_name} WHERE ended_at_ms IS NULL and marked_for_deletion = 0"
            params = ()
        else:
            sql = f"SELECT id, ended_at_ms, last_pulse_ms FROM {self.table_name} WHERE id != ? AND ended_at_ms IS NULL and marked_for_deletion = 0"
            params = (active_time_entry_id,)
        rows = self.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def get_missing_field_ids(self, missing_field):
        sql = f"SELECT id FROM {self.table_name} WHERE {missing_field} IS NULL and marked_for_deletion = 0"
        params = ()
        rows = self.execute(sql, params).fetchall()
        return [row["id"] for row in rows]

    def get_row_count(self):
        return self.execute( f"SELECT COUNT(*) FROM {self.table_name}" ).fetchone()[0]

    def get_row_count_where_task_id(self, task_id):
        return self.execute( f"SELECT COUNT(*) FROM {self.table_name} WHERE task_id = ?", (task_id,)).fetchone()[0]
    def get_row_count_where_task_id_and_period_type(self, task_id, period_type : str):
        return self.execute( f"SELECT COUNT(*) FROM {self.table_name} WHERE task_id = ? and period_type = ?", (task_id, period_type)).fetchone()[0]

    def get_id_from_name(self, name):
        if name is None:
            return None
        result = self.db_connection.cursor.execute(f"""
            SELECT id
            FROM {self.table_name} 
            WHERE name = ?""",
        (name,))
        #return result.fetchone()['id']
        row = result.fetchone()

        return row["id"] if row is not None else None

    def get_id_from_name_as_str(self, name):
        return str(self.get_id_from_name(name))