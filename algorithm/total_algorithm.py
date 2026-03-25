import random
from typing import Dict, List

from entity.calculate_param import CalculateParam
from entity.sky_line_material import SkyLineMaterial
from entity.sky_line_part import SkyLinePart
from entity.sky_line_placed_part import SkyLinePlacedPart
from entity.solution import Solution
from algorithm.packing_algorithm import PackingAlgorithm
from utils.clone_util import string_list_clone, string_long_hash_map_clone
from utils.neighbor_util import swap_two_appoint_element_randomly


# ---------------------------------------------------------------------------
# TotalAlgorithm — 总算法（局部搜索 + 多板材排样）
# 对应 Java 版 com.dam.algorithm.TotalAlgorithm
# ---------------------------------------------------------------------------


class TotalAlgorithm:

    # ------------------------------------------------------------------
    # 公共接口
    # ------------------------------------------------------------------

    def pack_one_material_solve(
        self,
        sky_line_material: SkyLineMaterial,
        sky_line_part_list: List[SkyLinePart],
        calculate_param: CalculateParam,
    ) -> Solution:
        """
        在一块材料上面排样（二维排样求解方法）。
        对应 Java 版 packOneMaterialSolve。
        """
        knife_radius = calculate_param.knife_diameter / 2

        id_and_real_part_map: Dict[str, SkyLinePart] = {}
        id_and_fake_part_map: Dict[str, SkyLinePart] = {}
        id_and_part_num_map: Dict[str, int] = {}

        for part in sky_line_part_list:
            id_and_real_part_map[part.id] = part
            id_and_part_num_map[part.id] = part.num
            fake_part = part.clone()
            fake_part.width += knife_radius
            fake_part.height += knife_radius
            id_and_fake_part_map[fake_part.id] = fake_part

        # 修改材料（考虑预留边界距离和刀径）
        fake_material = sky_line_material.clone()
        fake_material.width -= (
            calculate_param.left_margin
            + calculate_param.right_margin
            + calculate_param.knife_diameter
        )
        fake_material.height -= (
            calculate_param.up_margin
            + calculate_param.down_margin
            + calculate_param.knife_diameter
        )

        solution = self.local_search(fake_material, id_and_fake_part_map, id_and_part_num_map)

        # 恢复间距，重新计算利用率
        total_area = 0.0
        for placed in solution.sky_line_placed_part_list:
            placed.width -= knife_radius
            placed.height -= knife_radius
            total_area += placed.width * placed.height
        solution.load_rate = total_area / sky_line_material.get_area()

        return solution

    def pack_multi_material_solve(
        self,
        sky_line_material: SkyLineMaterial,
        sky_line_part_list: List[SkyLinePart],
        calculate_param: CalculateParam,
    ) -> List[Solution]:
        """
        在多块材料上面排样（二维排样求解方法）。
        对应 Java 版 packMultiMaterialSolve。
        """
        knife_diameter = calculate_param.knife_diameter
        solution_list: List[Solution] = []

        # 修改材料（考虑预留边界距离和刀径）
        fake_material = sky_line_material.clone()
        fake_material.width -= (
            calculate_param.left_margin
            + calculate_param.right_margin
            - knife_diameter          # Java: + knifeDiameter（注意原始代码符号）
        )
        fake_material.height -= (
            calculate_param.up_margin
            + calculate_param.down_margin
            - knife_diameter
        )

        id_and_real_part_map: Dict[str, SkyLinePart] = {}
        id_and_fake_part_map: Dict[str, SkyLinePart] = {}
        id_and_part_num_map: Dict[str, int] = {}

        for part in sky_line_part_list:
            id_and_real_part_map[part.id] = part
            fake_part = part.clone()
            fake_part.width += knife_diameter
            fake_part.height += knife_diameter

            if self._judge_part_can_be_packed(fake_material, fake_part):
                id_and_part_num_map[part.id] = part.num
                id_and_fake_part_map[fake_part.id] = fake_part

        # 循环排样，直到所有零件都已排完
        while len(id_and_part_num_map) > 0:
            solution = self.local_search(fake_material, id_and_fake_part_map, id_and_part_num_map)
            # 更新 id_and_part_num_map
            for placed in solution.sky_line_placed_part_list:
                num = id_and_part_num_map.get(placed.id)
                if num is not None:
                    if num > 1:
                        id_and_part_num_map[placed.id] = num - 1
                    else:
                        del id_and_part_num_map[placed.id]
            solution_list.append(solution)

        # 结果后处理：还原回边界，重新计算利用率
        for solution in solution_list:
            total_area = 0.0
            for placed in solution.sky_line_placed_part_list:
                placed.x += calculate_param.left_margin
                placed.y += calculate_param.down_margin
                placed.width -= knife_diameter
                placed.height -= knife_diameter
                total_area += placed.width * placed.height
            solution.load_rate = total_area / sky_line_material.get_area()

        return solution_list

    # ------------------------------------------------------------------
    # 局部搜索
    # ------------------------------------------------------------------

    def local_search(
        self,
        fake_material: SkyLineMaterial,
        id_and_fake_part_map: Dict[str, SkyLinePart],
        id_and_part_num_map: Dict[str, int],
    ) -> Solution:
        """
        生成四种基础序列（按周长/面积/宽/高降序排列），
        并对每种序列进行局部搜索（随机交换两个矩形位置）。
        对应 Java 版 localSearch。
        """
        rng = random.Random(1 - 5)   # 与 Java 版保持相同种子

        # 计算总数量
        total_rectangle_num = sum(id_and_part_num_map.values())

        # 初始序列（只含有数量 > 0 的 id）
        init_sequence = [k for k, v in id_and_part_num_map.items() if v > 0]

        # 按周长降序
        seq1 = string_list_clone(init_sequence)
        seq1.sort(key=lambda pid: (
            id_and_fake_part_map[pid].width + id_and_fake_part_map[pid].height
        ) * 2, reverse=True)

        # 按面积降序
        seq2 = string_list_clone(init_sequence)
        seq2.sort(key=lambda pid:
            id_and_fake_part_map[pid].width * id_and_fake_part_map[pid].height,
            reverse=True)

        # 按宽度降序
        seq3 = string_list_clone(init_sequence)
        seq3.sort(key=lambda pid: id_and_fake_part_map[pid].width, reverse=True)

        # 按高度降序
        seq4 = string_list_clone(init_sequence)
        seq4.sort(key=lambda pid: id_and_fake_part_map[pid].height, reverse=True)

        sequence_list = [seq1, seq2, seq3, seq4]

        global_best_solution: Solution = None

        for sequence in sequence_list:
            solution = PackingAlgorithm().solve_one_order(
                fake_material,
                id_and_fake_part_map,
                string_long_hash_map_clone(id_and_part_num_map),
                string_list_clone(sequence),
            )
            if global_best_solution is None or solution.load_rate > global_best_solution.load_rate:
                global_best_solution = solution

            if len(sequence) > 2:
                for _ in range(total_rectangle_num):
                    new_sequence = self._generate_new_sequence_by_swap(sequence, rng)
                    new_solution = PackingAlgorithm().solve_one_order(
                        fake_material,
                        id_and_fake_part_map,
                        string_long_hash_map_clone(id_and_part_num_map),
                        string_list_clone(new_sequence),
                    )
                    if new_solution.load_rate > global_best_solution.load_rate:
                        global_best_solution = new_solution
                        sequence = new_sequence

        return global_best_solution

    # ------------------------------------------------------------------
    # 私有工具
    # ------------------------------------------------------------------

    @staticmethod
    def _judge_part_can_be_packed(
        fake_material: SkyLineMaterial,
        fake_part: SkyLinePart,
    ) -> bool:
        """判断零件是否可以被排样到材料上（含旋转）。"""
        if fake_part.width <= fake_material.width and fake_part.height <= fake_material.height:
            return True
        if fake_part.height <= fake_material.width and fake_part.width <= fake_material.height:
            return True
        return False

    @staticmethod
    def _generate_new_sequence_by_swap(
        sequence: List[str],
        rng: random.Random,
    ) -> List[str]:
        """随机交换序列中的两个元素，产生新序列。"""
        return swap_two_appoint_element_randomly(sequence, None, rng)
