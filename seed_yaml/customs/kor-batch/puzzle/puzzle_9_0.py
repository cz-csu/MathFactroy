# filename: puzzle_9_0.py
from fractions import Fraction
from math import gcd
import random
import time
from typing import List, Tuple, Dict


# -----------------------------
# 全局时间限制（秒）
# -----------------------------
_TIME_LIMIT_SEC = 150.0


# -----------------------------
# 基础工具函数
# -----------------------------
def _check_nonrepeat(vals: Tuple[int, ...]) -> bool:
    return len(set(vals)) == len(vals)


def _simplest(a: int, b: int) -> bool:
    if b == 0:
        return False
    return gcd(a, b) == 1


def _is_prime(x: int) -> bool:
    if x <= 1:
        return False
    if x <= 3:
        return True
    if x % 2 == 0 or x % 3 == 0:
        return False
    i = 5
    while i * i <= x:
        if x % i == 0 or x % (i + 2) == 0:
            return False
        i += 6
    return True


# -----------------------------
# 旧版函数（保留以兼容）
# -----------------------------
def _canon_answer_q1_old(a: int, b: int, c: int, d: int, target: int) -> str:
    return f'[[{a}+{b}*{c}-{d}={target}]]'


def solve_add_mul_sub_canon(
    digits: List[int],
    target: int,
    allow_repeat: bool,
    inc_flag: bool,
    ad_parity_same: bool
) -> str:
    start = time.time()
    pool = sorted(set(digits))
    sols = []
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('solve_add_mul_sub_canon timeout')
        for b in pool:
            for c in pool:
                for d in pool:
                    if not allow_repeat and not _check_nonrepeat((a, b, c, d)):
                        continue
                    if inc_flag and not (a < b < c < d):
                        continue
                    if ad_parity_same:
                        if (a & 1) != (d & 1):
                            continue
                    else:
                        if (a & 1) == (d & 1):
                            continue
                    if a + b * c - d == target:
                        sols.append((a, b, c, d))
                        if len(sols) > 1:
                            raise ValueError('Target not unique for old Q1')
    if len(sols) != 1:
        raise ValueError('Target does not lead to a unique solution for old Q1')
    a, b, c, d = sols[0]
    return _canon_answer_q1_old(a, b, c, d, target)


def pick_target_add_mul_sub(
    digits: List[int],
    allow_repeat: bool,
    inc_flag: bool,
    ad_parity_same: bool
) -> int:
    start = time.time()
    pool = sorted(set(digits))
    target_map: Dict[int, List[Tuple[int, int, int, int]]] = {}
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('pick_target_add_mul_sub timeout')
        for b in pool:
            for c in pool:
                for d in pool:
                    if not allow_repeat and not _check_nonrepeat((a, b, c, d)):
                        continue
                    if inc_flag and not (a < b < c < d):
                        continue
                    if ad_parity_same:
                        if (a & 1) != (d & 1):
                            continue
                    else:
                        if (a & 1) == (d & 1):
                            continue
                    val = a + b * c - d
                    target_map.setdefault(val, []).append((a, b, c, d))
    unique_targets = [t for t, sols in target_map.items() if len(sols) == 1]
    if not unique_targets:
        raise ValueError('No unique target for old Q1')
    return random.choice(unique_targets)


def _canon_answer_q2_old(a: int, b: int, c: int, d: int, e: int, f_: int, target: int) -> str:
    return f'[[{a}/{b}+{c}/{d}-{e}-{f_}={target}]]'


def solve_div_add_div_sub_sub_canon(
    digits: List[int],
    target: int,
    allow_repeat: bool,
    e_less_f: bool,
    simplest_terms: bool
) -> str:
    start = time.time()
    pool = sorted(set(digits))
    sols = []
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('solve_div_add_div_sub_sub_canon timeout')
        for b in pool:
            if b == 0:
                continue
            if simplest_terms and not _simplest(a, b):
                continue
            for c in pool:
                for d in pool:
                    if d == 0:
                        continue
                    if simplest_terms and not _simplest(c, d):
                        continue
                    for e in pool:
                        for f_ in pool:
                            six = (a, b, c, d, e, f_)
                            if not allow_repeat and not _check_nonrepeat(six):
                                continue
                            if e_less_f and not (e < f_):
                                continue
                            val = Fraction(a, b) + Fraction(c, d) - e - f_
                            if val.denominator == 1 and val.numerator == target:
                                sols.append(six)
                                if len(sols) > 1:
                                    raise ValueError('Target not unique for old Q2')
    if len(sols) != 1:
        raise ValueError('Target does not lead to a unique solution for old Q2')
    a, b, c, d, e, f_ = sols[0]
    return _canon_answer_q2_old(a, b, c, d, e, f_, target)


