class SkyLinePlacedPart:
    """已摆放的零件"""

    def __init__(self, id: str, x: float, y: float, width: float, height: float, is_rotate: bool):
        self.id = id
        self.x = x
        self.y = y
        # 实际摆放的宽和高，根据 is_rotate 可还原回原来 part 的高
        self.width = width
        self.height = height
        self.is_rotate = is_rotate

    def get_area(self) -> float:
        return self.width * self.height

    def __repr__(self):
        return (f"SkyLinePlacedPart(id={self.id!r}, x={self.x}, y={self.y}, "
                f"width={self.width}, height={self.height}, is_rotate={self.is_rotate})")
