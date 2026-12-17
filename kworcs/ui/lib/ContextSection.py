from tkinter import ttk


class ContextSection(ttk.LabelFrame):

    def __init__(self, parent):
        super().__init__(parent)
        self.grid_columnconfigure(1, weight=1)
        self._next_row = 0
        self._button_count = 0
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

    def add_property(self, label_text):
        row = ttk.Frame(self)
        row.grid(row=self._next_row, column=0, sticky="ew", padx=4, pady=2)
        label = ttk.Label(row, text=label_text)
        label.pack(side="left")
        value = ttk.Label(row, text="")
        value.pack(side="right")
        self._next_row += 1
        return value, row

    def add_button(self, text, command):
        button_index = self._button_count
        row = button_index // 2
        column = button_index % 2
        button = ttk.Button(self, text=text, command=command)
        button.grid(row=row, column=column, sticky="ew", padx=4, pady=2)
        self._button_count += 1
        return button
