import pytest

from test.scenario import Scenario


class TestImportTextAsNewRootTasks:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        text = """
root1
    1a
        1ai
        1aii
    1b
        1bi
        1bii    
"""
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()

            .add_test_domain()
            # ACT
            .import_text_as_new_root(text)
            .select_task("1a")
            .select_task("1b")
        )
        yield

    def test_selected_item(self):
        assert self.s.get_selected_task_name() == "1b"

    def test_previously_selected_item(self):
        assert self.s.get_previously_selected_task_name() == "1a"
