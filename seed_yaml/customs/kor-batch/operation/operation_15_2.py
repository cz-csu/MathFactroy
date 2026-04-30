# operation_15_6.py
import math
from typing import Dict, Any


def _sqrt_guard(x: float) -> float:
    """Return sqrt(x) with small-negative tolerance for numerical noise."""
    if x < 0 and x > -1e-12:
        x = 0.0
    if x < 0:
        raise ValueError("Negative radicand encountered for sqrt")
    return math.sqrt(x)


def _cuberoot(x: float) -> float:
    """Real cube root supporting negative values."""
    if x == 0:
        return 0.0
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def _round_to(x: float, digits: int) -> float:
    """Round to fixed digits using format to avoid binary float quirks."""
    return float(f"{x:.{digits}f}")


def _preprocess_for_f(s: float, C: float, branch_rule: int) -> float:
    """
    Branch preprocess for f:
      - branch_rule == 1: if s >= 0 then s += C else unchanged
      - else: unchanged
    """
    if branch_rule == 1:
        return s + C if s >= 0 else s
    return s


def _preprocess_for_g(t: float, D: float, branch_rule: int) -> float:
    """
    Branch preprocess for g:
      - branch_rule == 2: if t >= 0 then t += D else unchanged
      - else: unchanged
    """
    if branch_rule == 2:
        return t + D if t >= 0 else t
    return t


def f_eval(A: float, B: float, s: float, root_type: int) -> float:
    """
    Compute f(s) according to root_type:
      0: f(s) = sqrt(A + B*s^2)
      1: f(s) = sqrt(A + B*abs(s))
      2: f(s) = cbrt(A + B*s)
    Assumes A >= 0 and B >= 1 for sqrt-forms to ensure nonnegative radicand.
    """
    if root_type == 0:
        rad = A + B * (s ** 2)
        return _sqrt_guard(rad)
    elif root_type == 1:
        rad = A + B * abs(s)
        return _sqrt_guard(rad)
    elif root_type == 2:
        rad = A + B * s
        return _cuberoot(rad)
    else:
        raise ValueError("Invalid root_type")


def g_eval(P: float, Q: float, t: float, g_pattern: int) -> float:
    """
    Compute g(t) according to g_pattern:
      0: g(t) = t^3 - P*t + Q
      1: g(t) = t^3 + P*t + Q
      2: g(t) = t^3 - P*t - Q
    """
    if g_pattern == 0:
        return (t ** 3) - P * t + Q
    elif g_pattern == 1:
        return (t ** 3) + P * t + Q
    elif g_pattern == 2:
        return (t ** 3) - P * t - Q
    else:
        raise ValueError("Invalid g_pattern")


def _compose_fg(
    A: float, B: float, P: float, Q: float,
    x: float, root_type: int, g_pattern: int,
    C: float, D: float, branch_rule: int
) -> float:
    """
    Compute f(g(x)) respecting branch_rule preprocess on both sides where applicable.
    """
    x_for_g = _preprocess_for_g(x, D, branch_rule)
    gx = g_eval(P, Q, x_for_g, g_pattern)
    gx_for_f = _preprocess_for_f(gx, C, branch_rule)
    return f_eval(A, B, gx_for_f, root_type)


def _compose_gf(
    A: float, B: float, P: float, Q: float,
    x: float, root_type: int, g_pattern: int,
    C: float, D: float, branch_rule: int
) -> float:
    """
    Compute g(f(x)) respecting branch_rule preprocess on both sides where applicable.
    """
    x_for_f = _preprocess_for_f(x, C, branch_rule)
    fx = f_eval(A, B, x_for_f, root_type)
    fx_for_g = _preprocess_for_g(fx, D, branch_rule)
    return g_eval(P, Q, fx_for_g, g_pattern)


