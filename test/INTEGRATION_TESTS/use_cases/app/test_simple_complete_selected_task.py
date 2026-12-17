import pytest

from test.scenario import Scenario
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

        )
        yield

    def test_no_time_entry_record(self):
        self.s.assert_active_time_entry_record_id(None)

    def test_one_time_entry_record(self):
        self.s.fsm_dispatch_start_selected_task()
        self.s.assert_active_time_entry_record_id(1)

    def test_ten_minutes_elapsed(self):
        self.s.clock_advance_minutes(10)
        self.s.fsm_dispatch_end_timebox()
        self.s.assert_time(utc_datetime(2026, 1, 1, 9, 10))

    def test_two_time_entry_records(self):
        self.s.select_task("task 1")
        self.s.fsm_dispatch_start_selected_task()
        self.s.assert_active_time_entry_record_id(2)

    def test_twenty_minutes_elapsed(self):
        self.s.clock_advance_minutes(10)
        self.s.complete_selected_task()
        self.s.assert_time(utc_datetime(2026, 1, 1, 9, 20))