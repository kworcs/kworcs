import logging
from dataclasses import dataclass
import traceback

from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.application.Events.ErrorEvent import ErrorEvent
from kworcs.application.Exceptions.Exceptions import ValidationError
from kworcs.application.Exceptions.ValidationException import ValidationException
from kworcs.domain.use_cases.app.SetLastSeenPulse import SetLastSeenPulse
from kworcs.domain.use_cases.task.SetSelectedTask import SetSelectedTask
from kworcs.domain.use_cases.post_fsm.Absent import Absent
from kworcs.domain.use_cases.post_fsm.ResumeFromAbsent import ResumeFromAbsent
from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator
from kworcs.infrastructure.events.EventBus import EventBus


DONT_LOG_USE_CASES = {
    SetLastSeenPulse,
}

DEBUG_USE_CASES = {
    Absent,
    ResumeFromAbsent,
    SetSelectedTask,
}


@dataclass
class UseCaseExecutor:
    repo_mediator: RepoMediator
    event_bus: EventBus
    environment: Environment

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    def set_container(self, container):
        self._container = container

    def execute(self, command_cls, *args, **kwargs):
        """
        Execute a UseCase.

        In TEST environment, exceptions are deliberately allowed to propagate
        so that tests fail normally.

        In all other environments, exceptions escaping the UseCase execution
        boundary are converted into ErrorEvents after attempting a rollback.
        """
        if self.environment == Environment.TEST:
            return self._execute(command_cls, *args, **kwargs)

        try:
            return self._execute(command_cls, *args, **kwargs)

        except ValidationException as exception:
            self._handle_validation_error(exception)

        except ValidationError as exception:
            self._handle_validation_error(exception)

        except Exception as exception:
            self._handle_unexpected_error(
                command_cls,
                args,
                kwargs,
                exception,
            )

        return None

    def _execute(self, command_cls, *args, **kwargs):
        command = self.resolve_any(self._container, command_cls)

        self._log_execution(command_cls, args, kwargs)

        result = command.execute(*args, **kwargs)

        #if self.environment != Environment.TEST:
        self.repo_mediator.commit()

        return result

    def _handle_validation_error(self, exception):
        error_event = ErrorEvent(
            title="Validation Error",
            message=str(exception)
        )

        self._rollback_and_publish(error_event)

    def _handle_unexpected_error(
            self,
            command_cls,
            args,
            kwargs,
            exception,
    ):
        self.logger.exception(
            "Unhandled exception while executing %s args=%r kwargs=%r",
            command_cls.__name__,
            args,
            kwargs,
        )

        error_event = ErrorEvent(
            title="Unexpected Error",
            message=str(exception),
            exception=exception,
            traceback=traceback.format_exc(),
        )

        self._rollback_and_publish(error_event)

    def _rollback_and_publish(self, error_event):
        try:
            self.repo_mediator.rollback()

        except Exception:
            self.logger.exception(
                "Failed to rollback after UseCase error"
            )

        try:
            self.event_bus.publish(error_event)

        except Exception:
            self.logger.exception(
                "Failed to publish ErrorEvent after UseCase error"
            )

    def _log_execution(self, command_cls, args, kwargs):
        log_message = command_cls.__name__

        arguments = self._format_execution_arguments(args, kwargs)

        if arguments:
            log_message += arguments

        if command_cls in DEBUG_USE_CASES:
            self.logger.debug(log_message)

        elif command_cls in DONT_LOG_USE_CASES:
            pass

        else:
            self.logger.info(log_message)

    def resolve_any(self, container, cls):
        return container.resolve(cls)

    def _format_execution_arguments(self, args, kwargs):
        parts = []

        meaningful_args = [
            arg
            for arg in args
            if arg is not None
        ]

        if meaningful_args:
            if len(meaningful_args) == 1:
                parts.append(
                    f"args={self._format_value(meaningful_args[0])}"
                )
            else:
                parts.append(
                    "args=["
                    + ", ".join(
                        self._format_value(arg)
                        for arg in meaningful_args
                    )
                    + "]"
                )

        if kwargs:
            formatted_kwargs = ", ".join(
                f"{key}:{self._format_value(value)}"
                for key, value in kwargs.items()
            )
            parts.append(
                f"kwargs={formatted_kwargs}"
            )

        parenthesis_values = ", ".join(parts)

        return f"({parenthesis_values})"

    def _format_value(self, value):
        if value is None:
            return "None"

        if hasattr(value, "__dict__"):
            class_name = type(value).__name__
            values = vars(value)

            if values:
                attributes = ", ".join(
                    f"{key}={self._format_value(val)}"
                    for key, val in values.items()
                )
                return f"{class_name}({attributes})"

            return class_name

        return repr(value)
