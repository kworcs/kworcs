import pytest
from test.scenario import Scenario
from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime


class TestDataAggregation_1_task_1_timebox_1_time_entry_9am:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .with_6_tasks()
            .select_task("task 1a").fsm_dispatch_start_selected_task().clock_advance_seconds(1).complete_selected_task()
            .assert_day_boundary_time_entry_record_count(1)
            .select_task("task 1b").fsm_dispatch_start_selected_task().clock_advance_seconds(2).complete_selected_task()
            .assert_day_boundary_time_entry_record_count(2)
            .select_task("task 1c").fsm_dispatch_start_selected_task().clock_advance_seconds(3).complete_selected_task()
            .assert_day_boundary_time_entry_record_count(3)
            .select_task("task 2a").fsm_dispatch_start_selected_task().clock_advance_seconds(4).complete_selected_task()
            .assert_day_boundary_time_entry_record_count(4)
            .select_task("task 2b").fsm_dispatch_start_selected_task().clock_advance_seconds(5).complete_selected_task()
            .assert_day_boundary_time_entry_record_count(5)
            .select_task("task 2c").fsm_dispatch_start_selected_task().clock_advance_seconds(6).complete_selected_task()
        )
        yield

    def test_day_boundary_time_entry_records_count(self):
        self.s.assert_day_boundary_time_entry_record_count(6)
        #assert self.s.get_day_boundary_time_entry_record_count() == 6

    def test_day_boundary_timeboxes_records_count(self):
        assert self.s.get_day_boundary_timeboxes_record_count() == 6

    def test_dbtb_duration_minus_absences1(self): self.s.assert_dbtb_duration_seconds(1, 1)

    def test_dbtb_duration_minus_absences2(self): self.s.assert_dbtb_duration_seconds(2, 2)

    def test_dbtb_duration_minus_absences3(self): self.s.assert_dbtb_duration_seconds(3, 3)

    def test_dbtb_duration_minus_absences4(self): self.s.assert_dbtb_duration_seconds(4, 4)

    def test_dbtb_duration_minus_absences5(self): self.s.assert_dbtb_duration_seconds(5, 5)

    def test_dbtb_duration_minus_absences6(self): self.s.assert_dbtb_duration_seconds(6, 6)

    def test_daily_task_vector(self):
        self.s.assert_daily_task_vector(utc_datetime(2026,1,1), [1000,2000,3000,4000,5000,6000])

    def test_task_duration_distribution__datetime_utc(self):
        dt = utc_datetime(2026, 1, 1, hour=9)
        ut : ZonedTime = ZonedTime(dt)
        result = self.s.get_task_duration_distribution("day", ut.datetime)
        assert len(result) == 6, f"expected: len(result) == 6, actual: {len(result)}"
