import pytest
from test.scenario import Scenario
from kworcs.domain.Util.utc_datetime import utc_datetime

class TestObsidianVaultFilesystemService:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks().select_task("task 1a").assert_timebox_record_count(0)
            .fsm_dispatch_start_selected_task().reset_service_called_flags().assert_timebox_record_count(1)
            .assert_time(utc_datetime(2026, 1, 1, 9, 0))
            .clock_advance_minutes(10)
            # ACT
            .fsm_dispatch_end_timebox()
        )
        yield

    def test_something(self):
        pass