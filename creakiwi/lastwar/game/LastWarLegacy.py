import csv
import threading

import cv2
import mss
import numpy as np
import os
import pyautogui
import pytesseract
import random
import re
import time

from numpy.f2py.auxfuncs import isstring

from creakiwi.display import Display
from creakiwi.lastwar.thread import Interrupt
from datetime import datetime
from collections import namedtuple


from .GameWindow import GameWindow
from .HeadQuarter import HeadQuarter
from .Owned import Owned
from .Position import Position
from .Task import Task
from creakiwi.window import Window
from math import hypot
from PIL import Image
from typing import List, Optional

from ..network.HttpClient import HttpClient
from ...recorder import ScreenRecorder

Point = namedtuple("Point", ["x", "y"])
Inspection = namedtuple("Inspection", ["info", "share", "like"])

class LastWarLegacy:
    def __init__(self, display: Display):
        self.iterations: int = 0
        self._display = display
        self._state_mouse = None
        self._state_window = None
        self._game_name = 'lastwar-survivalgame'
        self._game_window: Optional[GameWindow] = None
        self._game_state = "map"
        self._headquarters: List[HeadQuarter] = []
        self.connected()
        self._client = HttpClient("https://last-war.creakiwi.com", "0198f66d-4f04-7f47-a8fc-1b2835cb10e2")
        #self._client = HttpClient("http://localhost:8085", "0197ac9e-3569-78a7-bc17-e5a11d704134")

    def get_window(self) -> Optional[Window]:
        return self._display.find_window_by_name(self._game_name)

    def connected(self) -> bool:
        self._display.reinit()
        lastwar_window = self._display.find_window_by_name(self._game_name)

        if lastwar_window is not None:
            if self._game_window is None:
                self._game_window = GameWindow(lastwar_window)
            return True
        return False

    def save_state(self):
        self._state_window = self._display.get_current_window()
        self._state_mouse = pyautogui.position()
        self._display.set_current_window(self.get_window())
        #center_x = self.get_window().x() + int(self.get_window().width() / 2)
        #center_y = self.get_window().y() + int(self.get_window().height() / 2)
        pyautogui.moveTo(self._game_window.get_center_x(), self._game_window.get_center_y())

    def restore_state(self):
        if self._state_window is not None:
            self._display.set_current_window(self._state_window)
        if self._state_mouse is not None:
            pyautogui.moveTo(self._state_mouse.x, self._state_mouse.y)

    def inspect_map_dumb(self):
        x = 163
        y = 193
        self._game_window.zoom_in_max()
        self._game_window.zoom_out(15)
        self.search_enter_position(str(x), str(y))
        self._game_window.zoom_in_max()
        self._game_window.zoom_out(15)
        i = 0
        while True:
            if i == 45:
                i = 0
                y += 10
                self.search_enter_position(str(x), str(y))
                self._game_window.zoom_in_max()
                self._game_window.zoom_out(15)

            self.inspect_area()
            self._game_window.drag_right()
            print(f"i={i} x={x+22*(i+1)} y={y}")
            i += 1
        #time.sleep(5)
        #self.screen_draggable()

    def _crown_point(self, crown_size: int) -> tuple[int, int]:
        if random.choice([True, False]):
            x = random.randint(1, crown_size)
        else:
            x = random.randint(1000 - crown_size, 999)

        # choisir côté pour y (haut ou bas)
        if random.choice([True, False]):
            y = random.randint(1, crown_size)
        else:
            y = random.randint(1000 - crown_size, 999)

        return x, y

    def tasks_dumb_crown(self, server: int, crown_size: int, init_x: int, init_y: int):
        min_val_x = 15
        min_val_y = 10
        max_val = 995
        step_x = 35
        step_y = 20
