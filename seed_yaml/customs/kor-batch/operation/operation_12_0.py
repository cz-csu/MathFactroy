# operation_12_0.py

from typing import Union
import math
import re

def square_m(m: int) -> int:
    """
    Return c = m*m with validation.
    """
    if not isinstance(m, int):
        raise TypeError('m must be an integer.')
    if m <= 0:
        raise ValueError('m must be a positive integer.')
    return m * m

def make_target(k: int, m: int) -> int:
    """
    Construct target for b=1:
      target = k*(k + m)
    Ensures unique integer X solution under X%1 with c=m*m.
    """
    if not (isinstance(k, int) and isinstance(m, int)):
        raise TypeError('k and m must be integers.')
    if k <= 0 or m <= 0:
        raise ValueError('k and m must be positive integers.')
    return k * (k + m)

def make_target_b2(k: int, m: int) -> int:
    """
    Construct target2 for b=2 using Y=2*k^2:
      Y%2 = Y^2 + sqrt(c*2*Y) with c=m^2
      sqrt(c*2*Y) = sqrt(m^2*2*2*k^2) = 2*m*k
      Y^2 = (2*k^2)^2 = 4*k^4
      target2 = 4*k^4 + 2*m*k
    This mapping is strictly increasing for k>=1, ensuring uniqueness.
    """
    if not (isinstance(k, int) and isinstance(m, int)):
        raise TypeError('k and m must be integers.')
    if k <= 0 or m <= 0:
        raise ValueError('k and m must be positive integers.')
    return 4 * (k ** 4) + 2 * m * k

def apply_op(a: int, b: int, c: int) -> str:
    """
    Custom operation (string canonical form):
      a % b = a^b + sqrt(c*a*b)
    Return canonical '<a^b>+sqrt(<c*a*b>)', e.g., '216+sqrt(72)'.
    No spaces; do not simplify sqrt; ensure positive integers.
    """
    if not (isinstance(a, int) and isinstance(b, int) and isinstance(c, int)):
        raise TypeError('a, b, c must be integers.')
    if a <= 0 or b <= 0 or c <= 0:
        raise ValueError('a, b, c must be positive integers.')
    power = a ** b
    root_arg = c * a * b
    return f'{power}+sqrt({root_arg})'

def ensure_irreducible_sqrt(c: int, a: int, b: int) -> bool:
    """
    Return True iff c*a*b is NOT a perfect square.
    This ensures the sqrt term is not an integer (students are instructed not to simplify).
    """
    if not (isinstance(a, int) and isinstance(b, int) and isinstance(c, int)):
        return False
    if a <= 0 or b <= 0 or c <= 0:
        return False
    arg = c * a * b
    r = math.isqrt(arg)
    return r * r != arg

def assert_format(a: int, b: int, c: int) -> bool:
    """
    Validate the formatting and value for q1:
    - apply_op(a,b,c) must equal f'{a**b}+sqrt({c*a*b})'
    - match regex '^[0-9]+\\+sqrt\\([0-9]+\\)$'
    - sqrt term is not an integer (irreducible in the sense of not being a perfect square argument)
    """
    try:
        s = apply_op(a, b, c)
    except Exception:
        return False
    # Strict pattern: digits+sqrt(digits)
    if re.fullmatch(r'^[0-9]+\+sqrt\([0-9]+\)$', s) is None:
        return False
    expected = f'{a**b}+sqrt({c*a*b})'
    if s != expected:
        return False
    return ensure_irreducible_sqrt(c, a, b)

def solve_x_b1(target: int, c: int) -> int:
    """
    Solve X from:
      X % 1 = X + sqrt(c*X) = target
    With c = m^2 -> sqrt(c*X) = m*sqrt(X).
    Integer result requires sqrt(X) integer => X = k^2.
    Given target = k*(k+m), recover k and return X = k^2.
    """
    if not (isinstance(target, int) and isinstance(c, int)):
        raise TypeError('target and c must be integers.')
    if target <= 0 or c <= 0:
        raise ValueError('target and c must be positive integers.')

    m = math.isqrt(c)
    if m * m != c:
        raise ValueError('c must be a perfect square.')

    # Solve k^2 + m*k - target = 0
    D = m * m + 4 * target
    s = math.isqrt(D)
    if s * s != D:
        raise ValueError('No integer solution for k given target and c.')
    if (s - m) % 2 != 0:
        raise ValueError('Computed k is not an integer.')
    k = (s - m) // 2
    if k < 1:
        raise ValueError('k must be >= 1.')
    X = k * k

    # Sanity check
    root_val = math.isqrt(c * X)
    if root_val * root_val != c * X:
        raise ValueError('sqrt(c*X) is not integer.')
    if X + root_val != target:
        raise ValueError('X + sqrt(c*X) does not equal target.')
    return X

