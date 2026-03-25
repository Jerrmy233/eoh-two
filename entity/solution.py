from typing import List, Optional
import heapq


class Solution:
    """排样结果"""

    def __init__(self):
        # 利用率
        self.load_rate: float = 0.0
        # 装载零件列表
        self.sky_line_placed_part_list: List = []
        # 将最后的天际线存储起来（最小堆，存储 Segment 列表）
        self.sky_line: List = []

    def __repr__(self):
        return (f"Solution(load_rate={self.load_rate}, "
                f"placed_count={len(self.sky_line_placed_part_list)})")
