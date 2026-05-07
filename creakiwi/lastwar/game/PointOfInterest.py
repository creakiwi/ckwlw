from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional

class PointOfInterest(ABC):
    def __init__(
            self,
            server: int,
            discover_date: datetime,
            shared: bool = False,
            x: Optional[int] = None,
            y: Optional[int] = None,
    ):
        self.server: int = server
        self.discover_date: datetime = discover_date
        self.shared: bool = shared
        self.x: Optional[int] = x
        self.y: Optional[int] = y

    def __str__(self) -> str:
        return f"#{self.server}(x:{self.x},y:{self.y})"
