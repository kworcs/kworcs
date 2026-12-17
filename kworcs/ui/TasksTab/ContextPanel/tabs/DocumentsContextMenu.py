import tkinter as tk
from collections.abc import Callable

from kworcs.application.i18n.Localizer import AppLocalizer


class DocumentsContextMenu:
    def __init__(
        self,
        parent,
        localizer: AppLocalizer,
        on_open: Callable[[], None],
    ):
        self.localizer = localizer
        self.on_open = on_open

        self.menu = tk.Menu(parent, tearoff=False)
        self.menu.add_command(
            label=self.localizer.t(
                "tabs.workspace.context.open_document"
            ),
            command=self.on_open,
        )

    def show(self, event):
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()
