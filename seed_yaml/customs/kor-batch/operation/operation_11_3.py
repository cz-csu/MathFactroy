# operation_11_7.py
from typing import List, Dict, Tuple
import random

def _digit_sum(n: int) -> int:
    """十进制各位数字之和。"""
    s = 0
    while n > 0:
        s += (n % 10)
        n //= 10
    return s

def _y_target_from_pair(c_const: int, t_const: int):
    """
    给定 (c, t)，返回方程 y^c - c^y = t 的正整数解 y，仅覆盖安全三种情形：
      1) c=2, t=-1 -> y=1
      2) c=3, t=-1 -> y=2
      3) c=2, t= 1 -> y=3
    """
    if c_const == 2 and t_const == -1:
        return 1
    if c_const == 3 and t_const == -1:
        return 2
    if c_const == 2 and t_const == 1:
        return 3
    return None

def _inner_value(a_const: int, X: int, op_type: int, d_shift: int, k_coeff: int) -> int:
    """
    内层运算 a_const ¥ X：
      - op_type == 0: y = (a + d - 1) * X - d
      - op_type == 1: y = a * X - k * sum_of_digits(X)
    """
    if op_type == 0:
        return (a_const + d_shift - 1) * X - d_shift
    else:
        return a_const * X - k_coeff * _digit_sum(X)

def _count_solutions(a_const: int,
                     op_type: int,
                     d_shift: int,
                     k_coeff: int,
                     y_target: int,
                     search_upper: int) -> int:
    """
    计算在 1..search_upper 内满足内层等式的 X 个数，超过 1 早停。
    """
    cnt = 0
    for X in range(1, search_upper + 1):
        if _inner_value(a_const, X, op_type, d_shift, k_coeff) == y_target:
            cnt += 1
            if cnt > 1:
                return cnt
    return cnt

def gen_params(y_target: int, search_upper: int) -> Dict[str, int]:
    """
    随机生成一组参数，使得在 1..search_upper 内 a ¥ X = y_target 的解唯一。
    使用两个模板：
      A: op_type=0, y=(a+d-1)*X - d
      B: op_type=1, y=a*X - k*digit_sum(X)
    """
    candidates: List[Dict[str, int]] = []

    # 模板A：从唯一解 X 出发构造 (a, d)
    # y = (a + d - 1) * X - d => 设 w = a + d - 1，则 d = w * X - y，a = w + 1 - d
    for unique_x in range(1, min(search_upper, 40) + 1):
        for w in range(2, 36):
            d = w * unique_x - y_target
            if 0 <= d <= 12:
                a_val = w + 1 - d
                if 2 <= a_val <= 120:
                    if _count_solutions(a_val, 0, d, 1, y_target, search_upper) == 1:
                        candidates.append({'a_const': a_val, 'op_type': 0, 'd_shift': d, 'k_coeff': 1})

    # 模板B：从唯一解 X 与 k 出发构造 a
    # y = a * X - k * s(X) => a = (y + k * s(X)) / X 必须为整数
    for unique_x in range(1, min(search_upper, 50) + 1):
        sX = _digit_sum(unique_x)
        for k in [1, 2, 3, 4]:
            num = y_target + k * sX
            if num % unique_x == 0:
                a_val = num // unique_x
                if 2 <= a_val <= 160:
                    if _count_solutions(a_val, 1, 0, k, y_target, search_upper) == 1:
                        candidates.append({'a_const': a_val, 'op_type': 1, 'd_shift': 0, 'k_coeff': k})

    if candidates:
        random.shuffle(candidates)
        return candidates[0]

    # 兜底随机扫描
    for _ in range(3000):
        op = random.choice([0, 1])
        if op == 0:
            unique_x = random.randint(1, search_upper)
            w = random.randint(2, 36)
            d = w * unique_x - y_target
            if 0 <= d <= 12:
                a_val = w + 1 - d
                if 2 <= a_val <= 160 and _count_solutions(a_val, 0, d, 1, y_target, search_upper) == 1:
                    return {'a_const': a_val, 'op_type': 0, 'd_shift': d, 'k_coeff': 1}
        else:
            unique_x = random.randint(1, search_upper)
            sX = _digit_sum(unique_x)
            k = random.choice([1, 2, 3, 4])
            num = y_target + k * sX
            if unique_x != 0 and num % unique_x == 0:
                a_val = num // unique_x
                if 2 <= a_val <= 160 and _count_solutions(a_val, 1, 0, k, y_target, search_upper) == 1:
                    return {'a_const': a_val, 'op_type': 1, 'd_shift': 0, 'k_coeff': k}

    # 最终兜底（保证唯一解 X=1）
    a_val = max(2, y_target + 1)
    return {'a_const': a_val, 'op_type': 0, 'd_shift': 0, 'k_coeff': 1}

