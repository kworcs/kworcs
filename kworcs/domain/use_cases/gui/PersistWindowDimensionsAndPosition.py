from dataclasses import dataclass

from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class PersistWindowDimensionsAndPosition():
    app_state_repo : AppStateRepo
    event_bus : EventBus
    def execute(self, width, height, x, y):
        self.app_state_repo.set_window_dimensions_and_position(width, height, x, y)