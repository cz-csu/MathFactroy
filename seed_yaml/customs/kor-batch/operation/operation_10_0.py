# operation_10_0.py
from fractions import Fraction
import math
import random
from typing import Dict, Tuple, Optional

def _integer_is_power(n: int) -> Tuple[int, int]:
    """
    Return (base, exp) such that base**exp == n and base is not a perfect power.
    If n is not a perfect power, return (n, 1).
    """
    if n <= 1:
        return (n, 1)
    max_e = int(math.log(n, 2))
    for e in range(max_e, 1, -1):
        b = round(n ** (1.0 / e))
        if b > 1 and pow(b, e) == n:
            return (b, e)
    return (n, 1)

def _to_canonical_fraction_string(frac: Fraction) -> str:
    """
    Canonical string for Fraction: integer if denominator==1 else 'p/q'.
    """
    return f'{frac.numerator}/{frac.denominator}' if frac.denominator != 1 else str(frac.numerator)

def compute_op_fraction(a: int, b: int) -> str:
    """
    Compute a￠b = log_b(a) + log_a(b) and return canonical string:
    - integer string if exact denominator is 1
    - reduced fraction string 'p/q' otherwise

    Prefer exact rational evaluation when a and b are perfect powers of the same base.
    Fallback: rationalize float approximation only when necessary.
    """
    if a <= 0 or b <= 0:
        raise ValueError('a and b must be positive integers')
    ba, ea = _integer_is_power(a)
    bb, eb = _integer_is_power(b)
    if ba == bb and ea > 0 and eb > 0:
        val = Fraction(ea, eb) + Fraction(eb, ea)
        return _to_canonical_fraction_string(val)
    # Fallback only for non-same-base inputs
    la = math.log(a)
    lb = math.log(b)
    v = la / lb + lb / la
    vf = Fraction(v).limit_denominator(10**6)
    return _to_canonical_fraction_string(vf)

def solve_x_from_chain(num: int, den: int) -> int:
    """
    Solve for X in (c￠c)￠X = num/den with X a positive integer.
    Since for any c>0, c￠c = 2, this reduces to 2￠X = num/den.
    Let y = log_2(X), then y + 1/y = num/den => den*y^2 - num*y + den = 0.
    Accept only integer y >= 0, so X=2^y is a positive integer.
    Verify with compute_op_fraction and ensure uniqueness.
    """
    t = 2
    # quadratic: den*y^2 - num*y + den = 0
    disc = num * num - 4 * den * den
    if disc < 0:
        raise ValueError('No real solutions for y')
    sqrt_disc = int(math.isqrt(disc))
    if sqrt_disc * sqrt_disc != disc:
        raise ValueError('y not rational, integer X unlikely')
    roots = []
    for s in (sqrt_disc, -sqrt_disc):
        y = Fraction(num + s, 2 * den)
        roots.append(y)

    def y_to_int_x(y_frac: Fraction) -> Optional[int]:
        p = y_frac.numerator
        q = y_frac.denominator
        # Only integer y yields integer X=2^y
        if q == 1 and p >= 0:
            return pow(t, p)
        return None

    candidates = [y_to_int_x(r) for r in roots]
    valid_set = set()
    for X in candidates:
        if X is None or X <= 0:
            continue
        res = compute_op_fraction(t, X)
        if '/' in res:
            rn, rd = map(int, res.split('/'))
        else:
            rn, rd = int(res), 1
        if rn * den == rd * num:
            valid_set.add(X)
    if len(valid_set) != 1:
        raise ValueError('No unique positive integer solution for X')
    return next(iter(valid_set))

def gen_ab_pair(max_exp: int) -> Tuple[int, int, int, int, int]:
    """
    Generate (a, b) as same-base perfect powers to ensure exact rational answers.
    To guarantee small-question 4 is exact (no approximation), fix base=2:
      a = 2^ea, b = 2^eb, with ea != eb, ea, eb in [2, max_exp].
    Return tuple (a, b, base, ea, eb).
    """
    if max_exp < 2:
        max_exp = 2
    base = 2
    ea = random.randint(2, max_exp)
    eb = random.randint(2, max_exp)
    if ea == eb:
        eb = ea + 1 if ea + 1 <= max_exp else ea - 1
        if eb < 2:
            eb = 2
    a = pow(base, ea)
    b = pow(base, eb)
    return (a, b, base, ea, eb)

