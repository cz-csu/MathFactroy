# operation_13_9.py

import random
import math
from typing import List, Tuple, Dict, Any

def _int_sqrt(n: int) -> int:
    """Integer square root if perfect square, else -1."""
    if n < 0:
        return -1
    r = int(math.isqrt(n))
    return r if r * r == n else -1

def _pythagorean_points(max_coord: int = 24, min_r: int = 4, max_r: int = 50) -> List[Tuple[int, int, int]]:
    """
    Generate integer coordinate pairs (x, y) whose norm sqrt(x^2 + y^2) is an integer radius r,
    bounded by radius range [min_r, max_r]. Returns list of (x, y, r).
    """
    triples = []
    for x in range(-max_coord, max_coord + 1):
        for y in range(-max_coord, max_coord + 1):
            if x == 0 and y == 0:
                continue
            s2 = x * x + y * y
            r = _int_sqrt(s2)
            if r != -1 and min_r <= r <= max_r:
                triples.append((x, y, r))
    random.shuffle(triples)
    return triples

def _reduce_vector(x: int, y: int, max_abs: int = 40) -> Tuple[int, int]:
    """
    Reduce vector components to keep magnitude reasonable by dividing by gcd if exceeding bounds.
    """
    ax, ay = abs(x), abs(y)
    if ax <= max_abs and ay <= max_abs:
        return x, y
    g = math.gcd(ax, ay)
    if g == 0:
        return x, y
    rx, ry = x // g, y // g
    if abs(rx) > max_abs or abs(ry) > max_abs:
        rx = 1 if rx > 0 else (-1 if rx < 0 else 0)
        ry = 1 if ry > 0 else (-1 if ry < 0 else 0)
    return rx, ry

def _round_clean(v: float, nd: int = 4):
    """
    Round to nd decimals, collapse tiny values to 0, convert to int if becomes an integer.
    - Four rounds to nd decimals
    - Values with abs < 10^-nd set to 0
    - -0 handled as 0
    - If the rounded value is an integer, return int; else return float
    """
    try:
        x = float(v)
    except Exception:
        return v
    x = round(x, nd)
    if abs(x) < 10 ** (-nd):
        x = 0.0
    # Remove negative zero and cast to int when possible
    if x == 0.0:
        return 0
    if float(int(x)) == x:
        return int(x)
    return x

def generate_instance() -> Dict[str, Any]:
    """
    Construct an instance for |(a + t d) - c| = r with two modes:
      - tangent: a on circle and d ⟂ (a - c) -> unique real root (double root)
      - secant:  a on circle and d not ⟂ (a - c) -> two distinct real roots
    Also:
      - Randomize center c.
      - Randomize parameter name among ['t', 's'] (reserve 'u' for affine transform).
      - Generate affine transform coefficients m, b for u = m * param + b.
      - Generate a weight vector (w1, w2) for a linear functional E = w1 * x + w2 * y.
    Returns dict with a1,a2,d1,d2,r,c1,c2,param,mode,m,b,w1,w2.
    """
    triples = _pythagorean_points(max_coord=24, min_r=4, max_r=50)
    if not triples:
        px, py, r = 3, 4, 5
    else:
        px, py, r = random.choice(triples)

    # Random center
    c1 = random.randint(-8, 8)
    c2 = random.randint(-8, 8)

    # Point p on circle centered at c: p = c + v, with |v| = r
    p1, p2 = c1 + px, c2 + py

    # Base data
    a1, a2 = int(p1), int(p2)
    vx, vy = a1 - c1, a2 - c2  # radius vector from center to point on circle

    # Choose mode
    mode = random.choice(['tangent', 'secant'])

    if mode == 'tangent':
        # Perpendicular direction: rotate by 90 degrees -> unique root
        d1_raw, d2_raw = -vy, vx
    else:
        # Secant: take a combination of perpendicular and radial direction to avoid perpendicularity
        # Perp component
        px1, py1 = -vy, vx
        # Add a small radial component scaled by k != 0
        k = random.choice([-3, -2, -1, 1, 2, 3])
        d1_raw, d2_raw = px1 + k * vx, py1 + k * vy
        # Rarely, if perpendicular accidentally persists, fallback tweak
        if vx * d1_raw + vy * d2_raw == 0:
            d1_raw += k
            d2_raw -= k

    d1, d2 = _reduce_vector(int(d1_raw), int(d2_raw), max_abs=40)
    if d1 == 0 and d2 == 0:
        d1, d2 = 1, 0

    # Reserve 'u' for affine transform variable; parameter name chosen from ['t', 's']
    param = random.choice(['t', 's'])

    # Affine transform u = m * param + b
    m = random.choice([2, 3, 4, 5, 6, 7])
    b = random.randint(-5, 5)

    # Weight vector for linear functional on intersection coordinates
    w1 = random.choice([-3, -2, -1, 1, 2, 3, 4])
    w2 = random.choice([-3, -2, -1, 1, 2, 3, 4])

    return {
        'a1': int(a1),
        'a2': int(a2),
        'd1': int(d1),
        'd2': int(d2),
        'r': int(r),
        'c1': int(c1),
        'c2': int(c2),
        'param': param,
        'mode': mode,
        'm': int(m),
        'b': int(b),
        'w1': int(w1),
        'w2': int(w2)
    }

