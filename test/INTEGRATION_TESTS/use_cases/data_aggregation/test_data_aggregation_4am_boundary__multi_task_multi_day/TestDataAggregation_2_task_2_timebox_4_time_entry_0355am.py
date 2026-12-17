import pytest

from test.scenario import Scenario
from kworcs.domain.Util.utc_datetime import utc_datetime

class TestDataAggregation_2_task_2_timebox_4_time_entry_0355am:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .clock_advance_hours(18).clock_advance_minutes(55)
            .assert_time(utc_datetime(2026, 1, 2, 3, 55))
            .assert_day_boundary_time_entry_record_count(0)
            .with_2_tasks().select_task("task 1")
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            # dbTE: 2:55-2:59:59, bdTE: 4:00-4:05 # special case: day boundary split
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            # dbTE: 3:15-3:25
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            # dbTE: 3:35-3:45
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            .complete_selected_task()
            # dbTE: 3:55-4:05
            .assert_task_completed_at(1, 2026, 1, 2, 5, 5)

            .select_task("task 2")
            .clock_advance_minutes(10)
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            # dbTE: 4:15-4:25
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            # dbTE: 4:35-4:45
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            # dbTE: 4:55-5:05
            .fsm_dispatch_absent().clock_advance_minutes(10)
            .fsm_dispatch_resume().clock_advance_minutes(10)
            .complete_selected_task()
            # dbTE: 5:15-5:25
            .assert_task_completed_at(2, 2026, 1, 2, 6, 25)
        )
        yield
    def test_day_boundary_time_entry_records_count(self):
        self.s.assert_day_boundary_time_entry_record_count(9)
    def test_day_boundary_timeboxes_records_count(self): 
        assert self.s.get_day_boundary_timeboxes_record_count() == 3
    def test_time_entry_1_timebox_id_1(self): 
        assert self.s.get_time_entry_timebox_id(1) == 1
    def test_time_entry_2_timebox_id_2(self): 
        assert self.s.get_time_entry_timebox_id(2) == 2
    def test_time_entry_3_timebox_id_2(self): 
        assert self.s.get_time_entry_timebox_id(3) == 2
    def test_time_entry_4_timebox_id_2(self): 
        assert self.s.get_time_entry_timebox_id(4) == 2
    def test_time_entry_5_timebox_id_2(self): 
        assert self.s.get_time_entry_timebox_id(5) == 2
    def test_time_entry_6_timebox_id_2(self): 
        assert self.s.get_time_entry_timebox_id(6) == 3
    def test_time_entry_7_timebox_id_2(self): 
        assert self.s.get_time_entry_timebox_id(7) == 3
    def test_time_entry_8_timebox_id_2(self): 
        assert self.s.get_time_entry_timebox_id(8) == 3
    def test_time_entry_9_timebox_id_2(self): 
        assert self.s.get_time_entry_timebox_id(9) == 3
    def test_get_timebox_id_task_id_1(self): 
        assert self.s.get_timebox_task_id(1) == 1
    def test_get_timebox_id_task_id_2(self): 
        assert self.s.get_timebox_task_id(2) == 1
    def test_get_timebox_id_task_id_3(self): 
        assert self.s.get_timebox_task_id(3) == 2
    def test_dbtb1_duration_minutes_minus_absences(self): self.s.assert_dbtb_duration_minutes(1, 5)
    def test_dbtb1_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(1, 5)
    def test_dbtb1_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_seconds(1, 0)
    def test_dbtb2_duration_minutes_minus_absences(self): self.s.assert_dbtb_duration_minutes(2, 35)
    def test_dbtb2_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(2, 65)
    def test_dbtb2_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_minutes(2, 30)
    def test_dbtb3_duration_minutes_minus_absences(self): self.s.assert_dbtb_duration_minutes(3, 40)
    def test_dbtb3_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(3, 70)
    def test_dbtb3_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_minutes(3, 30)
