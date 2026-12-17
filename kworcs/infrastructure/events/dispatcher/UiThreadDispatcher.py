from dataclasses import dataclass

# from kworcs.infrastructure.events.dispatcher.InvocationDispatcher import InvocationDispatcher
# from kworcs.ui.GuiRoot import GuiRoot
#
#
# @dataclass
# class UiThreadDispatcher(InvocationDispatcher):
#     root : GuiRoot
#
#     def dispatch(self, callback):
#         self.root.after(0, callback)

import queue
import tkinter as tk


class UiThreadDispatcher:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.queue = queue.Queue()
        self._poll_queue()

    def dispatch(self, callback):
        self.queue.put(callback)

    def _poll_queue(self):
        try:
            while True:
                callback = self.queue.get_nowait()
                callback()
        except queue.Empty:
            pass

        self.root.after(50, self._poll_queue)