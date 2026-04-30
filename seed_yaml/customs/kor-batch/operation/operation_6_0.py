# operation_6_0.py
from typing import List, Union
from random import randint
import re

def select_larger(a: int, b: int) -> int:
    return a if a >= b else b

def select_smaller(a: int, b: int) -> int:
    return a if a <= b else b

def _gcd(x: int, y: int) -> int:
    x, y = abs(x), abs(y)
    while y != 0:
        x, y = y, x % y
    return x

def _format_fraction(numer: int, denom: int) -> str:
    if denom == 0:
        raise ZeroDivisionError('Denominator cannot be zero.')
    sign = -1 if (numer * denom) < 0 else 1
    numer, denom = abs(numer), abs(denom)
    g = _gcd(numer, denom)
    n = (numer // g) * sign
    d = denom // g
    return f'{n}/{d}'

def compute_fraction_expr(a1: int, b1: int, a2: int, b2: int) -> str:
    """
    计算表达式 (max(a1,b1)) / (min(a2,b2)) 并化成最简真分数 'a/b'。
    要求：分母>1、|分子|<分母、不可约为整数。输出为 a/b 且最简。
    """
    numerator = select_larger(a1, b1)
    denominator = select_smaller(a2, b2)
    if denominator <= 1:
        raise ValueError('Denominator must be greater than 1.')
    if abs(numerator) >= denominator:
        raise ValueError('Must be a proper fraction with |numerator| < denominator.')
    if numerator % denominator == 0:
        raise ValueError('Fraction reduces to an integer, which is not allowed.')
    return _format_fraction(numerator, denominator)

def compute_ineq_X(x_base: int, s1: int, s2: int, target: int, use_min: bool) -> str:
    """
    兼容旧式：单等式构造，返回 'X≥x_base' 或 'X≤x_base'。
    """
    M = select_larger(s1, s2)
    if M <= 0 or x_base <= 0:
        raise ValueError('Invalid parameters for inequality.')
    if M * x_base != target:
        raise ValueError('Parameters do not satisfy the constructed equality.')
    return f'X≥{x_base}' if use_min else f'X≤{x_base}'

def compute_X_two_eq(x_base: int, s1: int, s2: int, target_max: int, target_min: int) -> int:
    """
    旧版小题2：由双等式求 X 的唯一值（整数）
    """
    M = select_larger(s1, s2)
    m = select_smaller(s1, s2)
    if x_base <= 0 or M <= 0 or m <= 0:
        raise ValueError('Invalid parameters for equality system.')
    if target_max != x_base * M or target_min != x_base * m:
        raise ValueError('Targets do not match constructed equalities.')
    return x_base

def compute_nested_eval(nums: List[int], pattern_id: int) -> int:
    """
    嵌套表达式求值：
      模板1(6数): ((n1 § n2) $ (n3 § n4)) § (n5 $ n6)
      模板2(6数): (n1 $ n2) § ((n3 § n4) $ (n5 § n6))
      模板3(8数): ((n1 § n2) § (n3 § n4)) $ ((n5 $ n6) § (n7 $ n8))
    其中 § = max，$ = min。
    """
    if pattern_id == 1:
        if len(nums) != 6:
            raise ValueError('Pattern 1 requires exactly 6 integers')
        n1, n2, n3, n4, n5, n6 = nums
        a = select_larger(n1, n2)   # §
        b = select_larger(n3, n4)   # §
        c = select_smaller(a, b)    # $
        d = select_smaller(n5, n6)  # $
        e = select_larger(c, d)     # §
        return e
    elif pattern_id == 2:
        if len(nums) != 6:
            raise ValueError('Pattern 2 requires exactly 6 integers')
        n1, n2, n3, n4, n5, n6 = nums
        a = select_smaller(n1, n2)  # $
        b = select_larger(n3, n4)   # §
        c = select_larger(n5, n6)   # §
        d = select_smaller(b, c)    # $
        e = select_larger(a, d)     # §
        return e
    elif pattern_id == 3:
        if len(nums) != 8:
            raise ValueError('Pattern 3 requires exactly 8 integers')
        n1, n2, n3, n4, n5, n6, n7, n8 = nums
        a = select_larger(n1, n2)   # §
        b = select_larger(n3, n4)   # §
        c = select_larger(a, b)     # §
        d = select_smaller(n5, n6)  # $
        e = select_smaller(n7, n8)  # $
        f = select_larger(d, e)     # §
        g = select_smaller(c, f)    # $
        return g
    else:
        raise ValueError('Unsupported pattern_id')

def gen_valid_nums(pattern_id: int, numbers_count: int, lowN: int, highN: int) -> List[int]:
    """
    依据模板生成满足结构性不等约束的随机数列（不在题面暴露）。
    加强版：
    - 成对输入均不相等（如n1≠n2，n3≠n4，…），避免显见线索。
    - 维持左右子树不相等等结构性约束。
    - 全局多样性约束，避免显见线索（至少 numbers_count-1 个互异值）。
    """
    def pairs_distinct_ok(arr: List[int], pair_idx: List[List[int]]) -> bool:
        for i, j in pair_idx:
            if arr[i] == arr[j]:
                return False
        return True

    for _ in range(3000):
        arr = [randint(lowN, highN) for _ in range(numbers_count)]
        # 全局多样性约束
        if len(set(arr)) < numbers_count - 1:
            continue

        try:
            if pattern_id == 1:
                if len(arr) != 6:
                    continue
                # 成对不等： (n1, n2), (n3, n4), (n5, n6)
                if not pairs_distinct_ok(arr, [[0,1],[2,3],[4,5]]):
                    continue
                n1, n2, n3, n4, n5, n6 = arr
                a = select_larger(n1, n2)
                b = select_larger(n3, n4)
                c = select_smaller(a, b)
                d = select_smaller(n5, n6)
                # 结构性不等
                if a != b and c != d:
                    return arr
            elif pattern_id == 2:
                if len(arr) != 6:
                    continue
                if not pairs_distinct_ok(arr, [[0,1],[2,3],[4,5]]):
                    continue
                n1, n2, n3, n4, n5, n6 = arr
                a = select_smaller(n1, n2)
                b = select_larger(n3, n4)
                c = select_larger(n5, n6)
                d = select_smaller(b, c)
                if b != c and a != d:
                    return arr
            elif pattern_id == 3:
                if len(arr) != 8:
                    continue
                if not pairs_distinct_ok(arr, [[0,1],[2,3],[4,5],[6,7]]):
                    continue
                n1, n2, n3, n4, n5, n6, n7, n8 = arr
                a = select_larger(n1, n2)
                b = select_larger(n3, n4)
                left = select_larger(a, b)
                d = select_smaller(n5, n6)
                e = select_smaller(n7, n8)
                right = select_larger(d, e)
                if left != right and a != b and d != e:
                    return arr
            else:
                # 未知模板兜底（保持不等与多样性约束前提下）
                return arr
        except Exception:
            continue

    # 兜底：保持多样性与成对不等的尽量满足
    fallback = [randint(lowN, highN) for _ in range(numbers_count)]
    if len(set(fallback)) < numbers_count - 1:
        used = set(fallback)
        i = 0
        while len(set(fallback)) < numbers_count - 1 and i < numbers_count:
            candidate = randint(lowN, highN)
            if candidate not in used:
                fallback[i] = candidate
                used.add(candidate)
            i += 1
    # 确保成对不等的基本要求（按模板逐对修复）
    if pattern_id == 1 and len(fallback) >= 6:
        for (i,j) in [(0,1),(2,3),(4,5)]:
            if fallback[i] == fallback[j]:
                fallback[j] = fallback[j] + 1 if fallback[j] + 1 <= highN else fallback[j] - 1
    if pattern_id == 2 and len(fallback) >= 6:
        for (i,j) in [(0,1),(2,3),(4,5)]:
            if fallback[i] == fallback[j]:
                fallback[j] = fallback[j] + 1 if fallback[j] + 1 <= highN else fallback[j] - 1
    if pattern_id == 3 and len(fallback) >= 8:
        for (i,j) in [(0,1),(2,3),(4,5),(6,7)]:
            if fallback[i] == fallback[j]:
                fallback[j] = fallback[j] + 1 if fallback[j] + 1 <= highN else fallback[j] - 1
    return fallback

def format_guard_fraction(ans: str) -> bool:
    """
    校验字符串是否为最简真分数：a/b，0<|a|<b，gcd(a,b)=1，无空格。
    """
    try:
        if not isinstance(ans, str):
            return False
        if ' ' in ans:
            return False
        m = re.fullmatch(r'(-?\d+)/(\d+)', ans)
        if not m:
            return False
        n = int(m.group(1))
        d = int(m.group(2))
        if d <= 1:
            return False
        if abs(n) >= d:
            return False
        return _gcd(n, d) == 1
    except Exception:
        return False

def format_guard_int(ans: Union[int, str]) -> bool:
    """
    校验答案为整数（int或无空格整数字符串）。
    """
    try:
        if isinstance(ans, int):
            return True
        if isinstance(ans, str) and ans.strip() == ans and re.fullmatch(r'-?\d+', ans):
            return True
        return False
    except Exception:
        return False

def check_X_uniqueness(x_base: int, s1: int, s2: int, target_max: int, target_min: int) -> bool:
    """
    旧版唯一性：target_max==x_base*max(s1,s2)且target_min==x_base*min(s1,s2)时，X唯一且为x_base。
    """
    M = select_larger(s1, s2)
    m = select_smaller(s1, s2)
    if x_base <= 0 or M <= 0 or m <= 0:
        return False
    return (target_max == x_base * M) and (target_min == x_base * m)

# -------- 新版小题2：双等式（和与差）推断唯一整数X --------
def compute_X_two_eq_v2(x_base: int, s1: int, s2: int, D_val: int, T_sum: int) -> int:
    """
    用两条方程求唯一整数X：
      A: (X § x_base) * min(s1, s2) + (X $ x_base) * max(s1, s2) = T_sum
      B: (X § x_base) - (X $ x_base) = D_val
    返回唯一解X，若不唯一或不一致则抛出异常。
    """
    if x_base <= 0 or D_val <= 0:
        raise ValueError('x_base and D_val must be positive.')
    M = select_larger(s1, s2)
    m = select_smaller(s1, s2)
    if M == m or M <= 0 or m <= 0:
        raise ValueError('s1 and s2 must be distinct positive integers.')

    # 两种可能分支
    x_ge = x_base + D_val  # 假设 X ≥ x_base
    sum_ge = x_ge * m + x_base * M

    x_le = x_base - D_val  # 假设 X ≤ x_base
    if x_le <= 0:
        sum_le = None  # 非法，直接标记不可能
    else:
        sum_le = x_base * m + x_le * M

    ok_ge = (sum_ge == T_sum)
    ok_le = (sum_le == T_sum) if sum_le is not None else False

    if ok_ge and not ok_le:
        return x_ge
    if ok_le and not ok_ge:
        return x_le
    raise ValueError('Parameters do not yield a unique integer X.')

def check_X_v2_uniqueness(x_base: int, s1: int, s2: int, D_val: int, T_sum: int) -> bool:
    """
    检查X唯一性：两分支中恰有一个与T_sum匹配，且对应X为正整数。
    """
    if x_base <= 0 or D_val <= 0:
        return False
    M = select_larger(s1, s2)
    m = select_smaller(s1, s2)
    if M == m or M <= 0 or m <= 0:
        return False

    x_ge = x_base + D_val
    sum_ge = x_ge * m + x_base * M

    x_le = x_base - D_val
    sum_le = None if x_le <= 0 else (x_base * m + x_le * M)

    ok_ge = (sum_ge == T_sum)
    ok_le = (sum_le == T_sum) if sum_le is not None else False

    return (ok_ge ^ ok_le) and (ok_ge or (ok_le and x_le > 0))

def verify_all(a1: int, b1: int, a2: int, b2: int,
               x_base: int, s1: int, s2: int, D_val: int, T_sum: int,
               pattern_id: int, nums: List[int], level: int) -> bool:
    """
    统一合法性与非平凡性校验：
    - Q1: 分母>1、|分子|<分母、不可整除。
    - Q2: s1≠s2，x_base>0，D_val>0，且 T_sum 与两分支恰好匹配一个。
    - Q3: 按模板的结构性不等约束（强化：各成对输入均不相等），并要求整体值多样性（见生成器）。
    """
    # Q1
    numerator = select_larger(a1, b1)
    denominator = select_smaller(a2, b2)
    if denominator <= 1:
        return False
    if abs(numerator) >= denominator:
        return False
    if numerator % denominator == 0:
        return False

    # Q2
    M = select_larger(s1, s2)
    m = select_smaller(s1, s2)
    if s1 == s2 or x_base <= 0 or D_val <= 0 or M <= 0 or m <= 0:
        return False
    x_ge = x_base + D_val
    sum_ge = x_ge * m + x_base * M
    x_le = x_base - D_val
    sum_le = None if x_le <= 0 else (x_base * m + x_le * M)
    ok_ge = (sum_ge == T_sum)
    ok_le = (sum_le == T_sum) if sum_le is not None else False
    if not (ok_ge ^ ok_le):
        return False

    # Q3
    try:
        if pattern_id == 1:
            if len(nums) != 6:
                return False
            n1, n2, n3, n4, n5, n6 = nums
            # 成对不等
            if not (n1 != n2 and n3 != n4 and n5 != n6):
                return False
            a = select_larger(n1, n2)
            b = select_larger(n3, n4)
            c = select_smaller(a, b)
            d = select_smaller(n5, n6)
            if a == b or c == d:
                return False
        elif pattern_id == 2:
            if len(nums) != 6:
                return False
            n1, n2, n3, n4, n5, n6 = nums
            if not (n1 != n2 and n3 != n4 and n5 != n6):
                return False
            a = select_smaller(n1, n2)
            b = select_larger(n3, n4)
            c = select_larger(n5, n6)
            d = select_smaller(b, c)
            if b == c or a == d:
                return False
        elif pattern_id == 3:
            if len(nums) != 8:
                return False
            n1, n2, n3, n4, n5, n6, n7, n8 = nums
            if not (n1 != n2 and n3 != n4 and n5 != n6 and n7 != n8):
                return False
            a = select_larger(n1, n2)
            b = select_larger(n3, n4)
            left = select_larger(a, b)
            d = select_smaller(n5, n6)
            e = select_smaller(n7, n8)
            right = select_larger(d, e)
            if left == right or a == b or d == e:
                return False
        else:
            return False
    except Exception:
        return False

    return True