from abc import ABC, abstractmethod
import tkinter as tk
from tkinter import ttk

from kworcs.application.i18n.Localizer import AppLocalizer


class ContextPanel(ttk.Frame, ABC):

    show_documents_tab = True
    show_properties_tab = True
    show_title = True

    def __init__(self, parent, localizer: AppLocalizer):
        super().__init__(parent)
        self.localizer = localizer
        self.grid_columnconfigure(0, weight=1)
        # Notebook gets all available vertical space.
        self.grid_rowconfigure(index=1, weight=1)
        self._create_header()
        self._create_notebook()
        self.context_view = None

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)
        self.grid_columnconfigure(0, weight=1)

    def _create_header(self):
        self.header = ttk.Frame(self)
        self.header.grid(row=0, column=0, sticky="ew", padx=8, pady=(4, 0))
        self.header.grid_columnconfigure(0, weight=1)
        if self.show_title:
            self.title_label = ttk.Label(self.header, text="", style="Heading.TLabel", justify="left")
            self.title_label.grid(row=0, column=0, sticky="ew")
        self.menu_button = ttk.Menubutton(self.header, text="☰", width=3, direction="left")
        self.menu_button.grid(row=0, column=1, sticky="e", padx=(8, 0))
        self.menu = tk.Menu(self.menu_button, tearoff=False)
        self.menu_button.configure(menu=self.menu)
        self.header.bind("<Configure>", self._update_title_wraplength)

    def _update_title_wraplength(self, event):
        menu_width = self.menu_button.winfo_width()
        available_width = (event.width - menu_width - 8)
        self.title_label.configure(wraplength=max(100, available_width))

    def set_title(self, title: str):
        self.title_label.configure(text=title)

    def _create_notebook(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=1, column=0, sticky="nsew", padx=8, pady=4)

    def clear_menu(self):
        self.menu.delete(0, "end")

    @abstractmethod
    def build_menu(self):
        pass

    def _get_text(self, key: str) -> str:
        return self.localizer.t(key)

    def refresh_language(self):
        self.context_view.refresh_language()

    def apply_theme(self, theme_cols):
        self.context_view.apply_theme(theme_cols)