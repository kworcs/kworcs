import pytest

from test.scenario import Scenario
from kworcs.domain.Util.utc_datetime import utc_datetime



class TestDataAggregation_1_task_1_timebox_2_time_entry_0345am:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .clock_advance_hours(18).clock_advance_minutes(45)
            .assert_time(utc_datetime(2026, 1, 2, 3, 45)) # Berlin is one hour later, in January
            .with_1_task().select_task("task 1")
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            .complete_selected_task().assert_task_completed_at(1, 2026, 1, 2, 4, 15)
        )
        yield

    def test_day_boundary_time_entry_records_count(self): 
        assert self.s.get_day_boundary_time_entry_record_count() == 2

    def test_day_boundary_timeboxes_records_count(self):
        assert self.s.get_day_boundary_timeboxes_record_count() == 2

    def test_dbtb1_duration_minutes(self): self.s.assert_dbtb_duration_minutes(1, 10)

    def test_dbtb1_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(1, 15)

    def test_dbtb1_absence_minutes(self): self.s.assert_dbtb_absence_duration_minutes(1, 5)

    def test_dbtb2_duration_minutes(self): self.s.assert_dbtb_duration_minutes(2, 10)

    def test_dbtb2_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(2, 15)

    def test_dbtb2_absence_minutes(self): self.s.assert_dbtb_absence_duration_minutes(2, 5)
