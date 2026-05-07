from creakiwi.lastwar.game.Owned import Owned
from datetime import datetime
from typing import Optional

class Task(Owned):
    def __init__(
            self,
            server: int,
            discover_date: datetime,
            shared: bool = False,
            stared: bool = False,
            x: Optional[int] = None,
            y: Optional[int] = None,
            username: Optional[str] = None,
            alliance: Optional[str] = None,
            level: Optional[int] = None,
            timer: Optional[int] = None,
            image: Optional[str] = None,
            future: Optional[bool] = None,
            shareable: Optional[bool] = None,
    ):
        super().__init__(server, discover_date, shared, x, y, username, alliance)
        self.stared: bool = stared
        self.level: Optional[int] = level
        self.timer: Optional[int] = timer
        self.image: Optional[str] = image
        self.future: Optional[bool] = future
        self.shareable: Optional[bool] = shareable