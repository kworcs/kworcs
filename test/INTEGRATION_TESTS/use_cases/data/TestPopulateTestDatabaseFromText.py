import pytest
from test.scenario import Scenario


class TestPopulateTestDatabaseFromText:
    # same as above. find out what the difference is, which one is actually being used, which is dead code, which is perhaps a service and not a use case
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()

            .add_test_domain()
            # ACT
            .populateTestDatabase_from_text()
        )
        yield

    def test_task_count(self): 
        assert self.s.get_task_count() == 22

    def test_parent_ids(self):
        kworcs_id = self.s.get_task_id_from_task_name("Project 1: Kworcs")
        wip_id = self.s.get_task_id_from_task_name("WIP Controller")
        inf_id = self.s.get_task_id_from_task_name("Project 3: Infrastructure")
        cap_id = self.s.get_task_id_from_task_name("Continuous Automated Provisioning")
        self.s.assert_parent_id(wip_id, kworcs_id)
        self.s.assert_parent_id(cap_id, inf_id)
