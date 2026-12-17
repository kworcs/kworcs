import pytest
from test.scenario import Scenario


class TestAddTask:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .assert_task_count(0)
            # ACT
            .add_task("task a", None, None)
        )
        yield
    def test_task_count(self): self.s.assert_task_count(1)
