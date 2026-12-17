from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime
import pytest
from test.scenario import Scenario


class TestStartSelectedTimeboxFromRunning:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks()
            .assert_timebox_record_count(0)
            .select_task("task 1a")
            .assert_fsm_state("IDLE")
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            .assert_timebox_record_count(1)
            .assert_fsm_state("RUNNING")
            .select_task("task 1b")
            # ACT
            .fsm_dispatch_start_selected_task()
        )
        yield

    def test_timebox_record_count(self): 
        assert self.s.get_timebox_record_count() == 2

    def test_fsm_state(self):
        assert self.s.get_fsm_state() == "RUNNING"

    def test_obsidian_opened(self):
        assert self.s.get_obsidian_service_called() is True

    def test_time_entry_record_count(self):
        assert self.s.get_time_entry_record_count() == 2

    def test_active_timebox_record_id_is_2(self):
        assert self.s.get_active_timebox_record_id() == 2

    def test_active_time_entry_record_id_is_2(self):
        assert self.s.get_active_time_entry_record_id() == 2

    def test_time_entry_record_1_started_at(self):
        assert self.s.get_time_entry_record_started_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 0)).epoch_ms

    def test_time_entry_record_1_ended_at(self):
        assert self.s.get_time_entry_record_ended_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 10)).epoch_ms

    def test_timebox_record_1_started_at(self):
        assert self.s.get_timebox_record_started_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 0)).epoch_ms

    def test_timebox_record_1_ended_at(self):
        assert self.s.get_timebox_record_ended_at(1) == ZonedTime(utc_datetime(2026, 1, 1, 9, 10)).epoch_ms

    def test_time_entry_record_2_started_at(self):
        assert self.s.get_time_entry_record_started_at(2) == ZonedTime(utc_datetime(2026, 1, 1, 9, 10)).epoch_ms

    def test_time_entry_record_2_ended_at(self):
        assert self.s.get_time_entry_record_ended_at(2) is None

    def test_timebox_record_2_started_at(self):
        assert self.s.get_timebox_record_started_at(2) == ZonedTime(utc_datetime(2026, 1, 1, 9, 10)).epoch_ms

    def test_timebox_record_2_ended_at(self):
        assert self.s.get_timebox_record_ended_at(2) is None