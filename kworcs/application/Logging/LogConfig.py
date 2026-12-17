import os
import shutil
from dataclasses import dataclass, field
import logging
from importlib import resources
from pathlib import Path

import yaml

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.Logging.LogCategories import LogCategory


@dataclass(frozen=True)
class LoggerConfig:
    enabled: bool = True
    level: str = "DEBUG"
    categories: frozenset[LogCategory] | None = None

    def accepts_category(self, category: LogCategory) -> bool:
        if self.categories is None:
            return True

        return category in self.categories


@dataclass(frozen=True)
class LogProfile:
    default_level: str = "WARNING"
    loggers: dict[str, LoggerConfig] = field(default_factory=dict)


@dataclass(frozen=True)
class LogConfig:

    enabled: bool = True
    active_profiles: list[str] = field(
        default_factory=lambda: ["normal"]
    )
    profiles: dict[str, LogProfile] = field(default_factory=dict)

    @classmethod
    def from_yaml(cls, path):

        with Path(path).open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        # ------------------------------------------------------------
        # Active profiles
        # ------------------------------------------------------------

        active_profiles = data.get("active_profiles", ["normal"])

        # Allow:
        #
        # active_profiles: normal
        #
        # as well as:
        #
        # active_profiles:
        #   - normal
        #   - fsm
        #
        if isinstance(active_profiles, str):
            active_profiles = [active_profiles]

        if not isinstance(active_profiles, list):
            raise ValueError(
                "active_profiles must be a string or a list of strings"
            )

        if not all(isinstance(name, str) for name in active_profiles):
            raise ValueError(
                "active_profiles must contain only strings"
            )

        # ------------------------------------------------------------
        # Profiles
        # ------------------------------------------------------------

        profiles = {}

        raw_profiles = data.get("profiles", {})

        if not isinstance(raw_profiles, dict):
            raise ValueError(
                "'profiles' must be a mapping"
            )

        for profile_name, profile_data in raw_profiles.items():

            if not isinstance(profile_data, dict):
                raise ValueError(
                    f"Logging profile '{profile_name}' must be a mapping"
                )

            loggers = {}

            raw_loggers = profile_data.get("loggers", {})

            if not isinstance(raw_loggers, dict):
                raise ValueError(
                    f"'loggers' in profile '{profile_name}' "
                    "must be a mapping"
                )

            for logger_name, logger_data in raw_loggers.items():

                if not isinstance(logger_data, dict):
                    raise ValueError(
                        f"Logger configuration '{logger_name}' "
                        f"in profile '{profile_name}' must be a mapping"
                    )

                categories = logger_data.get("categories")

                if categories is not None:
                    if not isinstance(categories, list):
                        raise ValueError(
                            f"'categories' for logger '{logger_name}' "
                            "must be a list"
                        )

                    try:
                        categories = frozenset(
                            LogCategory(category)
                            for category in categories
                        )
                    except ValueError as exc:
                        raise ValueError(
                            f"Unknown log category in logger "
                            f"'{logger_name}' in profile "
                            f"'{profile_name}': {exc}"
                        ) from exc

                loggers[logger_name] = LoggerConfig(
                    enabled=logger_data.get("enabled", True),
                    level=logger_data.get("level", "DEBUG"),
                    categories=categories,
                )

            profiles[profile_name] = LogProfile(
                default_level=profile_data.get(
                    "default_level",
                    "WARNING",
                ),
                loggers=loggers,
            )

        # ------------------------------------------------------------
        # Validate active profiles
        # ------------------------------------------------------------

        unknown_profiles = [
            name
            for name in active_profiles
            if name not in profiles
        ]

        if unknown_profiles:
            raise ValueError(
                f"Unknown logging profile(s): {unknown_profiles}. "
                f"Available profiles: {list(profiles.keys())}"
            )

        # ------------------------------------------------------------
        # Construct immutable configuration
        # ------------------------------------------------------------

        return cls(
            enabled=data.get("enabled", True),
            active_profiles=active_profiles,
            profiles=profiles,
        )

    def get_active_profiles(self) -> list[LogProfile]:

        return [
            self.profiles[profile_name]
            for profile_name in self.active_profiles
        ]

    def find_logger_configs(
        self,
        logger_name: str,
    ) -> list[LoggerConfig]:

        configs = []

        for profile in self.get_active_profiles():

            matching_names = [
                name
                for name in profile.loggers
                if (
                    logger_name == name
                    or logger_name.startswith(name + ".")
                )
            ]

            if not matching_names:
                continue

            longest_name = max(
                matching_names,
                key=len,
            )

            configs.append(
                profile.loggers[longest_name]
            )

        return configs

    def is_enabled(
        self,
        logger_name: str,
        level: int,
        category: LogCategory = LogCategory.GENERAL,
    ) -> bool:

        if not self.enabled:
            return False

        configs = self.find_logger_configs(logger_name)

        if not configs:
            return False

        # A logger is enabled only if every matching profile
        # allows it.
        if not all(config.enabled for config in configs):
            return False

        # The most specific configured level is taken from the
        # last active profile.
        configured_level = getattr(
            logging,
            configs[-1].level.upper(),
        )

        if level < configured_level:
            return False

        # Category handling:
        #
        # None means "all categories".
        #
        # When multiple profiles specify categories, the union
        # of those categories is accepted.
        configured_categories = [
            config.categories
            for config in configs
            if config.categories is not None
        ]

        if not configured_categories:
            return True

        accepted_categories = set().union(
            *configured_categories
        )

        return category in accepted_categories


    @classmethod
    def merge_missing_keys(cls, defaults: dict, user: dict, path: str = "") -> bool:
        """
        Recursively adds keys from defaults into user.

        Returns True if anything was added.
        """
        changed = False

        for key, value in defaults.items():

            current_path = f"{path}.{key}" if path else key

            if key not in user:
                user[key] = value
                logger = logging.getLogger(__name__)
                logger.warning("Added missing config key '%s'", current_path)
                changed = True

            elif isinstance(value, dict) and isinstance(user[key], dict):
                if cls.merge_missing_keys(value, user[key], current_path):
                    changed = True

        return changed

    @classmethod
    def resolve_test_config(cls):
        test_config_in_src = resources.files("kworcs.infrastructure.config").joinpath("test", "log_config.yml")
        return cls.from_yaml(test_config_in_src)

    @classmethod
    def resolve_dev_config(cls):
        # dev always runs from app.config in src
        dev_config_in_src = resources.files("kworcs.infrastructure.config").joinpath("dev", "log_config.yml")
        return cls.from_yaml(dev_config_in_src)

        # dev_config_in_src = resources.files("kworcs.infrastructure.config").joinpath("dev", "config.yml")
        # with dev_config_in_src.open("r", encoding="utf-8") as f: data = yaml.safe_load(f) or {}
        # return cls.from_dict( data, config_path=dev_config_in_src)

    @classmethod
    def resolve_installation_config(cls, environment_paths: EnvironmentPaths):
        log_config_in_fs = environment_paths.log_config_path
        if not os.path.exists(environment_paths.log_config_path):
            # create from source config
            log_config_in_src = resources.files("kworcs.infrastructure.config.app").joinpath("log_config.yml")

            # Copy the packaged config on first run
            with (
                log_config_in_src.open("rb") as src,
                log_config_in_fs.open("wb") as dst,
            ):
                shutil.copyfileobj(src, dst)

        return cls.from_yaml(log_config_in_fs)