def pick_target_div_add_div_sub_sub(
    digits: List[int],
    allow_repeat: bool,
    e_less_f: bool,
    simplest_terms: bool
) -> int:
    start = time.time()
    pool = sorted(set(digits))
    target_map: Dict[int, List[Tuple[int, int, int, int, int, int]]] = {}
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('pick_target_div_add_div_sub_sub timeout')
        for b in pool:
            if b == 0:
                continue
            if simplest_terms and not _simplest(a, b):
                continue
            for c in pool:
                for d in pool:
                    if d == 0:
                        continue
                    if simplest_terms and not _simplest(c, d):
                        continue
                    for e in pool:
                        for f_ in pool:
                            six = (a, b, c, d, e, f_)
                            if not allow_repeat and not _check_nonrepeat(six):
                                continue
                            if e_less_f and not (e < f_):
                                continue
                            val = Fraction(a, b) + Fraction(c, d) - e - f_
                            if val.denominator == 1:
                                target_map.setdefault(val.numerator, []).append(six)
    unique_targets = [t for t, sols in target_map.items() if len(sols) == 1]
    if unique_targets:
        return random.choice(unique_targets)
    candidates = list(target_map.keys())
    if not candidates:
        raise ValueError('No unique target for old Q2')
    return random.choice(candidates)


# -----------------------------
# 新版通用：Q1（四元算式）
# -----------------------------
def _q1_eval(template: str, a: int, b: int, c: int, d: int) -> int:
    if template == 'a+b*c-d':
        return a + b * c - d
    elif template == 'a*b+c-d':
        return a * b + c - d
    elif template == 'a*b-c+d':
        return a * b - c + d
    else:
        raise ValueError(f'Unsupported Q1 template: {template}')


def _q1_prod(template: str, a: int, b: int, c: int, d: int) -> int:
    if template == 'a+b*c-d':
        return b * c
    else:
        return a * b


def _q1_canon(template: str, a: int, b: int, c: int, d: int, target: int) -> str:
    if template == 'a+b*c-d':
        return f'[[{a}+{b}*{c}-{d}={target}]]'
    elif template == 'a*b+c-d':
        return f'[[{a}*{b}+{c}-{d}={target}]]'
    elif template == 'a*b-c+d':
        return f'[[{a}*{b}-{c}+{d}={target}]]'
    else:
        raise ValueError(f'Unsupported Q1 template for canon: {template}')


def pick_target_expr_q1(
    digits: List[int],
    template: str,
    allow_repeat: bool,
    inc_flag: bool,
    ad_parity_same: bool,
    prod_cap_enabled: bool,
    prod_cap: int
) -> int:
    start = time.time()
    pool = sorted(set(digits))
    val_to_solutions: Dict[int, List[Tuple[int, int, int, int]]] = {}
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('pick_target_expr_q1 timeout')
        for b in pool:
            for c in pool:
                for d in pool:
                    if not allow_repeat and not _check_nonrepeat((a, b, c, d)):
                        continue
                    if inc_flag and not (a < b < c < d):
                        continue
                    if ad_parity_same:
                        if (a & 1) != (d & 1):
                            continue
                    else:
                        if (a & 1) == (d & 1):
                            continue
                    if prod_cap_enabled and _q1_prod(template, a, b, c, d) > prod_cap:
                        continue
                    val = _q1_eval(template, a, b, c, d)
                    val_to_solutions.setdefault(val, []).append((a, b, c, d))
    if not val_to_solutions:
        raise ValueError('No feasible target found for Q1 under rules')
    unique_targets = [t for t, sols in val_to_solutions.items() if len(sols) == 1]
    if unique_targets:
        return random.choice(unique_targets)
    candidates = list(val_to_solutions.keys())
    return random.choice(candidates)


