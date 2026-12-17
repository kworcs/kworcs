import pytest

from test.scenario import Scenario


class TestCompleteSelectedTaskArchive:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()

            .with_test_app().disable_system_services()

            .with_tasks(
                "Project",
                "Task A"
            )

            .with_task_document(
                "Task A",
                "README.md",
                "# Task A"
            )

            .with_task_document(
                "Project",
                "Overview.md",
                """
                See [[Tasks/Project/Task A/README]]
                """
            )

            .select_task("Task A")
        )

        yield

    def test_folder_archived(self):
        self.s.complete_selected_task()

        self.s.assert_document_exists(
            "Completed/Tasks/Project/Task A/README.md"
        )

    def test_original_folder_removed(self):
        self.s.assert_document_not_exists(
            "Tasks/Project/Task A/README.md"
        )

    def test_links_updated(self):
        self.s.assert_document_contains_text_from_task_name(
            "Tasks/Project/Overview.md",
            "[[Tasks/Completed/Tasks/Project/Task A/README]]"
        )