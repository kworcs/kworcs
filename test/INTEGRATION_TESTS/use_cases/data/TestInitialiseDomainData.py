import pytest
from test.scenario import Scenario


class TestInitialiseDomainData:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks()
            .select_task_id(2)
            .register_scenario_as_domain_data_event_listener()
            # ACT
            .initialise_domain_data()
        )
        yield

    def test_on_set_dimensions_called(self): 
        assert self.s.ctx.on_set_dimensions_called is True

    def test_on_task_selection_changed_called(self): 
        assert self.s.ctx.on_task_selection_changed_called is True

    def test_on_update_task_hierarchy_called(self):
        assert self.s.ctx.on_update_task_hierarchy_called is True

