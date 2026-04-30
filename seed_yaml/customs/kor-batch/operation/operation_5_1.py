# operation_5_5.py
import random
from math import gcd
from typing import List, Tuple, Dict, Union


# --------------------------
# Basic number-theoretic utils
# --------------------------
def lcm2(a: int, b: int) -> int:
    if a <= 0 or b <= 0:
        raise ValueError('lcm2 expects positive integers')
    return a // gcd(a, b) * b


def combined_energy_three(x: int, y: int, z: int) -> int:
    return lcm2(lcm2(x, y), z)


def divisors(n: int) -> List[int]:
    if n <= 0:
        raise ValueError('n must be positive')
    ds = set()
    i = 1
    while i * i <= n:
        if n % i == 0:
            ds.add(i)
            ds.add(n // i)
        i += 1
    return sorted(ds)


def _is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def _primes_in_range(lo: int, hi: int) -> List[int]:
    if lo > hi:
        lo, hi = hi, lo
    return [p for p in range(max(2, lo), hi + 1) if _is_prime(p)]


def _num_divisors_from_exponents(exps: List[int]) -> int:
    res = 1
    for e in exps:
        res *= (e + 1)
    return res


def prime_factorization(n: int) -> Dict[int, int]:
    """Return dict p -> exponent for n."""
    if n <= 0:
        raise ValueError('n must be positive for factorization')
    d = {}
    x = n
    c = 0
    while x % 2 == 0:
        x //= 2
        c += 1
    if c > 0:
        d[2] = c
    p = 3
    while p * p <= x:
        if x % p == 0:
            cc = 0
            while x % p == 0:
                x //= p
                cc += 1
            d[p] = cc
        p += 2
    if x > 1:
        d[x] = 1
    return d


def _pow_int(a: int, e: int) -> int:
    return a ** e


# --------------------------
# Feasibility check for structural constraints
# --------------------------
def _has_feasible_triple(target: int) -> bool:
    """Check existence of x,y,z > 1, divisors of target, pairwise distinct, x <= y <= z, and lcm(x,y,z)==target."""
    D = [d for d in divisors(target) if d > 1]
    if len(D) < 3:
        return False
    target_pf = prime_factorization(target)

    def _z_min_for_target_and_l(l: int) -> int:
        l_pf = prime_factorization(l)
        z = 1
        for p, Te in target_pf.items():
            le = l_pf.get(p, 0)
            if le < Te:
                z *= (p ** Te)
        return z

    for x in D:
        for y in D:
            if y < x:
                continue
            l = lcm2(x, y)
            if target % l != 0:
                continue
            z = _z_min_for_target_and_l(l)
            if z <= 1 or target % z != 0:
                continue
            if z < y:
                continue
            if len({x, y, z}) != 3:
                continue
            if combined_energy_three(x, y, z) == target:
                return True
    return False


# --------------------------
# Target generation
# --------------------------
def gen_target(prime_cnt: int,
               p_low: int,
               p_high: int,
               exp_low: int,
               exp_high: int,
               max_divisors: int,
               max_value: int = None) -> int:
    """
    Generate a target as product of random prime powers with:
    - bounded divisor count
    - optional numeric upper bound (max_value)
    - guaranteed feasibility for the structural constraints
    """
    if prime_cnt < 1:
        prime_cnt = 1
    if p_low < 2:
        p_low = 2
    if p_high < p_low:
        p_high = p_low + 5
    if exp_low < 1:
        exp_low = 1
    if exp_high < exp_low:
        exp_high = exp_low

    pool = _primes_in_range(p_low, p_high)
    if len(pool) < prime_cnt:
        backup = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
        pool = sorted(set(pool + [p for p in backup if p_low <= p <= p_high]))
    if len(pool) < prime_cnt:
        pool = _primes_in_range(2, max(2, p_high))
        if len(pool) < prime_cnt:
            pool = [2, 3, 5, 7, 11, 13]

    attempts = 600
    best_candidate = None  # (chosen, exps, tau, value)
    for _ in range(attempts):
        k = min(prime_cnt, len(pool))
        chosen = random.sample(pool, k)
        exps = [random.randint(exp_low, exp_high) for _ in range(k)]
        tau = _num_divisors_from_exponents(exps)
        t = 1
        for p, e in zip(chosen, exps):
            t *= _pow_int(p, e)
        if (max_value is not None) and (t > max_value):
            if best_candidate is None or (best_candidate[2] > tau) or (best_candidate[2] == tau and best_candidate[3] > t):
                best_candidate = (chosen, exps, tau, t)
            continue
        if tau > max_divisors:
            if best_candidate is None or (best_candidate[2] > tau) or (best_candidate[2] == tau and best_candidate[3] > t):
                best_candidate = (chosen, exps, tau, t)
            continue
        if _has_feasible_triple(t):
            return t
        else:
            if best_candidate is None or (best_candidate[2] > tau) or (best_candidate[2] == tau and best_candidate[3] > t):
                best_candidate = (chosen, exps, tau, t)

    # Try constructive feasible target using two primes
    if len(pool) >= 2:
        a, b = random.sample(pool, 2)
        for e1 in [2, 3, 4]:
            for e2 in [2, 3, 4]:
                t = (a ** e1) * (b ** e2)
                if (max_value is not None) and (t > max_value):
                    continue
                if _num_divisors_from_exponents([e1, e2]) <= max_divisors and _has_feasible_triple(t):
                    return t

    # Fallback tweak
    if best_candidate is not None:
        chosen, exps, _, t = best_candidate
        for _ in range(200):
            i = random.randrange(len(exps))
            exps[i] = max(1, exps[i] + random.choice([-1, 1]))
            tt = 1
            for p, e in zip(chosen, exps):
                tt *= _pow_int(p, e)
            if (max_value is not None) and (tt > max_value):
                continue
            if _num_divisors_from_exponents(exps) <= max_divisors and _has_feasible_triple(tt):
                return tt
        if _has_feasible_triple(t):
            return t

    return 72


# --------------------------
# Objective generation and rendering
# --------------------------
def gen_objective() -> Dict[str, Union[str, List[int]]]:
    choices = ['sum', 'max', 'weighted_sum', 'semi_lex']
    t = random.choice(choices)
    if t == 'weighted_sum':
        weights = [random.randint(1, 3) for _ in range(3)]
        return {'type': 'weighted_sum', 'weights': weights}
    else:
        return {'type': t}


def gen_op_symbol() -> str:
    return random.choice(['∞', '⊙', '◇'])


def render_rule_text(objective: Dict[str, Union[str, List[int]]], op_symbol: str) -> str:
    t = objective.get('type', 'sum')
    if t == 'sum':
        return '在所有满足条件的三元组中以x加y加z最小为目标 若达到最小值的三元组不唯一则按x y z顺序的字典序最小者为唯一答案 字典序指先比较x若相同再比较y若仍相同再比较z'
    elif t == 'max':
        return '在所有满足条件的三元组中以三元组内的最大值最小为目标 若达到最小值的三元组不唯一则按x y z顺序的字典序最小者为唯一答案 字典序指先比较x若相同再比较y若仍相同再比较z'
    elif t == 'weighted_sum':
        w = objective.get('weights', [1, 1, 1])
        a, b, c = int(w[0]), int(w[1]), int(w[2])
        return f'在所有满足条件的三元组中以加权和{a}乘x加{b}乘y加{c}乘z最小为目标 若达到最小值的三元组不唯一则按x y z顺序的字典序最小者为唯一答案 字典序指先比较x若相同再比较y若仍相同再比较z'
    elif t == 'semi_lex':
        return '在所有满足条件的三元组中先使x加y最小 若存在并列则再使z最小 若仍并列则按x y z顺序的字典序最小者为唯一答案 字典序指先比较x若相同再比较y若仍相同再比较z'
    else:
        return '在所有满足条件的三元组中以x加y加z最小为目标 若达到最小值的三元组不唯一则按x y z顺序的字典序最小者为唯一答案 字典序指先比较x若相同再比较y若仍相同再比较z'


def render_struct_text(target: int) -> str:
    # Consolidated structural constraints with explicit LCM requirement
    return f'并要求x y z均为{target}的因数且为大于1的正整数且两两不同且满足x不大于y不大于z且它们的最小公倍数等于{target}'


# --------------------------
# Core solver (strict with structural constraints)
# --------------------------
def _z_min_for_target_and_l(target_pf: Dict[int, int], l: int) -> int:
    """Compute the minimal z such that lcm(l, z) == target given target prime factorization."""
    l_pf = prime_factorization(l)
    z = 1
    for p, Te in target_pf.items():
        le = l_pf.get(p, 0)
        if le < Te:
            z *= (p ** Te)
    return z


def solve_generic(target: int, objective: Dict[str, Union[str, List[int]]]) -> Tuple[int, int, int]:
    if target <= 0:
        raise ValueError('target must be positive')
    obj_type = objective.get('type', 'sum')
    weights = objective.get('weights', [1, 1, 1])

    target_pf = prime_factorization(target)
    D = [d for d in divisors(target) if d > 1]

    best_key = None
    best_triple = None

    for x in D:
        for y in D:
            if y < x:
                continue
            l = lcm2(x, y)
            if target % l != 0:
                continue
            z = _z_min_for_target_and_l(target_pf, l)
            if z <= 1:
                continue
            if target % z != 0:
                continue
            if z < y:
                continue
            if len({x, y, z}) != 3:
                continue
            if combined_energy_three(x, y, z) != target:
                continue

            if obj_type == 'sum':
                primary = x + y + z
                key = (primary, x, y, z)
            elif obj_type == 'max':
                primary = max(x, y, z)
                key = (primary, x, y, z)
            elif obj_type == 'weighted_sum':
                a, b, c = int(weights[0]), int(weights[1]), int(weights[2])
                primary = a * x + b * y + c * z
                key = (primary, x, y, z)
            elif obj_type == 'semi_lex':
                primary = (x + y, z)
                key = (primary[0], primary[1], x, y, z)
            else:
                primary = x + y + z
                key = (primary, x, y, z)

            if best_key is None or key < best_key:
                best_key = key
                best_triple = (x, y, z)

    if best_triple is None:
        raise ValueError('no feasible triple for given target and constraints')

    return best_triple


def check_solution_generic(target: int, objective: Dict[str, Union[str, List[int]]], ans) -> bool:
    """Validate answer format, structural constraints, feasibility and optimality with tie-break under the stated rules."""
    if not isinstance(ans, (tuple, list)) or len(ans) != 3:
        return False
    try:
        x, y, z = int(ans[0]), int(ans[1]), int(ans[2])
    except Exception:
        return False
    if x <= 1 or y <= 1 or z <= 1:
        return False
    if not (x <= y <= z):
        return False
    if len({x, y, z}) != 3:
        return False
    if target % x != 0 or target % y != 0 or target % z != 0:
        return False
    if combined_energy_three(x, y, z) != target:
        return False
    try:
        bx, by, bz = solve_generic(target, objective)
    except Exception:
        return False
    return (x, y, z) == (bx, by, bz)