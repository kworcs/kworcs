from dataclasses import dataclass

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.Events.publishers.LanguageChangedPublisher import LanguageChangedPublisher
from kworcs.infrastructure.config.AppConfig import AppConfig


@dataclass(frozen=True)
class SetSelectedVaultLanguage():
    app_config: AppConfig
    language_changed_publisher: LanguageChangedPublisher
    environment_paths: EnvironmentPaths

    def execute(self, language, dialect = None):
        self.app_config.set_selected_vault_language(language)
        self.app_config.set_vault_dialect(dialect)
        self.app_config.save(self.environment_paths)
        self.language_changed_publisher.publish()
