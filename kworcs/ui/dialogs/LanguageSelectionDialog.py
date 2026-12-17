import tkinter as tk
from tkinter import ttk

from kworcs.application.i18n.Localizer import Localizer
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases


class LanguageSelectionDialog(tk.Toplevel):

    SYSTEM_LOCALE = "Use system locale"

    def __init__(
        self,
        parent,
        app_query: AppQuery,
        use_cases: UseCases,
        localizer: Localizer,
        title_i18n_string: str # dialog.language_selection.title
    ):
        super().__init__(parent)
        self.parent = parent
        self.app_query = app_query
        self.use_cases = use_cases
        self.localizer = localizer

        self.title(self.localizer.t(title_i18n_string))
        self.resizable(False, False)
        self.language_var = tk.StringVar()
        self.dialect_var = tk.StringVar()
        self._build_ui()
        self._load_current_selection()
        self.transient(self.parent)
        self.grab_set()
        self.protocol( "WM_DELETE_WINDOW", self.on_cancel)

    def _build_ui(self):
        frame = ttk.Frame(self, padding=10)
        frame.grid(row=0, column=0)

        #
        # Language
        #
        ttk.Label(
            frame, text=self.localizer.t("dialog.language_selection.language")
        ).grid( row=0, column=0, sticky="w", padx=5, pady=5 )
        self.language_combo = ttk.Combobox(frame, state="readonly", textvariable=self.language_var)
        self.language_combo.grid( row=0, column=1, padx=5, pady=5 )
        self.language_combo.bind( "<<ComboboxSelected>>", self.on_language_changed )

        #
        # Dialect
        #
        ttk.Label(
            frame, text=self.localizer.t("dialog.language_selection.dialect")
        ).grid( row=1, column=0, sticky="w", padx=5, pady=5 )
        self.dialect_combo = ttk.Combobox( frame, state="readonly", textvariable=self.dialect_var )
        self.dialect_combo.grid( row=1, column=1, padx=5, pady=5 )

        #
        # Buttons
        #
        button_frame = ttk.Frame(frame)
        button_frame.grid( row=2, column=0, columnspan=2, pady=10 )
        ttk.Button(
            button_frame, text=self.localizer.t("dialog.button.ok"), command=self.on_ok
        ).grid( row=0, column=0, padx=5 )

        ttk.Button(
            button_frame, text=self.localizer.t("dialog.button.cancel"), command=self.on_cancel
        ).grid( row=0, column=1, padx=5 )

    def _load_current_selection(self):
        languages = self.app_query.get_i18n_language_names()
        languages.sort()
        languages.insert( 0, self.SYSTEM_LOCALE )
        self.language_combo["values"] = languages
        current_language = self.app_query.get_configured_language()
        current_dialect = self.app_query.get_configured_dialect()
        if not current_language: self.language_var.set(self.SYSTEM_LOCALE)
        else: self.language_var.set(current_language)
        self.update_dialects()
        if current_dialect: self.dialect_var.set(current_dialect)

    def on_language_changed(self, event=None):
        self.update_dialects()

    def update_dialects(self):
        language = self.language_var.get()
        dialects = self.app_query.get_i18n_dialect_names(language)
        if dialects:
            self.dialect_combo["values"] = dialects
            self.dialect_combo["state"] = "readonly"
            # if self.dialect_var.get() == "":
            #     self.dialect_var.set("allgemein")
            if self.dialect_var.get() not in dialects:
                self.dialect_var.set(dialects[0])
        else:
            self.dialect_combo["values"] = []
            self.dialect_var.set("")
            self.dialect_combo["state"] = "disabled"

    def on_ok(self):
        language = self.language_var.get()
        dialect = self.dialect_var.get()
        if language == self.SYSTEM_LOCALE:
            language = ""
            dialect = ""
        #self.use_cases.set_selected_language(language, dialect)
        self.set_selected_language_use_case(language, dialect)
        self.destroy()

    def set_selected_language_use_case(self, language, dialect):
        pass

    def on_cancel(self):
        self.destroy()

class AppLanguageSelectionDialog(LanguageSelectionDialog):
    def set_selected_language_use_case(self, language, dialect):
        self.use_cases.set_selected_app_language( language, dialect )

class VaultLanguageSelectionDialog(LanguageSelectionDialog):
    def set_selected_language_use_case(self, language, dialect):
        self.use_cases.set_selected_vault_language( language, dialect )

