# operation_12_7.py
import random
import math
import re
from typing import List, Tuple, Dict, Optional

def _gcd(a: int, b: int) -> int:
    return math.gcd(a, b)

def _lcm(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return a // _gcd(a, b) * b

def _inv_mod(a: int, m: int) -> int:
    """Modular inverse of a modulo m; requires gcd(a, m) == 1."""
    t, new_t = 0, 1
    r, new_r = m, a % m
    while new_r != 0:
        q = r // new_r
        t, new_t = new_t, t - q * new_t
        r, new_r = new_r, r - q * new_r
    if r != 1:
        raise ValueError('Inverse does not exist')
    if t < 0:
        t += m
    return t

def _factorize(n: int) -> Dict[int, int]:
    """Trial division factorization for small n."""
    x = n
    factors: Dict[int, int] = {}
    d = 2
    while d * d <= x:
        while x % d == 0:
            factors[d] = factors.get(d, 0) + 1
            x //= d
        d += 1 if d == 2 else 2
    if x > 1:
        factors[x] = factors.get(x, 0) + 1
    return factors

def _totient(n: int) -> int:
    """Euler's totient via prime factorization."""
    if n <= 0:
        return 0
    result = n
    for p in _factorize(n).keys():
        result = result // p * (p - 1)
    return result

def _multiplicative_order(a: int, mod: int) -> int:
    """Multiplicative order of a modulo mod, assuming gcd(a, mod) == 1."""
    if _gcd(a, mod) != 1:
        raise ValueError('a and mod must be coprime for multiplicative order')
    phi = _totient(mod)
    order = phi
    for p in _factorize(phi).keys():
        while order % p == 0 and pow(a, order // p, mod) == 1:
            order //= p
    return order

def _orders_via_crt(a: int, k: int) -> Tuple[int, Dict[int, int]]:
    """
    Returns (lcm_order, per_mod_orders) where per_mod_orders maps p^e to ord_{p^e}(a).
    Requires gcd(a, k) == 1.
    """
    fac = _factorize(k)
    per: Dict[int, int] = {}
    l = 1
    for p, e in fac.items():
        pe = p ** e
        ord_pe = _multiplicative_order(a % pe, pe)
        per[pe] = ord_pe
        l = _lcm(l, ord_pe)
    return l, per

def _certify_order_via_crt(a: int, k: int) -> int:
    """
    Certify that ord_k(a) equals lcm of orders modulo each prime power dividing k.
    Returns ord_k(a) and raises if inconsistency detected.
    """
    ord_direct = _multiplicative_order(a, k)
    lcm_order, per = _orders_via_crt(a, k)
    if ord_direct != lcm_order:
        raise ValueError('CRT order mismatch')
    return ord_direct

def gen_style() -> Dict[str, str]:
    """
    Randomize Chinese terms to diversify description without changing answer format.
    Returns a dict with keys:
      - 'fp': synonym for fixed point (e.g., '不动点' or '固定点')
      - 'cycle': synonym for cycle (e.g., '循环' or '环' or '周期')
    """
    fp_terms = ['不动点', '固定点']
    cycle_terms = ['循环', '环', '周期']
    return {'fp': random.choice(fp_terms), 'cycle': random.choice(cycle_terms)}

def _pick_b_with_fp(a: int, k: int) -> int:
    # Ensure b % g == 0 with variety
    g = _gcd(a - 1, k)
    m = k // g
    if m > 1 and random.random() < 0.7:
        t = random.randint(1, m - 1)
    else:
        t = random.randint(0, max(0, m - 1))
    return (g * t) % k

def _pick_b_without_fp(a: int, k: int) -> Optional[int]:
    # Ensure b % g != 0 if possible
    g = _gcd(a - 1, k)
    if g == 1:
        return None
    for _ in range(20):
        b = random.randint(0, k - 1)
        if b % g != 0:
            return b
    return (g + 1) % k

def _least_fixed_point(a: int, b: int, k: int) -> Optional[int]:
    g = _gcd(a - 1, k)
    if b % g != 0:
        return None
    m = k // g
    a1 = (a - 1) // g
    b1 = (b // g) % m
    inv_a1 = _inv_mod(a1 % m, m)
    x0 = (-b1 * inv_a1) % m
    return x0

def _cycle_length(a: int, b: int, k: int, n: int) -> int:
    """
    Compute the exact minimal period length of the orbit of n under f(x) = a*x + b (mod k).
    """
    seen: Dict[int, int] = {}
    u = n
    step = 0
    while True:
        if u in seen:
            # cycle detected, length = current_step - first_occurrence_step
            return step - seen[u]
        seen[u] = step
        u = (a * u + b) % k
        step += 1

def gen_params(k_min: int = 6, k_max: int = 300) -> List[int]:
    """
    Generate (k, a, b, n) with diversity, uniqueness, and interesting dynamics.
    """
    attempts = 0
    while True:
        attempts += 1
        if attempts > 2000:
            attempts = 0
        k = random.randint(k_min, k_max)
        if k < 2:
            continue
        coprimes = [x for x in range(2, k) if _gcd(x, k) == 1 and x % k != 1]
        if not coprimes:
            continue
        a = random.choice(coprimes)
        try:
            ord_k = _certify_order_via_crt(a, k)
        except Exception:
            continue
        if not (2 <= ord_k <= 900):
            continue
        g = _gcd(a - 1, k)
        ensure_fp = random.random() < 0.5
        if ensure_fp:
            b = _pick_b_with_fp(a, k)
        else:
            bw = _pick_b_without_fp(a, k)
            if bw is None:
                b = _pick_b_with_fp(a, k)
                ensure_fp = True
            else:
                b = bw
        # Choose n with preference to nontrivial cycles
        tries = 0
        while True:
            tries += 1
            n = random.randint(0, k - 1)
            length = _cycle_length(a, b, k, n)
            # avoid too many trivial cycles of length 1
            if length != 1 or tries > 40 or random.random() < 0.15:
                break
        return [k, a, b, n]

def describe_fixed_point_condition(a: int, b: int, k: int) -> str:
    """
    Canonical condition string for fixed points of u_{i+1} ≡ a u_i + b (mod k).
    """
    g = _gcd(a - 1, k)
    m = k // g
    if b % g != 0:
        return f'g 等于 {g}，m 等于 {m}，充要条件为 b 对 g 的余数为 0，当前不满足，因而不存在不动点'
    a1 = (a - 1) // g
    b1 = (b // g) % m
    inv_a1 = _inv_mod(a1 % m, m)
    x0 = (-b1 * inv_a1) % m
    return f'g 等于 {g}，m 等于 {m}，充要条件为 b 对 g 的余数为 0，满足时不动点集合为 x 等于 {x0} 加上 t 乘以 {m}，其中 t 属于整数'

def analyze_affine(a: int, b: int, k: int, n: int) -> Dict[str, object]:
    """
    Analyze orbit for u_{i+1} ≡ a u_i + b (mod k) from start n.
    Returns dict with keys: will_cycle, fixed_point, r, length.
    - will_cycle: always True (finite state).
    - fixed_point: if exists, return a representative x_star in [0, m-1], else None.
    - r: if fixed_point exists, r = (n - x_star) % k, else None.
    - length: exact minimal period length of the orbit starting from n.
    """
    will_cycle = True
    g = _gcd(a - 1, k)
    x_star: Optional[int] = None
    r_val: Optional[int] = None
    if b % g == 0:
        m = k // g
        a1 = (a - 1) // g
        inv_a1 = _inv_mod(a1 % m, m)
        x0 = (-(b // g) * inv_a1) % m
        x_star = int(x0)
        r_val = int((n - x_star) % k)
    length = _cycle_length(a, b, k, n)
    return {'will_cycle': will_cycle, 'fixed_point': x_star, 'r': r_val, 'length': int(length)}

def cycle_upper_bound(a: int, b: int, k: int) -> int:
    """
    Upper bound on minimal period for all orbits: ord_k(a) (with gcd(a, k) == 1).
    """
    return _certify_order_via_crt(a, k)

def format_affine_result(a: int, b: int, k: int, n: int) -> str:
    """
    Return a canonical, fixed-format string for q2:
    'will_cycle 等于 <True/False>, fixed_point 等于 <int或None>, r 等于 <int或None>, length 等于 <int>'
    """
    res = analyze_affine(a, b, k, n)
    return f"will_cycle 等于 {res['will_cycle']}, fixed_point 等于 {res['fixed_point']}, r 等于 {res['r']}, length 等于 {res['length']}"

# ========= 新增：答案格式校验函数（唯一性验证的替代） =========

def check_q1_format(s: str) -> bool:
    """
    校验 q1 的固定格式字符串：
    必备片段：'g 等于 '、'm 等于 '、'充要条件为 b 对 g 的余数为 0'
    允许两种结尾结构：
      1) '当前不满足，因而不存在不动点'
      2) '满足时不动点集合为 x 等于 <int> 加上 t 乘以 <int>，其中 t 属于整数'
    """
    if not isinstance(s, str):
        return False
    base_ok = ('g 等于 ' in s) and ('m 等于 ' in s) and ('充要条件为 b 对 g 的余数为 0' in s)
    if not base_ok:
        return False
    if '当前不满足，因而不存在不动点' in s:
        return True
    # 尝试匹配“满足时不动点集合为 x 等于 X 加上 t 乘以 M，其中 t 属于整数”
    pat = r'满足时不动点集合为 x 等于 (\d+) 加上 t 乘以 (\d+)，其中 t 属于整数$'
    return re.search(pat, s) is not None

def check_q2_format(s: str) -> bool:
    """
    校验 q2 的固定格式字符串：
    'will_cycle 等于 <bool>, fixed_point 等于 <int或None>, r 等于 <int或None>, length 等于 <int>'
    """
    if not isinstance(s, str):
        return False
    # 基础片段
    need = ['will_cycle 等于 ', 'fixed_point 等于 ', 'r 等于 ', 'length 等于 ']
    if not all(x in s for x in need):
        return False
    # 正则严格匹配四段
    pat = (
        r'^will_cycle 等于 (True|False), '
        r'fixed_point 等于 ((\d+)|None), '
        r'r 等于 ((\d+)|None), '
        r'length 等于 (\d+)$'
    )
    m = re.match(pat, s)
    if not m:
        return False
    # length 必须是非负整数
    length_str = m.group(6)
    try:
        length = int(length_str)
        return length >= 0
    except Exception:
        return False

def check_int(x) -> bool:
    """校验 q3 的答案为整数。"""
    return isinstance(x, int)