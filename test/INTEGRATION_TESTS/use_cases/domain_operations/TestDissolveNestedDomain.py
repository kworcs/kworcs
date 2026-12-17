import pytest

from test.scenario import Scenario


# =============================================================
# INITIAL TASK STRUCTURE:
#
# Domain: deeply_nested_domain 1
# └── Domain: A 2
#     └── Domain: B 3
#         └── Domain: C 4
#             ├── task: C1 1
#             │   ├── task: C1a 2
#             │   └── task: C1b 3
#             ├── task: D1 4
#             │   ├── task: D1a 5
#             │   └── task: D1b 6
#             └── task: E1 7
#                 ├── task: E1a 8
#                 └── task: E1b 9
#
# ACTION: dissolve domain C
#
# RESULT:
#
# Domain: deeply_nested_domain 1
# └── Domain: A 2
#     └── Domain: B 3
#            ├── Domain: C1 5
#            │    ├── task: C1a 2
#            │    └── task: C1b 3
#            ├── Domain: D1 6
#            │    ├── task: D1a 5
#            │    └── task: D1b 6
#            └── Domain: E1 7
#                 ├── task: E1a 8
#                 └── task: E1b 9
# =============================================================

class TestDissolveNestedDomain:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .add_deeply_nested_domain()
            .create_deeply_nested_domain_task_documents()
            .add_deeply_nested_domain_wikilinks()
            .assert_domain_task_count("C", 9)
            .assert_domain_count(4)
            .dissolve_domain_from_name("C")
        )
        yield

    @pytest.mark.parametrize(
        "task_name, expected_domain, expected_parent_name",
        [
            ("C1a", "C1", None),
            ("C1b", "C1", None),

            ("D1a", "D1", None),
            ("D1b", "D1", None),

            ("E1a", "E1", None),
            ("E1b", "E1", None),
        ]
    )
    def test_task_domain_ids_parents(self, task_name, expected_domain, expected_parent_name):
        task_id = self.s.app_query.get_task_id_from_task_name(task_name)
        expected_domain_id = self.s.app_query.get_domain_id_from_name(expected_domain)
        expected_parent_id = self.s.app_query.get_task_id_from_task_name(expected_parent_name)
        self.s.assert_task_domain_id(
            task_id = task_id, expected_domain_id = expected_domain_id
        )
        self.s.assert_task_parent_id(
            task_id = task_id, expected_parent_id=expected_parent_id
        )

    @pytest.mark.parametrize(
        "domain, domain_parent",
        [
            ("deeply_nested_domain", None),
            ("C1", "B"),
            ("D1", "B"),
            ("E1", "B"),
        ]
    )
    def test_domain_parent_ids(self, domain, domain_parent):
        domain_id = self.s.app_query.get_domain_id_from_name(domain)
        expected_domain_parent_id = self.s.app_query.get_domain_id_from_name(domain_parent)
        self.s.assert_domain_parent(
            domain_id=domain_id, expected_parent_domain_id=expected_domain_parent_id
        )

    def test_total_task_count(self):
        self.s.assert_task_count(6)

    def test_domain_count_unchanged(self):
        self.s.assert_domain_count(6)

    def test_domain_deeply_nested_domain_task_count(self):
        self.s.assert_sub_domain_count("deeply_nested_domain", 1)

    def test_domain_B_task_count(self):
        self.s.assert_sub_domain_count("B", 3)

    def test_domain_C1_task_count(self):
        self.s.assert_domain_task_count("C1", 2)

    def test_domain_D1_task_count(self):
        self.s.assert_domain_task_count("D1", 2)

    def test_domain_E1_task_count(self):
        self.s.assert_domain_task_count("E1", 2)

    def test_old_domain_removed(self):
        assert not self.s.vault_file_exists(
            "Tasks/Active/deeply_nested_domain/A/B/C"
        )

    def test_old_task_document_paths_removed(self):
        assert not self.s.vault_file_exists(
            "Tasks/Active/deeply_nested_domain/A/B/C/C1/C1a/Workbook.md"
        )

    def test_task_documents_moved_C1a(self):
        assert self.s.vault_file_exists(
            "Tasks/Active/deeply_nested_domain/A/B/C1/C1a/Workbook.md"
        )

    def test_task_documents_moved_C1b(self):
        assert self.s.vault_file_exists(
            "Tasks/Active/deeply_nested_domain/A/B/C1/C1b/Workbook.md"
        )

    def test_wikilinks_updated(self):
        content = self.s.read_vault_file(
            "Tasks/Active/deeply_nested_domain/A/B/C1/C1a/Workbook.md"
        )
        assert "[[Tasks/Active/deeply_nested_domain/A/B/C1/C1b/Workbook.md" in content

    def test_orig_contents_no_longer_exists(self):
        content = self.s.read_vault_file(
            "Tasks/Active/deeply_nested_domain/A/B/C1/C1a/Workbook.md"
        )
        assert not "[[Tasks/Active/deeply_nested_domain/A/B/C/C1/C1a/Workbook.md" in content
