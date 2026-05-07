from abc import ABC, abstractmethod
from creakiwi.display import Display

class Window(ABC):
    def __init__(self, display: Display, id: int, name: str, window):
        self._display = display
        self._id: int = id
        self._name: str = name
        self._window = window

    def display(self) -> Display:
        return self._display

    def id(self) -> int:
        return self._id

    def name(self) -> str:
        return self._name

    def window(self):
        return self._window

    @abstractmethod
    def x(self) -> int:
        pass

    @abstractmethod
    def y(self) -> int:
        pass

    @abstractmethod
    def width(self) -> int:
        pass

    @abstractmethod
    def height(self) -> int:
        pass

    def __str__(self) -> str:
        return f'{self.__class__.__name__}(id: {self.id()}, name: {self.name()}, x: {self.x()}, y: {self.y()}, width: {self.width()}, height: {self.height()})'