def solve_expr_q1(
    digits: List[int],
    target: int,
    template: str,
    allow_repeat: bool,
    inc_flag: bool,
    ad_parity_same: bool,
    prod_cap_enabled: bool,
    prod_cap: int
) -> str:
    start = time.time()
    pool = sorted(set(digits))
    sols: List[Tuple[int, int, int, int]] = []
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('solve_expr_q1 timeout')
        for b in pool:
            for c in pool:
                for d in pool:
                    if not allow_repeat and not _check_nonrepeat((a, b, c, d)):
                        continue
                    if inc_flag and not (a < b < c < d):
                        continue
                    if ad_parity_same:
                        if (a & 1) != (d & 1):
                            continue
                    else:
                        if (a & 1) == (d & 1):
                            continue
                    if prod_cap_enabled and _q1_prod(template, a, b, c, d) > prod_cap:
                        continue
                    if _q1_eval(template, a, b, c, d) == target:
                        sols.append((a, b, c, d))
    if not sols:
        raise ValueError('No solution reaches the target for Q1 under rules')
    best = min(sols)
    a, b, c, d = best
    return _q1_canon(template, a, b, c, d, target)


def template_text_q1(template: str) -> str:
    if template == 'a+b*c-d':
        return '表达式 a+b*c-d 按正常运算优先级先乘后加减'
    elif template == 'a*b+c-d':
        return '表达式 a*b+c-d 按正常运算优先级先乘后加减'
    elif template == 'a*b-c+d':
        return '表达式 a*b-c+d 按正常运算优先级先乘后加减'
    else:
        return '未知模板'


def example_q1(template: str) -> str:
    if template == 'a+b*c-d':
        return '[[1+2*3-4=3]]'
    elif template == 'a*b+c-d':
        return '[[1*2+3-4=1]]'
    elif template == 'a*b-c+d':
        return '[[2*3-4+1=3]]'
    else:
        return '[[1+2*3-4=3]]'


# -----------------------------
# 新版通用：Q2（分数与整数混合）
# -----------------------------
def _q2_eval(template: str, a: int, b: int, c: int, d: int, e: int, f_: int) -> Fraction:
    if template == 'a/b+c/d-e-f':
        return Fraction(a, b) + Fraction(c, d) - e - f_
    elif template == 'a/b-c/d+e-f':
        return Fraction(a, b) - Fraction(c, d) + e - f_
    elif template == 'a/b+c/d-e/f':
        return Fraction(a, b) + Fraction(c, d) - Fraction(e, f_)
    else:
        raise ValueError(f'Unsupported Q2 template: {template}')


def _q2_canon(template: str, a: int, b: int, c: int, d: int, e: int, f_: int, target: int) -> str:
    if template == 'a/b+c/d-e-f':
        return f'[[{a}/{b}+{c}/{d}-{e}-{f_}={target}]]'
    elif template == 'a/b-c/d+e-f':
        return f'[[{a}/{b}-{c}/{d}+{e}-{f_}={target}]]'
    elif template == 'a/b+c/d-e/f':
        return f'[[{a}/{b}+{c}/{d}-{e}/{f_}={target}]]'
    else:
        raise ValueError(f'Unsupported Q2 template for canon: {template}')


def pick_target_expr_q2(
    digits: List[int],
    template: str,
    allow_repeat: bool,
    e_less_f: bool,
    simplest_terms: bool,
    frac_order_asc: bool
) -> int:
    start = time.time()
    pool = sorted(set(digits))
    val_to_solutions: Dict[int, List[Tuple[int, int, int, int, int, int]]] = {}
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('pick_target_expr_q2 timeout')
        for b in pool:
            if b == 0:
                continue
            if simplest_terms and not _simplest(a, b):
                continue
            for c in pool:
                for d in pool:
                    if d == 0:
                        continue
                    if simplest_terms and not _simplest(c, d):
                        continue
                    for e in pool:
                        for f_ in pool:
                            six = (a, b, c, d, e, f_)
                            if not allow_repeat and not _check_nonrepeat(six):
                                continue
                            if 'e/f' in template:
                                if f_ == 0:
                                    continue
                                if simplest_terms and not _simplest(e, f_):
                                    continue
                            if e_less_f and not (e < f_):
                                continue
                            if frac_order_asc and not (Fraction(a, b) <= Fraction(c, d)):
                                continue
                            val = _q2_eval(template, a, b, c, d, e, f_)
                            if val.denominator == 1:
                                val_to_solutions.setdefault(val.numerator, []).append(six)
    if not val_to_solutions:
        raise ValueError('No feasible target found for Q2 under rules')
    unique_targets = [t for t, sols in val_to_solutions.items() if len(sols) == 1]
    if unique_targets:
        return random.choice(unique_targets)
    candidates = list(val_to_solutions.keys())
    return random.choice(candidates)


