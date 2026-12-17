import logging
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.application.Events.publishers.DomainSelectionChangedPublisher import DomainSelectionChangedPublisher
from kworcs.application.Events.DomainSelectionChanged import DomainSelectionChanged
from kworcs.application.Events.TaskSelectionChanged import TaskSelectionChanged
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.entities.Timer import Timer
from kworcs.application.Events.FSMStateChanged import FSMStateChanged
from kworcs.domain.fsm.TaskManagerFSMDispatcher import TaskManagerFSMDispatcher
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


class StatusPanel(ttk.Frame):
    def __init__(
        self,
        parent : ttk.Frame,
        app_query: AppQuery,
        use_cases: UseCases,
        localizer: AppLocalizer,
        fsm_dispatcher: TaskManagerFSMDispatcher,
        app_state : AppStateRepo,
        projection_selection_changed_publisher: DomainSelectionChangedPublisher,
        task_selection_changed_publisher: TaskSelectionChangedPublisher,
    ):
        super().__init__(parent)
        self.logger = logging.getLogger(__name__)
        self.app_query = app_query
        self.use_cases = use_cases
        self.localizer = localizer
        self.fsm_dispatcher = fsm_dispatcher
        self.app_state = app_state
        self.projection_selection_changed_publisher = projection_selection_changed_publisher
        self.task_selection_changed_publisher = task_selection_changed_publisher

        self.active_task_var = None
        self.next_task_var = None

        self._timer_job = None

        self.create_widgets()

        self._widget_titles = {
            self.lbl_current_state: "tabs.tasks.tasks_control_panel.lbl_current_state",
            self.lbl_active_task: "tabs.tasks.tasks_control_panel.lbl_active_task",
            self.lbl_selected: "tabs.tasks.tasks_control_panel.lbl_selected"
        }
        self.timebox_timer = Timer(self, self.timebox_timer_label)

    # def on_timebox_expired(self):
    #     self.use_cases.dispatch_timebox_expired_notification()

    def create_widgets(self):

        # Status bar
        status_bar = ttk.Frame(self, style="StatusBar.TFrame")
        status_bar.pack(fill="x", padx=5, pady=5)

        status_bar.grid_columnconfigure(2, weight=1)

        # ------------------------------------------------------------------
        # Active task
        # ------------------------------------------------------------------

        self.lbl_active_task = ttk.Label(
            status_bar,
            text=self.localizer.t("tabs.tasks.tasks_control_panel.lbl_active_task")
        )
        self.lbl_active_task.grid(row=0, column=1, sticky="w")
        self.active_task_var = tk.StringVar(value="-")
        self.active_task_value = ttk.Label(status_bar, textvariable=self.active_task_var, font=("Arial", 10))
        self.active_task_value.grid(row=0, column=2, sticky="ew", padx=5)

        # Active task actions menu
        self.active_task_burger_menu_button = ttk.Menubutton(status_bar, text="☰", direction=["above"])
        self.active_task_burger_menu_button.grid(row=0, column=0, sticky="w", padx=(5, 5))
        self.active_task_menu = tk.Menu(self.active_task_burger_menu_button, tearoff=False)
        self.active_task_menu.add_command(
            label=self.localizer.t("tabs.tasks.tasks_control_panel.btn_end_timebox"),
            command=self.on_end_task_timebox_button_clicked
        )
        self.active_task_menu.add_command(
            label=self.localizer.t("tabs.tasks.tasks_control_panel.btn_complete_current_task"),
            command=self.on_complete_active_task_button_clicked
        )
        self.active_task_menu.add_command(
            label=self.localizer.t("tabs.tasks.tasks_control_panel.btn_select_active"),
            command=self.on_select_active_task_button_clicked
        )
        self.active_task_burger_menu_button["menu"] = self.active_task_menu

        # ------------------------------------------------------------------
        # Selected task
        # ------------------------------------------------------------------

        self.lbl_selected = ttk.Label(
            status_bar,
            text=self.localizer.t("tabs.tasks.tasks_control_panel.lbl_selected")
        )
        self.lbl_selected.grid(row=1, column=1, sticky="w")
        self.selected_var = tk.StringVar(value="-")
        self.selected_value = ttk.Label(status_bar, textvariable=self.selected_var, font=("Arial", 10))
        self.selected_value.grid(row=1, column=2, sticky="ew", padx=5)

        # Selected task actions menu
        self.selected_task_menu_button = ttk.Menubutton(status_bar, text="☰", direction=["above"])
        self.selected_task_menu_button.grid(row=1, column=0, sticky="w", padx=(5, 5))
        self.selected_task_menu = tk.Menu(self.selected_task_menu_button, tearoff=False)
        self.selected_task_menu.add_command(
            label=self.localizer.t("tabs.tasks.tasks_control_panel.btn_start_selected"),
            command=self.on_start_selected_button_clicked
        )
        self.selected_task_menu.add_command(
            label=self.localizer.t("tabs.tasks.tasks_control_panel.btn_complete_selected_task"),
            command=self.on_complete_selected_task_button_clicked
        )
        self.selected_task_menu_button["menu"] = self.selected_task_menu

        # # ------------------------------------------------------------------
        # # Selected Domain
        # # ------------------------------------------------------------------
        #
        # self.lbl_selected_domain = ttk.Label(
        #     status_bar,
        #     text=self.localizer.t("tabs.tasks.tasks_control_panel.lbl_domain")
        # )
        # self.lbl_selected_domain.grid(row=2, column=1, sticky="w")
        # self.selected_domin_var = tk.StringVar(value="-")
        # self.selected_domain_value = ttk.Label(status_bar, textvariable=self.selected_domin_var, font=("Arial", 10))
        # self.selected_domain_value.grid(row=2, column=2, sticky="ew", padx=5)
        #
        # # domain selection menu
        # self.selected_domain_menu_button = ttk.Menubutton(status_bar, text="☰", direction=["above"])
        # # self.selected_domain_menu_button = tk.Menubutton(
        # #     status_bar,
        # #     text="☰",
        # #     direction="above",
        # # )
        # self.selected_domain_menu_button.grid(row=2, column=0, sticky="w", padx=(5, 5))
        # self.selected_domain_menu = tk.Menu(self.selected_domain_menu_button, tearoff=False)
        # self._add_domain_menu(self.selected_domain_menu)
        # self.selected_domain_menu_button["menu"] = self.selected_domain_menu


        # FSM STATE and Timer

        # Right-hand timer/state panel.
        fsm_timer_frame = ttk.Frame(status_bar)
        fsm_timer_frame.grid(row=0, column=3, rowspan=2, sticky="ns", padx=(10, 5))
        fsm_timer_frame.grid_columnconfigure(0, weight=1)

        # label on top
        self.timebox_timer_label = ttk.Label(fsm_timer_frame, text="00:00", font=("Arial", 24))
        self.timebox_timer_label.grid(row=0, column=0, sticky="e")

        # Current state underneath
        state_frame = ttk.Frame(fsm_timer_frame)
        state_frame.grid(row=1, column=0, sticky="e")
        self.state_var = tk.StringVar()
        self.lbl_current_state = ttk.Label(
            state_frame,
            text=self.localizer.t("tabs.tasks.tasks_control_panel.lbl_current_state")
        )
        self.lbl_current_state.pack(side="left")
        self.label_state = ttk.Label(state_frame, textvariable=self.state_var, font=("Arial", 10, "bold"))
        self.label_state.pack(side="left", padx=(5, 0))


    def refresh_language(self):
        for widget, key in self._widget_titles.items():
            widget.configure(text=self.localizer.t(key))
        self.set_state_var(self.app_query.get_fsm_state())

    def on_absence_detection_event(self, event_name, data):
        self.logger.info(event_name)
        self.logger.info(data)
        match data["trigger"]:
            case "absent":
                self.timebox_timer.pause()
            case "present":
                self.timebox_timer.resume()

    def on_start_selected_button_clicked(self):
        domain_id = self.app_query.get_persisted_selected_domain_id()
        if not domain_id or not self.app_query.get_selected_task(domain_id):
            messagebox.showerror(
                self.localizer.t("tabs.tasks.tasks_control_panel.dialog.start_selected_button_clicked.title"),
                self.localizer.t("tabs.tasks.tasks_control_panel.dialog.start_selected_button_clicked.msg")
            )
            return
        self.fsm_dispatcher.start_selected_timebox()

    def on_end_task_timebox_button_clicked(self):
        self.fsm_dispatcher.end_timebox()

    def on_select_active_task_button_clicked(self):
        active_task_id = self.app_query.get_active_task()
        if active_task_id is None: return
        active_task_name = self.app_query.get_selected_task_name(active_task_id)
        projection_id = self.app_query.get_task_domain_id(active_task_id)
        if projection_id is None: return
        projection_name = self.app_query.get_domain_name(projection_id)
        self.use_cases.set_selected_domain(projection_id)
        self.use_cases.set_selected_task(active_task_id, projection_id)

    def on_complete_active_task_button_clicked(self):
        active_task_id = self.app_query.get_active_task()
        active_task_name = self.app_query.get_task_name(active_task_id)
        if not messagebox.askyesno(
                self.localizer.t("tabs.tasks.tasks_control_panel.dialog.complete_active_task.title"),
                self.localizer.t("tabs.tasks.tasks_control_panel.dialog.complete_active_task.msg", active_task_name=active_task_name, active_task_id=active_task_id),
        ): return
        self.fsm_dispatcher.complete_current_task()

    def on_complete_selected_task_button_clicked(self):
        projection_id = self.app_state.get_selected_domain_id()
        selected_task_id = self.app_query.get_selected_task(projection_id)
        if selected_task_id is None:
            messagebox.showerror("No selected task", "No selected task")
            return
        selected_task_name = self.app_query.get_task_name(selected_task_id)
        if not messagebox.askyesno(
                self.localizer.t("tabs.tasks.tasks_control_panel.dialog.complete_selected_task.title"),
                self.localizer.t("tabs.tasks.tasks_control_panel.dialog.complete_selected_task.msg", selected_task_name=selected_task_name, selected_task_id=selected_task_id)
        ): return
        active_task_id = self.app_query.get_active_task()
        if active_task_id == selected_task_id:
            self.fsm_dispatcher.complete_current_task()
        else:
            self.use_cases.complete_selected_task()

    def get_task_time_string(self, task_id):
        task_seconds = self.app_query.get_task_length_seconds_from_id(task_id)
        task_minutes = task_seconds // 60
        task_hours = task_minutes // 60
        task_days = task_hours // 24
        seconds = task_seconds % 60
        minutes = task_minutes % 60
        hours = task_hours % 24
        days = task_days
        timer_string = ""
        if days > 0:
            timer_string += f"{days} d, "
        if hours > 0:
            timer_string += f"{hours} h, "
        timer_string += f"{minutes} m"
        return timer_string

    def set_state_var(self, to_state):
        match to_state:
            case "RUNNING":
                self.state_var.set(self.localizer.t("fsm_states.running").upper())
            case "ABSENT":
                self.state_var.set(self.localizer.t("fsm_states.absent").upper())
            case "IDLE":
                self.state_var.set(self.localizer.t("fsm_states.idle").upper())

    def handle_fsm_state_changed(self, event : FSMStateChanged):
        self.set_state_var(event.to_state)

        match event.from_state:
            case "IDLE":
                match event.to_state:
                    case "RUNNING":
                        self.timebox_timer.start(self.app_query.get_current_timebox_length_seconds())
                        timer_string = self.get_task_time_string(event.task_id)
                        self.active_task_var.set(f"{event.projection_task_path} ({timer_string})")
            case "ABSENT":
                match event.to_state:
                    case "RUNNING":
                        self.timebox_timer.resume()
            case "RUNNING":
                match event.to_state:
                    case "ABSENT":
                        self.timebox_timer.pause()
                    case "IDLE":
                        self.timebox_timer.stop()
                        self.active_task_var.set(f"{None} ({None})")
                    case "RUNNING": # this happens when on_end_current_and_start_selected_timebox is triggered
                        self.timebox_timer.start(self.app_query.get_current_timebox_length_seconds())
                        timer_string = self.get_task_time_string(event.task_id)
                        self.active_task_var.set(f"{event.projection_task_path} ({timer_string})")
            case _: pass

    def handle_task_selection_changed(self, event : TaskSelectionChanged):
        print("StatusPanel::handle_task_selection_changed")
        if event.task_id is None: return
        #domain_id = self.app_query.get_task_domain_id(event.task_id)
        fully_qualified_nodepath = self.app_query.get_fully_qualified_nodepath(event.domain_id, event.task_id, join_str = " / ")
        self.selected_var.set(fully_qualified_nodepath)

    def handle_domain_selection_changed(self, event : DomainSelectionChanged):
        print("StatusPanel::handle_domain_selection_changed")
        if event.domain_id is None: return
        projection_nodepath = self.app_query.get_projection_nodepath(event.domain_id, join_str =" / ")
        self.selected_var.set(projection_nodepath)

    # def on_explore_vault_dir_button_clicked(self):
    #     pass