def gen_chain_target(y_max: int) -> Tuple[int, int, int]:
    """
    Inverse generation for (c￠c)￠X:
      Pick integer y in [2, y_max], set target num/den = y + 1/y.
      Then X = 2^y.
    Return (num, den, X) as integers; verify solve_x_from_chain(num, den) == X and uniqueness.
    """
    if y_max < 2:
        y_max = 2
    y = random.randint(2, y_max)
    frac = Fraction(y, 1) + Fraction(1, y)  # y + 1/y
    num, den = frac.numerator, frac.denominator
    X = pow(2, y)
    # safety verification and uniqueness guard
    solved = solve_x_from_chain(num, den)
    if solved != X:
        raise ValueError('Generation inconsistency for chain target')
    return (num, den, X)

def tuple_get(t, idx: int):
    """
    Safe tuple/list accessor to avoid YAML dict/tuple syntax.
    """
    return t[idx]

def compute_logs_as_dict(a: int, b: int) -> Dict[str, str]:
    """
    Return a dictionary describing individual logs as reduced fractions:
      {'log_b_a': 'p/q', 'log_a_b': 'r/s'}
    Prefer exact forms for same-base perfect powers; otherwise rationalize.
    """
    ba, ea = _integer_is_power(a)
    bb, eb = _integer_is_power(b)
    if a <= 0 or b <= 0:
        raise ValueError('a and b must be positive integers')
    if ba == bb and ea > 0 and eb > 0:
        f1 = Fraction(ea, eb)
        f2 = Fraction(eb, ea)
        return {'log_b_a': _to_canonical_fraction_string(f1), 'log_a_b': _to_canonical_fraction_string(f2)}
    la = math.log(a)
    lb = math.log(b)
    f1 = Fraction(la / lb).limit_denominator(10**6)
    f2 = Fraction(lb / la).limit_denominator(10**6)
    return {'log_b_a': _to_canonical_fraction_string(f1), 'log_a_b': _to_canonical_fraction_string(f2)}

def compute_logs_as_text(a: int, b: int) -> str:
    """
    Return a fixed-format dictionary-style string for logs:
      '{log_b_a: p/q, log_a_b: r/s}'
    This avoids returning an actual dict to prevent hashing errors in external wrappers.
    """
    d = compute_logs_as_dict(a, b)
    return '{log_b_a: ' + d['log_b_a'] + ', log_a_b: ' + d['log_a_b'] + '}'

def gcd_lcm(a: int, b: int) -> Tuple[int, int]:
    """
    Return (gcd(a,b), lcm(a,b)).
    """
    if a <= 0 or b <= 0:
        raise ValueError('a and b must be positive integers')
    g = math.gcd(a, b)
    l = a // g * b
    return (g, l)

def puzzle_uniqueness_guard(a: int, b: int, num: int, den: int, x_expected: int) -> bool:
    """
    Unified uniqueness checks:
      - Ensure solve_x_from_chain(num, den) yields exactly one positive integer solution and equals x_expected.
      - Ensure a￠b renders a canonical single value.
      - Ensure lcm(a,b)￠x_expected renders a canonical single value.
    Return True if all checks pass, otherwise raise ValueError.
    """
    x = solve_x_from_chain(num, den)
    if x != x_expected:
        raise ValueError('Uniqueness guard failed: X mismatch')
    # a￠b canonical check
    s1 = compute_op_fraction(a, b)
    if not isinstance(s1, str) or (('/' in s1) and any(part == '' for part in s1.split('/'))):
        raise ValueError('Non-canonical a￠b')
    # lcm(a,b)￠x canonical check
    _, l = gcd_lcm(a, b)
    s2 = compute_op_fraction(l, x_expected)
    if not isinstance(s2, str) or (('/' in s2) and any(part == '' for part in s2.split('/'))):
        raise ValueError('Non-canonical lcm(a,b)￠x')
    return True