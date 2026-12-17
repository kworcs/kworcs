from pathlib import Path
from tkinter import ttk
import tkinter as tk

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths


class SessionsTab(ttk.Frame):
    def __init__(self, parent, env_paths : EnvironmentPaths):
        super().__init__(parent)
        self.env_paths = env_paths
        filenames = sorted( ( p.name for p in Path(env_paths.log_dir).glob("*.log") ), reverse=True )
        ttk.Label(self, text="Session:").grid(
            row=0,
            column=0,
            padx=5,
            pady=5,
            sticky="w"
        )
        self.session_var = tk.StringVar()
        self.session_dropdown = ttk.Combobox(
            self,
            textvariable=self.session_var,
            values=filenames,
            state="readonly"
        )

        self.session_dropdown.grid(
            row=0,
            column=1,
            padx=5,
            pady=5,
            sticky="ew"
        )

        self.session_dropdown.bind(
            "<<ComboboxSelected>>",
            self.on_combobox_load_session_logs
        )

        self.text = tk.Text(
            self,
            wrap="word",
            state="disabled"
        )

        scrollbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.text.yview
        )

        self.text.configure(
            yscrollcommand=scrollbar.set
        )

        self.text.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="nsew"
        )

        scrollbar.grid(
            row=1,
            column=2,
            sticky="ns"
        )

        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        if filenames:
            self.session_dropdown.current(0)
            self.on_combobox_load_session_logs(None)

    def on_combobox_load_session_logs(self, event):
        filename = Path(self.env_paths.log_dir) / self.session_var.get()

        with open(filename, encoding="utf-8") as f:
            contents = f.read()

        self.text.configure(state="normal")
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", contents)
        self.text.configure(state="disabled")
