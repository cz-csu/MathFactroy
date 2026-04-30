# operation_7_6.py
from __future__ import annotations
import random
import math
from typing import Tuple, Union, List

Number = Union[int, float]


def gen_coprime_pair(lo: int, hi: int) -> Tuple[int, int]:
    """
    生成互质整数对 (a, b)，范围 [lo, hi]，且 a, b >= 1。
    额外约束：a / (a + b) 在约分后分母能整除 1000（可精确表示为三位以内的有限小数）。
    若尝试多次未找到，回退到穷举搜索，仍未找到则返回 (2, 3)。
    """
    lo = max(1, lo)
    for _ in range(2000):
        a = random.randint(lo, hi)
        b = random.randint(lo, hi)
        if a <= 0 or b <= 0:
            continue
        if math.gcd(a, b) != 1:
            continue
        denom = a + b
        g = math.gcd(a, denom)
        denom_red = denom // g
        if 1000 % denom_red == 0:
            return a, b
    candidates: List[Tuple[int, int]] = []
    for a in range(lo, hi + 1):
        for b in range(lo, hi + 1):
            if a > 0 and b > 0 and math.gcd(a, b) == 1:
                denom = a + b
                g = math.gcd(a, denom)
                denom_red = denom // g
                if 1000 % denom_red == 0:
                    candidates.append((a, b))
    if candidates:
        return random.choice(candidates)
    return 2, 3


def generate_drift(min_tenth: int, max_tenth: int, step: int = 1, exclude_zero: bool = True) -> int:
    """
    按 1/10 精度在 [min_tenth, max_tenth] 间生成整数漂移，间隔为 step。
    exclude_zero=True 时尽量避开 0。
    返回值单位为 1/10。
    """
    if step <= 0:
        step = 1
    pool = list(range(min_tenth, max_tenth + 1, step))
    if exclude_zero and 0 in pool and len(pool) > 1:
        pool.remove(0)
    return random.choice(pool)


def rand_weight_pair(den: int = 10) -> List[float]:
    """
    随机生成 (w1, w2)，满足 w1 + w2 = 1，步长为 1/den，且避免 w1 为 0 或 1。
    """
    if den < 4:
        den = 10
    w1_n = random.randint(1, den - 1)
    w1 = w1_n / float(den)
    w2 = 1.0 - w1
    return [w1, w2]


def to_fixed(x: Number, digits: int = 3) -> str:
    """
    将数值格式化为固定小数位的字符串。
    """
    fmt = "{:." + str(digits) + "f}"
    return fmt.format(float(x))


def to_fixed_num(x: Number, digits: int = 3) -> float:
    """
    将数值按固定小数位进行数值化（与 to_fixed 一致的舍入策略），返回 float。
    用于保证题面显示值与参与求解的数值一致。
    """
    return float(to_fixed(x, digits))


def format_pair(a: Number, b: Number, digits: int = 3) -> str:
    """
    将两个数值格式化为形如 [x.xxx, y.yyy] 的字符串（逗号后含单个空格，与题面示例一致）。
    """
    return "[" + to_fixed(a, digits) + ", " + to_fixed(b, digits) + "]"