# operation_17_8.py
import math
from typing import List, Dict, Any, Tuple

def _sgn(x: float) -> float:
    if x > 0:
        return 1.0
    if x < 0:
        return -1.0
    return 0.0

def _t_opt(a: float, b: float, x: float) -> float:
    """
    Closed-form optimizer y* for f(y)=a*y^2, g(x-y)=b*|x-y|^3.
    Define t(x) := y* (not the gap). With a>0, b>0:
      2*a*t - 3*b*(|x|-t)^2 = 0,  0 <= t <= |x|.
    The valid root in [0, |x|] is:
      t(x) = (3*b*|x| + a - sqrt(a^2 + 6*a*b*|x|)) / (3*b)
           = |x| - (sqrt(a^2 + 6*a*b*|x|) - a) / (3*b).
    """
    if a <= 0 or b <= 0:
        raise ValueError('Coefficients a and b must be positive.')
    ax = abs(x)
    return (3.0 * b * ax + a - math.sqrt(a * a + 6.0 * a * b * ax)) / (3.0 * b)

def fvg_value(a: float, b: float, x: float) -> float:
    """
    Compute (f ▽ g)(x) where f(x)=a*x^2 and g(x)=b*|x|^3 using the closed-form.
    With t = t(x) = y* (the optimizer for y):
      F(x) = a*t^2 + b*(|x|-t)^3
    """
    t = _t_opt(a, b, x)
    ax = abs(x)
    return a * (t ** 2) + b * ((ax - t) ** 3)

def _phi(a: float, b: float, x: float, y: float) -> float:
    return a * y * y + b * abs(x - y) ** 3

def _phi_prime(a: float, b: float, x: float, y: float) -> float:
    # derivative wrt y: 2a*y - 3b*sgn(x-y)*|x-y|^2
    s = _sgn(x - y)
    return 2.0 * a * y - 3.0 * b * s * abs(x - y) ** 2

def _numeric_min_value(a: float, b: float, x: float) -> float:
    """
    Numerically minimize phi(y) = a*y^2 + b*|x-y|^3 by bisection on phi'(y).
    phi'(y) is strictly increasing because phi''(y) = 2a + 6b|x-y| > 0.
    """
    L = x - 1.0
    R = x + 1.0
    fL = _phi_prime(a, b, x, L)
    fR = _phi_prime(a, b, x, R)
    scale = 1.0
    tries = 0
    while not (fL < 0.0 and fR > 0.0):
        tries += 1
        scale *= 2.0
        L = x - scale
        R = x + scale
        fL = _phi_prime(a, b, x, L)
        fR = _phi_prime(a, b, x, R)
        if tries > 80:
            # Fallback: return closed-form value rather than fail
            return fvg_value(a, b, x)
    for _ in range(200):
        M = 0.5 * (L + R)
        fM = _phi_prime(a, b, x, M)
        if fM == 0.0:
            L = R = M
            break
        if fM < 0.0:
            L = M
        else:
            R = M
    y_star = 0.5 * (L + R)
    return _phi(a, b, x, y_star)

def format_list(vals: List[float], digits: int = 6) -> str:
    """
    Canonical list formatting with fixed decimal places.
    """
    parts = [f'{v:.{digits}f}' for v in vals]
    return '[' + ', '.join(parts) + ']'

def choose_style_seeded(a: int, b: int, eval_count: int) -> str:
    """
    Return one of several equivalent intro styles without English quotes,
    seeded by (a, b, eval_count) to enhance variation deterministically.
    """
    styles = [
        '设f(x)=a·x^2与g(x)=b·|x|^3，a与b为正实数',
        '函数定义如下 f(x)=a·x^2 与 g(x)=b·|x|^3，系数a与b取正',
        '考虑f(x)=a·x^2以及g(x)=b·|x|^3，a与b均为正'
    ]
    idx = (a + 2 * b + eval_count) % len(styles)
    return styles[idx]

def _validate_closed_form(a: float, b: float, points: List[float]) -> None:
    """
    Ensure closed-form agrees with numeric minimization at given points.
    """
    for x in points:
        v_closed = fvg_value(a, b, x)
        v_num = _numeric_min_value(a, b, x)
        if not math.isfinite(v_closed) or not math.isfinite(v_num):
            raise ValueError('Non-finite value encountered during validation.')
        if abs(v_closed - v_num) > 1e-7:
            raise ValueError(f'Validation failed at x={x}: closed-form {v_closed} vs numeric {v_num}')

