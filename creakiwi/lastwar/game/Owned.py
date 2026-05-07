from creakiwi.lastwar.game.PointOfInterest import PointOfInterest
from datetime import datetime
from typing import Optional

class Owned(PointOfInterest):
    def __init__(
            self,
            server: int,
            discover_date: datetime,
            shared: bool = False,
            x: Optional[int] = None,
            y: Optional[int] = None,
            username: Optional[str] = None,
            alliance: Optional[str] = None,
    ):
        super().__init__(server, discover_date, shared, x, y)
        self.username: Optional[str] = username
        self.alliance: Optional[str] = alliance


    def __str__(self) -> str:
        if self.alliance is not None:
            return f"HQ {self.username}@{self.alliance}#{self.server}(x:{self.x},y:{self.y})"
        return f"HQ {self.username}#{self.server}(x:{self.x},y:{self.y})"
