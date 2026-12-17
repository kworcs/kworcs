import pytest
from kworcs.domain.Util.utc_datetime import utc_datetime
from test.scenario import Scenario
from kworcs.domain.Util.ZonedTime import ZonedTime

class TestEndCurrentTimeboxAndStartSelectedTimebox:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks()
            .select_task("task 1a").fsm_dispatch_start_selected_task()
            .clock_advance_minutes(10)
            # ACT
            .select_task("task 1b").fsm_dispatch_end_current_timebox_and_start_selected()
        )
        yield

    def test_fsm_state(self):
        assert self.s.get_fsm_state() == "RUNNING"

    def test_active_task_id(self):
        assert self.s.get_active_task_id() == self.s.ctx.task_1b_id

    def test_active_task_name(self):
        assert self.s.get_active_task_name() == "task 1b"

    def test_selected_task_id(self):
        assert self.s.get_selected_task() == self.s.ctx.task_1b_id

    def test_selected_task_name(self):
        assert self.s.get_selected_task_name() == "task 1b"

    def test_selected_task_persisted(self):
        assert self.s.get_persisted_selected_task_id() == self.s.ctx.task_1b_id

    def test_get_persisted_obsidian_service_active(self):
        assert self.s.get_persisted_obsidian_service_active() is False

    def test_get_persisted_system_notification_service_active(self):
        assert self.s.get_persisted_system_notification_service_active() is False

    def test_get_persisted_absence_detection_service_active(self):
        assert self.s.get_persisted_absence_detection_service_active() is False

    def test_system_notification_service_called(self):
        assert self.s.get_system_notification_service_called() is False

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