# from dataclasses import dataclass, field
# import logging
# from pathlib import Path
#
# import yaml
#
# from kworcs.application.Logging.LogCategories import LogCategory
#
#
# @dataclass(frozen=True)
# class LoggerConfig:
#     enabled: bool = True
#     level: str = "INFO"
#     categories: frozenset[LogCategory] | None = None
#
#     def accepts_category(self, category: LogCategory) -> bool:
#         if self.categories is None:
#             return True
#
#         return category in self.categories
#
#
# @dataclass(frozen=True)
# class LogProfile:
#     default_level: str = "WARNING"
#     loggers: dict[str, LoggerConfig] = field(default_factory=dict)
#
#
# @dataclass(frozen=True)
# class LogConfig:
#     enabled: bool = True
#     active_profiles: list[str] = field(
#         default_factory=lambda: ["normal"]
#     )
#     profiles: dict[str, LogProfile] = field(default_factory=dict)
#
#     @classmethod
#     def from_yaml(cls, path):
#         with Path(path).open("r", encoding="utf-8") as f:
#             data = yaml.safe_load(f) or {}
#
#         profiles = {}
#
#         for profile_name, profile_data in data.get("profiles", {}).items():
#             loggers = {}
#
#             for logger_name, logger_data in profile_data.get(
#                     "loggers", {}
#             ).items():
#
#                 categories = logger_data.get("categories")
#
#                 if categories is not None:
#                     categories = frozenset(
#                         LogCategory(category)
#                         for category in categories
#                     )
#
#                 loggers[logger_name] = LoggerConfig(
#                     enabled=logger_data.get("enabled", True),
#                     level=logger_data.get("level", "INFO"),
#                     categories=categories,
#                 )
#
#             profiles[profile_name] = LogProfile(
#                 default_level=profile_data.get(
#                     "default_level",
#                     "WARNING",
#                 ),
#                 loggers=loggers,
#             )
#
#         active_profiles = data.get(
#             "active_profiles",
#             ["normal"],
#         )
#
#         if isinstance(active_profiles, str):
#             active_profiles = [active_profiles]
#
#         unknown_profiles = [
#             name
#             for name in active_profiles
#             if name not in profiles
#         ]
#
#         if unknown_profiles:
#             raise ValueError(
#                 f"Unknown logging profile(s): {unknown_profiles}"
#             )
#
#         return cls(
#             enabled=data.get("enabled", True),
#             active_profiles=active_profiles,
#             profiles=profiles,
#         )
#
#     # @classmethod
#     # def from_yaml(cls, path):
#     #     with Path(path).open("r", encoding="utf-8") as f:
#     #         data = yaml.safe_load(f) or {}
#     #
#     #     profiles = {}
#     #
#     #     for profile_name, profile_data in data.get(
#     #         "profiles", {}
#     #     ).items():
#     #         loggers = {}
#     #
#     #         for logger_name, logger_data in profile_data.get(
#     #             "loggers", {}
#     #         ).items():
#     #             categories = logger_data.get("categories")
#     #
#     #             if categories is not None:
#     #                 categories = frozenset(
#     #                     LogCategory(category)
#     #                     for category in categories
#     #                 )
#     #
#     #             loggers[logger_name] = LoggerConfig(
#     #                 enabled=logger_data.get("enabled", True),
#     #                 level=logger_data.get("level", "INFO"),
#     #                 categories=categories,
#     #             )
#     #
#     #         profiles[profile_name] = LogProfile(
#     #             default_level=profile_data.get(
#     #                 "default_level",
#     #                 "WARNING",
#     #             ),
#     #             loggers=loggers,
#     #         )
#     #
#     #     active_profiles = data.get(
#     #         "active_profiles",
#     #         ["normal"],
#     #     )
#     #
#     #     # Allow a single string for backwards compatibility.
#     #     if isinstance(active_profiles, str):
#     #         active_profiles = [active_profiles]
#     #
#     #     return cls(
#     #         enabled=data.get("enabled", True),
#     #         active_profiles=active_profiles,
#     #         profiles=profiles,
#     #     )
#
#     def get_active_profiles(self) -> list[LogProfile]:
#         result = []
#
#         for profile_name in self.active_profiles:
#             try:
#                 result.append(self.profiles[profile_name])
#             except KeyError:
#                 raise ValueError(
#                     f"Unknown logging profile: {profile_name}"
#                 )
#
#         return result
#
#     def find_logger_config(
#         self,
#         logger_name: str,
#     ) -> LoggerConfig | None:
#
#         matching_configs = []
#
#         for profile in self.get_active_profiles():
#             matching_names = [
#                 name
#                 for name in profile.loggers
#                 if (
#                     logger_name == name
#                     or logger_name.startswith(name + ".")
#                 )
#             ]
#
#             if matching_names:
#                 longest_name = max(
#                     matching_names,
#                     key=len,
#                 )
#
#                 matching_configs.append(
#                     profile.loggers[longest_name]
#                 )
#
#         if not matching_configs:
#             return None
#
#         return self._merge_logger_configs(matching_configs)
#
#     @staticmethod
#     def _merge_logger_configs(
#         configs: list[LoggerConfig],
#     ) -> LoggerConfig:
#
#         enabled = all(
#             config.enabled
#             for config in configs
#         )
#
#         level = configs[-1].level
#
#         category_sets = [
#             config.categories
#             for config in configs
#             if config.categories is not None
#         ]
#
#         if not category_sets:
#             categories = None
#         else:
#             categories = frozenset().union(
#                 *category_sets
#             )
#
#         return LoggerConfig(
#             enabled=enabled,
#             level=level,
#             categories=categories,
#         )
#
#     def is_enabled(
#         self,
#         logger_name: str,
#         level: int,
#         category: LogCategory = LogCategory.GENERAL,
#     ) -> bool:
#
#         if not self.enabled:
#             return False
#
#         config = self.find_logger_config(logger_name)
#
#         # Unconfigured loggers are disabled.
#         if config is None:
#             return False
#
#         if not config.enabled:
#             return False
#
#         configured_level = getattr(
#             logging,
#             config.level.upper(),
#         )
#
#         if level < configured_level:
#             return False
#
#         return config.accepts_category(category)
#
#
# # from dataclasses import dataclass, field
# # import logging
# # from pathlib import Path
# #
# # import yaml
# #
# # from kworcs.application.Logging.LogCategories import LogCategory
# #
# #
# # @dataclass(frozen=True)
# # class LoggerConfig:
# #     enabled: bool = True
# #     level: str = "INFO"
# #     categories: frozenset[LogCategory] | None = None
# #
# #     def accepts_category(self, category: LogCategory) -> bool:
# #         # No category restriction means all categories are enabled.
# #         if self.categories is None:
# #             return True
# #
# #         return category in self.categories
# #
# #
# # @dataclass(frozen=True)
# # class LogProfile:
# #     default_level: str = "WARNING"
# #     loggers: dict[str, LoggerConfig] = field(default_factory=dict)
# #
# #
# # @dataclass(frozen=True)
# # class LogConfig:
# #     enabled: bool = True
# #     active_profiles: str = "normal"
# #     profiles: dict[str, LogProfile] = field(default_factory=dict)
# #
# #     @classmethod
# #     def from_yaml(cls, path):
# #         with Path(path).open("r", encoding="utf-8") as f:
# #             data = yaml.safe_load(f) or {}
# #
# #         profiles = {}
# #
# #         for profile_name, profile_data in data.get("profiles", {}).items():
# #             loggers = {}
# #
# #             for logger_name, logger_data in profile_data.get(
# #                 "loggers", {}
# #             ).items():
# #                 categories = logger_data.get("categories")
# #
# #                 if categories is not None:
# #                     categories = frozenset(
# #                         LogCategory(category)
# #                         for category in categories
# #                     )
# #
# #                 loggers[logger_name] = LoggerConfig(
# #                     enabled=logger_data.get("enabled", True),
# #                     level=logger_data.get("level", "INFO"),
# #                     categories=categories,
# #                 )
# #
# #             profiles[profile_name] = LogProfile(
# #                 default_level=profile_data.get(
# #                     "default_level",
# #                     "WARNING",
# #                 ),
# #                 loggers=loggers,
# #             )
# #
# #         return cls(
# #             enabled=data.get("enabled", True),
# #             active_profiles=data.get("active_profiles", "normal"),
# #             profiles=profiles,
# #         )
# #
# #     def get_active_profile(self) -> LogProfile:
# #         try:
# #             return self.profiles[self.active_profiles]
# #         except KeyError:
# #             raise ValueError(
# #                 f"Unknown logging profile: {self.active_profiles}"
# #             )
# #
# #     def find_logger_config(self, logger_name: str):
# #         profile = self.get_active_profile()
# #
# #         matching_names = [
# #             name
# #             for name in profile.loggers
# #             if (
# #                 logger_name == name
# #                 or logger_name.startswith(name + ".")
# #             )
# #         ]
# #
# #         if not matching_names:
# #             return None
# #
# #         longest_name = max(matching_names, key=len)
# #
# #         return profile.loggers[longest_name]
# #
# #     def is_enabled(
# #         self,
# #         logger_name: str,
# #         level: int,
# #         category: LogCategory = LogCategory.GENERAL,
# #     ) -> bool:
# #
# #         if not self.enabled:
# #             return False
# #
# #         config = self.find_logger_config(logger_name)
# #
# #         # Unconfigured loggers are disabled.
# #         if config is None:
# #             return False
# #
# #         if not config.enabled:
# #             return False
# #
# #         configured_level = getattr(
# #             logging,
# #             config.level.upper(),
# #         )
# #
# #         if level < configured_level:
# #             return False
# #
# #         return config.accepts_category(category)
# #
# #
# # # from dataclasses import dataclass, field
# # # import logging
# # # from pathlib import Path
# # # import yaml
# # #
# # #
# # # @dataclass(frozen=True)
# # # class LoggerConfig:
# # #     enabled: bool = True
# # #     level: str = "INFO"
# # #
# # #
# # # @dataclass(frozen=True)
# # # class LogConfig:
# # #     enabled: bool = True
# # #     default_level: str = "INFO"
# # #     loggers: dict[str, LoggerConfig] = field(default_factory=dict)
# # #
# # #     @classmethod
# # #     def from_yaml(cls, path):
# # #         with Path(path).open("r", encoding="utf-8") as f:
# # #             data = yaml.safe_load(f) or {}
# # #
# # #         loggers = {
# # #             name: LoggerConfig(**config)
# # #             for name, config in data.get("loggers", {}).items()
# # #         }
# # #
# # #         return cls(
# # #             enabled=data.get("enabled", True),
# # #             default_level=data.get("default_level", "INFO"),
# # #             loggers=loggers,
# # #         )
# # #
# # #     def find_logger_config(self, logger_name: str):
# # #         matching_names = [
# # #             name
# # #             for name in self.loggers
# # #             if logger_name == name or logger_name.startswith(name + ".")
# # #         ]
# # #
# # #         if not matching_names:
# # #             return None
# # #
# # #         longest_name = max(matching_names, key=len)
# # #         return self.loggers[longest_name]
# # #
# # #     def is_enabled(self, logger_name: str, level: int) -> bool:
# # #         config = self.find_logger_config(logger_name)
# # #
# # #         if config is None:
# # #             return False
# # #
# # #         configured_level = getattr(logging, config.level.upper())
# # #
# # #         return config.enabled and level >= configured_level
# # #
# # #     # def is_enabled(self, logger_name: str, level: int) -> bool:
# # #     #     config = self.find_logger_config(logger_name)
# # #     #
# # #     #     if config is None:
# # #     #         return False
# # #     #
# # #     #     return config.enabled and level >= config.level