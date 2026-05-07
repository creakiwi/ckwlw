from abc import ABC, abstractmethod
from creakiwi.window import Window
from typing import List

class Screen(ABC):
    def __init__(self, index: int):
        self._index: int = index
        self.windows: List[Window] = []

    def index(self) -> int:
        return self._index

    @abstractmethod
    def width(self) -> int:
        pass

    @abstractmethod
    def height(self) -> int:
        pass

    def __str__(self) -> str:
        return f'{self.__class__.__name__}(width: {self.width()}, height: {self.height()})'