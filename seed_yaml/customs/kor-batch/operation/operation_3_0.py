# operation_3_0.py
import random
from typing import List, Sequence

def randint_inclusive(lo: int, hi: int) -> int:
    """
    Return a random integer in [lo, hi]. If lo > hi, swap them.
    """
    if lo > hi:
        lo, hi = hi, lo
    return random.randint(lo, hi)

def rand_nonzero(lo: int, hi: int) -> int:
    """
    Return a random integer in [lo, hi] excluding 0. If [lo, hi] == {0},
    expand by 1 to allow non-zero. Retries until non-zero is found.
    """
    if lo > hi:
        lo, hi = hi, lo
    if lo == 0 and hi == 0:
        hi = 1
    while True:
        x = random.randint(lo, hi)
        if x != 0:
            return x

def rand_choice(seq: Sequence):
    """
    Return a random element from a non-empty sequence.
    """
    if not seq:
        raise ValueError('Empty sequence in rand_choice.')
    return random.choice(list(seq))

def choose_k_a(k_ab: int) -> int:
    """
    Choose k_a from [-3, -2, -1, 0, 1, 2, 3], but if k_ab == 0, enforce k_a != 0
    to avoid a zero denominator in solve_x for all b.
    """
    candidates = [-3, -2, -1, 0, 1, 2, 3]
    if k_ab == 0:
        candidates = [x for x in candidates if x != 0]
    return rand_choice(candidates)

def choose_k_c_nonzero() -> int:
    """
    Choose k_c from [-4, -3, -2, -1, 1, 2, 3, 4], excluding 0 to enable inversion for c.
    """
    return rand_choice([-4, -3, -2, -1, 1, 2, 3, 4])

def pick_u4() -> int:
    """
    Pick a small non-zero step u4 in {1, 2, 3, 4}.
    """
    return rand_choice([1, 2, 3, 4])

def rand_b_with_nonzero_denom(lo: int, hi: int, k_ab: int, k_a: int) -> int:
    """
    Sample b in [lo, hi] such that denom_x = k_ab*b + k_a != 0.
    """
    if lo > hi:
        lo, hi = hi, lo
    if k_ab == 0:
        if k_a == 0:
            k_a = 1
        return random.randint(lo, hi)
    bad = None
    if (-(k_a)) % k_ab == 0:
        b0 = (-(k_a)) // k_ab
        bad = b0
    candidates = [b for b in range(lo, hi + 1) if b != bad]
    if not candidates:
        return lo if lo != bad else lo + 1
    return rand_choice(candidates)

def rand_b_with_nonzero_denom_ad(lo: int, hi: int, k_ab: int, k_a: int, k_d: int) -> int:
    """
    Sample b in [lo, hi] such that denom_ad = k_ab*b + k_a + k_d != 0.
    """
    if lo > hi:
        lo, hi = hi, lo
    if k_ab == 0:
        return random.randint(lo, hi)
    bad = None
    if (-(k_a + k_d)) % k_ab == 0:
        b0 = (-(k_a + k_d)) // k_ab
        bad = b0
    candidates = [b for b in range(lo, hi + 1) if b != bad]
    if not candidates:
        return lo if lo != bad else lo + 1
    return rand_choice(candidates)

def _format_term(coeff: int, body: str) -> str:
    """
    Format one algebraic term into Chinese text without quotes.
    body examples: 'a乘以b', 'a', 'b', 'c', 'd', '常数'
    """
    c = abs(coeff)
    if c == 0:
        return ''
    if body == '常数':
        return str(c)
    if c == 1:
        return body
    return str(c) + '乘以' + body

def generate_rule_text(k_ab: int, k_a: int, k_b: int, k_c: int, k_d: int, k_const: int) -> str:
    """
    Generate readable Chinese text for:
    R(a,b,c,d) = k_ab*a*b + k_a*a + k_b*b + k_c*c + k_d*d + k_const
    Use 加 and 减 to connect terms, omit zero terms, unify the first negative term as '负...'.
    """
    raw = [
        (k_ab, 'a乘以b'),
        (k_a, 'a'),
        (k_b, 'b'),
        (k_c, 'c'),
        (k_d, 'd'),
        (k_const, '常数'),
    ]
    text = ''
    first_added = False
    for coeff, body in raw:
        if coeff == 0:
            continue
        piece = _format_term(coeff, body)
        if not piece:
            continue
        if not first_added:
            if coeff < 0:
                text += '负' + _format_term(-coeff, body)
            else:
                text += _format_term(coeff, body)
            first_added = True
        else:
            if coeff > 0:
                text += '加' + (piece if body != '常数' else _format_term(coeff, body))
            else:
                text += '减' + _format_term(-coeff, body)
    if not first_added:
        text = '0'
    return text

def generate_relation_text(s: int, m: int) -> str:
    """
    Generate relation text based on s in {1,-1}:
      s == 1: a - d = m  -> 'a减d等于m'
      s == -1: d - a = m -> 'd减a等于m'
    """
    if s == 1:
        return f'a减d等于{m}'
    else:
        return f'd减a等于{m}'

