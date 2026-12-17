import pytest
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from test.scenario import Scenario

# Test goals
# - simulate corrupted records, fix them

class TestDatabaseRepairService:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .with_6_tasks()
            .select_task("task 1a")
            .fsm_dispatch_start_selected_task()
            .clock_advance_seconds(1)
            .complete_selected_task()
            .assert_day_boundary_time_entry_record_count(1)
        )
        yield

    def test_corrupt_and_fix(self):
        q: AppQuery = self.s.app_query
        ended_at_ms = q.timebox_repo.get_scalar_where_id("ended_at_ms", 1)
        last_pulse_ms = q.timebox_repo.get_scalar_where_id("last_pulse_ms", 1)
        assert last_pulse_ms is None
        assert ended_at_ms is not None
        q.timebox_repo.set_scalar_where_id("last_pulse_ms", ended_at_ms, 1)
        q.timebox_repo.set_scalar_where_id("ended_at_ms", None, 1)
        self.s.use_cases.repair_database()

        fixed_ended_at_ms = q.timebox_repo.get_scalar_where_id("ended_at_ms", 1)
        fixed_last_pulse_ms = q.timebox_repo.get_scalar_where_id("last_pulse_ms", 1)
        assert fixed_ended_at_ms is not None
        assert fixed_ended_at_ms == ended_at_ms
        assert fixed_last_pulse_ms is None

