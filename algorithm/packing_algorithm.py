import heapq
from typing import Dict, List, Optional

from entity.segment import Segment
from entity.sky_line_material import SkyLineMaterial
from entity.sky_line_part import SkyLinePart
from entity.sky_line_placed_part import SkyLinePlacedPart
from entity.solution import Solution

# 是否区分靠左还是靠右（对应 Java 版 isNeedDistinguishLeftOrRight = false）
_IS_NEED_DISTINGUISH_LEFT_OR_RIGHT = False


class PackingAlgorithm:
    """天际线装箱算法，对应 Java 版 PackingAlgorithm。"""

    # ------------------------------------------------------------------
    # 公共接口
    # ------------------------------------------------------------------

    def solve_one_order(
        self,
        sky_line_material: SkyLineMaterial,
        id_and_part_map: Dict[str, SkyLinePart],
        id_and_part_num_map: Dict[str, int],
        sequence: List[str],
    ) -> Solution:
        """
        求解单个订单的排样结果。
        id_and_part_num_map 和 sequence 会被就地修改，调用前请传入副本。
        """
        sky_line: List[Segment] = []
        heapq.heappush(sky_line, Segment(0, 0, sky_line_material.width))

        solution = Solution()
        solution.sky_line_placed_part_list = []

        self._sky_line_pack(
            sky_line_material, id_and_part_map, id_and_part_num_map,
            sequence, sky_line, solution,
        )

        solution.sky_line = sky_line
        total_area = sum(p.width * p.height for p in solution.sky_line_placed_part_list)
        solution.load_rate = total_area / sky_line_material.get_area()
        return solution

    def solve_multi_order(
        self,
        sky_line_material: SkyLineMaterial,
        id_and_part_map_list: List[Dict[str, SkyLinePart]],
        id_and_part_num_map_list: List[Dict[str, int]],
        sequence_list: List[List[str]],
    ) -> Solution:
        """
        求解多个订单：先装第一个订单，保留天际线再装下一个。
        """
        sky_line: List[Segment] = []
        heapq.heappush(sky_line, Segment(0, 0, sky_line_material.width))

        solution = Solution()
        solution.sky_line_placed_part_list = []

        for i in range(len(id_and_part_map_list)):
            if len(sky_line) == 0:
                break
            self._sky_line_pack(
                sky_line_material,
                id_and_part_map_list[i],
                id_and_part_num_map_list[i],
                sequence_list[i],
                sky_line,
                solution,
            )

        solution.sky_line = sky_line
        return solution

    # ------------------------------------------------------------------
    # 核心私有方法
    # ------------------------------------------------------------------

    def _sky_line_pack(
        self,
        sky_line_material: SkyLineMaterial,
        id_and_part_map: Dict[str, SkyLinePart],
        id_and_part_num_map: Dict[str, int],
        sequence: List[str],
        sky_line: List[Segment],
        solution: Solution,
    ) -> None:
        """基于天际线装载矩形（就地修改 sky_line / sequence / id_and_part_num_map）。"""
        while len(sky_line) > 0 and len(sequence) > 0:
            lh = sky_line_material.height + 1
            rh = lh

            shortest: Segment = heapq.heappop(sky_line)
            left_seg: Optional[Segment] = None
            right_seg: Optional[Segment] = None

            for seg in sky_line:
                if self._doubles_equal(seg.x + seg.width, shortest.x):
                    lh = seg.y - shortest.y
                    left_seg = seg
                if self._doubles_equal(seg.x, shortest.x + shortest.width):
                    rh = seg.y - shortest.y
                    right_seg = seg
                if left_seg is not None and right_seg is not None:
                    break

            best_score = -1
            best_part_id = ""
            place_type = -1
            best_rotate = False

            for part_id in sequence:
                part = id_and_part_map[part_id]
                arr = self._score(
                    shortest.y, shortest.width,
                    sky_line_material.height, lh, rh,
                    part.width, part.height,
                )
                is_rotate = False
                if part.is_allow_rotate:
                    arr1 = self._score(
                        shortest.y, shortest.width,
                        sky_line_material.height, lh, rh,
                        part.height, part.width,
                    )
                    if arr1[0] > arr[0]:
                        is_rotate = True
                        arr[0] = arr1[0]
                        arr[1] = arr1[1]

                if arr[0] > best_score:
                    best_rotate = is_rotate
                    best_score = arr[0]
                    best_part_id = part_id
                    place_type = arr[1]

                if arr[0] == arr[2]:
                    break  # 已达最高分，提前退出

            if place_type == -1:
                # 当前 segment 放不下任何矩形，与相邻较矮的 segment 合并
                if lh < rh or (lh == rh and lh < sky_line_material.height):
                    left_seg.width += shortest.width
                    heapq.heapify(sky_line)
                elif rh < lh:
                    sky_line.remove(right_seg)
                    shortest.y = right_seg.y
                    shortest.width += right_seg.width
                    heapq.heappush(sky_line, shortest)
                else:
                    break
            else:
                self._place(
                    sky_line, shortest, best_part_id,
                    id_and_part_map, id_and_part_num_map,
                    sequence, solution, place_type, best_rotate,
                )

    def _place(
        self,
        sky_line: List[Segment],
        shortest: Segment,
        part_id: str,
        id_and_part_map: Dict[str, SkyLinePart],
        id_and_part_num_map: Dict[str, int],
        sequence: List[str],
        solution: Solution,
        place_type: int,
        best_rotate: bool,
    ) -> None:
        """装载矩形并更新天际线。"""
        part = id_and_part_map[part_id]

        num = id_and_part_num_map[part_id]
        if num > 1:
            id_and_part_num_map[part_id] = num - 1
        else:
            del id_and_part_num_map[part_id]
            sequence.remove(part_id)

        place_wid = part.height if best_rotate else part.width
        place_hei = part.width if best_rotate else part.height

        if place_type == 0:
            solution.sky_line_placed_part_list.append(SkyLinePlacedPart(
                part.id, shortest.x, shortest.y, place_wid, place_hei, best_rotate,
            ))
            self._add_segment(sky_line, Segment(shortest.x, shortest.y + place_hei, place_wid))
            self._add_segment(sky_line, Segment(shortest.x + place_wid, shortest.y, shortest.width - place_wid))
        else:
            solution.sky_line_placed_part_list.append(SkyLinePlacedPart(
                part.id,
                shortest.x + shortest.width - place_wid,
                shortest.y,
                place_wid, place_hei, best_rotate,
            ))
            self._add_segment(sky_line, Segment(shortest.x, shortest.y, shortest.width - place_wid))
            self._add_segment(sky_line, Segment(
                shortest.x + shortest.width - place_wid,
                shortest.y + place_hei,
                place_wid,
            ))

    @staticmethod
    def _add_segment(sky_line: List[Segment], segment: Segment) -> None:
        if segment.width > 0:
            heapq.heappush(sky_line, segment)

    # ------------------------------------------------------------------
    # 评分
    # ------------------------------------------------------------------

    def _score(
        self,
        segment_y: float, segment_wid: float, material_hei: float,
        lh: float, rh: float,
        part_width: float, part_height: float,
    ) -> List[int]:
        """
        对当前 segment 放置 part_width x part_height 的矩形进行评分。
        返回 [score, pack_side, max_score]
          pack_side: 0=靠左, 1=靠右
        """
        pack_side = 0
        use_score_type = 3
        max_score = {1: 3, 2: 9, 3: 7}[use_score_type]

        if part_width > segment_wid or (segment_y + part_height) > material_hei:
            return [-1, 0, max_score]

        score = 0
        cd = self._compare_double

        if use_score_type == 1:
            if self._doubles_equal(segment_wid, part_width):
                score += 1
            if self._doubles_equal(rh, part_height):
                score += 1
                if _IS_NEED_DISTINGUISH_LEFT_OR_RIGHT:
                    pack_side = 1
            if self._doubles_equal(lh, part_height):
                score += 1
                pack_side = 0

        elif use_score_type == 2:
            score = int((part_width * 10) / segment_wid)

        elif use_score_type == 3:
            if lh >= rh:
                if   cd(part_width, segment_wid) == 0  and cd(part_height, lh) == 0:   score = 7
                elif cd(part_width, segment_wid) == 0  and cd(part_height, rh) == 0:   score = 6
                elif cd(part_width, segment_wid) == 0  and cd(part_height, lh) == 1:   score = 5
                elif cd(part_width, segment_wid) == -1 and cd(part_height, lh) == 0:   score = 4
                elif (cd(part_width, segment_wid) == 0
                      and cd(part_height, lh) == -1
                      and cd(part_height, rh) == 1):                                    score = 3
                elif cd(part_width, segment_wid) == -1 and cd(part_height, rh) == 0:
                    score = 2
                    if _IS_NEED_DISTINGUISH_LEFT_OR_RIGHT: pack_side = 1
                elif cd(part_width, segment_wid) == 0  and cd(part_height, rh) == -1:  score = 1
                elif cd(part_width, segment_wid) == -1 and cd(part_height, lh) != 0:   score = 0
            else:
                if   cd(part_width, segment_wid) == 0  and cd(part_height, rh) == 0:   score = 7
                elif cd(part_width, segment_wid) == 0  and cd(part_height, lh) == 0:   score = 6
                elif cd(part_width, segment_wid) == 0  and cd(part_height, rh) == 1:   score = 5
                elif cd(part_width, segment_wid) == -1 and cd(part_height, rh) == 0:
                    score = 4
                    if _IS_NEED_DISTINGUISH_LEFT_OR_RIGHT: pack_side = 1
                elif (cd(part_width, segment_wid) == 0
                      and cd(part_height, rh) == -1
                      and cd(part_height, lh) == 1):                                    score = 3
                elif cd(part_width, segment_wid) == -1 and cd(part_height, lh) == 0:   score = 2
                elif cd(part_width, segment_wid) == 0  and cd(part_height, lh) == -1:  score = 1
                elif cd(part_width, segment_wid) == -1 and cd(part_height, rh) != 0:
                    score = 0
                    if _IS_NEED_DISTINGUISH_LEFT_OR_RIGHT: pack_side = 1

        return [score, pack_side, max_score]

    # ------------------------------------------------------------------
    # 工具方法
    # ------------------------------------------------------------------

    @staticmethod
    def _doubles_equal(a: float, b: float) -> bool:
        """判断两个浮点数是否近似相等（误差 < 0.001）。"""
        return abs(a - b) < 0.001

    @staticmethod
    def _compare_double(d1: float, d2: float) -> int:
        """比较两浮点数：0=相等，1=d1>d2，-1=d1<d2（误差 1e-6）。"""
        if abs(d1 - d2) < 1e-6:
            return 0
        return -1 if d1 < d2 else 1
