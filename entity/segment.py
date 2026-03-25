from functools import total_ordering


@total_ordering
class Segment:
    """
    天际线线段。
    排序规则：y 越小越优先；y 相同时 x 越小越优先。
    """

    def __init__(self, x: float, y: float, width: float):
        self.x = x
        self.y = y
        self.width = width

    def __eq__(self, other):
        if not isinstance(other, Segment):
            return NotImplemented
        return self.y == other.y and self.x == other.x

    def __lt__(self, other):
        if not isinstance(other, Segment):
            return NotImplemented
        if self.y != other.y:
            return self.y < other.y
        return self.x < other.x

    def __repr__(self):
        return f"Segment(x={self.x}, y={self.y}, width={self.width})"