#        self.inspect_tasks(server, 253, 143)
#        return
#        self.search_enter_position(str(min_val_x), str(min_val_y))
#        self._game_window.zoom_out(10)
#        return

        i = 0
        y = init_y if i == 0 else min_val_y
        while y <= max_val:
            x = init_x if i == 0 else min_val_x
            while x <= max_val:
                if (x <= crown_size or x >= max_val - crown_size) or (y <= crown_size or y >= max_val - crown_size):
                    self.search_enter_position(str(x), str(y))
                    print(f"{x},{y}")
                    self._game_window.zoom_out(9)
                    self._game_window.move_to(self._game_window._game_window.x(), self._game_window.get_center_y())
                    time.sleep(2.5)
                    print("sleepoff")
                    self.inspect_tasks(server, x, y)
                x += step_x
                #x = 1000
            y += step_y
            i += 1

    def go(self, server:int, x: int, y: int):
        with open("tasks_star_long.csv", newline="") as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                mx = int(row[1])
                my = int(row[2])
                self.search_enter_position(str(mx), str(my))
                self._game_window.zoom_out(9)
                self._game_window.move_to(self._game_window._game_window.x(), self._game_window.get_center_y())
                self.inspect_tasks(server, mx, my)

    def record(self, server: int, x: int, y: int):
#        def _run_find():
        intr = Interrupt()
        step_y = 20
        map_x = x
        map_y = y

        sstart = time.time()
        while map_y < 1000:
            self.search_enter_position(str(map_x), str(map_y))
            self._game_window.zoom_out_fade(7)
            self._game_window.move_to(self._game_window._game_window.x(), self._game_window.get_center_y())

            i = 0
            start = time.time()
            while i < 31:
                if intr.kill is True:
                    intr.kill = False
                    print("KILLED")
                    return

                while intr.pause is True and intr.kill is False:
                    print("PAUSED")
                    time.sleep(1)

                self._find_tasks(server)
                self._game_window.drag_right()
                time.sleep(0.3)
                i += 1
            elapsed = time.time() - start
            print(f"Elapsed time: {elapsed:.2f} seconds")
            elapsed = time.time() - sstart
            print(f"Total e time: {elapsed:.2f} seconds")
            map_y += step_y

#        thread = threading.Thread(target=_run_find, daemon=True).start()

    def update(self, server: int, iterations: int = 1):
        def _run_update():
            intr = Interrupt()
            tasks = self._client.get_tasks_to_update(server)
            tasks_count = len(tasks)

            for i, task in enumerate(tasks, start=1):
                if intr.kill is True:
                    intr.kill = False
                    print("KILLED")
                    return

                while intr.pause is True and intr.kill is False:
                    print("PAUSED")
                    time.sleep(1)

                print(f"{i}/{tasks_count}")
                self.search_enter_position(str(task["x"]), str(task["y"]))
                self._game_window.zoom_out_fade(7, True)
                self._find_tasks(server)
                i += 1

        thread = threading.Thread(target=_run_update, daemon=True).start()

    def _find_tasks(self, server: int):
        tasks_templates = [
            "assets/tasks/nm7_task_star.png",
            "assets/tasks/nm7_task_star_share.png",
            #"assets/tasks/nm7_05_task_star.png",
            #"assets/tasks/nm7_05_task_star_cloud.png",
            #"assets/tasks/nm7_04_task_star.png",
            #"assets/tasks/nm7_04_task_star_cloud.png",
            #"assets/tasks/nm7_03_task_star.png",
            #"assets/tasks/nm7_03_task_star_cloud.png",
            #"assets/tasks/nm7_02_task_star.png",
            #"assets/tasks/nm7_02_task_star_cloud.png",
            #"test/test3.png",
        ]
        tasks_inspected = set()

        for template in tasks_templates:
            #tasks = self._find_on_region(template, grayscale=False, confidence=0.90, algorithm="template")
            tasks = self._find_on_region(template, grayscale=False, confidence=0.7, algorithm="template")
            if len(tasks) > 0:
                print(f"try {template}: {len(tasks)}")
            for poi in tasks:
                poi_tuple = (poi.x, poi.y)
                if poi_tuple not in tasks_inspected:
                    task = self._inspect_task(poi, server, True, template == "assets/tasks/nm7_task_star_share.png")
                    tasks_inspected.add(poi_tuple)

    def _inspect_task(self, poi: Point, server: int, stared: bool = False, force_share: bool = False):
        task = Task(
            server,
            datetime.now(),
            False,
            stared,
            shareable=False
        )
        self._game_window.move_and_click(poi.x, poi.y)
        time.sleep(0.5)
        bookmark = self._poi_bookmark(poi)
        popup = self._poi_is_popup(poi)
        stealable = self._task_is_stealable(task, poi)
        task.level = self._extract_level(self._get_region_level(poi))

        if bookmark is None and popup is True:
            print("bookmark not found but popup")
            self._game_window.esc()
            task.shareable = False
            return
        if bookmark is None:
            task.shareable = False
            return

        if force_share is True:
            task.shareable = True
            task.timer = 0

