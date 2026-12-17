import pytest

from test.scenario import Scenario
from kworcs.domain.Util.utc_datetime import utc_datetime


class TestDataBasics:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .assert_time(utc_datetime(2026, 1, 1, 9, 0))
            .with_1_task().assert_task_count(1).select_task("task 1")
            .fsm_dispatch_start_selected_task().clock_advance_minutes(10)
            .complete_selected_task()
        )
        yield

    def test_task_id(self):
        assert self.s.assert_task_id("task 1", 1)

    def test_task_count(self):
        assert self.s.assert_task_count(1)

    def test_task_created_at(self):
        assert self.s.assert_task_created_at(1, 2026, month=1, day=1, hour=9, minute=0)

    def test_task_completed_at(self):
        assert self.s.assert_task_completed_at(1, 2026, month=1, day=1, hour=9, minute=10)

    def test_time_entry_started_at(self):
        assert self.s.assert_time_entry_started_at(1, 2026, month=1, day=1, hour=9, minute=0)

    def test_time_entry_ended_at(self):
        assert self.s.assert_time_entry_ended_at(1, 2026, month=1, day=1, hour=9, minute=10)

    def test_timebox_started_at(self):
        assert self.s.assert_timebox_started_at(1, 2026, month=1, day=1, hour=9, minute=0)

    def test_timebox_ended_at(self):
        assert self.s.assert_timebox_ended_at(1, 2026, month=1, day=1, hour=9, minute=10)

    def test_selected_task_id(self):
        assert self.s.get_selected_task() is None