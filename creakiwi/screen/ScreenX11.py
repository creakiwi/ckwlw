from .Screen import Screen

class ScreenX11(Screen):
    def __init__(self, index: int, screen):
        super().__init__(index)
        self.screen = screen

    def width(self) -> int:
        return self.screen.width_in_pixels

    def height(self) -> int:
        return self.screen.height_in_pixels