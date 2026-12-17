import pytest

from test.scenario import Scenario


class TestDataAggregation_1_task_1_timebox_1_time_entry_9am_and_timezone:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .with_1_task().select_task("task 1")
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            .complete_selected_task()
        )
        yield

    def test_task_completed_at(self): self.s.assert_task_completed_at(1, 2026, 1, 1, 9, 10)

    def test_time_entry_records_count(self):
        assert self.s.get_time_entry_record_count() == 1

    def test_timeboxes_records_count(self):
        assert self.s.get_timebox_record_count() == 1

    def test_day_boundary_time_entry_records_count(self):
        assert self.s.get_day_boundary_time_entry_record_count() == 1

    def test_day_boundary_timeboxes_records_count(self):
        assert self.s.get_day_boundary_timeboxes_record_count() == 1

    def test_dbtb_duration_minus_absences(self): self.s.assert_dbtb_duration_minutes(1, 10)

    def test_dbtb_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(1, 10)

    def test_dbtb_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_minutes(1, 0)
