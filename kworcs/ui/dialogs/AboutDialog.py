import tkinter as tk
from tkinter import ttk
import webbrowser

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.infrastructure.bootstrap.version import get_version


class AboutDialog(tk.Toplevel):
    def __init__(self, parent, localizer: AppLocalizer):
        super().__init__(parent)
        self.localizer = localizer

        # ------------------------------------------------------------------
        # Title
        # ------------------------------------------------------------------
        self.title(self.localizer.t("menu.help.about.title"))
        self.resizable(False, False)
        # Make modal
        self.transient(parent)
        self.grab_set()
        # Close on Escape
        self.bind("<Escape>", lambda e: self.destroy())

        frame = ttk.Frame(self, padding=20)
        frame.pack(fill="both", expand=True)

        # ------------------------------------------------------------------
        # App Name, description, copyright, license notice
        # ------------------------------------------------------------------
        ttk.Label(frame, text=self.localizer.t("menu.help.about.app_name"), font=("TkDefaultFont", 18, "bold") ).pack()
        ttk.Label(frame, text=self.localizer.t("menu.help.about.app_version", semver_version_string=get_version()), font=("TkDefaultFont", 11, "bold") ).pack(pady=(0, 15))
        ttk.Label(frame, text=self.localizer.t("menu.help.about.description_1"), font=("TkDefaultFont", 11) ).pack(pady=(0, 15))
        ttk.Label(frame, text=self.localizer.t("menu.help.about.description_2"), font=("TkDefaultFont", 10) ).pack(pady=(0, 15))
        self._link(frame, text=self.localizer.t("menu.help.about.license_notice"), url=self.localizer.t("menu.help.about.license_link"))

        # ------------------------------------------------------------------
        # Links
        # ------------------------------------------------------------------
        ttk.Label(frame, text=self.localizer.t("menu.help.about.links.heading"), font=("TkDefaultFont", 10, "bold") ).pack()
        self._link(frame, text=self.localizer.t("menu.help.about.links.github.text"), url=self.localizer.t("menu.help.about.links.github.url"))
        self._link(frame, text=self.localizer.t("menu.help.about.links.issues.text"), url=self.localizer.t("menu.help.about.links.issues.url"))
        self._link(frame, text=self.localizer.t("menu.help.about.links.wiki.text"), url=self.localizer.t("menu.help.about.links.wiki.url") )
        ttk.Separator(frame).pack(fill="x", pady=15)
        ttk.Button(frame, text="Close", command=self.destroy, width=12 ).pack()

        # Center on parent
        self.update_idletasks()

        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2

        self.geometry(f"+{x}+{y}")

        self.wait_window(self)

    def _link(self, parent, text, url):
        lbl = ttk.Label(
            parent,
            text=text,
            cursor="hand2",
            font=("TkDefaultFont", 9, "underline"),
        )
        lbl.pack(pady=2)
        lbl.bind("<Button-1>", lambda e: webbrowser.open(url))


# Example:
if __name__ == "__main__":
    root = tk.Tk()
    about_dialog = AboutDialog(root)
