import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

from kworcs.domain.events.ShowCompletedTasksChanged import ShowCompletedTasksChanged
from kworcs.ui.TasksTab.TasksTreePanel import TasksTreePanel
from kworcs.ui.TasksTab.ContextPanel.TaskContextPanel import TaskContextPanel
from kworcs.ui.lib.WidgetFactory import WidgetFactory


@dataclass
class PlanningTab(ttk.Frame):
    parent: ttk.Notebook
    widget_factory: WidgetFactory

    def __post_init__(self):
        super().__init__(self.parent)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.h_pane = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.h_pane.grid(row=0, column=0, sticky="nsew")
        ##########################
        # TREE AND CONTEXT PANELS
        ##########################
        self.tasks_panel = self.widget_factory.create(
            TasksTreePanel, self.h_pane
        )
        self.task_context_panel = self.widget_factory.create(
            TaskContextPanel, self.h_pane
        )
        self.h_pane.add(self.tasks_panel, weight=5)
        self.h_pane.add(self.task_context_panel, weight=1)

        self.tasks_panel.refresh()

    # Colour
    def apply_theme(self, theme_cols):
        self.tasks_panel.apply_theme(theme_cols)


    def handle_show_completed_tasks_changed(self, event : ShowCompletedTasksChanged):
        self.tasks_panel.set_show_completed_tasks(event.show)
        self.tasks_panel.refresh()
