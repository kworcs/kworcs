import pytest

from test.scenario import Scenario


class TestArchiveUpdatesWikiLinks:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .with_2_tasks()
        )
        yield

    def test_task1(self):
        # Task 1
        self.s.select_task("task 1")
        self.s.fsm_dispatch_start_selected_task()
        projection_id = self.s.app_query.get_selected_domain_id()
        task_id = self.s.app_query.get_selected_task()
        self.s.create_task_workbook_document(projection_id, task_id)
        self.s.append_to_workbook("task 1", "Some notes.")
        self.s.fsm_dispatch_end_timebox()

        self.s.assert_document_contains_text_from_task_name(
            task_name="task 1",
            document="Workbook",
            text="Some notes.",
        )

    def test_task2(self):
        # Task 2
        vault_root = self.s.app_query.get_vault_active_tasks_folder()
        self.s.select_task("task 2")
        self.s.start_selected_timebox()
        projection_id = self.s.app_query.get_selected_domain_id()
        task_id = self.s.app_query.get_selected_task()
        self.s.create_task_journal_document(projection_id, task_id)
        self.s.append_to_journal("task 2", f"See [[{vault_root}/domain_1/task 1/Workbook]]")
        self.s.end_timebox()

        self.s.assert_document_contains_text_from_task_name(
            task_name="task 2",
            document="Journal",
            text=f"[[{vault_root}/domain_1/task 1/Workbook]]"
        )

    def test_archive_task1(self):
        # Archive task 1
        self.s.select_task("task 1")
        self.s.complete_selected_task()
        self.s.assert_document_contains_text_from_task_name(
            task_name="task 2",
            document="Journal",
            text="[[Tasks/Completed/domain_1/task 1(1)/Workbook]]"
        )