def solve_expr_q2(
    digits: List[int],
    target: int,
    template: str,
    allow_repeat: bool,
    e_less_f: bool,
    simplest_terms: bool,
    frac_order_asc: bool
) -> str:
    start = time.time()
    pool = sorted(set(digits))
    sols: List[Tuple[int, int, int, int, int, int]] = []
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('solve_expr_q2 timeout')
        for b in pool:
            if b == 0:
                continue
            if simplest_terms and not _simplest(a, b):
                continue
            for c in pool:
                for d in pool:
                    if d == 0:
                        continue
                    if simplest_terms and not _simplest(c, d):
                        continue
                    for e in pool:
                        for f_ in pool:
                            six = (a, b, c, d, e, f_)
                            if not allow_repeat and not _check_nonrepeat(six):
                                continue
                            if 'e/f' in template:
                                if f_ == 0:
                                    continue
                                if simplest_terms and not _simplest(e, f_):
                                    continue
                            if e_less_f and not (e < f_):
                                continue
                            if frac_order_asc and not (Fraction(a, b) <= Fraction(c, d)):
                                continue
                            val = _q2_eval(template, a, b, c, d, e, f_)
                            if val.denominator == 1 and val.numerator == target:
                                sols.append(six)
    if not sols:
        raise ValueError('No solution reaches the target for Q2 under rules')
    best = min(sols)
    a, b, c, d, e, f_ = best
    return _q2_canon(template, a, b, c, d, e, f_, target)


def template_text_q2(template: str) -> str:
    if template == 'a/b+c/d-e-f':
        return '表达式 a/b+c/d-e-f 分母不得为0 结果需为整数'
    elif template == 'a/b-c/d+e-f':
        return '表达式 a/b-c/d+e-f 分母不得为0 结果需为整数'
    elif template == 'a/b+c/d-e/f':
        return '表达式 a/b+c/d-e/f 分母不得为0 结果需为整数'
    else:
        return '未知模板'


def example_q2(template: str) -> str:
    # 统一为最简分数与合法分母，避免与随机规则冲突，仅用于展示答案格式
    if template == 'a/b+c/d-e-f':
        return '[[1/1+1/1-1-1=0]]'
    elif template == 'a/b-c/d+e-f':
        return '[[1/1-1/1+1-1=0]]'
    elif template == 'a/b+c/d-e/f':
        return '[[1/1+1/1-1/1=1]]'
    else:
        return '[[1/1+1/1-1-1=0]]'


# -----------------------------
# 新增：Q3（复合模板与多元约束）
# -----------------------------
def _q3_eval(template: str, a: int, b: int, c: int, d: int, e: int, f_: int) -> int:
    if template == 'a*(b+c)-d*e+f':
        return a * (b + c) - d * e + f_
    elif template == '(a+b)*c-d-e+f':
        return (a + b) * c - d - e + f_
    elif template == 'a*b+c*d-e-f':
        return a * b + c * d - e - f_
    else:
        raise ValueError(f'Unsupported Q3 template: {template}')


def _q3_canon(template: str, a: int, b: int, c: int, d: int, e: int, f_: int, target: int) -> str:
    if template == 'a*(b+c)-d*e+f':
        return f'[[{a}*({b}+{c})-{d}*{e}+{f_}={target}]]'
    elif template == '(a+b)*c-d-e+f':
        return f'[[({a}+{b})*{c}-{d}-{e}+{f_}={target}]]'
    elif template == 'a*b+c*d-e-f':
        return f'[[{a}*{b}+{c}*{d}-{e}-{f_}={target}]]'
    else:
        raise ValueError(f'Unsupported Q3 template for canon: {template}')


def _q3_products(template: str, a: int, b: int, c: int, d: int, e: int) -> List[int]:
    if template == 'a*(b+c)-d*e+f':
        return [a * (b + c), d * e]
    elif template == '(a+b)*c-d-e+f':
        return [(a + b) * c]
    elif template == 'a*b+c*d-e-f':
        return [a * b, c * d]
    else:
        return []


def template_text_q3(template: str) -> str:
    if template == 'a*(b+c)-d*e+f':
        return '表达式 a*(b+c)-d*e+f 按正常运算优先级先括号再乘法再加减'
    elif template == '(a+b)*c-d-e+f':
        return '表达式 (a+b)*c-d-e+f 按正常运算优先级先括号再乘法再加减'
    elif template == 'a*b+c*d-e-f':
        return '表达式 a*b+c*d-e-f 按正常运算优先级先乘法再加减'
    else:
        return '未知模板'


