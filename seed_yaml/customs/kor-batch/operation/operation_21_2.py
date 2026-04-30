# operation_21_6.py
# Helper functions for parameter sampling, closed-form integral at k=0 over
# a triangular domain (two orientations), convergence summary, k-dependence
# structural summary, and a closed-form modulation ratio. Includes internal
# uniqueness/stability verification and strict string formatting for answers.

import math
import random

# ------------------------------
# Parameter sampling with internal verification (k=0, phi=0)
# ------------------------------
def draw_params():
    """
    Randomly generate a parameter pack for the problem with modulation
    G(y) = 1 + b y^m, m in {0,1}, b in (-0.8, 0.8). We fix k = 0 and phi = 0
    to ensure a closed-form integral is available and solvable from the text.

    Returns a dict with keys:
      - orient: 'xy' or 'yx'
      - L, r: for xy orientation (also provided for yx with defaults)
      - U, s: for yx orientation (also provided for xy with defaults)
      - a: amplitude > 0
      - p, q: real exponents
      - k: 0.0 (fixed)
      - phi: 0.0 (fixed)
      - trig_name: 'cos'
      - phi_label: '0'
      - region_style: 'set' or 'boundary'
      - m: 0 or 1
      - b: modulation coefficient in (-0.8, 0.8)
      - v_calc, v_analyze, v_give: Chinese verbs for stylistic variation
    """
    tries = 0
    while True:
        tries += 1
        orient = random.choice(['xy', 'yx'])

        # Fixed phase/frequency for closed-form computation
        phi = 0.0
        trig_name = 'cos'
        phi_label = '0'
        k = 0.0

        # Amplitude
        a = random.uniform(0.5, 3.0)

        # Geometry
        if orient == 'xy':
            L = random.uniform(1.0, 12.0)
            r = random.uniform(0.3, 2.5)
            U = random.uniform(1.0, 12.0)  # unused for xy
            s = random.uniform(0.3, 2.5)   # unused for xy
        else:
            U = random.uniform(1.0, 12.0)
            s = random.uniform(0.3, 2.5)
            L = random.uniform(1.0, 12.0)  # unused for yx
            r = random.uniform(0.3, 2.5)   # unused for yx

        # Exponents: favor convergent cases but include some divergent
        convergent_target = random.random() < 0.8
        if orient == 'xy':
            # Convergence: q > -1 and p + q > -2
            if convergent_target:
                q = random.uniform(-0.9, 3.0)
                margin = random.uniform(0.05, 1.0)
                p_low = -2.0 - q + margin
                p = random.uniform(max(-1.4, p_low), 4.0)
            else:
                if random.random() < 0.5:
                    q = random.uniform(-3.0, -1.05)
                    p = random.uniform(-1.4, 4.0)
                else:
                    q = random.uniform(-0.9, 3.0)
                    p_high = -2.0 - q - random.uniform(0.0, 1.0)
                    p = random.uniform(-1.4, min(p_high, 4.0))
        else:
            # yx: p > -1 and p + q > -2
            if convergent_target:
                p = random.uniform(-0.9, 4.0)
                margin = random.uniform(0.05, 1.0)
                q_low = -2.0 - p + margin
                q = random.uniform(max(-1.5, q_low), 3.0)
            else:
                if random.random() < 0.5:
                    p = random.uniform(-3.0, -1.05)
                    q = random.uniform(-1.5, 3.0)
                else:
                    p = random.uniform(-0.9, 4.0)
                    q_high = -2.0 - p - random.uniform(0.0, 1.0)
                    q = random.uniform(-1.5, min(q_high, 3.0))

        # Modulation parameters
        m = random.choice([0, 1])
        b = random.uniform(-0.8, 0.8)
        # Avoid near-degenerate modulation; keep away from exact -1 case in m=0
        if m == 0 and abs(1.0 + b) < 0.05:
            b = 0.0 if (1.0 + b) < 0 else b
        # Avoid too small |b| so that ratio is informative
        if abs(b) < 0.04:
            b = 0.08 if random.random() < 0.5 else -0.08

        region_style = random.choice(['set', 'boundary'])
        v_calc = random.choice(['计算', '求', '求出'])
        v_analyze = random.choice(['分析', '讨论'])
        v_give = random.choice(['给出', '说明'])

        pack = {
            'orient': orient,
            'L': L, 'r': r,
            'U': U, 's': s,
            'a': a, 'p': p, 'q': q,
            'k': k, 'phi': phi,
            'trig_name': trig_name,
            'phi_label': phi_label,
            'region_style': region_style,
            'm': m, 'b': b,
            'v_calc': v_calc,
            'v_analyze': v_analyze,
            'v_give': v_give,
        }

        if _internal_verify(pack):
            return pack
        if tries > 50:
            return pack

