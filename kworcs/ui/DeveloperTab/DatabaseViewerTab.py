from tkinter import font
from tkinter import ttk
import sqlite3

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.infrastructure.database.DbConnection import DbConnection


DISPLAY_TIMEZONE = "Europe/Berlin"

EPOCH_MS_COLUMNS = {
    "started_at_ms",
    "ended_at_ms",
    "last_pulse_ms",
    "applied_at_ms",
    "created_at_ms",
    "completed_at_ms",
    # ...
}

DURATION_MS_COLUMNS = {
    "duration_ms",
    "absence_ms",
    "current_duration_ms",
    "current_absence_ms",
}


class TableView(ttk.Frame):
    def __init__(
            self,
            parent,
            conn: sqlite3.Connection,
            table_name: str,
            *,
            show_raw_values: bool = False,
    ):
        super().__init__(parent)

        self.conn = conn
        self.table_name = table_name
        self.show_raw_values = show_raw_values

        self._build_ui()
        self._load_schema()
        self._load_data()

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(self, show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)

        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

    def _load_schema(self):
        cursor = self.conn.execute(
            f"PRAGMA table_info({self.table_name})"
        )
        columns = [row[1] for row in cursor.fetchall()]

        self.tree["columns"] = columns

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="w", width=120, stretch=True)

    @staticmethod
    def _is_epoch_ms_column(column_name: str) -> bool:
        return column_name.endswith("_ms")

    @staticmethod
    def _format_epoch_ms(value) -> str:
        return ZonedTime(
            value,
            time_zone=DISPLAY_TIMEZONE,
        ).datetime.strftime("%Y-%m-%d %H:%M:%S")

    def _format_value(self, column_name: str, value) -> str:
        if value is None:
            return ""

        if (
                not self.show_raw_values
                and column_name in EPOCH_MS_COLUMNS
                and isinstance(value, int)
        ):
            return self._format_epoch_ms(value)

        return str(value)

    # resize columns according to their title or cell contents width
    def _load_data(self):

        # Clear existing rows
        for item in self.tree.get_children():
            self.tree.delete(item)

        cursor = self.conn.execute(f"SELECT * FROM {self.table_name}")
        rows = cursor.fetchall()

        columns = self.tree["columns"]

        tree_font = font.nametofont("TkDefaultFont")
        padding = 12

        # Start with header widths
        max_widths = {
            col: tree_font.measure(col) + padding
            for col in columns
        }

        for row in rows:
            values = []

            for col, value in zip(columns, row):
                text = self._format_value(col, value)
                values.append(text)

                width = tree_font.measure(text) + padding
                if width > max_widths[col]:
                    max_widths[col] = width

            self.tree.insert("", "end", values=values)

        # Apply computed widths
        for col in columns:
            self.tree.column(
                col,
                width=max_widths[col],
                stretch=False,
            )

        # Set alignment
        for col in columns:
            anchor = (
                "e"
                if col.endswith("_id") or col.startswith("id")
                else "w"
            )
            self.tree.column(col, anchor=anchor)


class DatabaseViewerTab(ttk.Frame):
    def __init__(
            self,
            parent,
            db_conn: DbConnection,
            *,
            show_raw_values: bool = False,
    ):
        super().__init__(parent)
        self.conn = db_conn.connection

        self.show_raw_values = show_raw_values
        self._build_ui()

    def _get_views(self) -> list[str]:
        cursor = self.conn.execute(
            """
            SELECT name, type
            FROM sqlite_schema
            WHERE type IN ('table', 'view')
                AND name NOT LIKE 'sqlite_%'
            ORDER BY name;
            """
        )
        return [row[0] for row in cursor.fetchall()]

    def _get_table_names(self) -> list[str]:
        cursor = self.conn.execute(
            """
            SELECT name
            FROM sqlite_schema
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        )
        return [row[0] for row in cursor.fetchall()]

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=10,
            pady=10,
        )

        self.notebook.bind(
            "<<NotebookTabChanged>>",
            self._on_tab_changed,
        )

        tables = self._get_table_names()
        # [
        #     "tasks",
        #     "projections",
        #     "time_entries",
        #     "timeboxes",
        #     "app_state",
        #     "schema_migrations",
        #     "periods",
        #     "day_bounded_time_entries",
        #     "day_bounded_timeboxes",
        #     "task_duration_metrics",
        #     "sessions",
        #     "absences",
        #     "db_sessions",
        #     "db_absences",
        #     "timezones"
        # ]

        for table in tables:
            frame = TableView(
                self.notebook,
                self.conn,
                table,
                show_raw_values=self.show_raw_values,
            )
            self.notebook.add(frame, text=table)

        self.after_idle(
            lambda: self._on_tab_changed(
                type("Event", (), {"widget": self.notebook})()
            )
        )

    def _on_tab_changed(self, event):
        notebook = event.widget
        selected_tab_id = notebook.select()
        table_view = notebook.nametowidget(selected_tab_id)

        # Be strict: only refresh TableView instances
        if isinstance(table_view, TableView):
            table_view._load_data()

