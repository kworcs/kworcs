import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from tkinter import messagebox

from kworcs.domain.event_publishers.TextImportedToNewRootEventPublisher import TextImportedToNewRootEventPublisher
from kworcs.domain.event_publishers.TextImportedToSelectedTaskEventPublisher import \
    TextImportedToSelectedTaskEventPublisher


@dataclass
class ImportTextDialog(tk.Toplevel):
    text_imported_to_new_root_event_publisher: TextImportedToNewRootEventPublisher
    text_imported_to_selected_task_event_publisher: TextImportedToSelectedTaskEventPublisher

    parent : tk.Tk
    mode : str
    """
    Modal dialog to paste a text hierarchy and emit an import event.
    """
    def __post_init__(self) : # , parent : tk.Tk, mode: str):
        super().__init__(self.parent)

        self.parent = self.parent
        self.mode = self.mode  # e.g. "new_root" or "import_here"

        self.title("Import text hierarchy")
        self.geometry("700x500")
        self.transient(self.parent)
        self.grab_set()  # modal

        self._build_ui()
        self._bind_keys()

        self.text.focus_set()
        self.wait_window(self)

    # ---------------- UI ----------------

    def _build_ui(self):
        root = ttk.Frame(self, padding=10)
        root.grid(row=0, column=0, sticky="nsew")

        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)
        root.columnconfigure(0, weight=1)

        ttk.Label(
            root,
            text="Paste a text hierarchy (one item per line, indentation defines structure):",
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.text = tk.Text(root, wrap="none")
        self.text.grid(row=1, column=0, sticky="nsew")

        buttons = ttk.Frame(root)
        buttons.grid(row=2, column=0, sticky="e", pady=(10, 0))

        ttk.Button(buttons, text="Cancel", command=self._cancel).grid(
            row=0, column=0, padx=(0, 5)
        )
        ttk.Button(buttons, text="Import", command=self._import).grid(
            row=0, column=1
        )

    # ---------------- Bindings ----------------

    def _bind_keys(self):
        self.bind("<Escape>", lambda e: self._cancel())
        self.bind("<Control-Return>", lambda e: self._import())

    # ---------------- Actions ----------------
    def _import(self):
        content = self.text.get("1.0", "end").rstrip()
        if not content:
            messagebox.showwarning("Nothing to import", "Please paste some text.", parent=self)
            return

        # store payload in parent
        #self.parent._import_payload = {"mode": self.mode, "text": content}

        # generate a simple virtual event
        ##self.parent.event_generate("<<ImportTextHierarchy>>")

        match self.mode:
            case "new_root":
                self.text_imported_to_new_root_event_publisher.publish(text=content)
            case "import_here":
                self.text_imported_to_selected_task_event_publisher.publish(text=content)
            case _:
                raise ValueError(f"ImportTextDialog.mode should be new_root or import_here, value is {self.mode}")

        self.destroy()

    def _cancel(self):
        self.destroy()
