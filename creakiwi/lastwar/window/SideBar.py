import tkinter as tk

class SideBar(tk.Frame):
    def __init__(self, parent, side='left', **kwargs):
        super().__init__(parent, **kwargs)

        self.expanded = True
        self.default_width = 150
        self.collapsed_width = 50

        self.config(width=self.default_width)
        self.pack_propagate(False)
        self.pack(side=side, fill=tk.Y, expand=False)

        #toggle = tk.Button(self, text='<>' if side == 'left' else '<>', command=self.toggle)
        #toggle.pack(fill=tk.X)

    def toggle(self):
        self.expanded = not self.expanded
        new_width = self.default_width if self.expanded else self.collapsed_width
        self.config(width=new_width)