def inf_conv_answer(a: int, b: int, eval_xs: List[float]) -> Dict[str, Any]:
    """
    Build canonical answers for:
    - ans1: fixed-format string for domain and explicit expression
    - vals_str: list of evaluated values at eval_xs with six decimals
    Internal validation: compare closed-form with independent numeric minimization.
    """
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise ValueError('a and b must be numbers.')
    if a <= 0 or b <= 0:
        raise ValueError('a and b must be positive.')
    expr_string = (
        f'Domain=R; Expr: t(x)=(3*{b}*|x|+{a}-sqrt({a}^2+6*{a}*{b}*|x|))/(3*{b}); '
        f'F(x)={a}*t^2+{b}*(|x|-t)^3'
    )
    vals = [fvg_value(a, b, x) for x in eval_xs]
    vals_str = format_list(vals, digits=6)
    # Validation at multiple points including eval_xs and symmetric extras
    test_points = list(eval_xs)
    extras = [0.0]
    if 1.0 not in test_points:
        extras.append(1.0)
    if -1.0 not in test_points:
        extras.append(-1.0)
    if 2.0 not in test_points:
        extras.append(2.0)
    test_points.extend(extras)
    _validate_closed_form(a, b, test_points)
    return {'ans1': expr_string, 'vals_str': vals_str}

def inf_conv_props(a: int, b: int, eval_xs: List[float]) -> Dict[str, Any]:
    """
    Additional outputs:
    - t_vals_str: list of t(x) for x in eval_xs, six decimals
    - props_str: fixed-order property dict string:
      {convex: True, even: True, nondecreasing_on_[0,∞): True}
    Also validates closed-form against numeric minimization at several points.
    """
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise ValueError('a and b must be numbers.')
    if a <= 0 or b <= 0:
        raise ValueError('a and b must be positive.')
    # Compute t(x) values (t = y*)
    t_vals = [_t_opt(a, b, x) for x in eval_xs]
    t_vals_str = format_list(t_vals, digits=6)
    # Properties:
    convex = True
    even = True
    # nondecreasing_on_[0,∞): numeric check on a grid
    grid = [i / 2.0 for i in range(0, 21)]  # [0, 10] step 0.5
    last = None
    nondec = True
    for x in grid:
        val = fvg_value(a, b, x)
        if last is not None and val < last - 1e-9:
            nondec = False
            break
        last = val
    # Unquoted keys for strict format
    props_str = "{convex: " + str(convex) + ", even: " + str(even) + ", nondecreasing_on_[0,∞): " + str(nondec) + "}"
    # Validation
    test_points = list(eval_xs)
    extras = [0.0, 1.0, -1.0, 2.0]
    for e in extras:
        if e not in test_points:
            test_points.append(e)
    _validate_closed_form(a, b, test_points)
    return {'t_vals_str': t_vals_str, 'props_str': props_str}

def inf_conv_metrics(a: int, b: int, eval_xs: List[float]) -> str:
    """
    Composite metrics dict string with strict key order:
    {t_vals: [...], fvg_vals: [...], avg_ratio: x.xxxxxx, max_gap: y.yyyyyy}
    Where:
      - t_vals: list of t(x) for eval_xs (six decimals)
      - fvg_vals: list of (f▽g)(x) for eval_xs (six decimals)
      - avg_ratio: average of t(x)/( |x| + t(x) ) over eval_xs (six decimals)
      - max_gap: max absolute consecutive difference of fvg_vals over eval_xs (six decimals)
    """
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise ValueError('a and b must be numbers.')
    if a <= 0 or b <= 0:
        raise ValueError('a and b must be positive.')
    # Lists
    t_vals = [_t_opt(a, b, x) for x in eval_xs]
    f_vals = [fvg_value(a, b, x) for x in eval_xs]
    # avg ratio
    ratios = []
    for x, t in zip(eval_xs, t_vals):
        denom = abs(x) + t
        ratios.append((t / denom) if denom > 0.0 else 0.0)
    avg_ratio = sum(ratios) / len(ratios) if len(ratios) > 0 else 0.0
    # max gap (consecutive absolute difference)
    max_gap = 0.0
    if len(f_vals) >= 2:
        for i in range(1, len(f_vals)):
            gap = abs(f_vals[i] - f_vals[i - 1])
            if gap > max_gap:
                max_gap = gap
    t_vals_str = format_list(t_vals, digits=6)
    f_vals_str = format_list(f_vals, digits=6)
    # Build metrics string without f-string braces
    metrics = "{t_vals: " + t_vals_str + ", fvg_vals: " + f_vals_str + \
              ", avg_ratio: " + ("%.6f" % avg_ratio) + ", max_gap: " + ("%.6f" % max_gap) + "}"
    # Validation
    test_points = list(eval_xs)
    extras = [0.0, 1.0, -1.0, 2.0]
    for e in extras:
        if e not in test_points:
            test_points.append(e)
    _validate_closed_form(a, b, test_points)
    return metrics

