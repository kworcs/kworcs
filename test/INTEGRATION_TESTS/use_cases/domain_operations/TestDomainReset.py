import pytest
from test.scenario import Scenario


# =============================================================
# INPUT STRUCTURE
#
# Domain: A
# ├── Domain: A1
# │   ├── Task: A1_t1 (docs)
# │   ├── Task: A1_t2 (docs)
# │   ├── Domain: A1a
# │   │   ├── Task: A1a_t1 (docs)
# │   │   └── Task: A1a_t2 (docs)
# │   └── Domain: A1b
# │       ├── Task: A1b_t1 (docs)
# │       └── Task: A1b_t2 (docs)
# └── Domain: A2
#     └── Task: A2_t1 (docs)
# Domain:B
# ├── Domain: B1
# │   ├── Task: B1_t1 (docs)
# │   └── Domain: B1a
# │       └── Task: B1a_t1 (docs)
# └── Domain: B2
#     └── Task: B2_t1 (docs)
#
# =============================================================
# RESULT STRUCTURE
#
# Domain: New Domain
# ├── Task: A
# │   ├── Task: A1
# │   │   ├── Task: A1_t1 (docs)
# │   │   ├── Task: A1_t2 (docs)
# │   │   ├── Task: A1a
# │   │   │   ├── Task: A1a_t1 (docs)
# │   │   │   └── Task: A1a_t2 (docs)
# │   │   └── Task: A1b
# │   │       ├── Task: A1b_t1 (docs)
# │   │       └── Task: A1b_t2 (docs)
# │   └── Task: A2
# │       └── Task: A2_t1 (docs)
# └── Task: B
#     ├── Task: B1
#     │   ├── Task: B1_t1 (docs)
#     │   └── Task: B1a
#     │       └── Task: B1a_t1 (docs)
#     └── Task: B2
#         └── Task: B2_t1 (docs)
# =============================================================

