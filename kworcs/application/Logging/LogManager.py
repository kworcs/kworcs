import logging
import os
import sys
import threading
from dataclasses import dataclass
from enum import Enum, auto
from datetime import datetime
from pathlib import Path

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.Logging.ConfiguredLoggerFilter import ConfiguredLoggerFilter
from kworcs.application.Logging.LogConfig import LogConfig


class LogSource(Enum):
    LOGGING = auto()
    STDOUT = auto()
    STDERR = auto()


@dataclass(frozen=True)
class LogEntry:
    source: LogSource
    level: int | None
    message: str


class StreamSink:
    def __init__(self, manager, source, original):
        self.manager = manager
        self.source = source
        self.original = original

    def write(self, text):
        self.original.write(text)

        if text:
            self.manager.append_stream(
                self.source,
                text
            )

    def flush(self):
        self.original.flush()


class BufferingLogHandler(logging.Handler):
    """
    Logging handler that stores formatted log records in the
    Kworcs session log and in the in-memory entry buffer.
    """

    def __init__(self, manager):
        super().__init__()
        self.manager = manager

    def emit(self, record):
        self.manager.append_log(
            record.levelno,
            self.format(record)
        )


class SessionLog:
    def __init__(self, path):
        self.file = open(
            path,
            "a",
            encoding="utf-8"
        )

    def write(self, text):
        self.file.write(text)
        self.file.flush()

    def close(self):
        self.file.close()


class LogManager:
    def __init__(
        self,
        environment_paths: EnvironmentPaths,
        log_config: LogConfig,
    ):
        self.log_config = log_config
        self.log_dir = environment_paths.log_dir

        log_dir_path = Path(self.log_dir)
        log_dir_path.mkdir(
            parents=True,
            exist_ok=True
        )

        logpath = os.path.join(
            self.log_dir,
            datetime.now().strftime("%Y-%m-%d_%H-%M-%S.log")
        )

        self.session_log = SessionLog(logpath)

        self._lock = threading.Lock()
        self._entries = []

        # Preserve the original streams so they can be restored on shutdown.
        self._original_stdout = sys.stdout
        self._original_stderr = sys.stderr

        self.stdout = StreamSink(
            self,
            LogSource.STDOUT,
            self._original_stdout
        )

        self.stderr = StreamSink(
            self,
            LogSource.STDERR,
            self._original_stderr
        )

        self.formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%H:%M:%S"
        )

        # One filter instance shared by both logging destinations.
        self.configured_logger_filter = ConfiguredLoggerFilter(self.log_config)

        # Persistent Kworcs session log.
        self.handler = BufferingLogHandler(self)
        self.handler.setFormatter(self.formatter)
        self.handler.addFilter(
            self.configured_logger_filter
        )

        # Console output.
        self.console_handler = logging.StreamHandler(
            self._original_stdout
        )
        self.console_handler.setFormatter(self.formatter)
        self.console_handler.addFilter(
            self.configured_logger_filter
        )

        self.logger = logging.getLogger(__name__)

        self.initialise()

    def initialise(self):
        print("Initialising LogManager")

        sys.stdout = self.stdout
        sys.stderr = self.stderr

        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)

        # Kworcs owns the application-level root logging configuration.
        #
        # Remove handlers installed by Python, libraries, PyCharm,
        # basicConfig(), or earlier application startup code.
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
            handler.close()

        root_logger.addHandler(self.handler)
        root_logger.addHandler(self.console_handler)

        self.logger.info("LogManager initialised")

    def shutdown(self):
        root_logger = logging.getLogger()

        root_logger.removeHandler(self.handler)
        root_logger.removeHandler(self.console_handler)

        self.handler.close()
        self.console_handler.close()

        sys.stdout = self._original_stdout
        sys.stderr = self._original_stderr

        self.session_log.close()

    def _append(self, entry):
        with self._lock:
            self._entries.append(entry)
            self.session_log.write(entry.message)

    def append_stream(self, source, message):
        self._append(
            LogEntry(
                source,
                None,
                message
            )
        )

    def append_log(self, level, message):
        self._append(
            LogEntry(
                LogSource.LOGGING,
                level,
                message + "\n"
            )
        )

    def get_entries_since(self, index):
        with self._lock:
            next_index = len(self._entries)

            return (
                self._entries[index:next_index],
                next_index
            )