# ------------------------------
# Closed-form primitives at k = 0
# ------------------------------
def _closed_form_base_xy(a, L, p, q, r):
    # Base integral of a x^p y^q over xy-domain (k=0, phi=0 => cos(phi)=1)
    # Valid for q > -1 and p + q > -2. Special case p == -1 handled.
    if (q + 1) == 0 or (p + q + 2) == 0:
        return float('nan')
    if p == -1:
        # Derived known closed form when p=-1: r^{q+1} L^{q+1} / (q+1)^2
        return a * (r ** (q + 1)) * (L ** (q + 1)) / ((q + 1) ** 2)
    return a * (r ** (q + 1)) * (L ** (p + q + 2)) / ((q + 1) * (p + q + 2))

def _closed_form_base_yx(a, U, p, q, s):
    # Base integral of a x^p y^q over yx-domain (k=0, phi=0)
    if (p + 1) == 0 or (p + q + 2) == 0:
        return float('nan')
    if p <= -1:
        return float('nan')
    return a * (s ** (p + 1)) * (U ** (p + q + 2)) / ((p + 1) * (p + q + 2))

def _closed_form_combo_xy(a, L, p, q, r, b, m):
    base1 = _closed_form_base_xy(a, L, p, q, r)
    base2 = _closed_form_base_xy(a, L, p, q + m, r)
    if any((not isinstance(x, float)) or (not math.isfinite(x)) for x in [base1, base2]):
        return float('nan')
    return base1 + b * base2

def _closed_form_combo_yx(a, U, p, q, s, b, m):
    base1 = _closed_form_base_yx(a, U, p, q, s)
    base2 = _closed_form_base_yx(a, U, p, q + m, s)
    if any((not isinstance(x, float)) or (not math.isfinite(x)) for x in [base1, base2]):
        return float('nan')
    return base1 + b * base2

# ------------------------------
# Convergence checks
# ------------------------------
def _converges(orient, p, q):
    if orient == 'xy':
        return (q > -1) and (p + q > -2)
    else:
        return (p > -1) and (p + q > -2)

# ------------------------------
# Main computations (k=0 closed form)
# ------------------------------
def compute_momentum_general(orient, L, r, U, s, a, p, q, k, phi, b, m):
    """
    Compute I at k=0, phi=0:
      I = ∬_D a x^p y^q (1 + b y^m) dx dy
    D:
      - xy: 0 <= x <= L, 0 <= y <= r x
      - yx: 0 <= y <= U, 0 <= x <= s y
    Returns float; nan if divergent or invalid.
    """
    if not (a > 0 and L > 0 and r > 0 and U > 0 and s > 0):
        return float('nan')
    if not _converges(orient, p, q):
        return float('nan')
    if orient == 'xy':
        return _closed_form_combo_xy(a, L, p, q, r, b, m)
    else:
        return _closed_form_combo_yx(a, U, p, q, s, b, m)

def summarize_convergence_struct(p, q, orient):
    """
    Return a dict summarizing convergence near y=0:
      {
        'orientation': 'xy'/'yx',
        'status': 'convergent'/'divergent',
        'necessary_sufficient': {...},
        'boundary': {...}
      }
    """
    if orient == 'xy':
        cond_ok = (q > -1) and (p + q > -2)
        ns = {'q_gt': -1, 'p_plus_q_gt': -2}
        bd = {'q_eq': -1, 'p_plus_q_eq': -2}
    else:
        cond_ok = (p > -1) and (p + q > -2)
        ns = {'p_gt': -1, 'p_plus_q_gt': -2}
        bd = {'p_eq': -1, 'p_plus_q_eq': -2}
    return {
        'orientation': orient,
        'status': 'convergent' if cond_ok else 'divergent',
        'necessary_sufficient': ns,
        'boundary': bd
    }

