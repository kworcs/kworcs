import pytest

from test.scenario import Scenario


# =============================================================
# INITIAL TASK STRUCTURE
#
# Domain: X
# └── Task: A
#     ├── Task: A1
#     └── Task: A2
#
# ACTION: delete task A
#
# RESULT
#
# Domain: X
# ├── Task: A
# │   └── Task: A1
# └── Task: A2
# =============================================================

class TestMoveTaskUp:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .add_domain_X_simple().create_X_task_documents().add_X_test_wikilinks()
            .assert_domain_task_count("X", 3)
            .move_task_up_from_name("A2")
        )
        yield

    def test_total_task_count(self):
        self.s.assert_task_count(3)

    def test_domain_count_unchanged(self):
        self.s.assert_domain_count(1)

    def test_domain_X_task_count(self):
        self.s.assert_domain_task_count("X", 3)

    @pytest.mark.parametrize(
        "task_name, expected_domain, expected_parent_name",
        [
            ("A", "X", None),
            ("A1", "X", "A"),
            ("A2", "X", None),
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

    def test_A1(self):
        assert self.s.vault_file_exists(
            "Tasks/Active/X/A/A1/Workbook.md"
        )

    def test_orig_A2_moved(self):
        assert not self.s.vault_file_exists(
            "Tasks/Active/X/A/A2/Workbook.md"
        )

    def test_A2(self):
        assert self.s.vault_file_exists(
            "Tasks/Active/X/A2/Workbook.md"
        )

    def test_orig_contents_no_longer_exists(self):
        content = self.s.read_vault_file(
            "Tasks/Active/X/A/A1/Workbook.md"
        )
        assert not "[[Tasks/Active/X/A/A2/Workbook.md" in content

    def test_wikilinks_updated(self):
        content = self.s.read_vault_file(
            "Tasks/Active/X/A/A1/Workbook.md"
        )
        assert "[[Tasks/Active/X/A2/Workbook.md" in content