def gen_params_plus(y_target: int, search_upper: int) -> Dict[str, int]:
    """
    扩展参数生成：先生成唯一解的内层参数，再围绕该唯一解构造过滤条件。
    返回：
      {
        'a_const': ...,
        'op_type': ...,
        'd_shift': ...,
        'k_coeff': ...,
        'filter_type': ...,
        'fp1': ...,
        'fp2': ...,
        'unique_x': ...
      }
    """
    # 优先找到 unique_x > 1 的候选，避免显见解
    for _ in range(50):
        base = gen_params(y_target, search_upper)
        a_const = base['a_const']
        op_type = base['op_type']
        d_shift = base['d_shift']
        k_coeff = base['k_coeff']

        unique_candidates = []
        for X in range(1, search_upper + 1):
            if _inner_value(a_const, X, op_type, d_shift, k_coeff) == y_target:
                unique_candidates.append(X)
                if len(unique_candidates) > 1:
                    break
        if len(unique_candidates) == 1:
            unique_x = unique_candidates[0]
            if unique_x == 1:
                continue

            # 过滤条件设计：确保唯一解通过过滤
            candidates_filters: List[Tuple[int, int, int]] = []

            # type 0: 同余
            m = random.randint(2, 11)
            r = unique_x % m
            candidates_filters.append((0, m, r))

            # type 1: 数位和
            s = _digit_sum(unique_x)
            candidates_filters.append((1, s, 0))

            # type 2: 奇偶与倍数约束
            c_guess = 2 if y_target in [1, 3] else 3
            if unique_x % c_guess != 0:
                candidates_filters.append((2, unique_x % 2, 0))

            ftype, fp1, fp2 = random.choice(candidates_filters)
            return {
                'a_const': a_const,
                'op_type': op_type,
                'd_shift': d_shift,
                'k_coeff': k_coeff,
                'filter_type': ftype,
                'fp1': fp1,
                'fp2': fp2,
                'unique_x': unique_x
            }

    # 若仍失败，允许 X=1 的兜底
    base = gen_params(y_target, search_upper)
    a_const = base['a_const']
    op_type = base['op_type']
    d_shift = base['d_shift']
    k_coeff = base['k_coeff']
    unique_x = 1
    return {
        'a_const': a_const,
        'op_type': op_type,
        'd_shift': d_shift,
        'k_coeff': k_coeff,
        'filter_type': 0,
        'fp1': 2,
        'fp2': 1,
        'unique_x': unique_x
    }

def _apply_filter(X: int,
                  filter_type: int,
                  fp1: int,
                  fp2: int,
                  a_const: int,
                  c_const: int) -> bool:
    """
    过滤条件：
      - type 0: X % fp1 == fp2，其中 fp1 为不小于 2 的正整数
      - type 1: 数位和等于 fp1，数位和按十进制各位数字之和计算
      - type 2: X 与 a_const 奇偶性相同且 X 不是 c_const 的倍数
    """
    if filter_type == 0:
        if fp1 <= 0:
            return False
        return (X % fp1) == fp2
    elif filter_type == 1:
        return _digit_sum(X) == fp1
    else:
        return ((X % 2) == (a_const % 2)) and (X % c_const != 0)

def find_all_X_plus(search_upper: int,
                    a_const: int,
                    c_const: int,
                    t_const: int,
                    op_type: int,
                    d_shift: int,
                    k_coeff: int,
                    filter_type: int,
                    fp1: int,
                    fp2: int) -> List[int]:
    """
    在 1..search_upper 中找出所有使 a_const ¥ X == y_target 且满足过滤条件的 X。
    y_target 由 (c_const, t_const) 唯一确定。
    """
    y_target = _y_target_from_pair(c_const, t_const)
    if y_target is None:
        return []
    ans: List[int] = []
    for X in range(1, search_upper + 1):
        y = _inner_value(a_const, X, op_type, d_shift, k_coeff)
        if y == y_target and _apply_filter(X, filter_type, fp1, fp2, a_const, c_const):
            ans.append(X)
    return ans

def format_rule_text(op_type: int, d_shift: int, k_coeff: int, a_const: int) -> str:
    """
    生成题面中对自定义运算 ¥ 的清晰定义，并给出本题代入后的显式表达式。
    """
    if op_type == 0:
        return f"定义运算¥如下对于任意正整数u与v有u¥v等于将u加{d_shift}减1后与v相乘再减去{d_shift}在本题中{a_const}¥X等于({a_const}+{d_shift}-1)乘以X减去{d_shift}"
    else:
        return f"定义运算¥如下对于任意正整数u与v有u¥v等于u乘以v减去{k_coeff}倍v的数位和数位和按十进制各位数字之和计算在本题中{a_const}¥X等于{a_const}乘以X减去{k_coeff}倍X的数位和"

def format_filter_text(filter_type: int, fp1: int, fp2: int, a_const: int, c_const: int) -> str:
    """
    生成题面中对过滤条件的清晰说明。
    """
    if filter_type == 0:
        return f"另外X需要满足同余条件X模{fp1}的余数为{fp2}{'' if fp1 >= 2 else ''}"
    elif filter_type == 1:
        return f"另外X需要满足数位和等于{fp1}其中数位和按十进制各位数字之和计算"
    else:
        return f"另外X需要满足与{a_const}同奇偶并且X不是{c_const}的倍数"

def format_outer_text(c_const: int, t_const: int) -> str:
    """
    生成外层方程的文字描述，明确唯一性且与求解一致。
    """
    return f"外层方程为y的{c_const}次方减去{c_const}的y次方等于{t_const}该方程在正整数范围内有且仅有一个解记为y"

def compute_pair_answer(search_upper: int,
                        a_const: int,
                        c_const: int,
                        t_const: int,
                        op_type: int,
                        d_shift: int,
                        k_coeff: int,
                        filter_type: int,
                        fp1: int,
                        fp2: int,
                        y_target: int) -> List[int]:
    """
    返回 [X, y_target]。若 X 唯一存在则输出该配对，否则返回空列表。
    """
    xs = find_all_X_plus(search_upper, a_const, c_const, t_const, op_type, d_shift, k_coeff, filter_type, fp1, fp2)
    if len(xs) == 1:
        return [xs[0], y_target]
    return []