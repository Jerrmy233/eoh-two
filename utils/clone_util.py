import collections
from typing import Dict, List, Optional

# ---------------------------------------------------------------------------
# CloneUtil — 各种集合 / 数组的浅拷贝工具
# Java 版本中 clone 的目的是产生独立副本，Python 中直接 copy 即可。
# ---------------------------------------------------------------------------


def integer_list_clone(lst: List[int]) -> List[int]:
    """整数列表克隆"""
    return list(lst)


def string_list_clone(lst: List[str]) -> List[str]:
    """字符串列表克隆"""
    return list(lst)


def double_list_clone(lst: List[float]) -> List[float]:
    """浮点列表克隆"""
    return list(lst)


def int_int_hash_map_clone(d: Dict[int, int]) -> Dict[int, int]:
    """int -> int 字典克隆"""
    return dict(d)


def string_int_hash_map_clone(d: Dict[str, int]) -> Dict[str, int]:
    """str -> int 字典克隆"""
    return dict(d)


def string_long_hash_map_clone(d: Dict[str, int]) -> Dict[str, int]:
    """str -> long(int) 字典克隆"""
    return dict(d)


def string_int_linked_hash_map_clone(d: "collections.OrderedDict") -> "collections.OrderedDict":
    """有序 str -> int 字典克隆"""
    return collections.OrderedDict(d)


def string_map_clone(d: Dict[str, Dict[str, int]]) -> Dict[str, Dict[str, int]]:
    """str -> (str -> int) 嵌套字典克隆"""
    return {k: string_int_hash_map_clone(v) for k, v in d.items()}


def int_list_map_clone(d: Dict[int, List[int]]) -> Dict[int, List[int]]:
    """int -> List[int] 字典克隆"""
    return {k: integer_list_clone(v) for k, v in d.items()}


def two_d_int_arr_clone(arr):
    """二维整数数组克隆"""
    if arr is None:
        return None
    return [row[:] for row in arr]
