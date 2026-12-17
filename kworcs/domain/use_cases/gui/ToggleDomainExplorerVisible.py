from dataclasses import dataclass

from kworcs.domain.event_publishers.DomainExplorerPublisher import DomainExplorerPublisher
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo

@dataclass(frozen=True)
class ToggleDomainExplorerVisible:
    app_state_repo: AppStateRepo
    domain_explorer_publisher: DomainExplorerPublisher

    def execute(self):
        is_visible = self.app_state_repo.get_domain_explorer_visible()
        is_visible = not is_visible
        self.app_state_repo.set_domain_explorer_visible(is_visible)
        self.domain_explorer_publisher.publish(
            new_value=is_visible
        )