def sort_and_pad(vals: List[Any]) -> List[List[Any]]:
    """
    Sort numerics ascending and return [[t1, t2]].
    If only one value, duplicate it. If more than two, take the smallest two.
    Apply rounding and -0 cleanup and cast integers to int.
    """
    cleaned: List[Any] = []
    for v in vals:
        try:
            cleaned.append(_round_clean(float(v)))
        except Exception:
            cleaned.append(v)
    cleaned.sort()
    if len(cleaned) == 0:
        return [[None, None]]
    if len(cleaned) == 1:
        return [[cleaned[0], cleaned[0]]]
    return [[cleaned[0], cleaned[1]]]

def sort_and_pad_solutions(models: List[Any], symbol: Any, get_value_func) -> List[List[Any]]:
    """
    Extract parameter values from solution models via provided get_value function,
    then sort and pad as [[t1, t2]] with rounding and cleanup.
    """
    vals = []
    for m in models:
        vals.append(get_value_func(m, symbol))
    return sort_and_pad(vals)

def compute_discriminant(a1: int, a2: int, d1: int, d2: int, r: int, c1: int = 0, c2: int = 0) -> int:
    """
    Discriminant Δ of quadratic in parameter for |(a + t d) - c| = r:
    Let A = d·d, B = 2 (a - c)·d, C = (a - c)·(a - c) - r^2
    Δ = B^2 - 4 A C
    """
    ax = a1 - c1
    ay = a2 - c2
    dd = d1 * d1 + d2 * d2
    ad = ax * d1 + ay * d2
    c = ax * ax + ay * ay - r * r
    delta = (2 * ad) * (2 * ad) - 4 * dd * c
    return int(delta)

def compute_root_sum_product(a1: int, a2: int, d1: int, d2: int, r: int, c1: int = 0, c2: int = 0) -> List[Any]:
    """
    Sum and product of roots for A t^2 + B t + C = 0 with:
    A = d·d, B = 2 (a - c)·d, C = (a - c)·(a - c) - r^2
    sum = -B/A, product = C/A
    """
    ax = a1 - c1
    ay = a2 - c2
    dd = d1 * d1 + d2 * d2
    ad = ax * d1 + ay * d2
    c = ax * ax + ay * ay - r * r
    if dd == 0:
        return [float('nan'), float('nan')]
    s = - (2.0 * ad) / float(dd)
    p = float(c) / float(dd)
    return [_round_clean(s), _round_clean(p)]

def classify_case(models: List[Any], symbol: Any, get_value_func) -> str:
    """
    Classify as 'tangent' if exactly one solution (double root), else 'secant' if two.
    """
    if len(models) == 1:
        return 'tangent'
    return 'secant'

def _min_t_from_models(models: List[Any], symbol: Any, get_value_func):
    """
    Select the smaller parameter value among models; if only one exists, return it.
    """
    if not models:
        return float('nan')
    vals = [float(get_value_func(m, symbol)) for m in models]
    v = sorted(vals)[0]
    return _round_clean(v)

def compute_u_from_models(models: List[Any], symbol: Any, get_value_func, m: int, b: int):
    """
    Affine transform u = m * t + b using the smaller solution t if two exist.
    """
    tval = _min_t_from_models(models, symbol, get_value_func)
    # tval could be int or float already
    return _round_clean(m * float(tval) + b)

def compute_point_from_models(models: List[Any], symbol: Any, get_value_func,
                              a1: int, a2: int, d1: int, d2: int) -> List[Any]:
    """
    Intersection point coordinates (x, y) = a + t d using the smaller solution t if two exist.
    """
    tval = _min_t_from_models(models, symbol, get_value_func)
    x = _round_clean(a1 + d1 * float(tval))
    y = _round_clean(a2 + d2 * float(tval))
    return [x, y]

def compute_energy_value(models: List[Any], symbol: Any, get_value_func,
                         a1: int, a2: int, d1: int, d2: int, w1: int, w2: int):
    """
    Weighted linear functional E = w1 * x + w2 * y at the intersection point (x, y)
    computed with the smaller solution t if two exist.
    """
    pt = compute_point_from_models(models, symbol, get_value_func, a1, a2, d1, d2)
    return _round_clean(w1 * float(pt[0]) + w2 * float(pt[1]))