def example_q3(template: str) -> str:
    # 示例仅用于格式展示，不绑定随机规则
    if template == 'a*(b+c)-d*e+f':
        return '[[2*(1+3)-2*3+1=1]]'
    elif template == '(a+b)*c-d-e+f':
        return '[[(1+2)*3-2-3+1=5]]'
    elif template == 'a*b+c*d-e-f':
        return '[[1*2+1*3-3-0=0]]'
    return '[[2*(1+3)-2*3+1=1]]'


def pick_target_expr_q3(
    digits: List[int],
    template: str,
    allow_repeat: bool,
    strict_order_b_c_d_e: bool,
    prime_ab: bool,
    coprime_de: bool,
    parity_cf_same: bool,
    prod_cap_enabled: bool,
    prod_cap: int,
    sum_cap_enabled: bool,
    sum_cap: int
) -> int:
    start = time.time()
    pool = sorted(set(digits))
    val_to_solutions: Dict[int, List[Tuple[int, int, int, int, int, int]]] = {}
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('pick_target_expr_q3 timeout')
        for b in pool:
            for c in pool:
                for d in pool:
                    for e in pool:
                        for f_ in pool:
                            six = (a, b, c, d, e, f_)
                            if not allow_repeat and not _check_nonrepeat(six):
                                continue
                            if strict_order_b_c_d_e and not (b < c < d < e):
                                continue
                            if prime_ab and not _is_prime(a + b):
                                continue
                            if coprime_de and gcd(d, e) != 1:
                                continue
                            if parity_cf_same:
                                if (c & 1) != (f_ & 1):
                                    continue
                            else:
                                if (c & 1) == (f_ & 1):
                                    continue
                            if sum_cap_enabled and (a + b + c + d + e + f_) > sum_cap:
                                continue
                            if prod_cap_enabled:
                                prods = _q3_products(template, a, b, c, d, e)
                                if any(p > prod_cap for p in prods):
                                    continue
                            val = _q3_eval(template, a, b, c, d, e, f_)
                            val_to_solutions.setdefault(val, []).append(six)
    if not val_to_solutions:
        raise ValueError('No feasible target found for Q3 under rules')
    unique_targets = [t for t, sols in val_to_solutions.items() if len(sols) == 1]
    if unique_targets:
        return random.choice(unique_targets)
    candidates = list(val_to_solutions.keys())
    return random.choice(candidates)


def solve_expr_q3(
    digits: List[int],
    target: int,
    template: str,
    allow_repeat: bool,
    strict_order_b_c_d_e: bool,
    prime_ab: bool,
    coprime_de: bool,
    parity_cf_same: bool,
    prod_cap_enabled: bool,
    prod_cap: int,
    sum_cap_enabled: bool,
    sum_cap: int
) -> str:
    start = time.time()
    pool = sorted(set(digits))
    sols: List[Tuple[int, int, int, int, int, int]] = []
    for a in pool:
        if time.time() - start > _TIME_LIMIT_SEC:
            raise TimeoutError('solve_expr_q3 timeout')
        for b in pool:
            for c in pool:
                for d in pool:
                    for e in pool:
                        for f_ in pool:
                            six = (a, b, c, d, e, f_)
                            if not allow_repeat and not _check_nonrepeat(six):
                                continue
                            if strict_order_b_c_d_e and not (b < c < d < e):
                                continue
                            if prime_ab and not _is_prime(a + b):
                                continue
                            if coprime_de and gcd(d, e) != 1:
                                continue
                            if parity_cf_same:
                                if (c & 1) != (f_ & 1):
                                    continue
                            else:
                                if (c & 1) == (f_ & 1):
                                    continue
                            if sum_cap_enabled and (a + b + c + d + e + f_) > sum_cap:
                                continue
                            if prod_cap_enabled:
                                prods = _q3_products(template, a, b, c, d, e)
                                if any(p > prod_cap for p in prods):
                                    continue
                            val = _q3_eval(template, a, b, c, d, e, f_)
                            if val == target:
                                sols.append(six)
    if not sols:
        raise ValueError('No solution reaches the target for Q3 under rules')
    best = min(sols)
    a, b, c, d, e, f_ = best
    return _q3_canon(template, a, b, c, d, e, f_, target)


