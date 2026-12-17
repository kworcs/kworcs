from kworcs.infrastructure.events.dispatcher.InvocationDispatcher import InvocationDispatcher


class ImmediateDispatcher(InvocationDispatcher):
    def dispatch(self, callback): callback()