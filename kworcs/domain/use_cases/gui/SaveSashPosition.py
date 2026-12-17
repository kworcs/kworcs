from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class SaveSashPosition:
    app_state_repo : AppStateRepo
    event_bus : EventBus
    def execute(self, sash_pos):
        self.app_state_repo.set_tasks_split_sash(sash_pos)