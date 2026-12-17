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
    # Scenario:
    # in dataset ABC123_flat
    # start task C1
    # move C1 to domain A
    # end timebox C1
    # expect no exception related to ObsidianDocumentCleanupService not finding the file in its original position before the Domain move
    def test_move_task_updates_vaultpath(self):
        # A/A1 is completed, vault contains Completed/A/A1

        self.s.select_domain("A")
        self.s.select_task("A1")
        self.s.fsm_dispatch_start_selected_task()

        domain_A_id = self.s.app_query.get_domain_id_from_name("A")
        domain_B_id = self.s.app_query.get_domain_id_from_name("B")
        task_A1_id = self.s.app_query.get_task_id_from_task_name("A1")
        self.s.set_domain_on_task_hierarchy(task_A1_id, domain_B_id)

        task_domain_id = self.s.get_task_domain_id(task_A1_id)
        assert task_domain_id != domain_A_id
        assert task_domain_id == domain_B_id

        # Vault should not contain Tasks/Active/A/A1
        self.s.assert_not_document_exists(
            f"Tasks/Active/A/A1/Workbook.md"
        )
        # Vault should contain Tasks/Active/A/root_a/A1
        self.s.assert_document_exists(
            f"Tasks/Active/B/A1/Workbook.md"
        )

        self.s.complete_selected_task()

