from abc import ABC, abstractmethod
from creakiwi.screen import Screen
from creakiwi.window import Window
from typing import List, Optional

class Display(ABC):
    def __init__(self):
        self._screens: List[Screen] = []
        self._windows: List[Window] = []
        self._init_screens()
        self._init_windows()

    def find_window_by_name(self, name: str) -> Optional[Window]:
        name = name.replace(' ', '').lower()
        for window in self._windows:
            if name in str(window.name()).replace(' ', '').lower():
                return window
        return None

    @abstractmethod
    def _init_screens(self):
        pass

    @abstractmethod
    def _init_windows(self) -> None:
        pass

    @abstractmethod
    def get_current_window(self) -> Optional[Window]:
        pass

    @abstractmethod
    def set_current_window(self, window: Window) -> None:
        pass

    def reparent(self, parent_window: Window, child_window: Window):
        pass

    def reinit(self) -> None:
        self._screens = []
        self._windows = []
        self._init_screens()
        self._init_windows()

    def __str__(self) -> str:
        return f'{self.__class__.__name__}(screens: {len(self.screens)}, windows: {len(self.windows)})'
