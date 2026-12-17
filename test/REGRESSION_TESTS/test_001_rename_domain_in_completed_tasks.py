import pytest

from test.scenario import Scenario


class TestABC123:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .dataset_ABC123()
        )
        yield

    # -------------------------------------------------
    # Regression: completed task domains not renamed.
    #
    # A/A1 is completed:
    #   Completed/A/A1(<id>)
    #
    # Rename domain A -> X:
    #   Completed/X/A1(<id>)
    #
    # -------------------------------------------------
    # A/A1 is completed, vault contains Completed/A/A1
    # Domain A renamed to X
    # Vault should contain Completed/X/A1
    # -------------------------------------------------
    def test_rename_domain_in_completed_tasks(self):
        # A/A1 is completed, vault contains Completed/A/A1
        self.s.select_domain("A")
        self.s.select_task("A1")
        ai_id = self.s.app_query.get_task_id_from_task_name("A1")
        assert ai_id > 0
        assert ai_id is not None
        self.s.TEST_create_task_documents_in_selected_task()
        self.s.append_text_to_task_document_from_name(
            domain_name="A", task_name="A1",
            document="Workbook.md",
            text="some test text"
        )
        self.s.complete_selected_task()
        # Domain A renamed to X
        self.s.rename_selected_domain("X")
        # Vault should contain Completed/X/A1
        self.s.assert_not_document_exists(
            f"Tasks/Completed/A/A1({ai_id})/Workbook.md"
        )
        self.s.assert_document_exists(
            f"Tasks/Completed/X/A1({ai_id})/Workbook.md"
        )
