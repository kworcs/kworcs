import pytest

from test.scenario import Scenario


# =============================================================
# INITIAL TASK STRUCTURE:
#
# Domain X
# ├── A 1
# │   ├── A1 2
# │   └── A2 3
# ├── B 4
# │   └── B1 5
# └── C 6
#     └── C1 7
#         ├── C1a 8
#         └── C1b 9
#
# ACTION: dissolve domain X
#
# RESULT:
#
# Domain A
# ├── A1
# └── A2
#
# Domain B
# └── B1
#
# Domain C
# └── C1
#     ├── C1a
#     └── C1b

# =============================================================

class TestDissolveDomain:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .add_domain_X().create_X_task_documents()
            .add_X_test_wikilinks()
            .assert_domain_task_count("X", 9)
            .dissolve_domain_from_name("X")
        )
        yield

    @pytest.mark.parametrize(
        "task_name, expected_domain, expected_parent_name",
        [
            ("A1", "A", None),
            ("A2", "A", None),
            ("B1", "B", None),
            ("C1", "C", None),
            ("C1a", "C", "C1"),
            ("C1b", "C", "C1"),
        ]
    )
    def test_task_domain_ids_parents(self, task_name, expected_domain, expected_parent_name):
        task_id = self.s.app_query.get_task_id_from_task_name(task_name)
        domain_id = self.s.app_query.get_domain_id_from_name(expected_domain)
        parent_id = self.s.app_query.get_task_id_from_task_name(expected_parent_name)
        self.s.assert_task_domain_id(
            task_id = task_id, expected_domain_id = domain_id
        )
        self.s.assert_task_parent_id(
            task_id = task_id, expected_parent_id=parent_id
        )

    @pytest.mark.parametrize(
        "domain, domain_parent",
        [
            ("A", None),
            ("B", None),
            ("C", None),
        ]
    )
    def test_domain_parent_ids(self, domain, domain_parent):
        domain_id = self.s.app_query.get_domain_id_from_name(domain)
        parent_id = self.s.app_query.get_task_id_from_task_name(domain_parent)
        self.s.assert_domain_parent(
            domain_id=domain_id, expected_parent_domain_id=parent_id
        )

    def test_total_task_count(self):
        self.s.assert_task_count(6)

    def test_domain_count_unchanged(self):
        self.s.assert_domain_count(3)

    def test_domain_A_task_count(self):
        self.s.assert_domain_task_count("A", 2)

    def test_domain_B_task_count(self):
        self.s.assert_domain_task_count("B", 1)

    def test_domain_C_task_count(self):
        self.s.assert_domain_task_count("C", 3)

    def test_old_domain_removed(self):
        assert not self.s.vault_file_exists(
            "Tasks/Active/X/"
        )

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
            "Tasks/Active/A/A1/Workbook.md"
        )
        assert not "[[Tasks/Active/X/A/A2/Workbook.md" in content
