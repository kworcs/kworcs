import pytest

from test.scenario import Scenario


# =============================================================
# INITIAL TASK STRUCTURE:
#
# Domain X
# ├── A
# │   ├── A1
# │   └── A2
# ├── B
# │   └── B1
# └── C
#     └── C1
#         ├── C1a
#         └── C1b
#
# ACTION: dissolve task A
#
# RESULT:
#
# Domain A
# ├── A1
# └── A2
#
# Domain X
# ├── B
# │   └── B1
# └── C
#     └── C1
#         ├── C1a
#         └── C1b

# =============================================================

class TestPromoteTask:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .add_domain_X().create_X_task_documents()
            .add_X_test_wikilinks()
            .assert_domain_task_count("X", 9)
            .promote_task_from_name("X", "A")
        )
        yield

    def test_pass(self):
        pass

    @pytest.mark.parametrize(
        "task_name, expected_domain, expected_parent_name",
        [
            ("A1", "A", None),
            ("A1", "A", None),
            ("B", "X", None),
            ("B1", "X", "B"),
            ("C", "X", None),
            ("C1", "X", "C"),
            ("C1a", "X", "C1"),
            ("C1b", "X", "C1"),
        ]
    )
    def test_task_domain_ids_parents(self, task_name, expected_domain, expected_parent_name):
        self.s.assert_task_domain_id(
            task_id = self.s.app_query.get_task_id_from_task_name(task_name),
            expected_domain_id = self.s.app_query.get_domain_id_from_name(expected_domain)
        )
        self.s.assert_task_parent_id(
            task_id=self.s.app_query.get_task_id_from_task_name(task_name),
            expected_parent_id=self.s.app_query.get_task_id_from_task_name(expected_parent_name)
        )

    def test_total_task_count(self):
        self.s.assert_task_count(8)

    def test_domain_count_unchanged(self):
        self.s.assert_domain_count(2)

    def test_domain_X_task_count(self):
        self.s.assert_domain_task_count("X", 6)

    def test_domain_A_task_count(self):
        self.s.assert_domain_task_count("A", 2)

    def test_old_task_document_paths_removed(self):
        assert not self.s.vault_file_exists(
            "Tasks/Active/X/A/A1/Workbook.md"
        )

    def test_task_documents_moved_A1(self):
        assert self.s.vault_file_exists(
            "Tasks/Active/A/A1/Workbook.md"
        )

    def test_task_documents_moved_A2(self):
        assert self.s.vault_file_exists(
            "Tasks/Active/A/A2/Workbook.md"
        )

    def test_wikilinks_updated(self):
        content = self.s.read_vault_file(
            "Tasks/Active/A/A1/Workbook.md"
        )
        assert "[[Tasks/Active/A/A2/Workbook.md" in content

    def test_orig_contents_no_longer_exists(self):
        content = self.s.read_vault_file(
            "Tasks/Active/X/A1/Workbook.md"
        )
        assert not "[[Tasks/Active/X/A/A2/Workbook.md" in content
