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
# └── Task: A
#     ├── Task: A1
#     └── Task: A2_RENAMED
# =============================================================
class TestRenameTask:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .add_domain_X_simple()
            .create_X_task_documents()
            .add_X_test_wikilinks()
            .assert_domain_task_count("X", 3)
            .assert_task_id("A2", 3)
            .set_selected_domain(1)
            .select_task_id(3)
            .reset_events_called()
            # ACT
            .rename_task(3, "A2_RENAMED")
        )
        yield

    def test_task_name(self):
        assert self.s.get_task_name(3) == "A2_RENAMED"


    def test_orig_A2_moved(self):
        assert not self.s.vault_file_exists(
            "Tasks/Active/X/A/A2/Workbook.md"
        )

    def test_A2(self):
        assert self.s.vault_file_exists(
            "Tasks/Active/X/A/A2_RENAMED/Workbook.md"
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
        assert "[[Tasks/Active/X/A/A2_RENAMED/Workbook.md" in content



