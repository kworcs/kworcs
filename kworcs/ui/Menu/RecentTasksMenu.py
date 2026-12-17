from dataclasses import dataclass
from functools import partial
import tkinter as tk

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.interface_adapters.interface_adapters import TASK_CTL__RecentTasksMenu__StartTask_04

@dataclass
class RecentTasksMenu:
    parent: tk.Menu
    app_localizer: AppLocalizer
    app_query : AppQuery
    app_config: AppConfig
    ctl_task_recent_tasks_menu__start_task: TASK_CTL__RecentTasksMenu__StartTask_04

    def __post_init__(self):
        self.menu = tk.Menu(self.parent, tearoff=False)
        self.parent.add_cascade(
            label=self.app_localizer.t("menu.recent.title"),
            menu=self.menu,
        )

    def refresh(self) -> None:
        self.menu.delete(0, tk.END)
        count = self.app_config.number_of_recently_used_items
        items = self.app_query.get_recently_used_items(count)
        for item in items:
            self.menu.add_command(
                label=(str(
                    self.app_query.get_projection_nodepath(item.domain_id, join_str=' / ') / item.name
                )),
                command=partial(
                    self.ctl_task_recent_tasks_menu__start_task.controller,
                    item.domain_id,
                    item.task_id,
                ),
            )