def get_results(
    A: float,
    B: float,
    P: float,
    Q: float,
    x1: float,
    x2: float,
    root_type: int,
    g_pattern: int,
    comp_type: int,
    display_precision: int,
    C: float,
    D: float,
    branch_rule: int,
) -> Dict[str, Any]:
    """
    Compute two values based on comp_type and compare them.
    Return dict with keys: 'fgx1', 'gfx2', 'cmp', where:
      cmp = 1  if fgx1 > gfx2
      cmp = 0  if fgx1 == gfx2
      cmp = -1 if fgx1 < gfx2

    - comp_type = 0: v1 = f(g(x1)), v2 = g(f(x2))
    - comp_type = 1: v1 = f(f(x1)), v2 = g(g(x2))
    - comp_type = 2: v1 = f(g(f(x2))), v2 = g(f(g(x1)))

    Branch preprocess:
      - branch_rule == 1: each time before evaluating f, if input >= 0 then add C.
      - branch_rule == 2: each time before evaluating g, if input >= 0 then add D.
      - else: none.

    Comparison is performed on rounded values with 'display_precision' digits.
    """
    if comp_type == 0:
        v1 = _compose_fg(A, B, P, Q, x1, root_type, g_pattern, C, D, branch_rule)
        v2 = _compose_gf(A, B, P, Q, x2, root_type, g_pattern, C, D, branch_rule)
    elif comp_type == 1:
        x1_for_f1 = _preprocess_for_f(x1, C, branch_rule)
        f1 = f_eval(A, B, x1_for_f1, root_type)
        f1_for_f2 = _preprocess_for_f(f1, C, branch_rule)
        v1 = f_eval(A, B, f1_for_f2, root_type)

        x2_for_g1 = _preprocess_for_g(x2, D, branch_rule)
        g1 = g_eval(P, Q, x2_for_g1, g_pattern)
        g1_for_g2 = _preprocess_for_g(g1, D, branch_rule)
        v2 = g_eval(P, Q, g1_for_g2, g_pattern)
    elif comp_type == 2:
        x2_for_f = _preprocess_for_f(x2, C, branch_rule)
        fx2 = f_eval(A, B, x2_for_f, root_type)
        fx2_for_g = _preprocess_for_g(fx2, D, branch_rule)
        gfx2_inner = g_eval(P, Q, fx2_for_g, g_pattern)
        gfx2_for_f = _preprocess_for_f(gfx2_inner, C, branch_rule)
        v1 = f_eval(A, B, gfx2_for_f, root_type)

        x1_for_g = _preprocess_for_g(x1, D, branch_rule)
        gx1 = g_eval(P, Q, x1_for_g, g_pattern)
        gx1_for_f = _preprocess_for_f(gx1, C, branch_rule)
        fgx1_inner = f_eval(A, B, gx1_for_f, root_type)
        fgx1_for_g = _preprocess_for_g(fgx1_inner, D, branch_rule)
        v2 = g_eval(P, Q, fgx1_for_g, g_pattern)
    else:
        raise ValueError("Invalid comp_type")

    a = _round_to(v1, display_precision)
    b = _round_to(v2, display_precision)
    if a > b:
        c = 1
    elif a < b:
        c = -1
    else:
        c = 0

    return {'fgx1': a, 'gfx2': b, 'cmp': c}


def ensure_unique(
    A: float,
    B: float,
    P: float,
    Q: float,
    x1: float,
    x2: float,
    root_type: int,
    g_pattern: int,
    comp_type: int,
    display_precision: int,
    C: float,
    D: float,
    branch_rule: int,
) -> bool:
    """
    Uniqueness check under rounding:
      - Recompute results with higher precision (display_precision + 3).
      - If the rounded comparison yields cmp = 0, require high-precision values to be equal.
      - If rounded comparison yields cmp = 1 or -1, require the high-precision comparison to be consistent.
      - Any numerical error (e.g., sqrt of negative) fails.

    Works in constant time and is robust against rounding artifacts.
    """
    try:
        ans = get_results(
            A, B, P, Q, x1, x2, root_type, g_pattern,
            comp_type, display_precision, C, D, branch_rule
        )
        cmp_low = ans.get('cmp', None)
        if cmp_low not in (-1, 0, 1):
            return False

        # recompute with higher precision
        hp = display_precision + 3
        if hp < display_precision:
            hp = display_precision + 3

        if comp_type == 0:
            v1 = _compose_fg(A, B, P, Q, x1, root_type, g_pattern, C, D, branch_rule)
            v2 = _compose_gf(A, B, P, Q, x2, root_type, g_pattern, C, D, branch_rule)
        elif comp_type == 1:
            x1_for_f1 = _preprocess_for_f(x1, C, branch_rule)
            f1 = f_eval(A, B, x1_for_f1, root_type)
            f1_for_f2 = _preprocess_for_f(f1, C, branch_rule)
            v1 = f_eval(A, B, f1_for_f2, root_type)

            x2_for_g1 = _preprocess_for_g(x2, D, branch_rule)
            g1 = g_eval(P, Q, x2_for_g1, g_pattern)
            g1_for_g2 = _preprocess_for_g(g1, D, branch_rule)
            v2 = g_eval(P, Q, g1_for_g2, g_pattern)
        elif comp_type == 2:
            x2_for_f = _preprocess_for_f(x2, C, branch_rule)
            fx2 = f_eval(A, B, x2_for_f, root_type)
            fx2_for_g = _preprocess_for_g(fx2, D, branch_rule)
            gfx2_inner = g_eval(P, Q, fx2_for_g, g_pattern)
            gfx2_for_f = _preprocess_for_f(gfx2_inner, C, branch_rule)
            v1 = f_eval(A, B, gfx2_for_f, root_type)

            x1_for_g = _preprocess_for_g(x1, D, branch_rule)
            gx1 = g_eval(P, Q, x1_for_g, g_pattern)
            gx1_for_f = _preprocess_for_f(gx1, C, branch_rule)
            fgx1_inner = f_eval(A, B, gx1_for_f, root_type)
            fgx1_for_g = _preprocess_for_g(fgx1_inner, D, branch_rule)
            v2 = g_eval(P, Q, fgx1_for_g, g_pattern)
        else:
            return False

        a_hp = _round_to(v1, hp)
        b_hp = _round_to(v2, hp)

        if cmp_low == 0:
            return a_hp == b_hp
        elif cmp_low == 1:
            return a_hp > b_hp
        elif cmp_low == -1:
            return a_hp < b_hp
        else:
            return False

    except Exception:
        return False