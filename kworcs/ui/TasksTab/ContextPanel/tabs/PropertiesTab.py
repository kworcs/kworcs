from kworcs.ui.lib.ContextSection import ContextSection


class PropertiesTab(ttk.Frame):
    def __init__(self, parent, get_text):
        super().__init__(parent)

        self._build_ui(get_text)

    def _build_ui(self, get_text):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.properties_section = ContextSection(self)
        self.properties_section.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        self.total_time_value, self.total_time_row = self.properties_section.add_property(
            self._get_text("tabs.workspace.context.total_time")
        )
        self.timebox_count_value, self.timebox_count_row = self.properties_section.add_property(
            self._get_text("tabs.workspace.context.timebox_count")
        )
        self.task_id_value, self.task_id_row = self.properties_section.add_property("task id")
        self.parent_id_value, self.parent_id_row = self.properties_section.add_property("parent id")
        self.domain_id_value, self.projection_id_row = self.properties_section.add_property("projection id")