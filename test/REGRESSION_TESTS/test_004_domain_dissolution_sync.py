import pytest

from test.scenario import Scenario


class TestDomainDissolution:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .dataset_ABC123()
        )
        yield

    # -------------------------------------------------
    # Regression: dissolving a domain did not synchronize
    # the corresponding vault folders correctly.
    #
    # Before:
    #   Active/A/A1/Workbook.md
    #
    # Move A1 onto root_a.
    #
    # After:
    #   Active/A/root_a/A1/Workbook.md
    # -------------------------------------------------
    def test_move_task_updates_vaultpath(self):
        # A/A1 is completed, vault contains Completed/A/A1
        self.s.select_domain("A")

        domain_A_id = self.s.app_query.get_domain_id_from_name("A")
        # create root level task "root_a"
        self.s.add_task(
            task_name="root_a",
            parent_id=None,
            domain_id=domain_A_id
        )

        # Now do the set parent id to "move" A1 onto root_a
        a1_id = self.s.app_query.get_task_id_from_task_name("A1")
        root_a = self.s.app_query.get_task_id_from_task_name("root_a")

        self.s.change_task_parent_id(
            task_ids=[a1_id],
            new_parent_id=root_a
        )

        # Vault should not contain Active/A/A1
        self.s.assert_not_document_exists(
            f"Tasks/Active/A/A1/Workbook.md"
        )
        # Vault should contain Active/A/root_a/A1
        self.s.assert_document_exists(
            f"Tasks/Active/A/root_a/A1/Workbook.md"
        )
