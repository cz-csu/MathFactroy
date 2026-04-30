# puzzle_9_6.py
import random
import math
from typing import List, Tuple

def generate_primes(max_digit: int, min_digit: int = 2) -> List[int]:
    """
    生成区间 [min_digit, max_digit] 内的质数列表。
    若 max_digit < 2 返回空列表。
    """
    if max_digit < 2:
        return []
    def is_prime(x: int) -> bool:
        if x < 2:
            return False
        if x % 2 == 0:
            return x == 2
        f = 3
        while f * f <= x:
            if x % f == 0:
                return False
            f += 2
        return True
    lo = max(min_digit, 2)
    return [n for n in range(lo, max_digit + 1) if is_prime(n)]

def pick_distinct_weights() -> List[int]:
    """
    随机抽取三组互不相同的权重，取值范围为 1..5。
    返回 [w1, w2, w3]。
    """
    pool = list(range(1, 6))
    random.shuffle(pool
    )
    return pool[:3]

def pick_modulus_pair() -> List[int]:
    """
    从 {3,4,5,6,7} 中抽取两个不同的模数，避免 2 仅提供奇偶信息。
    返回 [m1, m2]。
    """
    pool = [3, 4, 5, 6, 7]
    random.shuffle(pool)
    return pool[:2]

def pick_k_positions(positions: List[str], k: int) -> List[str]:
    """
    从位置列表中随机抽取 k 个不同位置。
    """
    if k > len(positions):
        raise ValueError("k 大于位置数量")
    return random.sample(positions, k)

def pick_small_coeffs() -> List[int]:
    """
    返回长度为4的小整数系数组 [alpha, beta, gamma, delta]，每个系数在 1..3。
    历史兼容函数，现用于需要4个系数的场景。
    """
    return [random.randint(1, 3) for _ in range(4)]

def pick_two_coeffs() -> List[int]:
    """
    返回长度为2的小整数系数组 [c1, c2]，每个系数在 1..3。
    用于仅需两个系数的线性关系。
    """
    return [random.randint(1, 3) for _ in range(2)]

def pick_two_coeffs_strict() -> List[int]:
    """
    返回长度为2的严格小整数系数组 [c1, c2]，两者取自 {2,3,4} 且不相同。
    用于提升二元线性和线索的复杂度，减少显见解。
    """
    pool = [2, 3, 4]
    random.shuffle(pool)
    return pool[:2]

def pick_two_disjoint_pairs(positions: List[str]) -> List[str]:
    """
    抽取4个互不相同的位置，按顺序构成两对：(p1, p2), (p3, p4)。
    返回 [p1, p2, p3, p4]。
    """
    if len(positions) < 4:
        raise ValueError("位置数量不足以构成两对")
    chosen = random.sample(positions, 4)
    return chosen  # [p1, p2, p3, p4]

def choose_increasing_pair(positions: List[str], values: List[int]) -> Tuple[str, str]:
    """
    给定位置与对应取值，返回一个满足 values[i] < values[j] 的位置对 (pos_i, pos_j)。
    若有多个，返回首个；该关系来自首阶段解，二阶段加入不会产生冲突。
    """
    n = len(positions)
    for i in range(n):
        for j in range(i + 1, n):
            if values[i] < values[j]:
                return positions[i], positions[j]
    # 理论上不可能触发（所有数字互不相同），兜底返回随机一对
    pair = random.sample(positions, 2)
    return pair[0], pair[1]

def choose_extreme_positions(positions: List[str], values: List[int]) -> Tuple[str, str]:
    """
    返回 (min_pos, max_pos)，分别对应首阶段解中最小值与最大值所在位置。
    """
    min_idx = min(range(len(values)), key=lambda k: values[k])
    max_idx = max(range(len(values)), key=lambda k: values[k])
    return positions[min_idx], positions[max_idx]

def choose_increasing_triple(positions: List[str], values: List[int]) -> Tuple[str, str, str]:
    """
    从首阶段解中选取三个位置，满足对应取值严格递增。
    策略：按值升序排序后取前三个位置，保证 values[a] < values[b] < values[c]。
    """
    idxs = sorted(range(len(values)), key=lambda i: values[i])
    return positions[idxs[0]], positions[idxs[1]], positions[idxs[2]]

def _mod_candidate_count(r: int, m: int, min_digit: int, max_digit: int) -> int:
    """
    计算在区间 [min_digit, max_digit] 内，满足 x % m == r 的整数解个数。
    """
    if m <= 0:
        return 0
    # k 满足：min_digit <= r + k*m <= max_digit
    kmin = math.ceil((min_digit - r) / m)
    kmax = math.floor((max_digit - r) / m)
    return max(0, kmax - kmin + 1)

def choose_modulus_for_value(value: int, min_digit: int, max_digit: int) -> int:
    """
    针对给定的真实数位 value 与范围 [min_digit, max_digit]，选择一个模数 m，
    使得同余 x % m == (value % m) 在该范围内的解至少有 2 个，从而避免“显见线索”。
    优先候选集合为 {3, 4, 5, 6}。
    若均无法满足，退化为在 {3, 4, 5, 6} 中随机返回一个。
    """
    candidates = [3, 4, 5, 6]
    random.shuffle(candidates)
    for m in candidates:
        r = value % m
        cnt = _mod_candidate_count(r, m, min_digit, max_digit)
        if cnt >= 2:
            return m
    return random.choice(candidates)