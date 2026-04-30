# operation_4_0.py
from typing import List, Optional, Tuple
import random

def even_average(a: int, b: int) -> Optional[float]:
    """
    计算闭区间 [a, b] 内所有偶数的平均值。
    数学性质：若区间内存在偶数，则该平均值恒为整数（等差数列首末项均为偶数，和为偶数，除以 2 为整数）。
    返回：
      - int：若区间内存在偶数
      - None：若区间内无偶数
    """
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError('Inputs must be integers.')
    lo, hi = (a, b) if a <= b else (b, a)
    start = lo if lo % 2 == 0 else lo + 1
    end = hi if hi % 2 == 0 else hi - 1
    if start > end:
        return None
    avg = (start + end) / 2.0
    if abs(avg - round(avg)) < 1e-12:
        return int(round(avg))
    return avg  # 逻辑上不会发生，保留以增强健壮性

def solve_for_X(a: int, target_avg: float, x_min: Optional[int] = None, x_max: Optional[int] = None) -> List[int]:
    """
    在区间 [x_min, x_max] 中找出所有满足 even_average(a, X) == target_avg 的整数 X。
    若未给定 x_min/x_max，默认 [a, a+30]。
    返回升序唯一解列表。
    """
    if not isinstance(a, int):
        raise TypeError("Parameter 'a' must be an integer.")
    if x_min is None:
        x_min = a
    if x_max is None:
        x_max = a + 30
    if x_min > x_max:
        x_min, x_max = x_max, x_min

    sols = set()
    for X in range(max(a, x_min), x_max + 1):
        avg = even_average(a, X)
        if avg is None:
            continue
        # 浮点鲁棒比较
        if isinstance(avg, float) or isinstance(target_avg, float):
            if abs(float(avg) - float(target_avg)) < 1e-12:
                sols.add(X)
        else:
            if avg == target_avg:
                sols.add(X)
    return sorted(sols)

def solve_for_X_with_mod(a: int, target_avg: float, x_min: int, x_max: int, m: int, r: int) -> List[int]:
    """
    在 [x_min, x_max] 中找出所有满足：
      - even_average(a, X) == target_avg
      - X % m == r
    的整数 X。
    """
    if m <= 0:
        raise ValueError("Modulus m must be positive.")
    base = solve_for_X(a, target_avg, x_min, x_max)
    return [x for x in base if x % m == r]

def solve_for_X_with_parity(a: int, target_avg: float, x_min: int, x_max: int, parity: int) -> List[int]:
    """
    在 [x_min, x_max] 中找出所有满足：
      - even_average(a, X) == target_avg
      - X % 2 == parity（parity 取 0 表示偶数，1 表示奇数）
    的整数 X。
    """
    if parity not in (0, 1):
        raise ValueError('parity must be 0 or 1')
    base = solve_for_X(a, target_avg, x_min, x_max)
    return [x for x in base if x % 2 == parity]

def solve_for_X_with_filter(a: int, target_avg: float, x_min: int, x_max: int,
                            filter_type: str, parity: Optional[int], m: Optional[int], r: Optional[int]) -> List[int]:
    """
    统一的带筛选条件求解器：
      - filter_type 为 'none'：不加额外筛选
      - filter_type 为 'parity'：按奇偶筛选（parity 0/1）
      - filter_type 为 'mod'：按同余筛选（m > 0, r 为余数）
    返回满足条件的升序列表。
    """
    if filter_type == 'none':
        return solve_for_X(a, target_avg, x_min, x_max)
    elif filter_type == 'parity':
        if parity is None:
            raise ValueError('parity must be given when filter_type == "parity"')
        return solve_for_X_with_parity(a, target_avg, x_min, x_max, parity)
    elif filter_type == 'mod':
        if m is None or r is None:
            raise ValueError('m and r must be given when filter_type == "mod"')
        return solve_for_X_with_mod(a, target_avg, x_min, x_max, m, r)
    else:
        raise ValueError('Unknown filter_type: ' + str(filter_type))

def choose_x_in_range_with_even(a: int, x_max: int) -> int:
    """
    在 [a, x_max] 中随机选择一个 X，保证区间 [a, X] 内存在偶数。
    方法：
      - first_even 为 >= a 的第一个偶数
      - highest_even 为 <= x_max 的最后一个偶数
      - 随机选取某个偶数 e，并以均匀概率返回 e 或 min(e+1, x_max)
    """
    if x_max < a:
        a, x_max = x_max, a
    first_even = a if a % 2 == 0 else a + 1
    highest_even = x_max if x_max % 2 == 0 else x_max - 1
    if first_even > highest_even:
        # 极端情况下回退到保证存在偶数的最小修正
        return first_even
    e = random.randrange(first_even, highest_even + 1, 2)
    return e if random.random() < 0.5 else min(e + 1, x_max)

def select_op_sign() -> str:
    """
    随机选择题面使用的运算符号。
    候选：#, ◇, ⊕, @
    """
    return random.choice(['#', '◇', '⊕', '@'])

