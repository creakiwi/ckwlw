from typing import Optional

import pyautogui as pg
import time
from creakiwi.lastwar.game import Position
from creakiwi.window import Window
from pyscreeze import Box, Point

class GameWindow:
    def __init__(self, game_window: Window):
        self._game_window = game_window
        self._left_width: int = 75
        self._right_width: int = 95
        self._bottom_height: int = 190
        #self._bottom_height: int = 220
        self._top_height: int = 115

    def get_draggable_area_x_min(self) -> int:
        return self._game_window.x() + self._left_width

    def get_draggable_area_y_min(self) -> int:
        return self._game_window.y() + self._top_height

    def get_draggable_area_x_max(self) -> int:
        return self._game_window.x() + self._game_window.width() - self._right_width

    def get_draggable_area_y_max(self) -> int:
        return self._game_window.y() + self._game_window.height() - self._bottom_height

    def get_draggable_area_width(self) -> int:
        return self.get_draggable_area_x_max() - self.get_draggable_area_x_min()

    def get_draggable_area_height(self) -> int:
        return self.get_draggable_area_y_max() - self.get_draggable_area_y_min()

    def get_center_x(self) -> int:
        return self.get_draggable_area_x_min() + int(self.get_draggable_area_width() / 2)

    def get_center_y(self):
        return self.get_draggable_area_y_min() + int(self.get_draggable_area_height() / 2)

    def get_center(self) -> Position:
        return Position(self.get_center_x(), self.get_center_y())

    def move_center(self):
        pg.moveTo(self.get_center_x(), self.get_center_y())

    def move_center_and_click(self):
        self.move_center()
        pg.click()

    def move_to(self, x: int, y: int):
        pg.moveTo(x, y)

    def _zoom(self, step: int):
        time.sleep(0.2)
        pg.moveTo(self.get_center_x(), self.get_center_y())
        pg.scroll(step)

    def zoom_in_max(self):
        self._zoom(100)

    def zoom_in(self, step: int = 1):
        self._zoom(step)

    def zoom_out(self, step: int = 1):
        self._zoom(-step)

    def zoom_out_fade(self, step: int = 1, move: bool = False):
        s = step
        while s > 0:
            self._zoom(-1)
            s -= 1
        if move is True:
            self.move_to(self._game_window.x(), self._game_window.y())

    def zoom_out_max(self):
        self._zoom(-100)

    def find_and_click(self, image: str, confidence: Optional[float] = None, duration: float = 0.1, minSearchTime: Optional[float] = 1.5):
        find = self.find_one_center(image, confidence, minSearchTime)
        self.move_and_click(find.x, find.y, duration)

    def find_one_center(self, image: str, confidence: Optional[float] = None, minSearchTime: Optional[float] = 1.5):
        # noinspection PyTypeChecker
        return pg.center(self.find_one(image, confidence=confidence, minSearchTime=minSearchTime))

    def find_one(self, image: str, confidence: Optional[float] = None, minSearchTime: Optional[float] = 1.5):
        time.sleep(0.5)
        return pg.locateOnScreen(image, confidence, minSearchTime=minSearchTime)

    def move_and_click(self, x: int, y: int, duration: float = 0.1) -> None:
        pg.moveTo(x, y, duration)
        pg.click()
        time.sleep(0.5)

    def click(self):
        pg.click()
        time.sleep(0.5)

    def drag_left(self):
        pg.moveTo(self.get_draggable_area_x_min(), self.get_center_y(), 0.1)
        pg.dragTo(self.get_draggable_area_x_max() + int((self.get_center_x() - self.get_draggable_area_x_max()) / 2), self.get_center_y(), 0.2)
        time.sleep(1)

    def drag_right(self):
        pg.moveTo(self.get_draggable_area_x_max(), self.get_center_y(), 0.1)
        pg.dragTo(self.get_draggable_area_x_min() + int((self.get_center_x() - self.get_draggable_area_x_min()) / 2), self.get_center_y(), 0.2)
        time.sleep(1)

    def drag_top(self):
        pg.moveTo(self.get_center_x(), self.get_draggable_area_y_min(), 0.1)
        pg.dragTo(self.get_center_x(), self.get_draggable_area_y_max() + int((self.get_center_y() - self.get_draggable_area_y_max()) / 2), 0.2)
        time.sleep(1)

    def drag_bottom(self):
        pg.moveTo(self.get_center_x(), self.get_draggable_area_y_max(), 0.1)
        pg.dragTo(self.get_center_x(), self.get_draggable_area_x_min() + int((self.get_center_y() - self.get_draggable_area_y_min()) / 2), 0.5)
        time.sleep(1)

    def esc(self):
        pg.press("esc")
        time.sleep(0.5)
