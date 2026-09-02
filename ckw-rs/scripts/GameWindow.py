class GameWindow:
    def __init__(self, bot, window_x=0, window_y=0, window_w=1920, window_h=1080):
        self._bot = bot
        # Assuming fullscreen for now if window boundaries aren't known
        self._x = window_x
        self._y = window_y
        self._width = window_w
        self._height = window_h
        
        self._left_width = 75
        self._right_width = 95
        self._bottom_height = 190
        self._top_height = 115

    def get_draggable_area_x_min(self):
        return self._x + self._left_width

    def get_draggable_area_y_min(self):
        return self._y + self._top_height

    def get_draggable_area_x_max(self):
        return self._x + self._width - self._right_width

    def get_draggable_area_y_max(self):
        return self._y + self._height - self._bottom_height

    def get_draggable_area_width(self):
        return self.get_draggable_area_x_max() - self.get_draggable_area_x_min()

    def get_draggable_area_height(self):
        return self.get_draggable_area_y_max() - self.get_draggable_area_y_min()

    def get_center_x(self):
        return self.get_draggable_area_x_min() + int(self.get_draggable_area_width() / 2)

    def get_center_y(self):
        return self.get_draggable_area_y_min() + int(self.get_draggable_area_height() / 2)

    def move_center(self):
        self._bot.move_mouse(self.get_center_x(), self.get_center_y())

    def move_center_and_click(self):
        self._bot.click(self.get_center_x(), self.get_center_y())

    def move_to(self, x, y):
        self._bot.move_mouse(x, y)

    def _zoom(self, step):
        self._bot.wait(0.2)
        self.move_center()
        self._bot.scroll(step)

    def zoom_in_max(self):
        self._zoom(10)

    def zoom_out(self, step=1):
        self._zoom(-step)

    def find_one_center(self, image, confidence=0.8):
        # We need to map relative paths to absolute since we are running from a cargo dir
        path = f"../{image}"
        self._bot.wait(0.5)
        pos = self._bot.find_image(path, confidence, None, True)
        if pos:
            return pos
        raise Exception(f"Image not found: {image}")

    def move_and_click(self, x, y):
        self._bot.click(x, y)
        self._bot.wait(0.5)

    def drag_right(self):
        self._bot.drag_mouse(
            self.get_draggable_area_x_max(), self.get_center_y(),
            self.get_draggable_area_x_min() + int((self.get_center_x() - self.get_draggable_area_x_min()) / 2), self.get_center_y(),
            0.5
        )
        self._bot.wait(1.0)

    def esc(self):
        self._bot.press_key("esc")
        self._bot.wait(0.5)