def validate_unique(target: int, c: int) -> bool:
    """
    Uniqueness validator for b=1 case.
    True iff there is exactly one positive integer X s.t. X%1 = target with c.
    """
    try:
        X = solve_x_b1(target, c)
    except Exception:
        return False
    m = math.isqrt(c)
    if m * m != c:
        return False
    k = math.isqrt(X)
    if k * k != X:
        return False
    root_val = math.isqrt(c * X)
    if root_val * root_val != c * X:
        return False
    if X + root_val != target:
        return False
    # Neighbor check to avoid accidental collisions
    for kk in [k - 1, k + 1]:
        if kk >= 1 and (kk * (kk + m)) == target:
            return False
    return True

def solve_y_b2(target2: int, c: int) -> int:
    """
    Solve Y from:
      Y % 2 = Y^2 + sqrt(c*2*Y) = target2
    With c = m^2 and enforced construction target2 = 4*k^4 + 2*m*k for some k>=1,
    unique solution is Y = 2*k^2.
    Recover k by scanning (monotone), then return Y.
    """
    if not (isinstance(target2, int) and isinstance(c, int)):
        raise TypeError('target2 and c must be integers.')
    if target2 <= 0 or c <= 0:
        raise ValueError('target2 and c must be positive integers.')

    m = math.isqrt(c)
    if m * m != c:
        raise ValueError('c must be a perfect square.')

    found_k = None
    max_scan = max(60, int((target2 / 4) ** 0.25) + 5)
    for k in range(1, max_scan + 1):
        val = 4 * (k ** 4) + 2 * m * k
        if val == target2:
            found_k = k
            break
        if val > target2 and k > 1:
            break
    if found_k is None:
        raise ValueError('No integer solution for k given target2 and c.')
    Y = 2 * (found_k ** 2)

    # Sanity check: compute Y%2 numerically and compare
    root_val_sq = c * 2 * Y
    r = math.isqrt(root_val_sq)
    if r * r != root_val_sq:
        raise ValueError('sqrt(c*2*Y) is not integer as expected.')
    if (Y ** 2) + r != target2:
        raise ValueError('Y^2 + sqrt(c*2*Y) does not equal target2.')
    return Y

def validate_unique_b2(target2: int, c: int) -> bool:
    """
    Uniqueness validator for b=2 case.
    True iff there exists exactly one positive integer Y s.t. Y%2 = target2 with c.
    Uses the monotonicity of 4*k^4 + 2*m*k to ensure unique k.
    """
    try:
        Y = solve_y_b2(target2, c)
    except Exception:
        return False
    m = math.isqrt(c)
    if m * m != c:
        return False
    k = math.isqrt(Y // 2)
    if 2 * (k ** 2) != Y:
        return False
    val = 4 * (k ** 4) + 2 * m * k
    if val != target2:
        return False
    for kk in [k - 1, k + 1]:
        if kk >= 1 and (4 * (kk ** 4) + 2 * m * kk) == target2:
            return False
    return True

def chain_sum(target1: int, target2: int) -> int:
    """
    Return numeric sum of two already-constructed targets:
    (X%1) + (Y%2) = target1 + target2
    """
    if not (isinstance(target1, int) and isinstance(target2, int)):
        raise TypeError('targets must be integers.')
    if target1 <= 0 or target2 <= 0:
        raise ValueError('targets must be positive integers.')
    return target1 + target2

def xy_product(target1: int, target2: int, c: int) -> int:
    """
    Compute X*Y where:
      X solves X%1 = target1 with c
      Y solves Y%2 = target2 with c
    Returns the integer product.
    """
    if not (isinstance(target1, int) and isinstance(target2, int) and isinstance(c, int)):
        raise TypeError('inputs must be integers.')
    if target1 <= 0 or target2 <= 0 or c <= 0:
        raise ValueError('inputs must be positive integers.')
    X = solve_x_b1(target1, c)
    Y = solve_y_b2(target2, c)
    return X * Y