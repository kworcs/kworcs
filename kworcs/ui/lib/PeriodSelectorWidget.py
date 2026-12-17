import logging
from dataclasses import dataclass
from tkinter import ttk
import tkinter as tk

from kworcs.application.Events.DatePeriodsUpdated import DatePeriodsUpdated
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.stateful_services.PeriodManager import PeriodManager

from enum import Enum


class PeriodType(str, Enum):
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"

@dataclass
class PeriodSelection:
    period_type: PeriodType = PeriodType.MONTH
    period_id: int | None = None
    granularity: PeriodType = PeriodType.DAY

class PeriodSelectorWidget(ttk.Frame):
    GRANULARITIES = ["day", "week", "month", "quarter", "year"]
    def __init__(
        self, parent, localizer : AppLocalizer,
        date_manager: PeriodManager,
        period_types,
        on_change,
        no_granularity = None,
        no_legend = None
    ):
        super().__init__(parent)
        self.logger = logging.getLogger(__name__)
        self.PERIOD_TYPES = period_types
        self.parent_on_change_call_back = on_change
        self.localizer = localizer
        self.date_manager = date_manager
        self.no_granularity = no_granularity
        self.no_legend = no_legend
        self.selection = PeriodSelection()
        self.build_gui()

    def build_gui(self):
        self.pack( fill="x", padx=10, pady=10 )

        controls_frame = ttk.Frame(self)
        controls_frame.pack(fill="x", padx=10, pady=10)

        #
        # Range
        #

        self.range_label = ttk.Label(
            controls_frame,
            text=self.localizer.t("tabs.charts.bar_chart_tab.label_range")
        )
        self.range_label.pack(side="left")

        self.range_var_localised = tk.StringVar(value=self.localizer.to_localised_period("month"))
        self.range_combo = ttk.Combobox(
            controls_frame,
            textvariable=self.range_var_localised, state="readonly", width=10,
            values=[
                self.localizer.to_localised_period(p)
                for p in self.PERIOD_TYPES
            ]
        )

        self.range_combo.pack(side="left", padx=5)
        self.range_combo.bind("<<ComboboxSelected>>", self.range_combo_selected)

        #
        # Date
        #

        self.date_label = ttk.Label(
            controls_frame,
            text=self.localizer.t("tabs.charts.bar_chart_tab.label_date")
        )
        self.date_label.pack(side="left", padx=(20, 0))

        self.dates_var = tk.StringVar()

        self.dates_combo = ttk.Combobox(
            controls_frame,
            textvariable=self.dates_var, state="readonly", width=12
        )

        self.dates_combo.pack(side="left", padx=5)
        self.dates_combo.bind("<<ComboboxSelected>>", self.dates_combo_selected)

        #
        # Granularity
        #
        if self.no_granularity != True:
            self.granularity_label = ttk.Label(
                controls_frame,
                text=self.localizer.t("tabs.charts.bar_chart_tab.label_granularity")
            )
            self.granularity_label.pack(side="left", padx=(20, 0))

            self.granularity_var_localised = tk.StringVar(value=self.localizer.to_localised_period("day"))

            self.granularity_combo = ttk.Combobox(
                controls_frame,
                textvariable=self.granularity_var_localised, state="readonly", width=10,
                values = [
                    self.localizer.to_localised_period(p)
                    for p in self.GRANULARITIES
                ]
            )

            self.granularity_combo.pack(side="left", padx=5)
            self.granularity_combo.bind("<<ComboboxSelected>>", self.granularity_combo_selected)

        #
        # Refresh
        #
        self.refresh_button = ttk.Button(
            controls_frame,
            text=self.localizer.t("tabs.charts.pie_chart_tab.btn_refresh"),
            command=self.parent_on_change_call_back
        )
        self.refresh_button.pack(side="left", padx=10)


        #
        # Legend
        #
        self.legend_var = tk.BooleanVar(value=False)
        if self.no_legend != True:
            self.legend_checkbox = ttk.Checkbutton(
                controls_frame,
                text=self.localizer.t("tabs.charts.common.checkbox_legend"),
                variable=self.legend_var,
                command=self.parent_on_change_call_back,
            )
            self.legend_checkbox.pack(side="left", padx=(10, 0))

        self._widget_titles = {
            self.range_label: "tabs.charts.bar_chart_tab.label_range",
            self.date_label: "tabs.charts.bar_chart_tab.label_date",
            self.refresh_button: "tabs.charts.pie_chart_tab.btn_refresh",
        }
        if not self.no_legend:
            self._widget_titles[self.legend_checkbox] = "tabs.charts.common.checkbox_legend"
        if not self.no_granularity:
            self._widget_titles[self.granularity_label] = "tabs.charts.bar_chart_tab.label_granularity"


    def show_legend(self) -> bool: return self.legend_var.get()

    def refresh_range_combo(self):
        labels = [
            self.localizer.to_localised_period(p)
            for p in self.PERIOD_TYPES
        ]

        self.range_combo["values"] = labels

        selected_period_type_english = self.selection.period_type.value
        selected_period_type_local = self.localizer.to_localised_period(selected_period_type_english)

        self.range_var_localised.set(selected_period_type_local)


    def refresh_granularity_combo(self):
        if self.no_granularity != True:
            labels = [
                self.localizer.to_localised_period(p)
                for p in self.GRANULARITIES
            ]

            self.granularity_combo["values"] = labels

            selected_granularity_english = self.selection.granularity
            selected_granularity_local = self.localizer.to_localised_period(selected_granularity_english)

            self.granularity_var_localised.set(selected_granularity_local)

    def range_combo_selected(self, event):
        localised = self.range_var_localised.get()
        english = self.localizer.local_to_english_period(localised)
        self.selection.period_type = PeriodType(english)
        self.set_dates_combo_values()
        self.parent_on_change_call_back()

    def granularity_combo_selected(self, event):
        localised = self.granularity_var_localised.get()
        english = self.localizer.local_to_english_period(localised)
        self.selection.granularity = PeriodType(english)
        self.parent_on_change_call_back()

    def dates_combo_selected(self, event):
        label = self.dates_var.get()
        self.selection.period_id = self.period_lookup[label]
        self.parent_on_change_call_back()

    def refresh_language(self):
        for widget, key in self._widget_titles.items():
            widget.configure(text=self.localizer.t(key))

        self.refresh_range_combo()
        self.refresh_granularity_combo()

    def set_dates_combo_values(self):
        localised_period, english_period = self.get_range_localised_and_english()
        match english_period:
            case "day":
                periods = self.available_periods.days
            case "week":
                periods = self.available_periods.weeks
            case "month":
                periods = self.available_periods.months
            case "quarter":
                periods = self.available_periods.quarters
            case "year":
                periods = self.available_periods.years
            case _:
                periods = []

        self.period_lookup = {
            p.label: p.period_id
            for p in periods
        }

        labels = [
            p.label
            for p in periods
        ]

        self.dates_combo["values"] = labels

        if labels:
            self.dates_var.set(labels[-1])
            self.selection.period_id = self.period_lookup[labels[-1]]

    def handle_date_periods_updated(self, event: DatePeriodsUpdated):
        print("TasksPanel::handle_date_periods_updated")
        self.available_periods = self.date_manager.get_available_periods()
        self.set_dates_combo_values()
        self.refresh_range_combo()
        if self.no_granularity != True:
            self.refresh_granularity_combo()
        # fire event to parent widget, or call a method on self.parent
        self.parent_on_change_call_back()

    def get_selected_period_id(self):
        return self.selection.period_id

    def get_range_localised_and_english(self):
        english = self.selection.period_type.value
        localised = self.localizer.to_localised_period(english)
        return localised, english

    def get_granularity_localised_and_english(self):
        english = self.selection.granularity.value
        localised = self.localizer.to_localised_period(english)
        return localised, english

    def get_english_granularity_var(self):
        return self.selection.granularity
