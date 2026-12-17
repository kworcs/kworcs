from dataclasses import dataclass

from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.domain.stateless_services.ImporterService import TabIndentedTasksOutlineImporter
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class PopulateTestDatabaseFromText:
    event_bus : EventBus
    task_repo : TaskRepo
    repo_mediator : RepoMediator
    app_state_repo : AppStateRepo
    task_hierarchy_change_publisher: TaskHierarchyChangedPublisher
    app_query: AppQuery

    def execute(self):
        """
        Returns a preconfigured test project hierarchy and WIP Queues
        for GUI testing without touching production data.
        """

        # parse_tasks_text_to_tasks(cls, text: str, task_repo : TaskRepo, domain_id, parent_id : int | None = None):

        selected_domain_id = self.app_query.get_selected_domain_id()
        TabIndentedTasksOutlineImporter.parse_tasks_text_to_tasks("""
Project 1: Kworcs
    WIP Controller
    CI
    prod deploy
    app menu
    timebox list in wip controller
    document architecture and refactor
    text importer
    WIP Controller V1 inbetriebnahme
    dev/prod reliable separation
Project 2: DevOps@Home
    Manual (NFS on PVE)
    Ansible (NFS on PVE)
Project 3: Infrastructure
    Continuous Automated Provisioning
    Kanboard with CAP
Project 4: Job search
    Employer market research
    My positioning statements
Personal
    Sun bathe
    Exercise
        """, self.task_repo, selected_domain_id)
        rm = self.repo_mediator

        # -----------------------------------------------------------------------------------------------------------------
        # WipCtl v3 test data
        # -----------------------------------------------------------------------------------------------------------------

        def tid(name: str) -> int:
            return int(self.task_repo.get_id_from_name_as_str(name))

        def tids(names: list[str]) -> list[int]:
            return [int(self.task_repo.get_id_from_name_as_str(name)) for name in names]

        # # Create V3 WQ row FIRST
        # wq_id = 10  # use a unique ID not colliding with v1
        #
        # # Define lists
        # wip_tasks = [
        #     "text importer",
        #     "WIP Controller V1 inbetriebnahme"
        # ]
        #
        # backlog_tasks = [
        #     "Manual (NFS on PVE)",
        #     "Kanboard with CAP",
        #     "Employer market research"
        # ]
        #
        # personal_tasks = [
        #     "Sun bathe",
        #     "Exercise"
        # ]
        #
        # wip_ids = tids(wip_tasks)
        # backlog_ids = tids(backlog_tasks)
        # personal_ids = tids(personal_tasks)

        # todo: create node_type assignments for these groups

        self.app_state_repo.set_window_dimensions_and_position(1498, 864, 1457, 357)
        self.task_hierarchy_change_publisher.publish()
