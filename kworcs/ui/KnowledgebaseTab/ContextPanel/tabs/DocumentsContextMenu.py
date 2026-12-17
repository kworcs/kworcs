import logging
import tkinter as tk
from dataclasses import dataclass

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.interface_adapters.interface_adapters import KB_CTL__ContextPanel_DocumentsTab__OpenSelectedDocument_01

@dataclass
class DocumentsContextMenu:
    parent: tk.Misc
    localizer: AppLocalizer
    kb_ctl__contextpanel_documentstab__openselecteddocument_01: KB_CTL__ContextPanel_DocumentsTab__OpenSelectedDocument_01

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)
        self._build_menu()

    def _build_menu(self):

        self.menu = tk.Menu(self.parent, tearoff=False)
        self.menu.add_command(
            label=self.localizer.t(
                "tabs.workspace.context.open_document"
            ),
            command=self.kb_ctl__contextpanel_documentstab__openselecteddocument_01.controller
        )

    def show(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)


