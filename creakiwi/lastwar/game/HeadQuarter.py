from datetime import datetime
from typing import Optional

class HeadQuarter:
    def __init__(
            self,
            server: int,
            username: str,
            discover_date: datetime,
            skin: Optional[str] = None,
            alliance: Optional[str] = None,
            x: Optional[int] = None,
            y: Optional[int] = None,
            power: Optional[int] = None,
            kills: Optional[int] = None,
    ):
        self.server = server
        self.username = username
        self.discover_date = discover_date
        self.skin = skin
        self.alliance = alliance
        self.x = x
        self.y = y
        self.power = power
        self.kills = kills

    def to_csv(self) -> []:
        return [self.server, self.x, self.y, self.username, self.discover_date.strftime("%Y%m%d_%H%M%S"), self.alliance, self.skin]

    def __str__(self) -> str:
        if self.alliance is not None:
            return f"HQ {self.username}@{self.alliance}#{self.server}(x:{self.x},y:{self.y})"
        return f"HQ {self.username}#{self.server}(x:{self.x},y:{self.y})"