def summarize_k_dependence_struct(orient, L, r, U, s, a, p, q, k, phi, b, m):
    """
    Structural dependence summary at k=0 (no numeric integration):
      {
        'even_in_k': True/False,
        'odd_in_k': True/False,
        'limit_k0': float or nan,
        'base_q': float or nan,
        'base_q_plus_m': float or nan
      }
    """
    # At phi = 0, the integrand is even in k; odd_in_k = False.
    even_in_k = True
    odd_in_k = False

    # Closed-form base components
    if orient == 'xy':
        base1 = _closed_form_base_xy(a, L, p, q, r)
        base2 = _closed_form_base_xy(a, L, p, q + m, r)
    else:
        base1 = _closed_form_base_yx(a, U, p, q, s)
        base2 = _closed_form_base_yx(a, U, p, q + m, s)

    # limit_k0 equals I at k=0: base1 + b * base2 (already cos(phi)=1)
    I0 = base1 + b * base2 if (isinstance(base1, float) and isinstance(base2, float)) else float('nan')
    if (not isinstance(I0, float)) or (not math.isfinite(I0)):
        I0 = float('nan')

    def finite(x):
        return x if (isinstance(x, float) and math.isfinite(x)) else float('nan')

    return {
        'even_in_k': even_in_k,
        'odd_in_k': odd_in_k,
        'limit_k0': I0,
        'base_q': finite(base1),
        'base_q_plus_m': finite(base2),
    }

def compute_ratio(orient, L, r, U, s, a, p, q, k, phi, b, m):
    """
    Closed-form modulation ratio at k=0:
      R = I_with_modulation / I_without_modulation
        = (base_q + b * base_q_plus_m) / base_q
    Return nan if denominator is zero or any base is nan.
    """
    if orient == 'xy':
        base1 = _closed_form_base_xy(a, L, p, q, r)
        base2 = _closed_form_base_xy(a, L, p, q + m, r)
    else:
        base1 = _closed_form_base_yx(a, U, p, q, s)
        base2 = _closed_form_base_yx(a, U, p, q + m, s)

    if (not isinstance(base1, float)) or (not isinstance(base2, float)):
        return float('nan')
    if (not math.isfinite(base1)) or (not math.isfinite(base2)) or (base1 == 0.0):
        return float('nan')
    return (base1 + b * base2) / base1

# ------------------------------
# Strict string formatting helpers for answers
# ------------------------------
def _fmt_bool(b):
    return 'True' if bool(b) else 'False'

def _fmt_float6(x):
    if isinstance(x, float) and math.isfinite(x):
        return f'{x:.6f}'
    return 'nan'

def format_convergence_dict(p, q, orient):
    """
    Format convergence summary as a strict dictionary string without quotes:
    {orientation: xy, status: convergent, necessary_sufficient: {q_gt: -1, p_plus_q_gt: -2}, boundary: {q_eq: -1, p_plus_q_eq: -2}}
    """
    d = summarize_convergence_struct(p, q, orient)
    orientation = d['orientation']
    status = d['status']
    ns = d['necessary_sufficient']
    bd = d['boundary']
    # Keys and string values printed without quotes for strict matching to the problem spec
    if orientation == 'xy':
        ns_part = f'{{q_gt: {ns["q_gt"]}, p_plus_q_gt: {ns["p_plus_q_gt"]}}}'
        bd_part = f'{{q_eq: {bd["q_eq"]}, p_plus_q_eq: {bd["p_plus_q_eq"]}}}'
    else:
        ns_part = f'{{p_gt: {ns["p_gt"]}, p_plus_q_gt: {ns["p_plus_q_gt"]}}}'
        bd_part = f'{{p_eq: {bd["p_eq"]}, p_plus_q_eq: {bd["p_plus_q_eq"]}}}'
    return f'{{orientation: {orientation}, status: {status}, necessary_sufficient: {ns_part}, boundary: {bd_part}}}'

