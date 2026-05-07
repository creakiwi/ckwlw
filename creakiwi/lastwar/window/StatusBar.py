import tkinter as tk
from creakiwi.lastwar.network import Network
from creakiwi.lastwar.game import LastWarLegacy

class StatusBar(tk.Frame):
    def __init__(self, parent, game: LastWarLegacy, apiKey: str):
        super().__init__(parent)

        self._network = Network(apiKey)
        self._game = game

        self.pack(side=tk.BOTTOM, fill=tk.X)

        self._network_status_text = tk.StringVar(master=self)
        self._network_status_text.set('Server connection checking...')
        self._network_icon = tk.Canvas(self, width=20, height=20, highlightthickness=0)
        self._network_icon.pack(side=tk.LEFT, padx=5, pady=2)
        self._network_circle = self._network_icon.create_oval(2, 2, 18, 18, fill='orange')
        self._network_label = tk.Label(self, textvariable=self._network_status_text, bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self._network_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.check_network_status()

        self._game_status_text = tk.StringVar(master=self)
        self._game_status_text.set('Game connection checking...')
        self._game_icon = tk.Canvas(self, width=20, height=20, highlightthickness=0)
        self._game_icon.pack(side=tk.LEFT, padx=5, pady=2)
        self._game_circle = self._game_icon.create_oval(2, 2, 18, 18, fill='orange')
        self._game_label = tk.Label(self, textvariable=self._game_status_text, bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self._game_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.check_game_status()

    def check_network_status(self) -> None:
        if self._network.connected():
            self._network_status_text.set('Server connected')
            self._network_icon.itemconfig(self._network_circle, fill='green')
        else:
            self._network_status_text.set('Server not Connected')
            self._network_icon.itemconfig(self._network_circle, fill='red')
        self.after(5000, self.check_network_status)

    def check_game_status(self) -> None:
        if self._game.connected():
            self._game_status_text.set('Last War connected')
            self._game_icon.itemconfig(self._game_circle, fill='green')
        else:
            self._game_status_text.set('Last War not Connected')
            self._game_icon.itemconfig(self._game_circle, fill='red')
        self.after(5000, self.check_game_status)
