import inspect
import tkinter as tk
from typing import Any

import punq


class WidgetFactory:
    """
    Creates Tk widgets with dependency injection.

    Tk widget dependencies are supplied from the parent argument.
    Application dependencies are resolved from the DI container.
    """

    def __init__(self, container: punq.Container):
        self._container = container

    def create(
        self,
        widget_cls: type,
        parent: tk.Misc,
        **overrides: Any
    ):
        """
        Create a widget instance.

        Parameters:
            widget_cls:
                The widget class to instantiate.

            parent:
                Parent Tk widget. Injected into any constructor parameter
                annotated as a Tk widget.

            overrides:
                Explicit constructor arguments that should override DI.

        Example:

            self.planning_tab = widget_factory.create(
                PlanningTab,
                self.notebook
            )
        """

        constructor = inspect.signature(widget_cls.__init__)

        kwargs = {}

        for name, parameter in constructor.parameters.items():

            # Ignore self
            if name == "self":
                continue

            if parameter.kind in (
                    inspect.Parameter.VAR_POSITIONAL,
                    inspect.Parameter.VAR_KEYWORD,
            ):
                continue

            # Explicit values always take precedence
            if name in overrides:
                kwargs[name] = overrides[name]
                continue

            annotation = parameter.annotation

            # Inject Tk widgets
            if self._is_tk_widget(annotation):
                kwargs[name] = parent
                continue

            # Inject application dependencies
            if annotation is not inspect.Parameter.empty:
                kwargs[name] = self._container.resolve(annotation)
                continue

            # No annotation and no override
            if parameter.default is not inspect.Parameter.empty:
                continue

            raise TypeError(
                f"Cannot resolve constructor parameter "
                f"'{name}' for {widget_cls.__name__}"
            )

        return widget_cls(**kwargs)

    @staticmethod
    def _is_tk_widget(annotation: type) -> bool:
        """
        Determine whether a constructor parameter expects a Tk widget.
        """

        try:
            return issubclass(annotation, tk.Misc)
        except TypeError:
            return False

