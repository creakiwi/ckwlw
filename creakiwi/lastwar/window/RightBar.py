from .SideBar import SideBar
import tkinter as tk

class RightBar(SideBar):
    def __init__(self, parent, **kw):
        super().__init__(parent, 'right', **kw)

        tk.Button(self, text="Droite 1").pack(fill=tk.X)
        tk.Button(self, text="Droite 2").pack(fill=tk.X)