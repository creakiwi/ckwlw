import csv
import random
import re
import time
import os
from datetime import datetime
from collections import namedtuple
from math import hypot

# Import local copies
from HeadQuarter import HeadQuarter
from Owned import Owned
from Position import Position
from Task import Task
from HttpClient import HttpClient

from GameWindow import GameWindow

Point = namedtuple("Point", ["x", "y"])
Inspection = namedtuple("Inspection", ["info", "share", "like"])

class Interrupt:
    # Minimal mock for threaded interrupt signals if needed
    kill = False
    pause = False

class LastWarLegacy:
    def __init__(self, bot):
        self.iterations = 0
        self._bot = bot
        self._state_mouse = None
        self._game_name = 'lastwar-survivalgame'
        self._game_window = GameWindow(bot)
        self._game_state = "map"
        self._headquarters = []
        self._client = HttpClient("https://last-war.creakiwi.com", "0198f66d-4f04-7f47-a8fc-1b2835cb10e2")

    def connected(self):
        return True

    def save_state(self):
        # State mouse save/restore is tricky without direct OS cursors, we'll mock or skip
        pass

    def restore_state(self):
        pass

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

    def _crown_point(self, crown_size: int):
        if random.choice([True, False]):
            x = random.randint(1, crown_size)
        else:
            x = random.randint(1000 - crown_size, 999)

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

        i = 0
        y = init_y if i == 0 else min_val_y
        while y <= max_val:
            x = init_x if i == 0 else min_val_x
            while x <= max_val:
                if (x <= crown_size or x >= max_val - crown_size) or (y <= crown_size or y >= max_val - crown_size):
                    self.search_enter_position(str(x), str(y))
                    print(f"{x},{y}")
                    self._game_window.zoom_out(9)
                    self._game_window.move_to(self._game_window.get_center_x(), self._game_window.get_center_y()) # approximate
                    time.sleep(2.5)
                    print("sleepoff")
                    self.inspect_tasks(server, x, y)
                x += step_x
            y += step_y
            i += 1

    def go(self, server: int, x: int, y: int):
        with open("tasks_star_long.csv", newline="") as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                mx = int(row[1])
                my = int(row[2])
                self.search_enter_position(str(mx), str(my))
                self._game_window.zoom_out(9)
                self._game_window.move_to(self._game_window.get_center_x(), self._game_window.get_center_y())
                self.inspect_tasks(server, mx, my)

    def record(self, server: int, x: int, y: int):
        intr = Interrupt()
        step_y = 20
        map_x = x
        map_y = y

        sstart = time.time()
        while map_y < 1000:
            self.search_enter_position(str(map_x), str(map_y))
            self._game_window.zoom_out_fade(7)
            self._game_window.move_to(self._game_window.get_center_x(), self._game_window.get_center_y())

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

    def update(self, server: int, iterations: int = 1):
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

    def _find_tasks(self, server: int):
        tasks_templates = [
            "../assets/tasks/nm7_task_star.png",
            "../assets/tasks/nm7_task_star_share.png",
        ]
        tasks_inspected = set()

        for template in tasks_templates:
            tasks = self._find_on_region(template, grayscale=False, confidence=0.7)
            if len(tasks) > 0:
                print(f"try {template}: {len(tasks)}")
            for poi in tasks:
                poi_tuple = (poi.x, poi.y)
                if poi_tuple not in tasks_inspected:
                    task = self._inspect_task(poi, server, True, template == "../assets/tasks/nm7_task_star_share.png")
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

    def _share_alliance(self, task: Task, share):
        self._game_window.move_and_click(share.x, share.y)
        share_alliance = self._find_on_region("../assets/share_alliance.png", self._get_region_share(), False)
        share_close = self._find_on_region("../assets/share_close.png", self._get_region_share(), False)

        if len(share_alliance) == 0 and share_close:
            self._game_window.esc()
            return

        self._game_window.move_and_click(share_alliance[0].x, share_alliance[0].y)
        confirm = self._find_on_region("../assets/fr/share.png", self._get_region_share_confirm(), False)

        if len(confirm) == 0:
            self._game_window.esc()
            return

        self._game_window.move_and_click(confirm[0].x, confirm[0].y)
        task.shared = True

    def _poi_info(self, poi):
        infos = self._find_on_region("../assets/poi_info.png", self._get_region_inspect(poi), False)
        return infos[0] if len(infos) == 1 else None

    def _poi_share(self, poi):
        shares = self._find_on_region("../assets/poi_share.png", self._get_region_inspect(poi), False)
        return shares[0] if len(shares) == 1 else None

    def _poi_bookmark(self, poi):
        bookmarks = self._find_on_region("../assets/poi_bookmark.png", self._get_region_inspect(poi), False)
        return bookmarks[0] if len(bookmarks) == 1 else None

    def _poi_is_popup(self, poi) -> bool:
        popups = self._find_on_region("../assets/poi_popup.png", self._get_region_inspect(poi), False)
        return len(popups) > 0

    def _task_is_stealable(self, task: Task, poi) -> bool:
        timers = self._find_on_region("../assets/timer.png", self._get_region_inspect(poi), False, confidence=0.8)
        if len(timers) >= 1:
            print("timer")
            task.timer = self._extract_timer({"top": int(timers[0].y - 14), "left": int(timers[0].x + 12), "width": 102, "height": 30})
            task.discover_date = datetime.now()
            task.shareable = True
            return True

        interrogation_marks = self._find_on_region("../assets/interrogation_marks.png", self._get_region_inspect(poi), False, confidence=0.9)
        if len(interrogation_marks) > 0:
            task.future = True
            task.shareable = False
            task.timer = 0
            return True

        steals = self._find_on_region("../assets/task_steal_red.png", self._get_region_inspect(poi), False, 0.8)
        if len(steals) >= 1:
            task.shareable = True
            return True

        unstealables = self._find_on_region("../assets/task_unstealable.png", self._get_region_inspect(poi), False, confidence=0.955)
        if len(unstealables) == 0:
            task.shareable = True
            return True

        print("unstealable")
        task.shareable = False
        return False

    def _extract_level(self, region=None):
        if region:
            text = self._bot.extract_text_from_region(region["left"], region["top"], region["width"], region["height"], "0123456789")
            print(f"level {text}")
            return int(text) if text.isdigit() else None
        return None

    def _hms_to_seconds(self, text: str):
        if text is None:
            return None
        pattern = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d$")
        if not pattern.match(text):
            return None
        h, m, s = map(int, text.split(":"))
        return h * 3600 + m * 60 + s

    def _extract_timer(self, region=None):
        if region:
            text = self._bot.extract_text_from_region(region["left"], region["top"], region["width"], region["height"], "0123456789:")
            print(f"timer {text}")
            return self._hms_to_seconds(text)
        return None

    def _extract_coordinates(self, task: Task, bookmark):
        region_bookmark = self._get_region_bookmark()
        self._game_window.move_and_click(bookmark.x, bookmark.y)
        
        specials = self._find_on_region("../assets/special.png", region_bookmark)
        enemies = self._find_on_region("../assets/enemy.png", region_bookmark)

        if len(specials) != 1 or len(enemies) != 1:
            return

        special_button = specials[0]
        enemy_button = enemies[0]
        min_x = int(special_button.x - special_button.w // 2)
        max_x = int(enemy_button.x - enemy_button.w // 2) - min_x + enemy_button.w
        region = {
            "top": int(special_button.y - special_button.h // 2 - 125),
            "left": min_x,
            "width": max_x,
            "height": 25,
        }
        text = self._bot.extract_text_from_region(region["left"], region["top"], region["width"], region["height"], None)
        pattern = re.compile(
            r"#\s*(?P<server>\d{1,4})"
            r"(?:[^0-9]+X[:\s]*(?P<x>\d{1,3}))?"
            r"(?:[^0-9]+Y[:\s]*(?P<y>\d{1,3}))?",
            re.IGNORECASE
        )
        match = pattern.search(text)
        if match:
            task.server = int(match.group("server")) if match.group("server") and match.group("server").isdigit() else None
            task.x = int(match.group("x")) if match.group("x") and match.group("x").isdigit() else None
            task.y = int(match.group("y")) if match.group("y") and match.group("y").isdigit() else None

    def _find_on_region(self, image: str, region=None, grayscale: bool = True, confidence: float = 0.9, pixel_radius_exclusion: int = 20):
        # We need to format the region for the Rust Bot Context if provided.
        # Rust Bot Context expects Option<(u32, u32, u32, u32)>
        r = None
        if region:
            r = (region["left"], region["top"], region["width"], region["height"])
            
        matches = self._bot.find_all_images(image, confidence, r, grayscale)
        found = []
        for match in matches:
            center_x, center_y, w, h = match
            # Create a Position object roughly matching the old API expectation
            pos = Position(
                center_x, center_y,
                center_x - w//2, center_y - h//2,
                w, h
            )
            if not self._excluded(pos, found, pixel_radius_exclusion):
                found.append(pos)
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

    def tasks(self, iterations: int, crown_size: int, server: int):
        self.iterations = 0
        while True:
            if iterations != 0:
                if self.iterations >= iterations:
                    break
                self.iterations += 1
            point = self._crown_point(crown_size)
            x, y = point[0], point[1]
            self.search_enter_position(str(x), str(y))
            self._game_window.move_to(self._game_window.get_center_x(), self._game_window.get_center_y())
            self.inspect_tasks(server, x, y)

    def inspect_tasks(self, server: int, x: int, y: int):
        try:
            tasks = self._find_on_region("../assets/tasks/task_star.png", confidence=0.7, grayscale=True)
            inspected = []
            i = 0
            for task in tasks:
                if i == 0:
                    try:
                        if self._excluded(task, inspected):
                            continue
                        result = self.share_alliance(server, task, x, y)
                        inspected.append(task)
                        if result is True:
                            i += 1
                    except Exception:
                        pass
        except Exception:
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
        position = self._compute(spot, x, y)

        if self._bot.find_image("../assets/interrogation_marks.png", 0.9, None, True):
            print("????")
            with open("tasks_star_long.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([server, position[0], position[1], datetime.now().strftime("%Y%m%d_%H%M%S")])
            self._game_window.esc()
            return False

        info_icon = self._bot.find_image("../assets/poi_info.png", 0.8, None, True)
        if info_icon:
            self._game_state = "poi"
        else:
            print("[!] task.info not found")
            if self._bot.find_image("../assets/like.png", 0.8, None, True):
                self._game_window.esc()
                return False
            else:
                if self._bot.find_image("../assets/poi_popup.png", 0.9, None, True):
                    pass
                else:
                    self._game_state = "map"
                    return False

        if not shareable and self._bot.find_image("../assets/timer.png", 0.8, None, True):
            shareable = True

        if not shareable and self._bot.find_image("../assets/task_full.png", 0.98, None, False):
            self._game_window.esc()
            return False

        if not shareable and self._bot.find_image("../assets/fr/rewards.png", 0.9, None, True):
            shareable = True

        if not shareable and self._bot.find_image("../assets/task_share.png", 0.9, None, False):
            shareable = True
            
        if not shareable:
            print("[!] Too long")
            with open("tasks_star_long.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([server, position[0], position[1], datetime.now().strftime("%Y%m%d_%H%M%S")])
            self._game_window.esc()
            return False

        if self._bot.find_image("../assets/interrogation_marks.png", 0.8, None, True):
            with open("tasks_star_long.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([server, x, y, datetime.now().strftime("%Y%m%d_%H%M%S")])
            self._game_window.esc()
            return False

        try:
            with open("tasks_star_share.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([server, x, y, datetime.now().strftime("%Y%m%d_%H%M%S")])
                
            share = self._bot.find_image("../assets/share.png", 0.8, None, True)
            if share:
                self._game_window.move_and_click(share[0], share[1])
                self._game_state = "spot"
                
                share_alliance = self._bot.find_image("../assets/share_alliance.png", 0.8, None, True)
                if share_alliance:
                    self._game_window.move_and_click(share_alliance[0], share_alliance[1])
                    
                    share_button = self._bot.find_image("../assets/fr/share.png", 0.8, None, True)
                    if share_button:
                        self._game_window.move_and_click(share_button[0], share_button[1])
                        return True
                    else:
                        self._game_state = "map"
                        self._game_window.esc()
                        return False
                else:
                    self._game_state = "map"
                    self._game_window.esc()
                    return False
        except Exception:
            if self._bot.find_image("../assets/poi_popup.png", 0.9, None, True):
                self._game_state = "map"
                self._game_window.esc()
                return False
            else:
                self._game_state = "map"
                return False
        return False

    def inspect_area(self):
        self.inspect_headquarters()

    def _excluded(self, needle, haystack, radius: int = 20) -> bool:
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
        levels = ["01", "06", "10", "14", "17", "17_shield", "17_burn", "20", "20_shield", "20_burn", "24", "24_shield", "27_shield", "30_shield", "woman", "woman_shield", "woman_burn", "frozen", "spaceship_shield"]
        inspected = []
        for level in levels:
            try:
                hqs = self._find_on_region(f"../assets/hq/hq_{level}.png", confidence=0.6, grayscale=True)
                for hq in hqs:
                    if self._excluded(hq, inspected):
                        continue
                    self.inspect_headquarter(hq, level)
                    inspected.append(hq)
            except Exception as e:
                pass

    def _sleep(self, sec: float) -> None:
        self._bot.wait(sec)

    def inspect_headquarter(self, hq, skin: str):
        self._sleep(5)
        self._game_window.move_and_click(hq.x, hq.y)
        
        hq_info = self._bot.find_image("../assets/hq_info.png", 0.8, None, True)
        if hq_info:
            self._game_state = "hq"
        else:
            if self._bot.find_image("../assets/like.png", 0.8, None, True):
                self._game_window.esc()
            self._game_state = "map"
            return None

        hq_bookmark = self._bot.find_image("../assets/hq_bookmark.png", 0.8, None, True)
        if hq_bookmark:
            # Recreate region for user extraction
            hq_info_region = {"left": hq_info[0] - 20, "top": hq_info[1] - 20, "width": 40, "height": 40} # rough approx of bounds
            headquarter = self.extract_user(hq_info_region, skin)
            if headquarter is None:
                return None
                
            self._game_window.move_and_click(hq_bookmark[0], hq_bookmark[1])
            self._game_state = "hq_bookmark"
            self.extract_coordinates(headquarter)
            
            with open("headquarters.csv", mode="a", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(headquarter.to_csv())
            self._headquarters.append(headquarter)
            print(headquarter)
            
            self._game_window.esc()
            self._game_state = "map"
        else:
            self._game_window.esc()
            self._game_state = "map"

    def _extract_user(self, info_icon):
        if info_icon is None:
            return None
        text = self._bot.extract_text_from_region(int(info_icon["left"] + 25), int(info_icon["top"]), 265, 26, None)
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
        return None

    def extract_user(self, hq_info, skin: str):
        text = self._bot.extract_text_from_region(int(hq_info["left"] + 25), int(hq_info["top"]), 265, 26, None)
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
        return None

    def extract_coordinates(self, headquarter: HeadQuarter):
        special_button = self._bot.find_image("../assets/special.png", 0.8, None, True)
        enemy_button = self._bot.find_image("../assets/enemy.png", 0.8, None, True)
        if special_button and enemy_button:
            min_x = int(special_button[0] - 20)
            min_y = int(special_button[1] - 125)
            max_x = int(enemy_button[0] + 20) - min_x
            max_y = 25
            text = self._bot.extract_text_from_region(min_x, min_y, max_x, max_y, None)
            pattern = re.compile(r"#(?P<server>\d+).*?(?P<x>\d+).*?(?P<y>\d+)")
            match = pattern.search(text)
            if match:
                headquarter.server = int(match.group("server"))
                headquarter.x = int(match.group("x"))
                headquarter.y = int(match.group("y"))

    def search_open(self):
        search_button = self._bot.find_image("../assets/search.png", 0.8, None, True)
        if search_button:
            self._game_window.move_and_click(search_button[0], search_button[1])
            self._game_state = "search"
        else:
            self._game_state = "map"
            raise Exception("Search button not found")

    def search_close(self):
        if self._game_state != "search":
            return
        self._game_window.esc()

    def search_enter_position(self, x: str, y: str):
        try:
            if self._game_state != "search":
                self.search_open()
        except:
            self._game_state = "map"
            return

        search_position_button = self._bot.find_image("../assets/search_position.png", 0.8, None, True)
        if search_position_button:
            self._game_window.move_and_click(search_position_button[0] - 210, search_position_button[1])
            for c in x:
                self._bot.press_key(c)
                self._bot.wait(0.1)

            self._game_window.move_and_click(search_position_button[0] - 80, search_position_button[1])
            for c in y:
                self._bot.press_key(c)
                self._bot.wait(0.1)

            self._game_window.move_and_click(search_position_button[0], search_position_button[1])
        else:
            self._game_window.esc()
        
        self._game_state = "map"
