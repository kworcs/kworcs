import logging

from kworcs.infrastructure.events.dispatcher.ImmediateDispatcher import ImmediateDispatcher
from kworcs.infrastructure.events.dispatcher.InvocationDispatcher import InvocationDispatcher

class EventBus:

    def __init__(self):
        self._subscribers = {}
        self._default_dispatcher = ImmediateDispatcher()
        self.logger = logging.getLogger(__name__)

    def unsubscribe_all(self):
        self._subscribers.clear()

    def subscribe(
            self,
            event_type,
            handler,
            dispatcher: InvocationDispatcher | None = None
    ):
        dispatcher = dispatcher or self._default_dispatcher
        handlers = handler if isinstance(handler, (list, tuple)) else [handler]
        subscribers = self._subscribers.setdefault(event_type, [])
        for handler in handlers:
            subscriber = (handler, dispatcher)
            if subscriber not in subscribers:
                subscribers.append(subscriber)

    def publish(self, event):
        subscribers = self._subscribers.get(type(event), [])
        for handler, dispatcher in subscribers:
            dispatcher.dispatch(lambda h=handler: self._invoke(h, event))



    def _invoke(self, handler, event):
        try:

            owner = getattr(
                getattr(handler, "__self__", None),
                "__class__",
                None,
            )

            owner_name = (
                owner.__name__
                if owner
                else "<function>"
            )

            if handler.__name__ not in ['on_set_active_timebox_last_seen_pulse', 'handle_heartbeat_event']:
                self.logger.debug(
                    "Invoking handler %s.%s",
                    owner_name,
                    handler.__name__,
                )

            handler(event)
        except Exception:
            self.logger.exception("Unhandled exception processing %s", type(event).__name__)

