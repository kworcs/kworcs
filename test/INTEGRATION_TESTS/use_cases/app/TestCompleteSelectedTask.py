import pytest
from test.scenario import Scenario
from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime


class TestCompleteSelectedTask:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_1_task()
            .select_task("task 1")
            .assert_selected_task(1)
            .assert_time(utc_datetime(2026, 1, 1, 9, 0))
            .assert_active_time_entry_record_id(None)
            .fsm_dispatch_start_selected_task()
            .assert_active_time_entry_record_id(1)
            .clock_advance_minutes(10)
            # ACT
            .complete_selected_task()
        )
        yield

    def test_active_time_entry_record_id(self): self.s.assert_active_time_entry_record_id(None)
    def test_selected_task_id(self): 
        assert self.s.get_selected_task() is None
    def test_active_time_entry_record_started_at(self): 
        assert self.s.get_time_entry_record_started_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 0)).epoch_ms
    def test_active_time_entry_record_ended_at(self): 
        assert self.s.get_time_entry_record_ended_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 10)).epoch_ms
    def test_task_created_at(self): self.s.assert_task_created_at(1, 2026, month=1, day=1, hour=9, minute=0)
    def test_task_completed_at(self): self.s.assert_task_completed_at(1, 2026, month=1, day=1, hour=9, minute=10)
    def test_time_entry_started_at(self): self.s.assert_time_entry_started_at(1, 2026, month=1, day=1, hour=9, minute=0)
    def test_time_entry_ended_at(self): self.s.assert_time_entry_ended_at(1, 2026, month=1, day=1, hour=9, minute=10)
    def test_time_entry_record_count(self): 
        assert self.s.get_time_entry_record_count() == 1
    def test_timebox_record_count(self): 
        assert self.s.get_timebox_record_count() == 1
    def test_active_timebox_record_id(self): 
        assert self.s.get_active_timebox_record_id() is None
    def test_active_time_entry_record_id(self): 
        assert self.s.get_active_time_entry_record_id() is None
    def test_time_entry_record_1_started_at(self): 
        assert self.s.get_time_entry_record_started_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 0)).epoch_ms
    def test_time_entry_record_1_ended_at(self): 
        assert self.s.get_time_entry_record_ended_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 10)).epoch_ms
    def test_timebox_record_1_started_at(self): 
        assert self.s.get_timebox_record_started_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 0)).epoch_ms
    def test_timebox_record_1_ended_at(self): 
        assert self.s.get_timebox_record_ended_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 10)).epoch_ms


