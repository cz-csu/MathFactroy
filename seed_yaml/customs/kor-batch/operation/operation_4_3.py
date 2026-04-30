# filename: operation_4_0.py
from typing import List, Union, Tuple
import random
import math

# -------------------------
# 基础单规则等差筛工具
# -------------------------
def _ap_list_between(a: int, b: int, d: int, r: int) -> List[int]:
    if d <= 0:
        raise ValueError("Step d must be positive.")
    lo = min(a, b)
    hi = max(a, b)
    r_mod = r % d
    start = lo + ((r_mod - (lo % d)) % d)
    if start > hi:
        return []
    length = (hi - start) // d + 1
    return [start + i * d for i in range(length)]

def prog_average(a: int, b: int, d: int, r: int) -> Union[int, float]:
    nums = _ap_list_between(a, b, d, r)
    if not nums:
        raise ValueError("No numbers satisfying the congruence in the interval.")
    avg = (nums[0] + nums[-1]) / 2
    return int(avg) if float(avg).is_integer() else avg

def solve_ap_average_eq(a: int,
                        target: Union[int, float],
                        x_low: int,
                        x_high: int,
                        d: int,
                        r: int,
                        require_congruence: bool = True) -> List[int]:
    sols: List[int] = []
    t = float(target)
    lo = min(x_low, x_high)
    hi = max(x_low, x_high)
    r_mod = r % d
    for x in range(lo, hi + 1):
        if require_congruence and (x % d != r_mod):
            continue
        try:
            avg = prog_average(a, x, d, r)
        except ValueError:
            continue
        if float(avg) == t:
            sols.append(x)
    return sorted(set(sols))

# -------------------------
# 并集规则工具
# -------------------------
def _union_sorted_unique(a: List[int], b: List[int]) -> List[int]:
    if not a and not b:
        return []
    return sorted(set(a) | set(b))

def union_ap_list_between(a: int, b: int, d1: int, r1: int, d2: int, r2: int) -> List[int]:
    l1 = _ap_list_between(a, b, d1, r1)
    l2 = _ap_list_between(a, b, d2, r2)
    return _union_sorted_unique(l1, l2)

def union_average(a: int, b: int, d1: int, r1: int, d2: int, r2: int) -> Union[int, float]:
    nums = union_ap_list_between(a, b, d1, r1, d2, r2)
    if not nums:
        raise ValueError("No numbers in the union for the interval.")
    s = sum(nums)
    n = len(nums)
    val = s / n
    return int(val) if float(val).is_integer() else val

def membership_flag(x: int, d1: int, r1: int, d2: int, r2: int) -> int:
    m1 = (x % d1) == (r1 % d1)
    m2 = (x % d2) == (r2 % d2)
    # 0: none, 1: only rule1, 2: only rule2, 3: both
    if m1 and not m2:
        return 1
    if m2 and not m1:
        return 2
    if m1 and m2:
        return 3
    return 0

# membership_mode:
# 0 = any (至少满足一条)
# 1 = xor (恰好满足一条)
# 2 = both (同时满足两条)
# 3 = only rule1
# 4 = only rule2
def _check_membership_mode(x: int, d1: int, r1: int, d2: int, r2: int, membership_mode: int) -> bool:
    flag = membership_flag(x, d1, r1, d2, r2)
    if membership_mode == 0:
        return flag in (1, 2, 3)
    if membership_mode == 1:
        return flag in (1, 2)
    if membership_mode == 2:
        return flag == 3
    if membership_mode == 3:
        return flag == 1
    if membership_mode == 4:
        return flag == 2
    return True

def solve_union_average_eq(a: int,
                           target: Union[int, float],
                           x_low: int,
                           x_high: int,
                           d1: int,
                           r1: int,
                           d2: int,
                           r2: int,
                           membership_mode: int = 0) -> List[int]:
    sols: List[int] = []
    t = float(target)
    lo = min(x_low, x_high)
    hi = max(x_low, x_high)
    for x in range(lo, hi + 1):
        if not _check_membership_mode(x, d1, r1, d2, r2, membership_mode):
            continue
        try:
            avg = union_average(a, x, d1, r1, d2, r2)
        except ValueError:
            continue
        if float(avg) == t:
            sols.append(x)
    return sorted(set(sols))

def kth_xor_member_at_or_after(a: int, k: int, d1: int, r1: int, d2: int, r2: int) -> int:
    if k <= 0:
        raise ValueError("k must be positive")
    cnt = 0
    x = a
    limit = a + 200000  # 安全上限
    while x <= limit:
        if _check_membership_mode(x, d1, r1, d2, r2, 1):
            cnt += 1
            if cnt == k:
                return x
        x += 1
    raise RuntimeError("Search limit exceeded in kth_xor_member_at_or_after.")

def pick_b_with_union(a: int, d1: int, r1: int, d2: int, r2: int) -> int:
    for _ in range(50):
        b = a + random.randint(0, 30)
        if union_ap_list_between(a, b, d1, r1, d2, r2):
            return b
    b = a
    for _ in range(300):
        if union_ap_list_between(a, b, d1, r1, d2, r2):
            return b
        b += 1
    return a

def union_counts(a: int, b: int, d1: int, r1: int, d2: int, r2: int) -> List[int]:
    l1 = _ap_list_between(a, b, d1, r1)
    l2 = _ap_list_between(a, b, d2, r2)
    s1, s2 = set(l1), set(l2)
    only1 = len(s1 - s2)
    only2 = len(s2 - s1)
    both = len(s1 & s2)
    total = len(s1 | s2)
    return [only1, only2, both, total]

def union_counts_via_target(a: int,
                            target: Union[int, float],
                            x_low: int,
                            x_high: int,
                            d1: int,
                            r1: int,
                            d2: int,
                            r2: int,
                            membership_mode: int = 1) -> List[int]:
    sols = solve_union_average_eq(a, target, x_low, x_high, d1, r1, d2, r2, membership_mode)
    if len(sols) != 1:
        return [-1, -1, -1, -1]
    x = sols[0]
    return union_counts(a, x, d1, r1, d2, r2)

def is_unique_union_solution(a: int,
                             target: Union[int, float],
                             x_low: int,
                             x_high: int,
                             d1: int,
                             r1: int,
                             d2: int,
                             r2: int,
                             membership_mode: int = 1) -> bool:
    sols = solve_union_average_eq(a, target, x_low, x_high, d1, r1, d2, r2, membership_mode)
    return len(sols) == 1

# -------------------------
# 兼容的偶数工具（保留）
# -------------------------
def _even_list_between(a: int, b: int) -> List[int]:
    lo = min(a, b)
    hi = max(a, b)
    start = lo if lo % 2 == 0 else lo + 1
    if start > hi:
        return []
    return list(range(start, hi + 1, 2))

def even_average(a: int, b: int) -> Union[int, float]:
    return prog_average(a, b, 2, 0)

def solve_even_average_eq(a: int,
                          target: Union[int, float],
                          x_low: int,
                          x_high: int,
                          require_even: bool = True) -> List[int]:
    return solve_ap_average_eq(a, target, x_low, x_high, 2, 0, require_congruence=require_even)