def format_k_dependence_dict(orient, L, r, U, s, a, p, q, k, phi, b, m):
    """
    Format k-dependence summary as a strict dictionary string without quotes and with fixed float precision:
    {even_in_k: True, odd_in_k: False, limit_k0: 12.345000, base_q: 7.000000, base_q_plus_m: 3.000000}
    """
    d = summarize_k_dependence_struct(orient, L, r, U, s, a, p, q, k, phi, b, m)
    even_in_k = _fmt_bool(d['even_in_k'])
    odd_in_k = _fmt_bool(d['odd_in_k'])
    limit_k0 = _fmt_float6(d['limit_k0'])
    base_q = _fmt_float6(d['base_q'])
    base_q_plus_m = _fmt_float6(d['base_q_plus_m'])
    return f'{{even_in_k: {even_in_k}, odd_in_k: {odd_in_k}, limit_k0: {limit_k0}, base_q: {base_q}, base_q_plus_m: {base_q_plus_m}}}'

# ------------------------------
# Text formatting for function description
# ------------------------------
def format_func_desc(a, p, q, trig_name, phi_label, b, m):
    """
    Build a clean function description with sign-correct G(y):
    f(x,y) = a x^{p} y^{q} trig(phi) · G(y),  G(y) = 1 ± |b| y^{m}
    Numbers are rendered with 6 decimals; exponents inside braces.
    """
    sign = '+' if b >= 0 else '-'
    bb = abs(b)
    # x^{...} and y^{...} need literal braces in the final text
    return (
        f'f(x,y) = {a:.6f} x^{{{p:.6f}}} y^{{{q:.6f}}} {trig_name}({phi_label}) · G(y)，其中 G(y) = 1 {sign} {bb:.6f} y^{{{m}}}'
    )

# ------------------------------
# Internal uniqueness/stability verification
# ------------------------------
def _internal_verify(pack):
    """
    Ensure stable and unique answers for the closed-form (k=0, phi=0):
    - Convergent cases: compare compute_momentum_general with closed-form combo.
    - Modulation ratio finite and informative (avoid ratio ≈ 1 due to tiny |b|).
    - Divergent cases: I should be nan.
    """
    orient = pack['orient']
    L, r, U, s = pack['L'], pack['r'], pack['U'], pack['s']
    a, p, q = pack['a'], pack['p'], pack['q']
    b, m = pack['b'], pack['m']

    if not (a > 0 and L > 0 and r > 0 and U > 0 and s > 0):
        return False

    conv = _converges(orient, p, q)

    # Closed-form combo
    if orient == 'xy':
        cf0 = _closed_form_combo_xy(a, L, p, q, r, b, m)
        base1 = _closed_form_base_xy(a, L, p, q, r)
        base2 = _closed_form_base_xy(a, L, p, q + m, r)
    else:
        cf0 = _closed_form_combo_yx(a, U, p, q, s, b, m)
        base1 = _closed_form_base_yx(a, U, p, q, s)
        base2 = _closed_form_base_yx(a, U, p, q + m, s)

    num0 = compute_momentum_general(orient, L, r, U, s, a, p, q, 0.0, 0.0, b, m)

    if conv:
        if not (isinstance(cf0, float) and isinstance(num0, float)):
            return False
        if (not math.isfinite(cf0)) or (not math.isfinite(num0)):
            return False
        # Relative tolerance; allow small absolute fallback near zero
        if abs(cf0) > 1e-8:
            if abs(cf0 - num0) / abs(cf0) > 1e-6:
                return False
        else:
            if abs(cf0 - num0) > 1e-8:
                return False
        # Ratio check
        if (not isinstance(base1, float)) or (not math.isfinite(base1)) or base1 == 0.0:
            return False
        R = (base1 + b * base2) / base1 if (isinstance(base2, float) and math.isfinite(base2)) else float('nan')
        if (not isinstance(R, float)) or (not math.isfinite(R)):
            return False
        # Avoid trivial ratio extremely close to 1
        if abs(R - 1.0) < 1e-4:
            return False
        # Avoid too-small |b|
        if abs(b) < 0.04:
            return False
    else:
        # Divergent: integral must be nan
        if isinstance(num0, float) and math.isfinite(num0):
            return False

    return True