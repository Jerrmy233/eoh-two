class SkyLineMaterial:
    """板材（大矩形）"""

    def __init__(self, id: str = "", width: float = 0.0, height: float = 0.0):
        self.id = id
        self.width = width
        self.height = height

    def get_area(self) -> float:
        return self.width * self.height

    def clone(self) -> "SkyLineMaterial":
        return SkyLineMaterial(self.id, self.width, self.height)

    def __repr__(self):
        return f"SkyLineMaterial(id={self.id!r}, width={self.width}, height={self.height})"
