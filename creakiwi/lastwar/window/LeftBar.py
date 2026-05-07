import tkinter as tk
import pyautogui
from .SideBar import SideBar
from creakiwi.lastwar.game import LastWarLegacy

class LeftBar(SideBar):
    def __init__(self, parent, game: LastWarLegacy, **kw):
        super().__init__(parent, 'left', **kw)

        self._game = game

        parent.bind('<Left>', self.click_drag_left)
        parent.bind('<Right>', self.click_drag_right)
        parent.bind('<Up>', self.click_drag_top)
        parent.bind('<Down>', self.click_drag_bottom)

        tk.Label(self, text="Server:").pack(fill=tk.X)
        self.server_entry = tk.Entry(self)
        self.server_entry.insert(0, "1502")
        self.server_entry.pack(fill=tk.X)

        tk.Label(self, text="X:").pack(fill=tk.X)
        self.x_entry = tk.Entry(self)
        self.x_entry.insert(0, "20")
        self.x_entry.pack(fill=tk.X)

        tk.Label(self, text="Y:").pack(fill=tk.X)
        self.y_entry = tk.Entry(self)
        self.y_entry.insert(0, "10")
        self.y_entry.pack(fill=tk.X)

        tk.Button(self, text="Go", command=self.click_go).pack(fill=tk.X)

        tk.Label(self, text="Iterations (0=infinite):").pack(fill=tk.X)
        self.iterations_entry = tk.Entry(self)
        self.iterations_entry.insert(0, "0")
        self.iterations_entry.pack(fill=tk.X)

        tk.Label(self, text="Crown size:").pack(fill=tk.X)
        self.crown_size_entry = tk.Entry(self)
        self.crown_size_entry.insert(0, "200")
        self.crown_size_entry.pack(fill=tk.X)

        #tk.Button(self, text="Zoom Max", command=self.click_zoom_in_max).pack(fill=tk.X)
        #tk.Button(self, text="Zoom +", command=self.click_zoom_in).pack(fill=tk.X)
        #tk.Button(self, text="Zoom -", command=self.click_zoom_out).pack(fill=tk.X)
        #tk.Button(self, text="Zoom Min", command=self.click_zoom_out_max).pack(fill=tk.X)
        tk.Button(self, text="Dumb inspect", command=self.click_dumb_inspect_map).pack(fill=tk.X)
        #tk.Button(self, text="Random inspect", command=self.click_random_inspect_map).pack(fill=tk.X)
        #tk.Button(self, text="Random Crown inspect", command=self.click_random_crown_inspect_map).pack(fill=tk.X)
        tk.Button(self, text="Tasks Dumb Crown", command=self.click_tasks_dumb_crown).pack(fill=tk.X)
        #tk.Button(self, text="Tasks Random Crown", command=self.click_tasks_random_crown).pack(fill=tk.X)
#        tk.Button(self, text="Tasks from CSV", command=self.click_tasks_csv(fill=tk.X))
        #tk.Button(self, text="<=", command=self.click_drag_left).pack(fill=tk.X)
        #tk.Button(self, text="=>", command=self.click_drag_right).pack(fill=tk.X)
        #tk.Button(self, text="^", command=self.click_drag_top).pack(fill=tk.X)
        #tk.Button(self, text="v", command=self.click_drag_bottom).pack(fill=tk.X)
        tk.Button(self, text="Record", command=self.click_record).pack(fill=tk.X)
        tk.Button(self, text="Update", command=self.click_update).pack(fill=tk.X)

    def click_zoom_in_max(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.zoom_in_max()
        self._game.restore_state()

    def click_zoom_in(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.zoom_in()
        self._game.restore_state()

    def click_zoom_out_max(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.zoom_out_max()
        self._game.restore_state()

    def click_zoom_out(self):
        self._game.save_state()
        self._game.zoom_out()
        self._game.restore_state()

    def click_dumb_inspect_map(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.inspect_map_dumb()
        self._game.restore_state()

    def click_random_inspect_map(self):
        if not self._game.connected():
            return

        pass
        self._game.save_state()
        self._game.inspect_map_dumb()
        self._game.restore_state()


    def click_random_crown_inspect_map(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.inspect_map_random_crown(int(self.iterations_entry.get()), int(self.crown_size_entry.get()))
        self._game.restore_state()

    def click_tasks_dumb_crown(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.tasks_dumb_crown(int(self.server_entry.get()), int(self.crown_size_entry.get()), int(self.x_entry.get()), int(self.y_entry.get()))
        self._game.restore_state()

    def click_tasks_random_crown(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.tasks(int(self.iterations_entry.get()), int(self.crown_size_entry.get()), int(self.server_entry.get()))
        self._game.restore_state()

    def click_go(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.go(int(self.server_entry.get()), int(self.x_entry.get()), int(self.y_entry.get()))
        self._game.restore_state()

    def click_record(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.record(int(self.server_entry.get()), int(self.x_entry.get()), int(self.y_entry.get()))
        self._game.restore_state()

    def click_update(self):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game.update(int(self.server_entry.get()), int(self.iterations_entry.get()))
        self._game.restore_state()

    def click_drag_left(self, event):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game._game_window.drag_left()
        self._game.restore_state()

    def click_drag_right(self, event):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game._game_window.drag_right()
        self._game.restore_state()

    def click_drag_top(self, event):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game._game_window.drag_top()
        self._game.restore_state()

    def click_drag_bottom(self, event):
        if not self._game.connected():
            return

        self._game.save_state()
        self._game._game_window.drag_bottom()
        self._game.restore_state()
