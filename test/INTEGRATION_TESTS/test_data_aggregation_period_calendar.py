import pytest

from test.scenario import Scenario


class TestDataAggregation_1_task_1_timebox_1_time_entry_9am:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .with_6_tasks()
            .select_task("task 1a")
            .fsm_dispatch_start_selected_task().clock_advance_seconds(1)
            .complete_selected_task()
            .select_task("task 1b")
            .fsm_dispatch_start_selected_task().clock_advance_seconds(2)
            .complete_selected_task()
            .select_task("task 1c")
            .fsm_dispatch_start_selected_task().clock_advance_seconds(3)
            .complete_selected_task()
            .select_task("task 2a")
            .fsm_dispatch_start_selected_task().clock_advance_seconds(4)
            .complete_selected_task()
            .select_task("task 2b")
            .fsm_dispatch_start_selected_task().clock_advance_seconds(5)
            .complete_selected_task()
            .select_task("task 2c")
            .fsm_dispatch_start_selected_task().clock_advance_seconds(6)
            .complete_selected_task()
        )
        yield

    def test_period_calendar(self): 
        assert self.s.get_period_record_count() > 0
