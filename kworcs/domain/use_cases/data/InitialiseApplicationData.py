from dataclasses import dataclass

from kworcs.application.Events.publishers.AppDimensionsChangePublisher import AppDimensionsChangePublisher
from kworcs.domain.event_publishers.ThemeChangedPublisher import ThemeChangedPublisher

@dataclass(frozen=True)
class InitialiseApplicationData:
    app_dimensions_change_publisher : AppDimensionsChangePublisher
    theme_changed_publisher: ThemeChangedPublisher

    def execute(self):
        self.app_dimensions_change_publisher.publish()
        self.theme_changed_publisher.publish()

