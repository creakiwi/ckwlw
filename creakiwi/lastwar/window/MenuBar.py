import tkinter as tk

class MenuBar(tk.Menu):
    def __init__(self, parent, show_page_callback, **kwargs):
        super().__init__(parent, **kwargs)

        file_menu = tk.Menu(self, tearoff=0)
        self.add_cascade(label='File', menu=file_menu)
        file_menu.add_command(label='Configuration', command=lambda: show_page_callback('config'))
        file_menu.add_command(label='Quit', command=parent.on_close)