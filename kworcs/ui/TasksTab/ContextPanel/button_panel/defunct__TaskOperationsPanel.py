from kworcs.ui.lib.ContextSection import ContextSection


class TaskOperationsPanel(ContextSection):
    def __init__(
        self,
        parent,
        get_text,
        on_start_timebox,
        on_end_timebox,
    ):
        super().__init__(parent)

        self.start_timebox_button = self.add_button(
            get_text("tabs.workspace.context.start_timebox"),
            on_start_timebox,
        )

        self.end_timebox_button = self.add_button(
            get_text("tabs.workspace.context.end_timebox"),
            on_end_timebox,
        )