def eval_rule(a: int, b: int, c: int, d: int,
              k_ab: int, k_a: int, k_b: int, k_c: int, k_d: int, k_const: int) -> int:
    """
    Evaluate R(a,b,c,d) = k_ab*a*b + k_a*a + k_b*b + k_c*c + k_d*d + k_const
    """
    return k_ab * a * b + k_a * a + k_b * b + k_c * c + k_d * d + k_const

def solve_x(target: int, b: int, c: int, d: int,
            k_ab: int, k_a: int, k_b: int, k_c: int, k_d: int, k_const: int) -> int:
    """
    Solve for X in R(X,b,c,d) = target, where
      R(X,b,c,d) = (k_ab*b + k_a)*X + (k_b*b + k_c*c + k_d*d + k_const)
    X = (target - (k_b*b + k_c*c + k_d*d + k_const)) / (k_ab*b + k_a)
    """
    denom = k_ab * b + k_a
    if denom == 0:
        raise ValueError('分母为零导致无唯一解')
    numerator = target - (k_b * b + k_c * c + k_d * d + k_const)
    if numerator % denom != 0:
        raise ValueError('不存在整数解X')
    return numerator // denom

def solve_a_d(t: int, b: int, c: int, m: int, s: int,
              k_ab: int, k_a: int, k_b: int, k_c: int, k_d: int, k_const: int) -> List[int]:
    """
    Solve for (a, d) from:
      1) R(a,b,c,d) = t
      2) d = a - s*m  (s in {1, -1})
    Substitute d:
      R = (k_ab*b + k_a + k_d)*a + (k_b*b + k_c*c + k_const) - k_d*s*m
    => a = (t - (k_b*b + k_c*c + k_const) + k_d*s*m) / (k_ab*b + k_a + k_d)
       d = a - s*m
    """
    denom = k_ab * b + k_a + k_d
    if denom == 0:
        raise ValueError('分母为零导致无唯一解')
    numerator = t - (k_b * b + k_c * c + k_const) + k_d * s * m
    if numerator % denom != 0:
        raise ValueError('不存在整数解a和d')
    a = numerator // denom
    d = a - s * m
    return [a, d]

def is_unique_a_d(t: int, b: int, c: int, m: int, s: int,
                  k_ab: int, k_a: int, k_b: int, k_c: int, k_d: int, k_const: int) -> bool:
    """
    Check uniqueness for integer (a, d) under:
      R(a,b,c,d) = t, d = a - s*m.
    Unique iff denom != 0 and numerator divisible by denom.
    """
    denom = k_ab * b + k_a + k_d
    if denom == 0:
        return False
    numerator = t - (k_b * b + k_c * c + k_const) + k_d * s * m
    return numerator % denom == 0

def solve_b_c_two_evals(t41: int, t42: int, a4: int, d4: int, u4: int,
                        k_ab: int, k_a: int, k_b: int, k_c: int, k_d: int, k_const: int) -> List[int]:
    """
    From:
      t41 = R(a4, b, c, d4)
      t42 = R(a4 + u4, b, c, d4)
    We have:
      t42 - t41 = u4 * (k_ab * b + k_a)
      => b = ( (t42 - t41)/u4 - k_a ) / k_ab
      Then:
      c = ( t41 - (k_ab*a4*b + k_a*a4 + k_b*b + k_d*d4 + k_const) ) / k_c
    Return [b, c], both integers, raises ValueError if invalid.
    """
    if u4 == 0:
        raise ValueError('步长u为零无法反解')
    if k_ab == 0:
        raise ValueError('k_ab为零导致b不可唯一反解')
    delta = t42 - t41
    if delta % u4 != 0:
        raise ValueError('差值与步长不整除，无法得到整数b')
    val = (delta // u4) - k_a
    if val % k_ab != 0:
        raise ValueError('无法得到整数b')
    b = val // k_ab
    if k_c == 0:
        raise ValueError('k_c为零导致c不可唯一反解')
    base = k_ab * a4 * b + k_a * a4 + k_b * b + k_d * d4 + k_const
    num_c = t41 - base
    if num_c % k_c != 0:
        raise ValueError('无法得到整数c')
    c = num_c // k_c
    return [b, c]

def is_unique_b_c(t41: int, t42: int, a4: int, d4: int, u4: int,
                  k_ab: int, k_a: int, k_b: int, k_c: int, k_d: int, k_const: int) -> bool:
    """
    Uniqueness check for integer (b, c) from two evaluations with step u4 on a:
      Unique iff u4 != 0, k_ab != 0, k_c != 0, (t42 - t41) divisible by u4,
      ((t42 - t41)/u4 - k_a) divisible by k_ab, and c computed is integer.
    """
    if u4 == 0 or k_ab == 0 or k_c == 0:
        return False
    delta = t42 - t41
    if delta % u4 != 0:
        return False
    val = (delta // u4) - k_a
    if val % k_ab != 0:
        return False
    b = val // k_ab
    base = k_ab * a4 * b + k_a * a4 + k_b * b + k_d * d4 + k_const
    num_c = t41 - base
    return num_c % k_c == 0