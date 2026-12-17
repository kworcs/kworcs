from dataclasses import dataclass

from kworcs.application.Events.AppDimensionsChanged import AppDimensionsChanged
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class AppDimensionsChangePublisher:
    app_state_repo: AppStateRepo
    event_bus: EventBus
    def publish(self):
        (window_size_width, window_size_height, window_x_pos, window_y_pos) = self.app_state_repo.get_window_dimensions_and_position()
        self.event_bus.publish(
            AppDimensionsChanged(window_size_width, window_size_height, window_x_pos, window_y_pos)
        )