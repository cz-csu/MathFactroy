# operation_19_5.py
from fractions import Fraction
import math
import random
import re

# ----- Basic fraction helpers -----

def simplify_fraction(x):
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x, 1)
    if isinstance(x, float):
        return Fraction(x).limit_denominator()
    # strings or other types
    return Fraction(x)

def format_fraction_str(x):
    """
    Convert a number or fraction to a canonical string (e.g., 2, -3/5).
    """
    f = simplify_fraction(x)
    return str(f)

def _is_perfect_square_int(n):
    if n < 0:
        return (False, None)
    r = int(math.isqrt(n))
    return (r*r == n, r if r*r == n else None)

def rational_sqrt(frac):
    f = simplify_fraction(frac)
    num = f.numerator
    den = f.denominator
    ok_num, r_num = _is_perfect_square_int(abs(num))
    ok_den, r_den = _is_perfect_square_int(den)
    if not (ok_num and ok_den):
        return None
    if num < 0:
        return None
    return Fraction(r_num, r_den)

# ----- Energy functions -----

def energy_exact(a, b, k):
    # legacy function (no bias term), kept for compatibility
    kf = simplify_fraction(k)
    return kf * (b*b - a*a)

def energy_biased(a, b, k, m):
    kf = simplify_fraction(k)
    mf = simplify_fraction(m)
    return kf * (b*b - a*a) + mf * (b - a)

def check_identity_offset(k, t, s):
    # legacy identity check without bias, kept for compatibility
    kf = simplify_fraction(k)
    lhs = energy_exact(t, t + s, kf)
    rhs = kf * ((t + s)*(t + s) - t*t)
    return lhs == rhs

def check_identity_offset_biased(k, m, t, s):
    kf = simplify_fraction(k)
    mf = simplify_fraction(m)
    lhs = energy_biased(t, t + s, kf, mf)
    rhs = kf * (s*s + 2*t*s) + mf * s
    return lhs == rhs

def is_positive(x):
    xf = simplify_fraction(x)
    return xf > 0

# ----- Random generators -----

def _rand_choice(seq):
    return seq[random.randint(0, len(seq)-1)]

def generate_k(den_choices=None, max_num=30):
    if den_choices is None:
        den_choices = [1, 2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 16, 18, 20, 24, 25, 30]
    d = _rand_choice(den_choices)
    n = random.randint(1, max_num)
    return Fraction(n, d)

def generate_m(min_m=-12, max_m=12):
    # allow zero for variety, but keep range bounded
    return random.randint(min_m, max_m)

def rand_root_fraction(max_num=20, den_choices=None, allow_zero=True):
    if den_choices is None:
        den_choices = [1, 2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 16, 20]
    d = _rand_choice(den_choices)
    n = random.randint(0 if allow_zero else 1, max_num)
    return Fraction(n, d)

def generate_segments_non_degenerate(
    min_a=-9, max_a=9, min_span=2, max_span=10, tries=100
):
    """
    Return (a1, b1, c1, d1) with b1 > a1, d1 > c1 and determinant
    (b1^2 - a1^2)*(d1 - c1) - (d1^2 - c1^2)*(b1 - a1) != 0
    to guarantee unique (k, m).
    """
    for _ in range(tries):
        a1 = random.randint(min_a, max_a)
        b1 = a1 + random.randint(min_span, max_span)
        c1 = random.randint(min_a, max_a)
        d1 = c1 + random.randint(min_span, max_span)
        A1 = b1*b1 - a1*a1
        B1 = b1 - a1
        A2 = d1*d1 - c1*c1
        B2 = d1 - c1
        det = A1*B2 - A2*B1
        if det != 0:
            return (a1, b1, c1, d1)
    # Fallback if rare degenerate case persists
    a1, b1, c1, d1 = -5, 3, -2, 9
    return (a1, b1, c1, d1)

# ----- Target constructors for biased energy -----

def make_target_for_a(k, b, root_a):
    # legacy (no bias), kept for compatibility
    kf = simplify_fraction(k)
    r = simplify_fraction(root_a)
    return kf * (b*b - r*r)

def make_target_for_b(k, a, root_b):
    # legacy (no bias), kept for compatibility
    kf = simplify_fraction(k)
    r = simplify_fraction(root_b)
    return kf * (r*r - a*a)

def make_target_for_a_biased(k, m, b, root_a):
    kf = simplify_fraction(k)
    mf = simplify_fraction(m)
    r = simplify_fraction(root_a)
    # ensure a = r is a root: T = E(r, b; k, m)
    return energy_biased(r, b, kf, mf)

def make_target_for_b_biased(k, m, a, root_b):
    kf = simplify_fraction(k)
    mf = simplify_fraction(m)
    r = simplify_fraction(root_b)
    # ensure b = r is a root: T = E(a, r; k, m)
    return energy_biased(a, r, kf, mf)

