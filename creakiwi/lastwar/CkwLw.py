import subprocess
import threading
import tkinter as tk

from creakiwi.display import DisplayBuilder
from creakiwi.window import Window
from creakiwi.lastwar.window import StatusBar, LeftBar, RightBar, MenuBar
from creakiwi.lastwar.game import LastWarLegacy
from creakiwi.lastwar.thread import Interrupt
from pynput import keyboard
from typing import Dict


class CkwLw(tk.Tk):
    def __init__(self):
        super().__init__()
        self._display = DisplayBuilder.display()
        self._game: LastWarLegacy = LastWarLegacy(self._display)
        self._current_page = None
        self._pages: Dict[str, tk.Frame] = {}
        self._main_frame = tk.Frame(self)
        self._reparented: bool = False
        self._keyboard_listener_paused: bool = False
        self._keyboard_listener = None
        self._paused = False
        self.frames()

        self.defaults()
        self.config(menu=MenuBar(self, self.show_page))
        self._status_bar = StatusBar(self, self._game, 'com.creakiwi.last-war.apiKey')
        self._left_bar = LeftBar(self, self._game)
        #self._right_bar = RightBar(self)
        self._main_frame.pack(fill=tk.BOTH, expand=True)

        self.show_page('game')
        #self.game_on_top()
        self.start_listeners()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def defaults(self):
        self.title('CkwLw')
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        self.geometry(f"{screen_width}x{screen_height}+0+0")
        #self.geometry('300x300')
        #self.attributes('-fullscreen', True)

    def frames(self):
        self._pages['game'] = tk.Frame(self._main_frame, bg="black")
        self._pages['config'] = tk.Frame(self._main_frame)

        tk.Label(self._pages['config'], text='Config').pack(expand=True)


    def show_page(self, page_name):
        frame = self._pages.get(page_name)
        if frame:
            if self._current_page is not None:
                self._pages[self._current_page].pack_forget()
            self._current_page = page_name
            frame.pack(fill=tk.BOTH, expand=True)
            #frame.tkraise()

    def embed_game_window(self, window: Window):
        self.update()
        ckwlw = self._display.find_window_by_name('ckwlw')
        game = self._pages['game']
        if False == self._reparented:
            #self.tk.call('wm', 'reparent', window.id(), game.winfo_id())
            subprocess.run(["xdotool", "windowreparent", str(window.id()), str(ckwlw.id())])
            #subprocess.run(["xdotool", "windowreparent", str(window.id()), str(game.winfo_id())])
            self._reparented = True

        x = game.winfo_rootx()
        y = game.winfo_rooty()
        w = game.winfo_width()
        h = game.winfo_height()

        #        subprocess.run(["xdotool", "windowunmap", str(window.id())])
#        subprocess.run(["xdotool", "windowmap", str(window.id())])
 #       subprocess.run(["xdotool", "windowraise", str(window.id())])
        subprocess.run(["xdotool", "windowmove", str(window.id()), str(x), str(y)])
        subprocess.run(["xdotool", "windowsize", str(window.id()), str(w), str(h)])
        subprocess.run(['wmctrl', '-i', '-r', str(window.id()), '-b', 'add,above'], check=True)
        self.remove_borders(window.id())

    def game_on_top(self):
        if self._game.connected() == True:
            self.update()
            ckwlw = self._display.find_window_by_name('ckwlw')
            window = self._game.get_window()

            if False == self._reparented:
                # self.tk.call('wm', 'reparent', window.id(), game.winfo_id())
                subprocess.run(["xdotool", "windowreparent", str(window.id()), str(ckwlw.id())])
                # subprocess.run(["xdotool", "windowreparent", str(window.id()), str(game.winfo_id())])
                self._reparented = True

            game = self._pages['game']
            x = game.winfo_rootx()
            y = game.winfo_rooty()
            w = game.winfo_width()
            h = game.winfo_height()
            subprocess.run(["xdotool", "windowmap", str(window.id())])
            subprocess.run(["xdotool", "windowraise", str(window.id())])
            subprocess.run(["xdotool", "windowmove", str(window.id()), str(x), str(y)])
            subprocess.run(["xdotool", "windowsize", str(window.id()), str(w), str(h)])
            #subprocess.run(['wmctrl', '-i', '-r', str(window.id()), '-b', 'add,above'], check=True)
            #self.remove_borders(window.id())
            self.after(100, self.game_on_top)
        else:
            self.after(1000, self.game_on_top)

    def remove_borders(self, window_id: int):
        hints = '0x2, 0x0, 0x0, 0x0, 0x0'  # MWM_HINTS_DECORATIONS flag
        try:
            subprocess.run([
                'wmctrl',
                '-i',
                '-r', str(window_id),
                '-b', 'toggle,undecorated'
            ], check=True)
            subprocess.run([
                'xprop',
                '-id', str(window_id),
                '-f', '_MOTIF_WM_HINTS', '32c',
                '-set', '_MOTIF_WM_HINTS', hints
            ], check=True)
        except subprocess.CalledProcessError as e:
            print(f'Error removing borders: {e}')

    def on_key_press(self, key):
        if self._paused:
            return  # Ignore key presses while paused

        try:
            key_str = key.char
        except AttributeError:
            key_str = str(key)
        if key_str == "Key.space":
            Interrupt.pause = True if Interrupt.pause is False else False
            if Interrupt.pause is True:
                print("PAUSE")
            else:
                print("RESUME")
        elif key_str == "q":
            Interrupt.kill = True
            print("KILL")

    def start_listeners(self):
        self.start_keyboard_listener()

    def start_keyboard_listener(self):
        def run_listener():
            self._keyboard_listener = keyboard.Listener(on_press=self.on_key_press)
            self._keyboard_listener.start()
            self._keyboard_listener.join()

        threading.Thread(target=run_listener, daemon=True).start()

    def stop_listeners(self):
        if self._keyboard_listener is not None:
            self._keyboard_listener.stop()


    def on_close(self):
#        self.stop_listeners()
        self.destroy()