# -----------------------------
# 断言函数：验证存在解且返回值为字典序最小规范答案
# -----------------------------
def assert_solution_exists_q1(
    digits: List[int],
    target: int,
    template: str,
    allow_repeat: bool,
    inc_flag: bool,
    ad_parity_same: bool,
    prod_cap_enabled: bool,
    prod_cap: int
) -> bool:
    pool = sorted(set(digits))
    sols: List[Tuple[int, int, int, int]] = []
    for a in pool:
        for b in pool:
            for c in pool:
                for d in pool:
                    if not allow_repeat and not _check_nonrepeat((a, b, c, d)):
                        continue
                    if inc_flag and not (a < b < c < d):
                        continue
                    if ad_parity_same:
                        if (a & 1) != (d & 1):
                            continue
                    else:
                        if (a & 1) == (d & 1):
                            continue
                    if prod_cap_enabled and _q1_prod(template, a, b, c, d) > prod_cap:
                        continue
                    if _q1_eval(template, a, b, c, d) == target:
                        sols.append((a, b, c, d))
    if not sols:
        return False
    best = min(sols)
    expected = _q1_canon(template, best[0], best[1], best[2], best[3], target)
    try:
        ans = solve_expr_q1(digits, target, template, allow_repeat, inc_flag, ad_parity_same, prod_cap_enabled, prod_cap)
    except Exception:
        return False
    return ans == expected


def assert_solution_exists_q2(
    digits: List[int],
    target: int,
    template: str,
    allow_repeat: bool,
    e_less_f: bool,
    simplest_terms: bool,
    frac_order_asc: bool
) -> bool:
    pool = sorted(set(digits))
    sols: List[Tuple[int, int, int, int, int, int]] = []
    for a in pool:
        for b in pool:
            if b == 0:
                continue
            if simplest_terms and not _simplest(a, b):
                continue
            for c in pool:
                for d in pool:
                    if d == 0:
                        continue
                    if simplest_terms and not _simplest(c, d):
                        continue
                    for e in pool:
                        for f_ in pool:
                            six = (a, b, c, d, e, f_)
                            if not allow_repeat and not _check_nonrepeat(six):
                                continue
                            if 'e/f' in template:
                                if f_ == 0:
                                    continue
                                if simplest_terms and not _simplest(e, f_):
                                    continue
                            if e_less_f and not (e < f_):
                                continue
                            if frac_order_asc and not (Fraction(a, b) <= Fraction(c, d)):
                                continue
                            val = _q2_eval(template, a, b, c, d, e, f_)
                            if val.denominator == 1 and val.numerator == target:
                                sols.append(six)
    if not sols:
        return False
    best = min(sols)
    expected = _q2_canon(template, best[0], best[1], best[2], best[3], best[4], best[5], target)
    try:
        ans = solve_expr_q2(digits, target, template, allow_repeat, e_less_f, simplest_terms, frac_order_asc)
    except Exception:
        return False
    return ans == expected


def assert_solution_exists_q3(
    digits: List[int],
    target: int,
    template: str,
    allow_repeat: bool,
    strict_order_b_c_d_e: bool,
    prime_ab: bool,
    coprime_de: bool,
    parity_cf_same: bool,
    prod_cap_enabled: bool,
    prod_cap: int,
    sum_cap_enabled: bool,
    sum_cap: int
) -> bool:
    pool = sorted(set(digits))
    sols: List[Tuple[int, int, int, int, int, int]] = []
    for a in pool:
        for b in pool:
            for c in pool:
                for d in pool:
                    for e in pool:
                        for f_ in pool:
                            six = (a, b, c, d, e, f_)
                            if not allow_repeat and not _check_nonrepeat(six):
                                continue
                            if strict_order_b_c_d_e and not (b < c < d < e):
                                continue
                            if prime_ab and not _is_prime(a + b):
                                continue
                            if coprime_de and gcd(d, e) != 1:
                                continue
                            if parity_cf_same:
                                if (c & 1) != (f_ & 1):
                                    continue
                            else:
                                if (c & 1) == (f_ & 1):
                                    continue
                            if sum_cap_enabled and (a + b + c + d + e + f_) > sum_cap:
                                continue
                            if prod_cap_enabled:
                                prods = _q3_products(template, a, b, c, d, e)
                                if any(p > prod_cap for p in prods):
                                    continue
                            val = _q3_eval(template, a, b, c, d, e, f_)
                            if val == target:
                                sols.append(six)
    if not sols:
        return False
    best = min(sols)
    expected = _q3_canon(template, best[0], best[1], best[2], best[3], best[4], best[5], target)
    try:
        ans = solve_expr_q3(digits, target, template, allow_repeat, strict_order_b_c_d_e, prime_ab, coprime_de, parity_cf_same, prod_cap_enabled, prod_cap, sum_cap_enabled, sum_cap)
    except Exception:
        return False
    return ans == expected