class SkyLinePart:
    """待排零件"""

    def __init__(self, id: str = "", width: float = 0.0, height: float = 0.0,
                 num: int = 1, is_allow_rotate: bool = False):
        self.id = id
        self.width = width
        self.height = height
        self.num = num
        self.is_allow_rotate = is_allow_rotate

    def clone(self) -> "SkyLinePart":
        return SkyLinePart(self.id, self.width, self.height, self.num, self.is_allow_rotate)

    def __repr__(self):
        return (f"SkyLinePart(id={self.id!r}, width={self.width}, height={self.height}, "
                f"num={self.num}, is_allow_rotate={self.is_allow_rotate})")
