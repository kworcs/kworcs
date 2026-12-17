import pytest

from test.scenario import Scenario


class TestMultipleObsidianEditsPersist:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .dataset_ABC123()
        )
        yield

    def assert_initial_state(self):
        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A, document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_A, referenced_task_id=self.s.ctx.ABC123.A2,
        )
        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A, document_task_id=self.s.ctx.ABC123.A2,
            referenced_domain_id=self.s.ctx.ABC123.domain_A, referenced_task_id=self.s.ctx.ABC123.A3,
        )
        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A, document_task_id=self.s.ctx.ABC123.A3,
            referenced_domain_id=self.s.ctx.ABC123.domain_B, referenced_task_id=self.s.ctx.ABC123.B1,
        )

        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_B, document_task_id=self.s.ctx.ABC123.B1,
            referenced_domain_id=self.s.ctx.ABC123.domain_B, referenced_task_id=self.s.ctx.ABC123.B2,
        )
        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_B, document_task_id=self.s.ctx.ABC123.B2,
            referenced_domain_id=self.s.ctx.ABC123.domain_B, referenced_task_id=self.s.ctx.ABC123.B3,
        )
        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_B, document_task_id=self.s.ctx.ABC123.B3,
            referenced_domain_id=self.s.ctx.ABC123.domain_C, referenced_task_id=self.s.ctx.ABC123.C1,
        )

        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_C, document_task_id=self.s.ctx.ABC123.C1,
            referenced_domain_id=self.s.ctx.ABC123.domain_C, referenced_task_id=self.s.ctx.ABC123.C2,
        )
        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_C, document_task_id=self.s.ctx.ABC123.C2,
            referenced_domain_id=self.s.ctx.ABC123.domain_C, referenced_task_id=self.s.ctx.ABC123.C3,
        )
        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_C, document_task_id=self.s.ctx.ABC123.C3,
            referenced_domain_id=self.s.ctx.ABC123.domain_A, referenced_task_id=self.s.ctx.ABC123.A1,
        )
        
    # -------------------------------------------------
    # Scenario:
    # in dataset ABC123_flat
    # start task C1
    # move C1 to domain A
    # end timebox C1
    # expect no exception related to ObsidianDocumentCleanupService not finding the file in its original position before the Domain move
    def test_move_task_updates_vaultpath(self):
        # A/A1 is completed, vault contains Completed/A/A1

        self.assert_initial_state()

        self.s.select_domain("A")
        self.s.select_task("A1")

        # first task start
        self.s.fsm_dispatch_start_selected_task()
        self.assert_initial_state()
        self.s.fsm_dispatch_end_timebox()
        self.assert_initial_state()
        self.s.fsm_dispatch_start_selected_task()

        self.s.simple_add_task_wikilink(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_B,
            referenced_task_id=self.s.ctx.ABC123.B1,
        )

        self.s.fsm_dispatch_end_timebox()
        self.assert_initial_state()

        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_A,
            referenced_task_id=self.s.ctx.ABC123.A2,
        )
        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_B,
            referenced_task_id=self.s.ctx.ABC123.B1,
        )

        # second task start

        self.s.fsm_dispatch_start_selected_task()

        self.s.simple_add_task_wikilink(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_C,
            referenced_task_id=self.s.ctx.ABC123.C1,
        )

        self.s.fsm_dispatch_end_timebox()

        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_A,
            referenced_task_id=self.s.ctx.ABC123.A2,
        )

        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_B,
            referenced_task_id=self.s.ctx.ABC123.B1,
        )

        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_C,
            referenced_task_id=self.s.ctx.ABC123.C1,
        )

        self.s.complete_selected_task()


        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_A,
            referenced_task_id=self.s.ctx.ABC123.A2,
        )

        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_B,
            referenced_task_id=self.s.ctx.ABC123.B1,
        )

        self.s.assert_wikilink_exists(
            document_domain_id=self.s.ctx.ABC123.domain_A,
            document_task_id=self.s.ctx.ABC123.A1,
            referenced_domain_id=self.s.ctx.ABC123.domain_C,
            referenced_task_id=self.s.ctx.ABC123.C1,
        )



