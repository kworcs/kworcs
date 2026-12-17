from dataclasses import dataclass

from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.infrastructure.events.EventBus import EventBus

@dataclass(frozen=True)
class ThemeChangedPublisher:
    event_bus: EventBus
    theme_mgr: ThemeMgr

    def publish(self):
        self.event_bus.publish(
            ThemeChanged(
                theme_name=self.theme_mgr.get_theme(),
                theme_cols=self.theme_mgr.get_chart_theme()
            )
        )