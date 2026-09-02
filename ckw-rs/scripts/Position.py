class Position:
    def __init__(
            self,
            x: int,
            y: int,
            left: int|None = None,
            top: int|None = None,
            width: int|None = None,
            height: int|None = None
    ):
        self.x = x
        self.y = y
        self.left = left
        self.top = top
        self.width = width
        self.height = height