# puzzle_23_8.py
# -*- coding: utf-8 -*-

import random
from typing import List, Any, Iterable

def randint_inclusive(a: int, b: int) -> int:
    """
    返回区间 [a, b] 内的一个随机整数（包含端点）。
    """
    return random.randint(a, b)

def pick_unique_indices(n: int, k: int) -> List[int]:
    """
    从范围 [0, n-1] 中无重复抽取 k 个索引，返回列表。
    若 k >= n，则退化为全部索引的打乱顺序。
    """
    if k >= n:
        arr = list(range(n))
        random.shuffle(arr)
        return arr
    return random.sample(range(n), k)

def stable_sample(lst: List[Any], k: int) -> List[Any]:
    """
    从列表中抽样 k 个元素。如果 k >= len(lst)，则返回打乱后的整个列表。
    """
    if k >= len(lst):
        tmp = lst[:]
        random.shuffle(tmp)
        return tmp
    return random.sample(lst, k)

def format_names(name_list: List[str], k: int) -> str:
    """
    将前 k 个姓名使用逗号加空格连接为字符串，增强可读性。
    如果 k 超过列表长度，则使用全部。
    """
    if not isinstance(name_list, list):
        try:
            name_list = list(name_list)
        except Exception:
            return ''
    k = min(k, len(name_list))
    return ', '.join(str(name_list[i]) for i in range(k))

def choose_select_num(p: int) -> int:
    """
    基于候选人数 p，在 [max(2, p//2 - 1), min(p - 2, p//2 + 1)] 内随机选择一个入选人数。
    保证至少 2 人，且距离 p 较大/较小两端留出余量，便于设置其他约束。
    """
    lo = max(2, p // 2 - 1)
    hi = min(p - 2, p // 2 + 1)
    if hi < lo:
        hi = lo
    return random.randint(lo, hi)

def get_regions(n: int) -> List[List[int]]:
    """
    默认返回单一区域，包含 [0, n-1] 全部索引。
    该函数用于满足外部合成器的导入需求，避免 ImportError。
    """
    if n <= 0:
        return [[]]
    return [list(range(n))]

def count_true(values: Iterable[Any]) -> int:
    """
    统计一个可迭代对象中为 True 或等价于 1 的元素个数或总和。
    该函数用于替代在 opt_formula 中直接调用 Python 内置 sum。
    """
    s = 0
    for v in values:
        try:
            s += 1 if bool(v) else 0
        except Exception:
            s += 0
    return s