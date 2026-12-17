import pytest
from test.scenario import Scenario


class TestCompleteAndUncomplete:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .add_domain_reset_test_hierarchy()
            .select_domain_A1()
            .select_task("A1_t1")
            .start_selected_timebox()
            .create_A1_task_documents()
            .clock_advance_minutes(10)
            .add_test_wikilinks()
        )
        yield

    def test_complete_uncomplete_document_lifecycle(self):

        base_path = self.s.app_query.vault_path_service.vault_fspath()
        # ACTIVE
        assert not self.s.app_query.task_repo.is_task_completed(self.s.ctx.task_A1_t1_id)
        self.s.assert_A1_active_task_document_naming()
        assert (base_path / "Tasks" / "Active" / "A" / "A1" / "A1_t1").exists()

        # ACTIVE -> COMPLETED
        self.s.post_fsm_use_cases.complete_current_task() # This should move documents to Completed
        assert self.s.app_query.task_repo.is_task_completed(self.s.ctx.task_A1_t1_id)
        self.s.assert_A1_completed_task_document_naming()
        assert not (base_path / "Tasks" / "Active" / "A" / "A1" / "A1_t1").exists()
        assert (base_path / "Tasks" / "Completed" / "A" / "A1" / "A1_t1(1)").exists()

        # COMPLETED -> ACTIVE
        self.s.uncomplete_task(self.s.ctx.task_A1_t1_id)
        assert not self.s.app_query.task_repo.is_task_completed(self.s.ctx.task_A1_t1_id)
        self.s.assert_A1_active_task_document_naming()
        assert (base_path / "Tasks" / "Active" / "A" / "A1" / "A1_t1").exists()
        assert not (base_path / "Tasks" / "Completed" / "A" / "A1" / "A1_t1(1)").exists()
        assert not (base_path / "Tasks" / "Completed" / "A" / "A1").exists()
        assert not (base_path / "Tasks" / "Completed" / "A").exists()
        assert not (base_path / "Tasks" / "Completed").exists()