def choose_solve_mode():
    return _rand_choice(['a', 'b'])

def mode_to_text(mode):
    return '解 a' if mode == 'a' else '解 b'

def make_target_general(k, mode, b_fixed, a_fixed, root_a, root_b):
    # legacy (no bias), kept for compatibility
    if mode == 'a':
        return make_target_for_a(k, b_fixed, root_a)
    return make_target_for_b(k, a_fixed, root_b)

def make_target_general_biased(k, m, mode, b_fixed, a_fixed, root_a, root_b):
    if mode == 'a':
        return make_target_for_a_biased(k, m, b_fixed, root_a)
    return make_target_for_b_biased(k, m, a_fixed, root_b)

# ----- Solvers (biased) -----

def solve_a_for_E_equals(k, b, target):
    # legacy (no bias), kept for compatibility
    kf = simplify_fraction(k)
    tf = simplify_fraction(target)
    if kf == 0:
        return []
    rhs = Fraction(b*b, 1) - (tf / kf)
    if rhs < 0:
        return []
    if rhs == 0:
        return [Fraction(0, 1)]
    r = rational_sqrt(rhs)
    if r is None:
        return []
    sols = [-r, r]
    sols.sort()
    return sols

def solve_b_for_E_equals(k, a, target):
    # legacy (no bias), kept for compatibility
    kf = simplify_fraction(k)
    tf = simplify_fraction(target)
    if kf == 0:
        return []
    rhs = Fraction(a*a, 1) + (tf / kf)
    if rhs < 0:
        return []
    if rhs == 0:
        return [Fraction(0, 1)]
    r = rational_sqrt(rhs)
    if r is None:
        return []
    sols = [-r, r]
    sols.sort()
    return sols

def solve_a_for_E_equals_biased(k, m, b, target):
    kf = simplify_fraction(k)
    mf = simplify_fraction(m)
    tf = simplify_fraction(target)
    # equation in a: k*a^2 + m*a - C = 0, where C = k*b^2 + m*b - T
    C = kf * b*b + mf * b - tf
    # discriminant Δ = m^2 + 4*k*C
    D = mf*mf + 4*kf*C
    sqrtD = rational_sqrt(D)
    if sqrtD is None or kf == 0:
        return []
    a1 = (-mf + sqrtD) / (2*kf)
    a2 = (-mf - sqrtD) / (2*kf)
    sols = [simplify_fraction(a1), simplify_fraction(a2)]
    sols = sorted(list(dict.fromkeys(sols)))
    return sols

def solve_b_for_E_equals_biased(k, m, a, target):
    kf = simplify_fraction(k)
    mf = simplify_fraction(m)
    tf = simplify_fraction(target)
    # equation in b: k*b^2 + m*b - C' = 0, where C' = k*a^2 + m*a + T
    Cp = kf * a*a + mf * a + tf
    D = mf*mf + 4*kf*Cp
    sqrtD = rational_sqrt(D)
    if sqrtD is None or kf == 0:
        return []
    b1 = (-mf + sqrtD) / (2*kf)
    b2 = (-mf - sqrtD) / (2*kf)
    sols = [simplify_fraction(b1), simplify_fraction(b2)]
    sols = sorted(list(dict.fromkeys(sols)))
    return sols

def solve_general_for_E_equals(k, mode, b_fixed, a_fixed, target):
    # legacy (no bias), kept for compatibility
    if mode == 'a':
        return solve_a_for_E_equals(k, b_fixed, target)
    return solve_b_for_E_equals(k, a_fixed, target)

def solve_general_for_E_equals_biased(k, m, mode, b_fixed, a_fixed, target):
    if mode == 'a':
        return solve_a_for_E_equals_biased(k, m, b_fixed, target)
    return solve_b_for_E_equals_biased(k, m, a_fixed, target)

# ----- Validators -----

def check_solutions_a(k, b, target, sols):
    # legacy (no bias), kept for compatibility
    if sols is None:
        return False
    try:
        fracs = [simplify_fraction(x) for x in sols]
    except Exception:
        return False
    if any(fracs[i] > fracs[i+1] for i in range(len(fracs)-1)):
        return False
    if len(set(fracs)) != len(fracs):
        return False
    kf = simplify_fraction(k)
    tf = simplify_fraction(target)
    for a in fracs:
        if energy_exact(a, b, kf) != tf:
            return False
    return True

def check_solutions_b(k, a, target, sols):
    # legacy (no bias), kept for compatibility
    if sols is None:
        return False
    try:
        fracs = [simplify_fraction(x) for x in sols]
    except Exception:
        return False
    if any(fracs[i] > fracs[i+1] for i in range(len(fracs)-1)):
        return False
    if len(set(fracs)) != len(fracs):
        return False
    kf = simplify_fraction(k)
    tf = simplify_fraction(target)
    for b in fracs:
        if energy_exact(a, b, kf) != tf:
            return False
    return True