#        share = self._poi_share(poi)
#        if task.shareable is True and share is not None:
#            self._share_alliance(task, share)

        if task.shared is True:
            self._game_window.move_and_click(poi.x, poi.y)

        if stealable is True:
            print(f"server: {task.server}")
            print(f"server: {task.x}")
            print(f"server: {task.y}")
            print(f"server: {task.shareable}")
            self._extract_coordinates(task, bookmark)
            self._client.post_task(task)
            self._game_window.esc()

    def _get_region_inspect(self, poi):
        return {
            "top": int(poi.y - 250),
            "left": int(poi.x - 205),
            "width": 400,
            "height": 405,
        }

    def _get_region_level(self, poi):
        return {
            "top": int(poi.y + 15 + 7),
            "left": int(poi.x - 5 + 3),
            "width": 10,
            "height": 10 + 3,
        }

    def _get_region_share(self):
        popup_width = 538
        popup_height = 532
        return {
            "top": int(self._game_window.get_center_y() - popup_height // 2),
            "left": int(self._game_window.get_center_x() - popup_width // 2),
            "width": popup_width,
            "height": popup_height,
        }

    def _get_region_bookmark(self):
        popup_width = 544
        popup_height = 596
        return {
            "top": int(self._game_window.get_center_y() - popup_height // 2),
            "left": int(self._game_window.get_center_x() - popup_width // 2),
            "width": popup_width,
            "height": popup_height,
        }

    def _get_region_share_confirm(self):
        return self._get_region_share()

    # should be replaced by POI
    def _share_alliance(self, task: Task, share):
        self._game_window.move_and_click(share.x, share.y)
        share_alliance = self._find_on_region("assets/share_alliance.png", self._get_region_share(), False)
        share_close = self._find_on_region("assets/share_close.png", self._get_region_share(), False)

        if len(share_alliance) == 0 and share_close is not None:
            self._game_window.esc()
            return

        self._game_window.move_and_click(share_alliance[0].x, share_alliance[0].y)
        confirm = self._find_on_region("assets/fr/share.png", self._get_region_share_confirm(), False)

        if len(confirm) == 0:
            self._game_window.esc()
            return

        self._game_window.move_and_click(confirm[0].x, confirm[0].y)
        task.shared = True

    def _poi_info(self, poi) -> Optional[Point]:
        infos = self._find_on_region("assets/poi_info.png", self._get_region_inspect(poi), False)

        return infos[0] if len(infos) == 1 else None

    def _poi_share(self, poi) -> Optional[Point]:
        shares = self._find_on_region("assets/poi_share.png", self._get_region_inspect(poi), False)

        return shares[0] if len(shares) == 1 else None

    def _poi_bookmark(self, poi) -> Optional[Point]:
        bookmarks = self._find_on_region("assets/poi_bookmark.png", self._get_region_inspect(poi), False)

        return bookmarks[0] if len(bookmarks) == 1 else None

    def _poi_is_popup(self, poi) -> bool:
        popups = self._find_on_region("assets/poi_popup.png", self._get_region_inspect(poi), False)

        return len(popups) > 0

    def _task_is_stealable(self, task: Task, poi) -> bool:
        timers = self._find_on_region("assets/timer.png", self._get_region_inspect(poi), False, confidence=0.8)
        if len(timers) == 1:
            print("timer")
            task.timer = self._extract_timer({"top": int(timers[0].y - 14), "left": int(timers[0].x + 12), "width": 102, "height": 30})
            task.discover_date = datetime.now()
            task.shareable = True
            return True

        interrogation_marks = self._find_on_region("assets/interrogation_marks.png", self._get_region_inspect(poi), False, confidence=0.9)
        if len(interrogation_marks) > 0:
            task.future = True
            task.shareable = False
            task.timer = 0
            return True

        steals = self._find_on_region("assets/task_steal_red.png", self._get_region_inspect(poi), False, 0.8)
        if len(steals) == 1:
            task.shareable = True
            return True

        unstealables = self._find_on_region("assets/task_unstealable.png", self._get_region_inspect(poi), False, confidence=0.955)
        if len(unstealables) == 0:
            task.shareable = True
            return True

        print("unstealable")
        task.shareable = False
        return False

    def _find_algorithm_template(self, haystack, needle):
        return cv2.matchTemplate(haystack, needle, cv2.TM_CCOEFF_NORMED)

    def _find_algorithm_canny(self, haystack, needle):
        haystack_edge = cv2.Canny(haystack, 50, 150)
        needle_edge = cv2.Canny(needle, 50, 150)

        return cv2.matchTemplate(haystack_edge, needle_edge, cv2.TM_CCOEFF_NORMED)

    def _region_fix(self, region = None):
        region = {
            "top": self._game_window._game_window.y(),
            "left": self._game_window._game_window.x(),
            "width": self._game_window._game_window.width(),
            "height": self._game_window._game_window.height(),
        } if region is None else region

        if region["left"] < 0:
            region["left"] = 0
        if region["top"] < 0:
            region["top"] = 0
        if region["width"] + region["left"] > self._game_window._game_window.width():
            region["width"] = self._game_window._game_window.width() - region["left"]
        if region["height"] + region["top"] > self._game_window._game_window.height():
            region["height"] = self._game_window._game_window.height() - region["top"]

        return region

    def _capture(self, region = None, file:str = None):
        region = self._region_fix(region)
        with mss.mss() as sct:
            screen = np.array(sct.grab(region))
            if file is not None:
                cv2.imwrite(file, screen)

        return screen

    def _extract_level(self, region = None) -> Optional[int]:
            screen = self._capture(region, "tmp/level.png")
            text = None
            text = pytesseract.image_to_string(screen, config=r"--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789")
            print(f"level {text.strip()}")

            return int(text.strip()) if isinstance(text, str) and text.strip().isdigit() else None

    def _hms_to_seconds(self, text: str | None) -> int | None:
        if text is None:
            return None

        pattern = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d$")
        if not pattern.match(text):
            return None

        h, m, s = map(int, text.split(":"))

        return h * 3600 + m * 60 + s

    def _extract_timer(self, region = None) -> int | None:
        screen = self._capture(region, "tmp/timer.png")
        img = cv2.imread("tmp/timer.png")
        fill_color = (0, 0, 0)
        h, w = img.shape[:2]
        mask = np.zeros((h + 2, w + 2), np.uint8)
        cv2.floodFill(img, mask, (0, 0), fill_color, loDiff=(30, 30, 30), upDiff=(30, 30, 30))

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
        kernel = np.ones((2, 2), np.uint8)
        dilated = cv2.dilate(thresh, kernel, iterations=1)
        cv2.imwrite("tmp/timer.png", dilated)
        #image = Image.open("tmp/timer.png").convert("RGBA")

        text = pytesseract.image_to_string(dilated, config=r"--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789:")
        print(f"timer {text.strip()}")

        return self._hms_to_seconds(text.strip())

    def _extract_coordinates(self, task: Task, bookmark):
        region_bookmark = self._get_region_bookmark()
        self._game_window.move_and_click(bookmark.x, bookmark.y)
        specials = self._find_on_region("assets/special.png", region_bookmark)
        enemies = self._find_on_region("assets/enemy.png", region_bookmark)

        if len(specials) != 1 or len(enemies) != 1:
            return

        special_button = specials[0]
        enemy_button = enemies[0]
        min_x = int(special_button.left)
        max_x = int(enemy_button.left) - min_x + enemy_button.width
        region = {
            "top": int(special_button.top - 125),
            "left": min_x,
            "width": max_x,
            "height": 25,
        }
        screen = self._capture(region, "tmp/coords.png")
        text = pytesseract.image_to_string(screen, lang='eng')
        pattern = re.compile(
            r"#\s*(?P<server>\d{1,4})"# server number after #
            r"(?:[^0-9]+X[:\s]*(?P<x>\d{1,3}))?"  # optional X (1–999)
            r"(?:[^0-9]+Y[:\s]*(?P<y>\d{1,3}))?", # optional Y (1–999)
            re.IGNORECASE
        )
        match = pattern.search(text)
        if match:
            task.server = int(match.group("server")) if isinstance(match.group("server"), str) and match.group("server").isdigit() else None
            task.x = int(match.group("x")) if isinstance(match.group("x"), str) and match.group("x").isdigit() else None
            task.y = int(match.group("y")) if isinstance(match.group("y"), str) and match.group("y").isdigit() else None

    def _find_on_region(
            self,
            image: str,
            region = None,
            grayscale: bool = True,
            confidence: float = 0.9,
            pixel_radius_exclusion: int = 20,
            algorithm: str = "template"
    ) -> list:
        region = self._region_fix(region)

        if algorithm == "canny":
            grayscale=True

        needle = cv2.imread(image, cv2.IMREAD_GRAYSCALE if grayscale else cv2.IMREAD_COLOR)
        found: list = []
        h, w = needle.shape[:2]

        with mss.mss() as sct:
            screen = np.array(sct.grab(region))
            cv2.imwrite("capture.png", screen)
            haystack = cv2.cvtColor(screen, cv2.COLOR_BGRA2GRAY if grayscale else cv2.COLOR_BGRA2BGR)
            if algorithm == "canny":
                matches = self._find_algorithm_canny(haystack, needle)
            else:
                matches = self._find_algorithm_template(haystack, needle)
            locations = np.where(matches >= confidence)

            for y, x in zip(*locations):
                # center
                center = Position(
                    int((x + w // 2) + region["left"]),
                    int((y + h // 2) + region["top"]),
                    int(region["left"] + x),
                    int(region["top"] + y),
                    int(w),
                    int(h),
                )
                if self._excluded(center, found, pixel_radius_exclusion) is False:
                    found.append(center)

        return found

    def inspect_map_random_crown(self, iterations: int, crown_size: int):
        self.iterations = 0
        while True:
            if iterations != 0:
                if self.iterations >= iterations:
                    break
                self.iterations += 1
            point = self._crown_point(crown_size)
            self.search_enter_position(str(point[0]), str(point[1]))
            self._game_window.zoom_in_max()
            self._game_window.zoom_out(15)
            self.inspect_area()

    def tasks(self, iterations:int, crown_size: int, server: int):
        #self._game_window.zoom_in_max()
        #self._game_window.zoom_out(25)
        #self.inspect_tasks(0, 0, 0)
        #return
        self.iterations = 0
        while True:
            if iterations != 0:
                if self.iterations >= iterations:
                    break
                self.iterations += 1
            point = self._crown_point(crown_size)
            x = point[0]
            y = point[1]
            self.search_enter_position(str(x), str(y))
            self._game_window.move_to(self._game_window._game_window.x(), self._game_window.get_center_y())
            #self._game_window.move_center()
            #time.sleep(3)
            #self._game_window.zoom_in_max()
            #self._game_window.zoom_out(25)
            self.inspect_tasks(server, x, y)

    def inspect_tasks(self, server:int, x: int, y: int):
        try:
            tasks = pyautogui.locateAllOnScreen("assets/tasks/task_star.png", confidence=0.7, grayscale=True)
            inspected = []
            i = 0
            for task in tasks:
                if i == 0:
                    try:
                        center_task = pyautogui.center(task)
                        if self._excluded(center_task, inspected):
                            continue
                        result = self.share_alliance(server, center_task, x, y)
                        inspected.append(center_task)
                        if result is True:
                            i += 1
                    except:
                        pass
        except Exception as e:
            #print(e)
            pass

    def _compute(self, poi, x: int, y: int):
        dx = poi.x - self._game_window.get_center_x()
        dy = poi.y - self._game_window.get_center_y()
        mx = x + dx * 0.02424
        my = y + dy * -0.02759
        return round(mx), round(my)

    def share_alliance(self, server: int, spot, x: int, y: int) -> bool:
        shareable = False
        self._game_window.move_and_click(spot.x, spot.y)
        print(f"cntr {self._game_window.get_center_x()},{self._game_window.get_center_y()}")
        print(f"task {spot.x},{spot.y}")
        position = self._compute(spot, x, y)
        print(f"pos° {position[0]},{position[1]}")

        # If ???? early return
        try:
            pyautogui.locateOnScreen("assets/interrogation_marks.png", confidence=0.9)
            print("????")
            with open("tasks_star_long.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([server, position[0], position[1], datetime.now().strftime("%Y%m%d_%H%M%S")])
            self._game_window.esc()
            return False
        except:
            pass

        info_icon = None
        try:
            info_icon = pyautogui.locateOnScreen("assets/poi_info.png", confidence=0.8, minSearchTime=1)
            self._game_state = "poi"
        except:
            print(f"[!] task.info not found")
            try:
                pyautogui.locateOnScreen("assets/like.png", confidence=0.8, minSearchTime=1)
                self._game_window.esc()
                return False
            except Exception:
                print(f"[!] task.like not found")
                try:
                    pyautogui.locateOnScreen("assets/poi_popup.png", confidence=0.9, minSearchTime=1)
                except:
                    self._game_state = "map"
                    return False

        owned = self._extract_user(info_icon)
        print(f"{owned}")

        try:
            if shareable is False:
                pyautogui.locateOnScreen("assets/timer.png", confidence=0.8, minSearchTime=1)
                print("shareable by timer")
                shareable = True
        except:
            pass

        if shareable is False:
            try:
                pyautogui.locateOnScreen("assets/task_full.png", confidence=0.98, minSearchTime=1, grayscale=False)
                print("Full")
                self._game_window.esc()
                return False
            except:
                pass

        try:
            if shareable is False:
                pyautogui.locateOnScreen("assets/fr/rewards.png", confidence=0.9, minSearchTime=1)
                print("shareable by rewards")
                shareable = True
        except:
            pass

        try:
            if shareable is False:
                pyautogui.locateOnScreen("assets/task_share.png", confidence=0.9, minSearchTime=1, grayscale=False)
                print("shareable by red button")
                shareable = True
        except:
            if shareable is False:
                print("[!] Too long")
                with open("tasks_star_long.csv", mode="a", newline="") as file:
                    writer = csv.writer(file)
                    writer.writerow([server, position[0], position[1], datetime.now().strftime("%Y%m%d_%H%M%S")])
                self._game_window.esc()
                return False

        try:
            pyautogui.locateOnScreen("assets/interrogation_marks.png", confidence=0.8, minSearchTime=1)
            print("[!] Too long")
            with open("tasks_star_long.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([server, x, y, datetime.now().strftime("%Y%m%d_%H%M%S")])
            self._game_window.esc()
            return False
        except pyautogui.ImageNotFoundException:
            pass

        try:
            with open("tasks_star_share.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([server, x, y, datetime.now().strftime("%Y%m%d_%H%M%S")])
            share = pyautogui.center(pyautogui.locateOnScreen("assets/share.png", confidence=0.8, minSearchTime=1))
            self._game_window.move_and_click(share.x, share.y)
            self._game_state = "spot"
            try:
                share_alliance = pyautogui.center(pyautogui.locateOnScreen("assets/share_alliance.png", confidence=0.8, minSearchTime=1))
                self._game_window.move_and_click(share_alliance.x, share_alliance.y)
                try:
                    share_button = pyautogui.center(pyautogui.locateOnScreen("assets/fr/share.png", confidence=0.8, minSearchTime=1))
                    self._game_window.move_and_click(share_button.x, share_button.y)
                    return True
                except Exception:
                    print("[!] share.share_fr not found")
                    self._game_state = "map"
                    self._game_window.esc()
                    return False
            except Exception:
                print("[!] share.share_alliance not found")
                self._game_state = "map"
                self._game_window.esc()
                return False
        except Exception:
            print(f"[!] spot.share not found")
            try:
                pyautogui.locateOnScreen("assets/poi_popup.png", confidence=0.9, minSearchTime=1)
                self._game_state = "map"
                self._game_window.esc()
                return False
            except:
                self._game_state = "map"
                return False
        return False


    def inspect_area(self):
        self.inspect_headquarters()

    def _excluded(self, needle, haystack, radius:int = 20) -> bool:
        if (needle.x > self._game_window.get_draggable_area_x_max()
            or needle.x < self._game_window.get_draggable_area_x_min()
            or needle.y < self._game_window.get_draggable_area_y_min()
            or needle.y > self._game_window.get_draggable_area_y_max()):
            return True
        for point in haystack:
            if hypot(needle.x - point.x, needle.y - point.y) <= radius:
                return True
        return False

    def inspect_headquarters(self):
        # 06_shield.png handled by 06.png
        levels = ["01", "06", "10", "14", "17", "17_shield", "17_burn", "20", "20_shield", "20_burn", "24", "24_shield", "27_shield", "30_shield", "woman", "woman_shield", "woman_burn", "frozen", "spaceship_shield"]
        inspected = []
        for level in levels:
            try:
                hqs = pyautogui.locateAllOnScreen("assets/hq/hq_"+level+".png", confidence=0.6, grayscale=True)
                print(f"level {level}:")
                for hq in hqs:
                    center = pyautogui.center(hq)
                    if self._excluded(center, inspected):
                        print("excluded")
                        continue
                    self.inspect_headquarter(center, level)
                    inspected.append(center)
            except Exception as e:
                print(e)
                #print(f" - None")
                pass

    def _sleep(self, sec: float) -> None:
        sleepSeconds = 5
        print(f"slow computer sleeping for {sleepSeconds}")
        time.sleep(sleepSeconds)

    def inspect_headquarter(self, hq, skin: str) -> Optional[HeadQuarter]:
        self._sleep(5)
        self._game_window.move_and_click(hq.x, hq.y)
        try:
            hq_info = pyautogui.locateOnScreen("assets/hq_info.png", confidence=0.8, minSearchTime=1)
            #hq_info = self._game_window.find_one("assets/hq_info.png", confidence=0.9)
            self._game_state = "hq"
        except Exception:
            print(f"[!] hq.info not found")
            try:
                like = pyautogui.locateOnScreen("assets/like.png", confidence=0.8, minSearchTime=1)
                self._game_window.esc()
            except Exception:
                pass
            finally:
                self._game_state = "map"
                return None

        try:
            hq_bookmark = pyautogui.center(pyautogui.locateOnScreen("assets/hq_bookmark.png", confidence=0.8, minSearchTime=1))
            #hq_bookmark = self._game_window.find_one_center("assets/hq_bookmark.png", confidence=0.8)
            headquarter = self.extract_user(hq_info, skin)
            if headquarter is None:
                return None
            self._game_window.move_and_click(hq_bookmark.x, hq_bookmark.y)
            self._game_state = "hq_bookmark"
            self.extract_coordinates(headquarter)
            with open("headquarters.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(headquarter.to_csv())
            headquarter.to_csv()
            self._headquarters.append(headquarter)
            print(headquarter)
            self._game_window.esc()
            self._game_state = "map"
        except Exception as e:
            print(f"[!] hq.bookmark not found")
            print(e)
            self._game_window.esc()
            self._game_state = "map"

    def _extract_user(self, info_icon) -> Optional[Owned]:
        if info_icon is None:
            return None

        try:
            pyautogui.screenshot("tmp/user.png", region=(
                int(info_icon.left + 25),
                int(info_icon.top),
                int(265),
                int(26)
            ))
            image = Image.open("tmp/user.png")
            text = pytesseract.image_to_string(image, lang='eng')
            text = re.sub(r"[\[\]\{\}\(\)]", "|", text)

            pattern = re.compile(r"(#(?P<server>\d{4})\s*)?(?:\|(?P<alliance>[^|]+)\|)?\s*(?P<username>.+)")
            result = pattern.match(text)
            if result:
                server = int(result.group("server")) if result.group("server") else None
                return Owned(
                    server=server,
                    username=result.group("username"),
                    discover_date=datetime.now(),
                    alliance=result.group("alliance"),
                )
        except Exception as e:
            print(e)
        finally:
            if os.path.exists("tmp/user.png"):
                os.remove("tmp/user.png")

    def extract_user(self, hq_info, skin: str) -> Optional[HeadQuarter]:
        try:
            pyautogui.screenshot("tmp/user.png", region=(
                int(hq_info.left + 25),
                int(hq_info.top),
                int(265),
                int(26)
            ))
            image = Image.open("tmp/user.png")
            text = pytesseract.image_to_string(image, lang='eng')
            text = re.sub(r"[\[\]\{\}\(\)]", "|", text)

            pattern = re.compile(r"#(?P<server>\d{4})\s*(?:\|(?P<alliance>[^|]+)\|)?\s*(?P<username>.+)")
            result = pattern.match(text)
            if result:
                return HeadQuarter(
                    server=int(result.group("server")),
                    username=result.group("username"),
                    discover_date=datetime.now(),
                    alliance=result.group("alliance"),
                    skin=skin,
                )
        except Exception as e:
            print(e)
        finally:
            if os.path.exists("tmp/user.png"):
                os.remove("tmp/user.png")

    def extract_coordinates(self, headquarter: HeadQuarter):
        try:
            special_button = pyautogui.locateOnScreen("assets/special.png", confidence=0.8, minSearchTime=1)
            enemy_button = pyautogui.locateOnScreen("assets/enemy.png", confidence=0.8, minSearchTime=1)
            min_x = int(special_button.left)
            min_y = int(special_button.top - 125)
            max_x = int(int(enemy_button.left) + int(enemy_button.width) - int(min_x))
            max_y = int(25)
            pyautogui.screenshot("tmp/coordinates.png", region=(min_x, min_y, max_x, max_y))
            image = Image.open("tmp/coordinates.png")
            text = pytesseract.image_to_string(image, lang='eng')
            if os.path.exists("tmp/coordinates.png"):
                os.remove("tmp/coordinates.png")
            pattern = re.compile(r"#(?P<server>\d+).*?(?P<x>\d+).*?(?P<y>\d+)")
            match = pattern.search(text)
            if match:
                headquarter.server = int(match.group("server"))
                headquarter.x = int(match.group("x"))
                headquarter.y = int(match.group("y"))
        except Exception as e:
            print(e)
        finally:
            if os.path.exists("tmp/coordinates.png"):
                os.remove("tmp/coordinates.png")

    def screenshot_draggable(self):
        time.sleep(0.3)
        pyautogui.screenshot("map.png", region=(
            self._game_window.get_draggable_area_x_min(),
            self._game_window.get_draggable_area_y_min(),
            self._game_window.get_draggable_area_width(),
            self._game_window.get_draggable_area_height(),
        ))

    def search_open(self):
        try:
            #self._game_window.find_and_click("assets/search.png", confidence=0.8)
            search_button = pyautogui.locateCenterOnScreen("assets/search.png", confidence=0.8, minSearchTime=1)
            self._game_window.move_and_click(search_button.x, search_button.y)
            self._game_state = "search"
        except Exception as e:
            self._game_state = "map"
            raise e

    def search_close(self):
        if self._game_state != "search":
            return
        self._game_window.esc()

    def search_enter_position(self, x:str = 0, y:str = 0):
        try:
            if self._game_state != "search":
                self.search_open()
        except:
            self._game_state = "map"
            return

        try:
            search_position_button = pyautogui.locateCenterOnScreen("assets/search_position.png", confidence=0.8, minSearchTime=1)
            #search_position_button = self._game_window.find_one_center("assets/search_position.png", confidence=0.8)
            self._game_window.move_and_click(search_position_button.x - 210, search_position_button.y)
            for c in x:
                pyautogui.press(c)

            self._game_window.move_and_click(search_position_button.x - 80, search_position_button.y)
            for c in y:
                pyautogui.press(c)

            self._game_window.move_and_click(search_position_button.x, search_position_button.y)
        except Exception:
            self._game_window.esc()

        finally:
            self._game_state = "map"
