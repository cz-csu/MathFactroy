# operation_19_0.py
import math
from typing import Union

def _format_num(x: float) -> str:
    """Format number to int string if integral within tolerance, else plain string."""
    if isinstance(x, (int,)):
        return str(x)
    xr = round(x)
    if abs(x - xr) < 1e-12:
        return str(int(xr))
    s = f"{x:.12g}"
    return s

def _to_int_if_close(x: float) -> Union[int, float]:
    xr = round(x)
    if abs(x - xr) < 1e-12:
        return int(xr)
    return x

def _nth_root_real(t: float, n: int) -> float:
    """Principal real n-th root for odd n; for even n, caller ensures t >= 0."""
    if n % 2 == 1:
        # odd root keeps sign
        return math.copysign(abs(t) ** (1.0 / n), t)
    # even root, assume t >= 0
    return (t if t >= 0 else float('nan')) ** (1.0 / n)

def star_value(a: Union[int, float], b: Union[int, float], k: Union[int, float], p: int) -> Union[int, float]:
    """
    Generalized operation a★b = ∫_a^b k x^p dx.
    With k = (p+1)*m, this equals m * (b^(p+1) - a^(p+1)), an integer for integer inputs.
    """
    n = p + 1
    m = k / n
    val = m * (b ** n - a ** n)
    return _to_int_if_close(val)

def solve_for_a(b: Union[int, float], val: Union[int, float], k: Union[int, float], p: int) -> str:
    """
    Solve for real a from a★b = val, where a★b = ∫_a^b k x^p dx = m (b^(p+1) - a^(p+1)), m = k/(p+1).
    Returns a fixed-format string:
      - '0' if unique zero solution,
      - 'posorneg' (e.g., '3or-3') if two real symmetric solutions exist (even power),
      - single value string if unique real root exists (odd power),
      - empty string if no real solution (prevented by generation).
    """
    n = p + 1
    m = k / n
    rhs = b ** n - (val / m)
    if abs(rhs) < 1e-12:
        rhs = 0.0
    if n % 2 == 1:
        # odd power: unique real root, sign preserved
        root = _nth_root_real(rhs, n)
        return _format_num(root)
    # even power
    if rhs < -1e-12:
        return ''
    if abs(rhs) < 1e-12:
        return '0'
    root = (rhs) ** (1.0 / n)
    pos = _format_num(root)
    neg = _format_num(-root)
    return f'{pos}or{neg}'

def count_real_solutions(b: Union[int, float], val: Union[int, float], k: Union[int, float], p: int) -> int:
    """
    Count real solutions for a★b = val under the generalized operation.
    For n = p+1:
      - if n is odd: always 1 real solution
      - if n is even: 0 if rhs<0, 1 if rhs==0, 2 if rhs>0
    """
    n = p + 1
    m = k / n
    rhs = b ** n - (val / m)
    if abs(rhs) < 1e-12:
        rhs = 0.0
    if n % 2 == 1:
        return 1
    if rhs < 0:
        return 0
    if rhs == 0:
        return 1
    return 2

def chain_sum(a: Union[int, float], b: Union[int, float], c: Union[int, float], d: Union[int, float],
              k: Union[int, float], p: int) -> Union[int, float]:
    """
    Additivity of the integral:
    a★d = a★b + b★c + c★d for any real a<b<c<d.
    """
    total = star_value(a, b, k, p) + star_value(b, c, k, p) + star_value(c, d, k, p)
    return _to_int_if_close(total)

def infer_p_from_ratio(s2: Union[int, float], s1: Union[int, float]) -> int:
    """
    Infer p from the scaling ratio: for r>0, 0★(2r) / 0★r = 2^(p+1).
    Returns p if the ratio matches a power of two with tolerance; otherwise -1.
    """
    if s1 == 0:
        return -1
    ratio = float(s2) / float(s1)
    if ratio <= 0:
        return -1
    k = round(math.log(ratio, 2.0))
    if abs(ratio - (2.0 ** k)) > 1e-9:
        return -1
    p = int(k - 1)
    return p

def verify_unique_p(s1: Union[int, float], s2: Union[int, float], p: int) -> bool:
    """
    Verify that the inferred p from s2/s1 equals provided p and is uniquely determined in {1,2,3,4}.
    """
    inferred = infer_p_from_ratio(s2, s1)
    if inferred != p:
        return False
    # uniqueness within allowed p in [1,4]
    if inferred not in (1, 2, 3, 4):
        return False
    return True

def infer_mscale(a: Union[int, float], b: Union[int, float], s: Union[int, float], p: int) -> int:
    """
    Infer m from a single observation s = a★b = m * (b^(p+1) - a^(p+1)).
    Return integer mscale if close to integer, else nearest integer.
    """
    n = p + 1
    denom = (b ** n - a ** n)
    if abs(denom) < 1e-12:
        return 0
    m = s / denom
    x = round(m)
    if abs(m - x) < 1e-9:
        return int(x)
    return int(x)