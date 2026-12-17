from dataclasses import dataclass

from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo

@dataclass
class DomainBootstrapper:
    app_query: AppQuery
    projection_repo: DomainRepo
    app_state : AppStateRepo
    app_config : AppConfig
    environment: Environment

    def execute(self):
        if self.environment == Environment.TEST:
            return
        if self.app_query.get_projected_domain_hierarchy() is not None:
            return
        # if self.projection_repo.has_any():
        #     return

        my_work_id = self.projection_repo.add_domain(
            name="My Work",
            parent_id=None,
        )

        # projects_id = self.projection_repo.add_projection(
        #     name="Projects",
        #     parent_id=my_work_id,
        # )
        #
        # self.projection_repo.add_projection(
        #     name="Personal",
        #     parent_id=my_work_id,
        # )
        #
        # self.projection_repo.add_projection(
        #     name="Someday",
        #     parent_id=my_work_id,
        # )

        self.app_state.set_kvp_int("domain_id", my_work_id)
