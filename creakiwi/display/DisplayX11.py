from .Display import Display
from creakiwi.screen import ScreenX11
from creakiwi.window import Window, WindowX11
from typing import Optional
from Xlib import display as XDisplay, X
from Xlib.xobject.drawable import Window as XWindow
import subprocess

class DisplayX11(Display):
    def __init__(self):
        self._display = XDisplay.Display()
        super().__init__()

    def _init_screens(self):
        screens = self._display.screen_count()
        for i in range(screens):
            self._screens.append(ScreenX11(i, self._display.screen(i)))

    def _init_windows(self):
        self._init_windows_recursive(self._display.screen().root)

    def _init_windows_recursive(self, window: XWindow):
        try:
            window_name = window.get_wm_name()
        except:
            window_name = None

        if window_name:
            self._windows.append(WindowX11(self._display, window.id, window_name, window))

        try:
            children = window.query_tree().children
            for child in children:
                self._init_windows_recursive(child)
        except:
            pass

    def get_current_window(self) -> Optional[Window]:
        focused_window_id = self._display.get_input_focus().focus.id
        for window in self._windows:
            if window.id() == focused_window_id:
                return window
        return None

    def set_current_window(self, window: WindowX11) -> None:
        try:
            subprocess.run(['xdotool', 'windowactivate', str(window.id())], check=True)
        except subprocess.CalledProcessError:
            print(f"Failed to focus window ID: {window.id()}")
