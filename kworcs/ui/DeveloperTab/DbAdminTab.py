from tkinter import ttk, simpledialog
from tkinter import messagebox

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo


class DbAdminTab(ttk.Frame):
    def __init__(
            self,
            parent,
            app_state_repo: AppStateRepo,
            use_cases: UseCases,
            localizer: AppLocalizer,
            period_repo: PeriodRepo
    ):
        super().__init__(parent)
        self.app_state_repo = app_state_repo
        self.use_cases = use_cases
        self.localizer = localizer
        self.period_repo = period_repo
        self._create_widgets()
        self._layout_widgets()

    def _create_widgets(self):
        self.maintenance_frame = ttk.LabelFrame( self, text=self.localizer.t("tabs.admin.db_admin.maintenance") )
        self.btn_domain_reset = ttk.Button(
            self.maintenance_frame,
            text=self.localizer.t("tabs.admin.db_admin.btn_domain_reset"),
            command=self.on_domain_reset
        )
        self.btn_reset_temporal_normalisation = ttk.Button(
            self.maintenance_frame,
            text=self.localizer.t("tabs.admin.db_admin.btn_reset_temporal_normalisation"),
            command=self.on_reset_temporal_normalisation
        )
        self.btn_repair_database = ttk.Button(
            self.maintenance_frame,
            text=self.localizer.t("tabs.admin.db_admin.btn_repair_database"),
            command=self.on_repair_database
        )
        self.btn_patch_database = ttk.Button(
            self.maintenance_frame,
            text=self.localizer.t("tabs.admin.db_admin.btn_patch_database"),
            command=self.on_patch_database
        )
        self.btn_delete_marked_records = ttk.Button(
            self.maintenance_frame,
            text=self.localizer.t("tabs.admin.db_admin.btn_delete_marked_records"),
            command=self.on_delete_marked_records
        )
        self.btn_set_timezone_on_all_records = ttk.Button(
            self.maintenance_frame,
            text=self.localizer.t("tabs.admin.db_admin.btn_set_timezone_on_all_records"),
            command=self.on_set_timezone_on_all_records
        )
        self.app_testing = ttk.LabelFrame(self, text=self.localizer.t("tabs.admin.db_admin.app_testing"))
        self.btn_generate_exception = ttk.Button(
            self.app_testing,
            text=self.localizer.t("tabs.admin.db_admin.generate_exception"),
            command=self.on_generate_exception
        )

    def _layout_widgets(self):
        self.maintenance_frame.pack(fill="x", padx=10, pady=10)
        self.btn_domain_reset.pack(anchor="w", padx=5, pady=5)
        self.btn_reset_temporal_normalisation.pack( anchor="w", padx=5, pady=5 )
        self.btn_repair_database.pack(anchor="w", padx=5, pady=5)
        self.btn_patch_database.pack(anchor="w", padx=5, pady=5)
        self.btn_delete_marked_records.pack(anchor="w", padx=5, pady=5)
        self.btn_set_timezone_on_all_records.pack(anchor="w", padx=5, pady=5)
        self.app_testing.pack(fill="x", padx=10, pady=10)
        self.btn_generate_exception.pack(anchor="w", padx=5, pady=5)

    def on_generate_exception(self):
        self.use_cases.generate_exception()

    def on_domain_reset(self):
        if not messagebox.askyesno(
                self.localizer.t("common.confirm"),
                self.localizer.t("tabs.admin.db_admin.confirm_domain_reset_normalisation")
        ): return
        self.use_cases.domain_reset()
        self.use_cases.update_temporal_model()

    def on_reset_temporal_normalisation(self):
        if not messagebox.askyesno(
                self.localizer.t("common.confirm"),
                self.localizer.t("tabs.admin.db_admin.confirm_reset_temporal_normalisation")
        ): return
        self.use_cases.reset_temporal_normalisation_periods_and_metrics()
        self.use_cases.update_temporal_model()

    def on_repair_database(self):
        self.use_cases.repair_database()
        self.use_cases.update_temporal_model()

    def on_patch_database(self):
        self.use_cases.patch_database()
        self.use_cases.update_temporal_model()

    def on_delete_marked_records(self):
        self.use_cases.delete_marked_records()

    def on_set_timezone_on_all_records(self):
        id = simpledialog.askstring(
            self.localizer.t("tabs.tasks.display_panel.dialog.set_timezone.title"),
            self.localizer.t("tabs.tasks.display_panel.dialog.set_timezone.prompt"),
        )
        if not id: return
        int_id = int(id)
        self.use_cases.set_timezone_on_all_records(int_id)

