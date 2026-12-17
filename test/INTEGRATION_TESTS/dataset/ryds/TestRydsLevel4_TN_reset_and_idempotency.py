import pytest
from test.scenario import Scenario

# Ryds is Reference Year Dataset
class TestRydsLevel4_TN_reset_and_idempotency:
    DETAIL_LEVEL = 4

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .with_domain_1_hours_5_tasks()
            .iterate_one_year_of_periods_unit_hours(request.cls.DETAIL_LEVEL)
        )
        yield

    @pytest.mark.parametrize(
        "level, task_name, expected",
        [
            (1,  "task_1_years_id",    1),
            (2,  "task_2_quarters_id", 4),
            (3,  "task_3_months_id",   12),
            (4,  "task_4_weeks_id",    53),
            (5,  "task_5_days_id",     365),
        ],
    )
    def test_timebox_count(self, level, task_name, expected):
        if level > self.DETAIL_LEVEL:
            pytest.skip(f"Detail level {level} disabled")

        self.s.assert_task_timeboxes_count(
            getattr(self.s.ctx, task_name),
            expected,
        )

    # assert each of the component of the totals. Count WHERE "period_type" and "task_id"
    @pytest.mark.parametrize(
        "level, task_name, period_type, total_expected",
        [
            (1, "task_1_years_id", "year", 1),
            (1, "task_1_years_id", "quarter", 1),
            (1, "task_1_years_id", "month", 1),
            (1, "task_1_years_id", "week", 1),
            (1, "task_1_years_id", "day", 1),

            (2, "task_2_quarters_id", "year", 1),
            (2, "task_2_quarters_id", "quarter", 4),
            (2, "task_2_quarters_id", "month", 4),
            (2, "task_2_quarters_id", "week", 4),
            (2, "task_2_quarters_id", "day", 4),

            (3, "task_3_months_id", "year", 1),
            (3, "task_3_months_id", "quarter", 4),
            (3, "task_3_months_id", "month", 12),
            (3, "task_3_months_id", "week", 12),
            (3, "task_3_months_id", "day", 12),

            (4, "task_4_weeks_id", "year", 1),
            (4, "task_4_weeks_id", "quarter", 4),
            (4, "task_4_weeks_id", "month", 12),
            (4, "task_4_weeks_id", "week", 53),
            (4, "task_4_weeks_id", "day", 53),

            (5, "task_5_days_id", "year", 1),
            (5, "task_5_days_id", "quarter", 4),
            (5, "task_5_days_id", "month", 12),
            (5, "task_5_days_id", "week", 53),
            (5, "task_5_days_id", "day", 365),
        ],
    )
    def test_metrics_count_task_1_years_component_year(self, level, task_name, period_type, total_expected):
        if level > self.DETAIL_LEVEL: pytest.skip(f"Detail level {level} disabled")

        id = getattr(self.s.ctx, task_name)
        self.s.assert_metrics_records_count_where_id_and_period_type(
            id,
            period_type=period_type,
            expected_count=total_expected
        )

    def test_metrics_count_task_1_years(self):
        level = 1
        if self.DETAIL_LEVEL < level: pytest.skip(f"Detail level {level} disabled")

        total_expected = (
                1  # year
                +1  # quarters
                +1  # months
                +1  # weeks
                +1  # days
        )
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_1_years_id, total_expected)

    def test_metrics_count_task_2_quarters(self):
        level = 2
        if self.DETAIL_LEVEL < level: pytest.skip(f"Detail level {level} disabled")

        total_expected = (
            1   #year
            +4  #quarters
            +4  #months
            +4  #weeks
            +4  #days
                  )
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_2_quarters_id, total_expected)

    def test_metrics_count_task_3_months(self):
        level = 3
        if self.DETAIL_LEVEL < level: pytest.skip(f"Detail level {level} disabled")

        total_expected = (
            1   #year
            +4  #quarters
            +12  #months
            +12  #weeks
            +12  #days
                  )
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_3_months_id, total_expected)

    def test_metrics_count_task_4_weeks(self):
        level = 4
        if self.DETAIL_LEVEL < level: pytest.skip(f"Detail level {level} disabled")

        total_expected = (
            1   #year
            +4  #quarters
            +12  #months
            +53  #weeks
            +53  #days
                  )
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_4_weeks_id, total_expected)

    def test_metrics_count_task_5_days(self):
        level = 5
        if self.DETAIL_LEVEL < level: pytest.skip(f"Detail level {level} disabled")

        total_expected = (
            1   #year
            +4  #quarters
            +12  #months
            +53  #weeks
            +365  #days
                  )
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_5_days_id, total_expected)

    def test_tn_reset(self):
        self.s.reset_temporal_normalisation_periods_and_metrics()
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_1_years_id, 0)
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_2_quarters_id, 0)
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_3_months_id, 0)
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_4_weeks_id, 0)
        self.s.assert_metrics_records_count_where_id(self.s.ctx.task_5_days_id, 0)

        # assert that app_settings.checkpoint is zero
        assert self.s.app_query.app_state_repo.get_checkpoint_temporal_normalisation_processed() == 0

        # perform TN, then verify
        self.s.update_temporal_model()
        self.test_metrics_count_task_1_years()
        self.test_metrics_count_task_2_quarters()
        self.test_metrics_count_task_3_months()
        self.test_metrics_count_task_4_weeks()
        self.test_metrics_count_task_5_days()

    def test_tn_idempotent(self):
        self.s.reset_temporal_normalisation_periods_and_metrics()
        self.s.update_temporal_model()
        self.test_metrics_count_task_1_years()
        self.test_metrics_count_task_2_quarters()
        self.test_metrics_count_task_3_months()
        self.test_metrics_count_task_4_weeks()
        self.test_metrics_count_task_5_days()
        self.s.update_temporal_model()
        self.test_metrics_count_task_1_years()
        self.test_metrics_count_task_2_quarters()
        self.test_metrics_count_task_3_months()
        self.test_metrics_count_task_4_weeks()
        self.test_metrics_count_task_5_days()

