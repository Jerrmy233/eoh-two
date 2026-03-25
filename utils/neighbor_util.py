import random as _random
from typing import List, Optional


# ---------------------------------------------------------------------------
# NeighborUtil — 邻域操作工具类
# 对应 Java 版 com.dam.utils.NeighborUtil
# ---------------------------------------------------------------------------


def _judge_whether_element_in_arr(element: int, arr) -> bool:
    """判断一个元素是否在数组中"""
    if arr is None:
        return False
    return element in arr


def generate_two_index_randomly(sequence_len: int, exclude_index_arr,
                                rng: _random.Random) -> List[int]:
    """
    随机生成两个不同的（且不在排除列表中的）索引。

    :param sequence_len:      序列长度
    :param exclude_index_arr: 不能被作为随机索引的索引集合（可为 None）
    :param rng:               Random 实例
    :return: [r1, r2]
    """
    r1 = int(rng.random() * sequence_len)
    while _judge_whether_element_in_arr(r1, exclude_index_arr):
        r1 = int(rng.random() * sequence_len)

    r2 = int(rng.random() * sequence_len)
    while r2 == r1 or _judge_whether_element_in_arr(r2, exclude_index_arr):
        r2 = int(rng.random() * sequence_len)

    return [r1, r2]


def swap_two_appoint_element(sequence: List[str], index1: int, index2: int,
                             need_data_validation: bool) -> List[str]:
    """
    给定一个序列和两个索引，将两个索引对应的元素进行交换，返回新序列。
    """
    if need_data_validation:
        if index1 >= len(sequence) or index2 >= len(sequence):
            raise IndexError("索引越界")
        if index1 == index2:
            raise ValueError("index1 == index2")

    sequence_clone = list(sequence)
    sequence_clone[index1], sequence_clone[index2] = sequence_clone[index2], sequence_clone[index1]
    return sequence_clone


def swap_two_appoint_element_randomly(sequence: List[str], exclude_index_arr,
                                      rng: _random.Random) -> List[str]:
    """随机生成两个索引来交换。"""
    arr = generate_two_index_randomly(len(sequence), exclude_index_arr, rng)
    return swap_two_appoint_element(sequence, arr[0], arr[1], False)


def reverse_sequence_between_two_appoint_index(sequence: List[int], index1: int, index2: int,
                                               need_data_validation: bool) -> List[int]:
    """
    通过反转 index1 和 index2 之间的元素产生新的序列。
    """
    if need_data_validation:
        if index1 >= len(sequence) or index2 >= len(sequence):
            raise IndexError("索引越界")
        if index1 == index2:
            raise ValueError("index1 == index2")

    sequence_clone = list(sequence)
    # 保证 index1 < index2
    if index2 < index1:
        index1, index2 = index2, index1

    while index1 < index2:
        sequence_clone[index1], sequence_clone[index2] = sequence_clone[index2], sequence_clone[index1]
        index1 += 1
        index2 -= 1

    return sequence_clone


def reverse_sequence_between_two_element_randomly(sequence: List[int], exclude_index_arr,
                                                  rng: _random.Random) -> List[int]:
    """随机翻转两个索引之间的序列片段。"""
    arr = generate_two_index_randomly(len(sequence), exclude_index_arr, rng)
    return reverse_sequence_between_two_appoint_index(sequence, arr[0], arr[1], False)


def insert_element_from_index1_to_index2(sequence: List[int], index1: int, index2: int,
                                         need_data_validation: bool) -> List[int]:
    """
    将 index1 的元素插入到 index2 的位置。
    type 0: 前面插到后面；type 1: 后面插到前面。
    """
    if need_data_validation:
        if index1 >= len(sequence) or index2 >= len(sequence):
            raise IndexError("索引越界")
        if index1 == index2:
            raise ValueError("index1 == index2")

    sequence_clone = list(sequence)
    insert_type = 0 if index1 < index2 else 1

    if insert_type == 0:
        # 将前面的元素插到后面
        move_element = sequence_clone[index1]
        for i in range(index1 + 1, index2 + 1):
            sequence_clone[i - 1] = sequence_clone[i]
        sequence_clone[index2] = move_element
    else:
        # 将后面的元素插到前面
        move_element = sequence_clone[index1]
        for i in range(index1, index2, -1):
            sequence_clone[i] = sequence_clone[i - 1]
        sequence_clone[index2] = move_element

    return sequence_clone


def insert_element_to_other_position(sequence: List[int], exclude_index_arr,
                                     rng: _random.Random) -> List[int]:
    """随机将一个元素插入到序列中的其他位置。"""
    arr = generate_two_index_randomly(len(sequence), exclude_index_arr, rng)
    return insert_element_from_index1_to_index2(sequence, arr[0], arr[1], False)


# ---------------------------------------------------------------------------
# 简单 main 演示（对应 Java 版 NeighborUtil.main）
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import random
    sequence_int = [8, 4, 3, 5, 2, 1, 7]
    rng = random.Random()

    # 翻转测试
    print(reverse_sequence_between_two_appoint_index(sequence_int, 5, 1, False))

    # 插入测试
    print(insert_element_from_index1_to_index2(sequence_int, 5, 1, False))
    print(insert_element_from_index1_to_index2(sequence_int, 1, 5, False))
