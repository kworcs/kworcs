import pytest
from test.scenario import Scenario


class TestDataAggregation_1_task_2_timebox_4_time_entry_9am_over_two_days:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .with_1_task().select_task("task 1")
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            .fsm_dispatch_end_timebox()
            .clock_advance_hours(24).select_task("task 1")
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            .complete_selected_task()
        )
        yield

    def test_task_completed_at(self): 
        assert self.s.assert_task_completed_at(1, 2026, 1, 2, 10, 0)

    def test_day_boundary_time_entry_records_count(self):
        assert self.s.get_day_boundary_time_entry_record_count() == 4

    def test_day_boundary_timeboxes_records_count(self):
        assert self.s.get_day_boundary_timeboxes_record_count() == 2

    def test_dbtb1_duration_minutes_minus_absences(self): self.s.assert_dbtb_duration_minutes(1, 20)

    def test_dbtb1_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(1, 30)

    def test_dbtb1_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_minutes(1, 10)

    def test_dbtb2_duration_minutes_minus_absences(self): self.s.assert_dbtb_duration_minutes(2, 20)

    def test_dbtb2_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(2, 30)

    def test_dbtb2_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_minutes(2, 10)