def design_q2_filter(a: int, x_max: int, x_star: int) -> Tuple[str, Optional[int], Optional[int], Optional[int]]:
    """
    为第二问设计筛选策略：
      - none：无额外限制（保证至少有解）
      - parity：限定 X 与 x_star 同奇偶（保证至少包含 x_star）
      - mod：限定 X % m == r，其中 r = x_star % m（在候选解中留出部分）
    返回 (filter_type, parity, m, r)
    """
    p = random.random()
    if p < 0.4:
        ft = 'none'
        return (ft, None, None, None)
    elif p < 0.75:
        ft = 'parity'
        parity = x_star % 2
        return (ft, parity, None, None)
    else:
        ft = 'mod'
        m = random.choice([3, 4, 5, 6])
        r = x_star % m
        return (ft, None, m, r)

def render_filter_text(filter_type: str, parity: Optional[int], m: Optional[int], r: Optional[int]) -> str:
    """
    将筛选条件渲染为题面中文描述片段。
      - none：返回空字符串
      - parity：返回“并且 X 为偶数/奇数”
      - mod：返回“并且 X 模 m 等于 r”
    """
    if filter_type == 'none':
        return ''
    if filter_type == 'parity':
        if parity not in (0, 1):
            raise ValueError('Invalid parity for render_filter_text')
        return ' 并且 X 为' + ('偶数' if parity == 0 else '奇数')
    if filter_type == 'mod':
        if m is None or r is None:
            raise ValueError('Invalid m/r for render_filter_text')
        return f' 并且 X 模 {m} 等于 {r}'
    raise ValueError('Unknown filter_type in render_filter_text')

def design_unique_filter(a: int, x_star: int) -> Tuple[int, int, str, Optional[int], Optional[int], Optional[int]]:
    """
    为第三问设计紧区间与筛选条件以保证唯一解。
    构造：
      - e = x_star 若为偶数，否则 e = x_star - 1
      - 令区间 [x3_min, x3_max] = [e, e+1]，在同一平均值下两个候选解仅相差 1
      - 随机选择 'parity' 或 'mod' 作为筛选：
        * parity：parity = x_star % 2，保证仅 x_star 满足
        * mod：选 m ∈ {3,4,5,6}，令 r = x_star % m，两个相邻整数仅一个满足
    返回 (x3_min, x3_max, filter_type, parity, m, r)
    """
    e = x_star if x_star % 2 == 0 else x_star - 1
    x3_min = e
    x3_max = e + 1
    if random.random() < 0.5:
        filter_type = 'parity'
        parity = x_star % 2
        return (x3_min, x3_max, filter_type, parity, None, None)
    else:
        filter_type = 'mod'
        m = random.choice([3, 4, 5, 6])
        r = x_star % m
        return (x3_min, x3_max, filter_type, None, m, r)

def design_unique_mod_filter(a: int, x_star: int) -> Tuple[int, int, int, int]:
    """
    保留旧版同余唯一性构造的兼容包装：
    返回 (x3_min, x3_max, m, r)，总是使用同余筛选。
    """
    e = x_star if x_star % 2 == 0 else x_star - 1
    x3_min = e
    x3_max = e + 1
    m = random.choice([3, 4, 5, 6])
    r = x_star % m
    return (x3_min, x3_max, m, r)

def verify_unique_q3(a: int, target_avg: float, x_min: int, x_max: int,
                     filter_type: str, parity: Optional[int], m: Optional[int], r: Optional[int]) -> bool:
    """
    快速唯一性验证：在 [x_min, x_max] 上枚举，返回是否恰好一个解。
    区间最多含两个整数，复杂度极低，保证效率。
    """
    sols = solve_for_X_with_filter(a, target_avg, x_min, x_max, filter_type, parity, m, r)
    return len(sols) == 1

def count_solutions_for_X(a: int, target_avg: float, x_min: int, x_max: int,
                          filter_type: str, parity: Optional[int], m: Optional[int], r: Optional[int]) -> int:
    """
    统计在给定参数下的解的数量，便于评估题目难度或做调优。
    """
    return len(solve_for_X_with_filter(a, target_avg, x_min, x_max, filter_type, parity, m, r))

def render_single_answer(x: Optional[float]) -> str:
    """
    将单个数值答案渲染为标准格式字符串：[[value]]
    若 x 为 None，返回空字符串（用于内部防御；题面已确保存在解）。
    """
    if x is None:
        return ''
    # 统一数值展示：整数不带小数，小数保留原样
    if isinstance(x, float) and abs(x - round(x)) >= 1e-12:
        return f'[[{x}]]'
    return f'[[{int(round(x))}]]'

def render_list_answer(xs: List[int]) -> str:
    """
    将整数列表答案渲染为标准格式字符串：[[x1 or x2 or ...]]
    列表为空时返回空字符串（用于防御；题面中会保证至少有一个解）。
    """
    if not xs:
        return ''
    return '[[' + ' or '.join(str(v) for v in xs) + ']]'