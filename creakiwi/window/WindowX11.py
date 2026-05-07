from .Window import Window
from creakiwi.display import Display
from Xlib.xobject.drawable import Window as XWindow

class WindowX11(Window):
    def __init__(self, display: Display, id: int, name: str, window):
        super().__init__(display, id, name, window)

    def x(self) -> int:
        return self._display.screen().root.translate_coords(self._window, 0, 0).x
        #return self._window.get_geometry().x

    def y(self) -> int:
        return self._display.screen().root.translate_coords(self._window, 0, 0).y
#        return self._window.get_geometry().y

    def width(self) -> int:
        return self._window.get_geometry().width

    def height(self) -> int:
        return self._window.get_geometry().height

    def window(self) -> XWindow:
        return super().window()