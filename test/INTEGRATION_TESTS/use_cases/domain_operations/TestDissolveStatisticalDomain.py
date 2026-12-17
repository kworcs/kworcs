import pytest

from test.scenario import Scenario


# =============================================================
# INITIAL TASK STRUCTURE:
#
# Domain: statistical_domain
# ├── A
# │   └── A1..10
# ├── B - Y
# └── Z
#     └── Z1..10
#
# ACTION: dissolve domain X
#
# RESULT:
#
# Domain A
# ├── A1..10
#
# Domain B
# └── B1..10
# ...
# Domain
# └── Z1..10

# =============================================================

class TestDissolveStatisticalDomain:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .add_statistical_domain(
                domain_name="statistical_domain",
                root_task_count=26,
                subtasks_per_root=10
            )
            #.create_X_task_documents()
            #.add_X_test_wikilinks()
            .assert_domain_task_count("statistical_domain", 286)
            .dissolve_domain_from_name("statistical_domain")
        )
        yield

    @pytest.mark.parametrize(
        "task_name, expected_domain, expected_parent_name",
        [
            ("A1", "A", None),
            ("A10", "A", None),
            ("B1", "B", None),
            ("B10", "B", None),
            ("X1", "X", None),
            ("X10", "X", None),
            ("Z1", "Z", None),
            ("Z10", "Z", None),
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
            ("X", None),
            ("Y", None),
            ("Z", None),
        ]
    )
    def test_domain_parent_ids(self, domain, domain_parent):
        domain_id = self.s.app_query.get_domain_id_from_name(domain)
        parent_id = self.s.app_query.get_task_id_from_task_name(domain_parent)
        self.s.assert_domain_parent(
            domain_id=domain_id, expected_parent_domain_id=parent_id
        )

    def test_all_domains_have_expected_task_count(self):
        for domain_name in map(chr, range(ord("A"), ord("Z") + 1)):
            self.s.assert_domain_task_count(
                domain_name,
                10
            )

    def test_total_task_count(self):
        self.s.assert_task_count(260)

    def test_domain_count_after_dissolution(self):
        self.s.assert_domain_count(26)

    def test_domain_A_task_count(self):
        self.s.assert_domain_task_count("A", 10)

    def test_domain_B_task_count(self):
        self.s.assert_domain_task_count("B", 10)

    def test_domain_Y_task_count(self):
        self.s.assert_domain_task_count("Y", 10)

    def test_domain_Z_task_count(self):
        self.s.assert_domain_task_count("Z", 10)

    # def test_old_domain_removed(self):
    #     assert not self.s.vault_file_exists(
    #         "Tasks/Active/statistical_domain/"
    #     )
    #
    # def test_old_task_document_paths_removed(self):
    #     assert not self.s.vault_file_exists(
    #         "Tasks/Active/statistical_domain/A/A1/Workbook.md"
    #     )
    #
    # def test_task_documents_moved_A1(self):
    #     assert self.s.vault_file_exists(
    #         "Tasks/Active/A/A1/Workbook.md"
    #     )
    #
    # def test_task_documents_moved_A2(self):
    #     assert self.s.vault_file_exists(
    #         "Tasks/Active/A/A2/Workbook.md"
    #     )
    #
    # def test_wikilinks_updated(self):
    #     content = self.s.read_vault_file(
    #         "Tasks/Active/A/A1/Workbook.md"
    #     )
    #     assert "[[Tasks/Active/A/A2/Workbook.md" in content
    #
    # def test_orig_contents_no_longer_exists(self):
    #     content = self.s.read_vault_file(
    #         "Tasks/Active/A/A1/Workbook.md"
    #     )
    #     assert not "[[Tasks/Active/statistical_domain/A/A2/Workbook.md" in content