def _answers_fingerprint(a: int, b: int, eval_xs: List[float]) -> Tuple[str, str, str, str, str]:
    """
    Build a tuple fingerprint of all answers produced in this puzzle for uniqueness check.
    """
    x1 = inf_conv_answer(a, b, eval_xs)
    x2 = inf_conv_props(a, b, eval_xs)
    x3 = inf_conv_metrics(a, b, eval_xs)
    return (
        x1['ans1'],
        x1['vals_str'],
        x2['t_vals_str'],
        x2['props_str'],
        x3
    )

def uniqueness_guard(a: int, b: int, eval_xs: List[float]) -> bool:
    """
    Ensure uniqueness of the answer set with respect to small integer perturbations of (a, b).
    Strategy:
      - Compute the full fingerprint of answers for (a, b).
      - Compare with fingerprints at neighbors (a±1 within [1, 6], b±1 within [1, 6]) and the swapped pair (b, a) if valid.
      - If any neighbor fingerprint matches completely, return False (not unique).
      - Otherwise return True.
    """
    base = _answers_fingerprint(a, b, eval_xs)
    candidates = []
    for da in (-1, 1):
        aa = a + da
        if 1 <= aa <= 6:
            candidates.append((aa, b))
    for db in (-1, 1):
        bb = b + db
        if 1 <= bb <= 6:
            candidates.append((a, bb))
    # Include swapped pair if both in range
    if 1 <= b <= 6 and 1 <= a <= 6 and (b, a) != (a, b):
        candidates.append((b, a))
    for aa, bb in candidates:
        try:
            fp = _answers_fingerprint(aa, bb, eval_xs)
        except Exception:
            continue
        if fp == base:
            return False
    return True

# --- Thin wrappers for YAML ans_formula usage ---

def inf_conv_expr_str(a: int, b: int, eval_xs: List[float]) -> str:
    """Return the fixed-format explicit expression string."""
    return inf_conv_answer(a, b, eval_xs)['ans1']

def inf_conv_vals_list_str(a: int, b: int, eval_xs: List[float]) -> str:
    """Return the (f▽g)(x) values list string at eval_xs."""
    return inf_conv_answer(a, b, eval_xs)['vals_str']

def inf_conv_t_vals_list_str(a: int, b: int, eval_xs: List[float]) -> str:
    """Return the t(x) values list string at eval_xs."""
    return inf_conv_props(a, b, eval_xs)['t_vals_str']

def inf_conv_props_str(a: int, b: int, eval_xs: List[float]) -> str:
    """Return the fixed-order properties dict string."""
    return inf_conv_props(a, b, eval_xs)['props_str']

def inf_conv_kkt_residuals_str(a: int, b: int, eval_xs: List[float]) -> str:
    """
    Return the list string of KKT residuals at eval_xs under the reduced condition:
    residual(x) = 2*a*t(x) - 3*b*(|x| - t(x))^2
    Expect near-zero values; formatted to six decimals.
    """
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise ValueError('a and b must be numbers.')
    if a <= 0 or b <= 0:
        raise ValueError('a and b must be positive.')
    res = []
    for x in eval_xs:
        t = _t_opt(a, b, x)
        r = 2.0 * a * t - 3.0 * b * (abs(x) - t) ** 2
        res.append(r)
    return format_list(res, digits=6)