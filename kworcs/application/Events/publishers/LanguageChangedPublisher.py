from dataclasses import dataclass

from kworcs.application.Events.LanguageChanged import LanguageChanged
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.events.EventBus import EventBus


@dataclass(frozen=True)
class LanguageChangedPublisher:
    app_config: AppConfig
    event_bus: EventBus
    def publish(self):
        #language = self.app_config.detect_language()
        self.event_bus.publish(LanguageChanged())