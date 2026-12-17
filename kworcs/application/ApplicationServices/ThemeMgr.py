
import ttkbootstrap as tb
from dataclasses import dataclass

from kworcs.application.dto.ChartThemeColours import ChartThemeColours
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass
class ThemeMgr:
    app_state_repo: AppStateRepo
    app_config: AppConfig

    #style = None

    def __post_init__(self):
        self.THEME_LABELS = {
            "nord-light": "Nord Light",
            "nord-dark": "Nord Dark",
            "solarized-light": "Solarized Light",
            "solarized-dark": "Solarized Dark",
            "catppuccin-light": "Catppuccin Light",
            "catppuccin-dark": "Catppuccin Dark",
            "gruvbox-light": "Gruvbox Light",
            "gruvbox-dark": "Gruvbox Dark",
            "dracula-light": "Dracula Light",
            "dracula-dark": "Dracula Dark",
            "tokyo-night-light": "Tokyo Night Light",
            "tokyo-night-dark": "Tokyo Night Dark",
            "one-light": "One Light",
            "one-dark": "One Dark",
            "everforest-light": "Everforest Light",
            "everforest-dark": "Everforest Dark",
            "vapor-light": "Vapor Light",
            "vapor-dark": "Vapor Dark",
            "minty-light": "Minty Light",
            "minty-dark": "Minty Dark",
            "pulse-light": "Pulse Light",
            "pulse-dark": "Pulse Dark",
            "united-light": "United Light",
            "united-dark": "United Dark",
            "sandstone-light": "Sandstone Light",
            "sandstone-dark": "Sandstone Dark",
        }

    def initialise(self):
        theme_name = self.app_state_repo.get_ui_theme()
        self.style = tb.Style(theme=theme_name)
        self.configure_ui_style()

    def set_theme(self, theme_name: str):
        self.style.theme_use(theme_name)
        self.configure_ui_style()

    def get_theme(self):
        return self.style.theme

    def get_frame_and_label_colours(self):
        background = self.style.lookup("TFrame", "background")
        foreground = self.style.lookup("TLabel", "foreground")
        return background, foreground

    def get_theme_menu_colours(self, theme_name: str) -> tuple[str, str]:
        theme = self.style._theme_definitions[theme_name]
        colors = theme.colors
        return (colors.bg, colors.fg)

    def get_theme_names(self) -> list[str]:
        return sorted(
            self.style.theme_names(),
            key=lambda name: (
                0 if name.endswith("-dark") else 1,
                name,
            ),
        )

    def get_chart_theme(self) -> ChartThemeColours: #, style: ttk.Style
        return ChartThemeColours(
            background=self.style.lookup("TFrame", "background"),
            foreground=self.style.lookup("TLabel", "foreground"),
        )

    def configure_ui_style(self):
        self.style.configure(
            "TNotebook.Tab",
            padding=[12, 6],
        )

        self.style.configure(
            "TButton",
            padding=[10, 6],
        )

        self.style.configure(
            "Treeview",
            rowheight=24,
        )

        self.style.configure(
            "Content.TFrame",
            background=self.style.lookup(
                "TFrame",
                "background",
            ),
        )

        # Tasks Tree

        self.style.layout(
            "Kworcs.TasksTreeview",
            self.style.layout("Treeview"),
        )

        self.style.configure(
            "Kworcs.TasksTreeview",
            background=self.style.lookup(
                "Treeview",
                "background",
            ),
            foreground=self.style.lookup(
                "Treeview",
                "foreground",
            ),
            fieldbackground=self.style.lookup(
                "Treeview",
                "fieldbackground",
            ),
            selectbackground=self.style.lookup(
                "Treeview",
                "selectbackground",
            ),
            selectforeground=self.style.lookup(
                "Treeview",
                "selectforeground",
            ),
            borderwidth=0,
            relief="flat",
        )

        rowheight = self.app_config.task_tree_row_height
        indent = self.app_config.task_tree_indent

        self.style.configure(
            "Kworcs.TasksTreeview",
            rowheight=rowheight,
            indent=indent
        )

        self.style.map(
            "Kworcs.TasksTreeview",
            background=self.style.map("Treeview", "background"),
            foreground=self.style.map("Treeview", "foreground"),
        )

        tree_maps = {}

        for option in ("background", "foreground", "fieldbackground"):
            tree_maps[option] = self.style.map("Treeview", option)

        self.style.map("Kworcs.TasksTreeview", **tree_maps)

        # # For knowledgebase documents tab
        # self.style.layout(
        #     "Kworcs.DocumentsTreeview",
        #     self.style.layout("Treeview")
        # )
        #
        # self.style.configure(
        #     "Kworcs.DocumentsTreeview",
        #     background=self.style.lookup("Treeview", "background"),
        #     foreground=self.style.lookup("Treeview", "foreground"),
        #     fieldbackground=self.style.lookup("Treeview", "fieldbackground"),
        #     borderwidth=0,
        #     relief="flat"
        # )
        #
        # self.style.map(
        #     "Kworcs.DocumentsTreeview",
        #     background=self.style.map("Treeview", "background"),
        #     foreground=self.style.map("Treeview", "foreground")
        # )
        #
        # # print(self.style.layout("Treeview"))
        # # print(self.style.element_options("Treeview.border"))
        #
        # self.style.layout(
        #     "Kworcs.DocumentsTreeview",
        #     [
        #         ("Treeview.padding", {
        #             "sticky": "nswe",
        #             "children": [
        #                 ("Treeview.treearea", {
        #                     "sticky": "nswe"
        #                 })
        #             ]
        #         })
        #     ]
        # )

        # Knowledgebase Documents Treeview

        self.style.layout(
            "Kworcs.DocumentsTreeview",
            [
                ("Treeview.padding", {
                    "sticky": "nswe",
                    "children": [
                        ("Treeview.treearea", {
                            "sticky": "nswe"
                        })
                    ]
                })
            ]
        )

        self.style.configure(
            "Kworcs.DocumentsTreeview",
            background=self.style.lookup("Treeview", "background"),
            foreground=self.style.lookup("Treeview", "foreground"),
            fieldbackground=self.style.lookup("Treeview", "fieldbackground"),
            borderwidth=0,
            relief="flat"
        )

        self.style.map(
            "Kworcs.DocumentsTreeview",
            background=self.style.map("Treeview", "background"),
            foreground=self.style.map("Treeview", "foreground")
        )

        print(self.style.layout("Kworcs.DocumentsTreeview"))