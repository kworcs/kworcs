import yaml

from kworcs.application.i18n.Pfälzisch_dialect.DialectTransformer import DialectTransformer
from kworcs.infrastructure.config.AppConfig import AppConfig
from importlib.resources import as_file, files

class Localizer:

    def setLanguageAndDialect(self, language, dialect_transformer=None):
        self.language = language
        self.dialect_transformer = dialect_transformer
        self.english = self.load_translation("English")
        self.local_language = self.load_translation(self.language)
        if self.dialect_transformer and self.dialect_transformer.dialect.strip() != "":
            self._transform_translation_hierarchy(self.local_language)

        self.english_to_localised_period_units_map = self.local_language["periods"]["units"]
        self.localised_to_english_period_units_map = {
            localized: key
            for key, localized in self.english_to_localised_period_units_map.items()
        }

        self.english_units = self.local_language["periods"]["english_units"]

    def _transform_translation_hierarchy(self, value):
        if isinstance(value, dict):
            for k, v in value.items():
                value[k] = self._transform_translation_hierarchy(v)
            return value

        if isinstance(value, list):
            return [self._transform_translation_hierarchy(v) for v in value]

        if isinstance(value, str):
            return self.dialect_transformer.transform(value)

        return value

    def local_to_english_period(self, value: str) -> str:
        for english, local in self.english_to_localised_period_units_map.items():
            if local == value:
                return english
        raise ValueError(f"Unknown period unit: {value!r}")

    def to_english_period(self, value: str) -> str:
        try:
            return self.localised_to_english_period_units_map[value]
        except KeyError:
            raise ValueError(f"Unknown period unit: {value!r}")


    def to_localised_period(self, value: str) -> str:
        try:
            return self.english_to_localised_period_units_map[value]
        except KeyError:
            raise ValueError(f"Unknown period unit: {value!r}")

    def lookup(self, translations, key: str) -> str:
        value = translations

        for part in key.split("."):
            if not isinstance(value, dict):
                raise TypeError(
                    f"'{key}' descends into a non-dictionary value."
                )

            if part not in value:
                raise KeyError(
                    f"Translation key '{key}' not found (missing '{part}')."
                )

            value = value[part]

        if not isinstance(value, str):
            raise TypeError(
                f"'{key}' does not resolve to a string."
            )

        return value

    def t(self, key: str, **kwargs):
        # TODO: catch KeyError, and inform that a keyword (value to be inserted into localised text) is expected to the localisation which wasnt provided
        try:
            value = self.lookup(self.local_language, key)
        except Exception as e:
            value = self.lookup(self.english, key)

        value = value.format(**kwargs)

        if self.dialect and self.dialect_transformer:
            value = self.dialect_transformer.transform(value)

        return value

    def load_translation(self, language: str):
        with as_file(files("kworcs.application.i18n").joinpath(f"{language}.yml")) as path:
            with open(path, encoding="utf-8") as f:
                return yaml.safe_load(f)

class AppLocalizer(Localizer):
    def __init__(self, app_config: AppConfig = None,):
        self.language = app_config.detect_language()
        if app_config.app_dialect:
            self.dialect = app_config.app_dialect
            self.dialect_transformer = DialectTransformer(app_config.app_dialect)
        else:
            self.dialect = None
            self.dialect_transformer = None
        self.setLanguageAndDialect(self.language, self.dialect_transformer)
class VaultLocalizer(Localizer):
    def __init__(self, app_config: AppConfig = None):
        self.language = app_config.detect_language()
        if app_config.vault_dialect:
            self.dialect = app_config.vault_dialect
            self.dialect_transformer = DialectTransformer(app_config.vault_dialect)
        else:
            self.dialect = None
            self.dialect_transformer = None
        self.setLanguageAndDialect(self.language, self.dialect_transformer)