import tkinter as tk
from tkinter import ttk

from kworcs.application.Logging.LogManager import (
    LogManager,
    LogSource,
)

# Python logging levels are:
#
# DEBUG = 10
# INFO = 20
# WARNING = 30
# ERROR = 40
# CRITICAL = 50


class LogTab(ttk.Frame):

    def __init__(
            self,
            parent,
            log_manager: LogManager,
            source=None,
            min_level=None,
            poll_ms=100
    ):
        super().__init__(parent)
        self.log_manager = log_manager
        self.source = source
        self.min_level = min_level
        self.index = 0
        self.poll_ms = poll_ms
        self.text = tk.Text(self, wrap="word", state="disabled")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=scrollbar.set)
        self.text.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.after(self.poll_ms, self._poll)

    def _poll(self):
        entries, self.index = self.log_manager.get_entries_since(self.index)
        if entries:
            self.text.configure(state="normal")
            for entry in entries:
                if self.source is not None:
                    if entry.source != self.source: continue
                if self.min_level is not None:
                    if entry.source != LogSource.LOGGING: continue
                    if entry.level < self.min_level: continue
                self.text.insert("end", entry.message)
            self.text.see("end")
            self.text.configure( state="disabled" )
        self.after( self.poll_ms, self._poll)
