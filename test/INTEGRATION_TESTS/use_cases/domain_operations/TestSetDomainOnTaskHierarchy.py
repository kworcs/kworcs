import pytest

from test.scenario import Scenario


# =============================================================
# INITIAL TASK STRUCTURE
#
# Domain X (1)
# ├── A (1)
# │   ├── A1 (2)
# │   └── A2 (3)
# ├── B (4)
# │   └── B1 (5)
# └── C (6)
#     └── C1 (7)
#         ├── C1a (8) (docs)
#         └── C1b (9) (docs)
# Domain Y (2) (empty)
#
# ACTION: set_domain_on_task_hierarchy(Y, C)
#
# RESULT
#
# Domain X
# ├── A
# │   ├── A1
# │   └── A2
# └── B
#     └── B1
#
# Domain Y
# └── C
#     └── C1
#         └── C1a
#         └── C1b
# =============================================================

class TestSetDomainOnTaskHierarchy:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario().with_test_app().disable_system_services()
            .add_domain_X()
                .create_C1_task_documents()
                .add_C_test_wikilinks()
                .assert_domain_task_count("X", 9)
            .add_domain_Y()
                .assert_domain_task_count("Y", 0)
            .set_domain_Y_on_task_hierarchy_C()
        )
        yield

    @pytest.mark.parametrize(
        "task_name, expected_domain",
        [
            ("A", "X"),
            ("A1", "X"),
            ("A2", "X"),
            ("B", "X"),
            ("B1", "X"),
            ("C", "Y"),
            ("C1", "Y"),
            ("C1a", "Y"),
            ("C1b", "Y"),
        ]
    )
    def test_task_domain_ids(self, task_name, expected_domain):
        self.s.assert_task_domain_id(
            task_id = self.s.app_query.get_task_id_from_task_name(task_name),
            expected_domain_id = self.s.app_query.get_domain_id_from_name(expected_domain)
        )

    def test_nothing_was_lost(self):
        self.s.assert_task_count(9)

    def test_domain_count_unchanged(self):
        self.s.assert_domain_count(2)

    def test_domain_X_task_count(self):
        self.s.assert_domain_task_count("X", 5)

    def test_domain_Y_task_count(self):
        self.s.assert_domain_task_count("Y", 4)


    def test_task_documents_moved(self):
        assert self.s.vault_file_exists(
            "Tasks/Active/Y/C/C1/C1a/Workbook.md"
        )

    def test_old_task_document_paths_removed(self):
        assert not self.s.vault_file_exists(
            "Tasks/Active/X/C/C1/C1a/Workbook.md"
        )

    def test_wikilinks_updated(self):
        content = self.s.read_vault_file(
            "Tasks/Active/Y/C/C1/C1a/Workbook.md"
        )
        assert "[[Tasks/Active/Y/C/C1/C1b/Workbook.md" in content

    def test_old_wikilinks_removed(self):
        content = self.s.read_vault_file(
            "Tasks/Active/Y/C/C1/C1a/Workbook.md"
        )
        assert "[[Tasks/Active/X/C/C1/C1b/Workbook.md" not in content

