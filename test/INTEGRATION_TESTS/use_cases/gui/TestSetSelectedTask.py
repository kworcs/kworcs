import pytest
from test.scenario import Scenario

class TestSetSelectedTask():
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks()
            # ACT
            .select_task("task 1a")
        )
        yield

    def test_get_selected_task_name(self):
        assert self.s.get_selected_task_name() == "task 1a"
