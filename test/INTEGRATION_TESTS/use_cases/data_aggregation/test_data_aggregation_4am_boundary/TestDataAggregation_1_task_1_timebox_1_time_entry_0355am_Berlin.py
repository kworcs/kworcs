import pytest
from test.scenario import Scenario
from kworcs.domain.Util.utc_datetime import utc_datetime


class TestDataAggregation_1_task_1_timebox_1_time_entry_0355am_Berlin:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .assert_time(utc_datetime(2026, 1, 1, 9, 0))
            .with_1_task().select_task("task 1")
            .clock_advance_hours(18).clock_advance_minutes(55)
            .assert_time(utc_datetime(2026, 1, 2, 3, 55)) # 2:55 UTC time in january is 3:55 Europe/Berlin time, and the 4am boundary split in applied in local time, not UTC
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            .complete_selected_task().assert_task_completed_at(1, 2026, 1, 2, 4, 5)
        )
        yield

    def test_day_boundary_time_entry_records_count(self):
        assert self.s.get_day_boundary_time_entry_record_count() == 2

    def test_day_boundary_timeboxes_records_count(self):
        assert self.s.get_day_boundary_timeboxes_record_count() == 2

    def test_dbtb1_duration_minutes_minus_absences(self): self.s.assert_dbtb_duration_seconds(1, 300)

    def test_dbtb1_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_seconds_with_absences(1, 300)

    def test_dbtb1_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_seconds(1, 0)

    def test_dbtb2_duration_minutes_minus_absences(self): self.s.assert_dbtb_duration_minutes(2, 5)

    def test_dbtb2_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(2, 5)

    def test_dbtb2_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_seconds(2, 0)
