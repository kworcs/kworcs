import pytest

from test.scenario import Scenario


class TestDeleteNewDocumentNotEdited:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks().select_task("task 1a")
            .fsm_dispatch_start_selected_task()
            # ACT
            .fsm_dispatch_end_timebox()
        )
        yield
    def test_workbook_exists(self): 
        assert self.s.workbook_does_not_exist("task 1a")
    def test_reference_exists(self): 
        assert self.s.reference_does_not_exist("task 1a")