def check_solutions_a_biased(k, m, b, target, sols):
    if sols is None:
        return False
    try:
        fracs = [simplify_fraction(x) for x in sols]
    except Exception:
        return False
    if any(fracs[i] > fracs[i+1] for i in range(len(fracs)-1)):
        return False
    if len(set(fracs)) != len(fracs):
        return False
    kf = simplify_fraction(k)
    mf = simplify_fraction(m)
    tf = simplify_fraction(target)
    for a in fracs:
        if energy_biased(a, b, kf, mf) != tf:
            return False
    return True

def check_solutions_b_biased(k, m, a, target, sols):
    if sols is None:
        return False
    try:
        fracs = [simplify_fraction(x) for x in sols]
    except Exception:
        return False
    if any(fracs[i] > fracs[i+1] for i in range(len(fracs)-1)):
        return False
    if len(set(fracs)) != len(fracs):
        return False
    kf = simplify_fraction(k)
    mf = simplify_fraction(m)
    tf = simplify_fraction(target)
    for b in fracs:
        if energy_biased(a, b, kf, mf) != tf:
            return False
    return True

def format_list_str(lst):
    if lst is None or len(lst) == 0:
        return '[]'
    try:
        fracs = [simplify_fraction(x) for x in lst]
    except Exception:
        return '[]'
    return '[' + ', '.join(str(x) for x in fracs) + ']'

def check_formatted_solution_general(k, mode, b_fixed, a_fixed, target, ans_str):
    # legacy (no bias), kept for compatibility
    sols = solve_general_for_E_equals(k, mode, b_fixed, a_fixed, target)
    expect = format_list_str(sols)
    return ans_str == expect

def check_formatted_solution_b(k, a_fixed, target, ans_str):
    # legacy (no bias), kept for compatibility
    sols = solve_b_for_E_equals(k, a_fixed, target)
    expect = format_list_str(sols)
    return ans_str == expect

def check_formatted_solution_general_biased(k, m, mode, b_fixed, a_fixed, target, ans_str):
    sols = solve_general_for_E_equals_biased(k, m, mode, b_fixed, a_fixed, target)
    expect = format_list_str(sols)
    return ans_str == expect

def check_formatted_solution_b_biased(k, m, a_fixed, target, ans_str):
    sols = solve_b_for_E_equals_biased(k, m, a_fixed, target)
    expect = format_list_str(sols)
    return ans_str == expect

# ----- Solve (k, m) -----

def determine_km_from_two(a1, b1, val1, c1, d1, val2):
    A1 = b1*b1 - a1*a1
    B1 = b1 - a1
    A2 = d1*d1 - c1*c1
    B2 = d1 - c1
    det = A1*B2 - A2*B1
    if det == 0:
        raise ValueError('Degenerate segments; cannot determine unique k, m.')
    v1 = simplify_fraction(val1)
    v2 = simplify_fraction(val2)
    k = (v1*B2 - v2*B1) / det
    m = (A1*v2 - A2*v1) / det
    if k <= 0:
        raise ValueError('Computed k is not positive; inconsistent with k > 0.')
    return (k, m)

def solve_km_str(a1, b1, val1, c1, d1, val2):
    k, m = determine_km_from_two(a1, b1, val1, c1, d1, val2)
    return f'k={str(simplify_fraction(k))}, m={str(simplify_fraction(m))}'

def _parse_km_str(ans_str):
    """
    Parse 'k=..., m=...' into Fractions. Strict canonical format required.
    """
    if not isinstance(ans_str, str):
        return None
    s = ans_str.strip()
    # exact pattern: k=<frac>, m=<frac or int>
    mobj = re.fullmatch(r'k=([\-]?\d+\/\d+|[\-]?\d+), m=([\-]?\d+\/\d+|[\-]?\d+)', s)
    if not mobj:
        return None
    k_str = mobj.group(1)
    m_str = mobj.group(2)
    try:
        kf = simplify_fraction(k_str)
        mf = simplify_fraction(m_str)
    except Exception:
        return None
    return (kf, mf)

def validate_km_answer(a1, b1, val1, c1, d1, val2, t, s, ans_str):
    parsed = _parse_km_str(ans_str)
    if parsed is None:
        return False
    k, m = parsed
    if k <= 0:
        return False
    # Verify both equations and identity
    ok1 = energy_biased(a1, b1, k, m) == simplify_fraction(val1)
    ok2 = energy_biased(c1, d1, k, m) == simplify_fraction(val2)
    ok3 = check_identity_offset_biased(k, m, t, s)
    return ok1 and ok2 and ok3

# Keep compatibility functions used in earlier YAML if needed
def check_consistency_identity_general(k, s):
    kf = simplify_fraction(k)
    lhs = energy_exact(0, s, kf)
    rhs = kf * (s*s)
    return lhs == rhs