class TestDomainReset:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .add_domain_A()
                .add_domain_A1().add_tasks_to_A1().create_A1_task_documents()
                    .add_domain_A1a().add_tasks_to_A1a().create_A1a_task_documents()
                    .add_domain_A1b().add_tasks_to_A1b().create_A1b_task_documents()
                .add_domain_A2().add_tasks_to_A2().create_A2_task_documents()
            .add_domain_B()
                .add_domain_B1().add_tasks_to_B1().create_B1_task_documents()
                    .add_domain_B1a().add_tasks_to_B1a().create_B1a_task_documents()
                .add_domain_B2().add_tasks_to_B2().create_B2_task_documents()
            .add_test_wikilinks()
            .assert_task_count(10)
            .assert_domain_count(9)
            # ACTION
            .domain_reset()
        )
        yield

    def test_new_domain_id_is_not_none(self):
        new_domain_id = self.s.app_query.domain_repo.get_scalar_where(
            field_to_get="id",
            where_field="name",
            value="New Domain"
        )
        assert new_domain_id is not None

    def test_only_one_domain_exists(self):
        # There should now be only one domain.
        assert self.s.app_query.domain_repo.get_row_count() == 1
        self.s.assert_domain_count(1)

    def test_domains_as_task_hierarchy(self):
        task_A_id = self.s.app_query.get_task_id_from_task_name("A")
        task_A1_id = self.s.app_query.get_task_id_from_task_name("A1")
        task_A1a_id = self.s.app_query.get_task_id_from_task_name("A1a")
        task_A1b_id = self.s.app_query.get_task_id_from_task_name("A1b")
        task_A2_id = self.s.app_query.get_task_id_from_task_name("A2")

        task_B_id = self.s.app_query.get_task_id_from_task_name("B")
        task_B1_id = self.s.app_query.get_task_id_from_task_name("B1")
        task_B1a_id = self.s.app_query.get_task_id_from_task_name("B1a")
        task_B2_id = self.s.app_query.get_task_id_from_task_name("B2")

        # -------------------------------------------------------------
        # Domain nodes became root-level tasks
        # -------------------------------------------------------------

        self.s.assert_parent_id(task_A_id, None)
        self.s.assert_parent_id(task_B_id, None)

        # -------------------------------------------------------------
        # Domain hierarchy became task hierarchy
        # -------------------------------------------------------------

        self.s.assert_parent_id(task_A1_id, task_A_id)
        self.s.assert_parent_id(task_A2_id, task_A_id)
        self.s.assert_parent_id(task_A1a_id, task_A1_id)
        self.s.assert_parent_id(task_A1b_id, task_A1_id)
        self.s.assert_parent_id(task_B1_id, task_B_id)
        self.s.assert_parent_id(task_B2_id, task_B_id)
        self.s.assert_parent_id(task_B1a_id, task_B1_id)

    def test_task_hierarchy_under_old_domains(self):
        task_A_id = self.s.app_query.get_task_id_from_task_name("A")
        task_A1_id = self.s.app_query.get_task_id_from_task_name("A1")
        task_A1a_id = self.s.app_query.get_task_id_from_task_name("A1a")
        task_A1b_id = self.s.app_query.get_task_id_from_task_name("A1b")
        task_A2_id = self.s.app_query.get_task_id_from_task_name("A2")

        task_B_id = self.s.app_query.get_task_id_from_task_name("B")
        task_B1_id = self.s.app_query.get_task_id_from_task_name("B1")
        task_B1a_id = self.s.app_query.get_task_id_from_task_name("B1a")
        task_B2_id = self.s.app_query.get_task_id_from_task_name("B2")

        self.s.assert_parent_id(self.s.ctx.task_A1_t1_id, task_A1_id)
        self.s.assert_parent_id(self.s.ctx.task_A1_t2_id, task_A1_id)
        self.s.assert_parent_id(self.s.ctx.task_A1a_t1_id, task_A1a_id)
        self.s.assert_parent_id(self.s.ctx.task_A1a_t2_id, task_A1a_id)
        self.s.assert_parent_id(self.s.ctx.task_A1b_t1_id, task_A1b_id)
        self.s.assert_parent_id(self.s.ctx.task_A1b_t2_id, task_A1b_id)
        self.s.assert_parent_id(self.s.ctx.task_A2_t1_id, task_A2_id)
        self.s.assert_parent_id(self.s.ctx.task_B1_t1_id, task_B1_id)
        self.s.assert_parent_id(self.s.ctx.task_B1a_t1_id, task_B1a_id)
        self.s.assert_parent_id(self.s.ctx.task_B2_t1_id, task_B2_id)

    def test_every_task_now_belongs_to_new_domain(self):
        task_A_id = self.s.app_query.get_task_id_from_task_name("A")
        task_A1_id = self.s.app_query.get_task_id_from_task_name("A1")
        task_A1a_id = self.s.app_query.get_task_id_from_task_name("A1a")
        task_A1b_id = self.s.app_query.get_task_id_from_task_name("A1b")
        task_A2_id = self.s.app_query.get_task_id_from_task_name("A2")

        task_B_id = self.s.app_query.get_task_id_from_task_name("B")
        task_B1_id = self.s.app_query.get_task_id_from_task_name("B1")
        task_B1a_id = self.s.app_query.get_task_id_from_task_name("B1a")
        task_B2_id = self.s.app_query.get_task_id_from_task_name("B2")

        all_task_ids = [
            task_A_id,
            task_A1_id,
            task_A1a_id,
            task_A1b_id,
            task_A2_id,
            task_B_id,
            task_B1_id,
            task_B1a_id,
            task_B2_id,

            self.s.ctx.task_A1_t1_id,
            self.s.ctx.task_A1_t2_id,
            self.s.ctx.task_A1a_t1_id,
            self.s.ctx.task_A1a_t2_id,
            self.s.ctx.task_A1b_t1_id,
            self.s.ctx.task_A1b_t2_id,
            self.s.ctx.task_A2_t1_id,
            self.s.ctx.task_B1_t1_id,
            self.s.ctx.task_B1a_t1_id,
            self.s.ctx.task_B2_t1_id,
        ]

        assert len(all_task_ids) == 19
        assert len(set(all_task_ids)) == 19

        new_domain_id = self.s.app_query.domain_repo.get_scalar_where("id", "name", "New Domain")

        for task_id in all_task_ids:
            self.s.assert_task_domain_id(
                task_id,
                new_domain_id
            )

    def test_nothing_was_lost(self):
        self.s.assert_task_count(19)

    @pytest.mark.parametrize("path", [
        "A/A1/A1_t1",
        "A/A1/A1_t2",
        "A/A1/A1a/A1a_t1",
        "A/A1/A1a/A1a_t2",
        "A/A1/A1b/A1b_t1",
        "A/A1/A1b/A1b_t2",
        "A/A2/A2_t1",
        "B/B1/B1_t1",
        "B/B1/B1a/B1a_t1",
        "B/B2/B2_t1",
    ])
    def test_task_documents_moved(self, path):
        assert self.s.vault_file_exists(
            f"Tasks/Active/New Domain/{path}/Workbook.md"
        )

    @pytest.mark.parametrize("path", [
        "A/A1/A1_t1",
        "A/A1/A1_t2",
        "A/A1/A1a/A1a_t1",
        "A/A1/A1a/A1a_t2",
        "A/A1/A1b/A1b_t1",
        "A/A1/A1b/A1b_t2",
        "A/A2/A2_t1",
        "B/B1/B1_t1",
        "B/B1/B1a/B1a_t1",
        "B/B2/B2_t1",
    ])
    def test_old_task_document_paths_removed(self, path):
        assert not self.s.vault_file_exists(
            f"Tasks/Active/{path}/Workbook.md"
        )

    # @pytest.mark.parametrize("source", "target", [
    #     "A/A1/A1_t1", "A/A1/A1_t2",
    #     "A/A1/A1_t2",
    #     "A/A1/A1a/A1a_t1",
    #     "A/A1/A1a/A1a_t2",
    #     "A/A1/A1b/A1b_t1",
    #     "A/A1/A1b/A1b_t2",
    #     "A/A2/A2_t1",
    #     "A/A2/A2_t2",
    #     "B/B1/B1_t1",
    #     "B/B1/B1a/B1a_t1",
    #     "B/B2/B2_t1",
    # ])
    def test_wikilinks_updated(self):
        content = self.s.read_vault_file(
            "Tasks/Active/New Domain/A/A1/A1_t1/Workbook.md"
        )
        assert "[[Tasks/Active/New Domain/A/A1/A1_t2/Workbook.md" in content

    def test_old_wikilinks_removed(self):
        content = self.s.read_vault_file(
            "Tasks/Active/New Domain/A/A1/A1_t1/Workbook.md"
        )
        assert "[[Tasks/Active/A/A1/A1_t2/Workbook.md" not in content
