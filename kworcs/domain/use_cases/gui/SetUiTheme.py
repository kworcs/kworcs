from dataclasses import dataclass

from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.domain.event_publishers.ThemeChangedPublisher import ThemeChangedPublisher
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class SetUiTheme:
    app_state_repo : AppStateRepo
    theme_mgr : ThemeMgr
    theme_changed_publisher: ThemeChangedPublisher

    def execute(self, theme_name: str):
        self.app_state_repo.set_ui_theme(theme_name)
        self.theme_mgr.set_theme(theme_name)
        self.theme_changed_publisher.publish()