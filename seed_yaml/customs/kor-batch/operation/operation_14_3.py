# operation_14_7.py
import random

# ------------------------
# Internal helpers
# ------------------------

def _rand_nonzero(lo, hi, exclude=None):
    """Pick a nonzero integer in [lo, hi], excluding any values in 'exclude'."""
    if exclude is None:
        exclude = set()
    else:
        exclude = set(exclude)
    candidates = [v for v in range(lo, hi + 1) if v != 0 and v not in exclude]
    if not candidates:
        candidates = [v for v in range(-10, 10) if v != 0 and v not in exclude]
    return random.choice(candidates)

def _format_int(v):
    """Format an integer exactly as a string."""
    if isinstance(v, int):
        return str(v)
    iv = int(round(v))
    if abs(v - iv) < 1e-12:
        return str(iv)
    return str(v)

def _term_coeffs(tag, a1, b1, c1, a2, b2, c2, A, B):
    """
    Return (rx, ry, rconst, ix, iy, iconst) for a term tag in {'xA','Ax','yB','By'}.
    """
    if tag == 'xA':
        # (x◎A)
        rx, ry, rconst = a1, 0, b1 * A + c1
        ix, iy, iconst = a2, 0, b2 * A + c2
        return rx, ry, rconst, ix, iy, iconst
    if tag == 'Ax':
        # (A◎x)
        rx, ry, rconst = b1, 0, a1 * A + c1
        ix, iy, iconst = b2, 0, a2 * A + c2
        return rx, ry, rconst, ix, iy, iconst
    if tag == 'yB':
        # (y◎B)
        rx, ry, rconst = 0, a1, b1 * B + c1
        ix, iy, iconst = 0, a2, b2 * B + c2
        return rx, ry, rconst, ix, iy, iconst
    if tag == 'By':
        # (B◎y)
        rx, ry, rconst = 0, b1, a1 * B + c1
        ix, iy, iconst = 0, b2, a2 * B + c2
        return rx, ry, rconst, ix, iy, iconst
    raise ValueError("Unknown term tag")

def _combine_terms(t1, t2, s2, a1, b1, c1, a2, b2, c2, A, B):
    """
    Combine two terms: t1 (+/-) t2 into total coefficients.
    s2 in {+1, -1} controls the sign before t2, t1 always '+'.
    Returns:
      rx, ry, rconst, ix, iy, iconst
    """
    r1 = _term_coeffs(t1, a1, b1, c1, a2, b2, c2, A, B)
    r2 = _term_coeffs(t2, a1, b1, c1, a2, b2, c2, A, B)
    rx = r1[0] + s2 * r2[0]
    ry = r1[1] + s2 * r2[1]
    rconst = r1[2] + s2 * r2[2]
    ix = r1[3] + s2 * r2[3]
    iy = r1[4] + s2 * r2[4]
    iconst = r1[5] + s2 * r2[5]
    return rx, ry, rconst, ix, iy, iconst

# ------------------------
# Public API
# ------------------------

def generate_problem_params():
    """
    Generate a randomized, uniquely solvable instance with layered constraints.
    Random choices:
      - Equation structure: t1 (+/-) t2 with t1,t2 in {'x◎A','A◎x','y◎B','B◎y'}.
      - Auxiliary condition on x◎y: pure imaginary, pure real, real part = r0, or imaginary part = i0.
    Ensures: 2x2 system determinant != 0, x,y are integers with opposite parity, values of moderate magnitude.
    Returns a dict with all fields referenced by YAML.
    """
    tags = ['xA', 'Ax', 'yB', 'By']
    label_map = {'xA': 'x◎A', 'Ax': 'A◎x', 'yB': 'y◎B', 'By': 'B◎y'}
    aux_types = ['pure_imag', 'pure_real', 'real_eq', 'imag_eq']

    while True:
        # Base coefficients
        a1 = _rand_nonzero(-6, 6)
        b1 = _rand_nonzero(-6, 6)
        a2 = _rand_nonzero(-6, 6)
        b2 = _rand_nonzero(-6, 6)

        # Constants A, B
        A = random.randint(-6, 6)
        B = random.randint(-6, 6)

        # Hidden solution (x, y) with opposite parity
        for _ in range(100):
            x_ans = random.randint(-6, 6)
            y_ans = random.randint(-6, 6)
            if (x_ans & 1) != (y_ans & 1):
                break
        else:
            continue

        # Choose auxiliary condition type
        aux = random.choice(aux_types)

        # Initialize c1, c2, and targets
        real_target = None
        imag_target = None

        # Main equation pieces
        t1 = random.choice(tags)
        t2 = random.choice(tags)
        s2 = random.choice([1, -1])

        # Set c1,c2 to meet auxiliary condition on x◎y
        if aux == 'pure_imag':
            c1 = -(a1 * x_ans + b1 * y_ans)
            c2 = random.randint(-6, 6)
            extra_desc = 'x◎y 为纯虚数 实部等于 0'
        elif aux == 'pure_real':
            c2 = -(a2 * x_ans + b2 * y_ans)
            c1 = random.randint(-6, 6)
            extra_desc = 'x◎y 为纯实数 虚部等于 0'
        elif aux == 'real_eq':
            real_target = random.randint(-4, 4)
            c1 = real_target - (a1 * x_ans + b1 * y_ans)
            c2 = random.randint(-6, 6)
            extra_desc = f'x◎y 的实部等于 {real_target}'
        else:
            imag_target = random.randint(-4, 4)
            c2 = imag_target - (a2 * x_ans + b2 * y_ans)
            c1 = random.randint(-6, 6)
            extra_desc = f'x◎y 的虚部等于 {imag_target}'

        # Combine into total system for the main equation
        rx, ry, rconst, ix, iy, iconst = _combine_terms(t1, t2, s2, a1, b1, c1, a2, b2, c2, A, B)

        # Determinant for the 2x2 system
        det_sys = rx * iy - ry * ix
        if det_sys == 0:
            continue

        # Compute R, I for the chosen (x_ans, y_ans)
        R = rx * x_ans + ry * y_ans + rconst
        I = ix * x_ans + iy * y_ans + iconst

        # Keep numbers moderate
        if max(abs(v) for v in [a1, b1, a2, b2, c1, c2, A, B, R, I, x_ans, y_ans]) > 80:
            continue

        # Compute x◎y and A◎B for layered constraints
        real_xy = a1 * x_ans + b1 * y_ans + c1
        imag_xy = a2 * x_ans + b2 * y_ans + c2
        real_ab = a1 * A + b1 * B + c1
        imag_ab = a2 * A + b2 * B + c2
        s_real = real_xy + real_ab
        d_imag = imag_ab - imag_xy

        sign_text = '＋' if s2 == 1 else '－'

        return {
            'a1': a1, 'b1': b1, 'c1': c1,
            'a2': a2, 'b2': b2, 'c2': c2,
            'A': A, 'B': B,
            'R': R, 'I': I,
            'x_ans': x_ans, 'y_ans': y_ans,
            # Equation structure
            't1': label_map[t1],
            't2': label_map[t2],
            't1_tag': t1,
            't2_tag': t2,
            's2': s2,
            'sign_text': sign_text,
            # Aux condition description and type
            'extra_desc': extra_desc,
            'aux_type': aux,
            'real_target': real_target,
            'imag_target': imag_target,
            # Determinant magnitude for difficulty heuristic
            'lin_det_abs': abs(det_sys),
            # Layered check values
            'real_ab': real_ab,
            'imag_ab': imag_ab,
            's_real': s_real,
            'd_imag': d_imag
        }

def format_pair_answer(x, y):
    """
    Return the canonical answer string for a single pair (x, y): '[[x,y]]'.
    """
    return '[[' + _format_int(x) + ',' + _format_int(y) + ']]'

def assert_unique_consistent(params):
    """
    Verify:
      - The 2x2 system implied by t1 (+/-) t2 has nonzero determinant.
      - Solving it with the constant terms yields exactly (x_ans, y_ans).
      - The auxiliary condition on x◎y holds.
      - The left-hand side recomputed equals R + I*i.
      - Layered checks S and D match definitions: S = Re(x◎y)+Re(A◎B), D = Im(A◎B)-Im(x◎y).
      - x and y are integers with opposite parity and reasonable magnitude.
    """
    a1 = params['a1']; b1 = params['b1']; c1 = params['c1']
    a2 = params['a2']; b2 = params['b2']; c2 = params['c2']
    A  = params['A'];  B  = params['B']
    R  = params['R'];  I  = params['I']
    x0 = params['x_ans']; y0 = params['y_ans']
    t1_tag = params['t1_tag']; t2_tag = params['t2_tag']; s2 = params['s2']
    aux = params['aux_type']; real_target = params['real_target']; imag_target = params['imag_target']
    s_real = params['s_real']; d_imag = params['d_imag']

    # Combine system
    rx, ry, rconst, ix, iy, iconst = _combine_terms(t1_tag, t2_tag, s2, a1, b1, c1, a2, b2, c2, A, B)
    det = rx * iy - ry * ix
    if det == 0:
        return False

    # Solve the 2x2 system:
    rhs1 = R - rconst
    rhs2 = I - iconst
    x = (rhs1 * iy - ry * rhs2) / det
    y = (rx * rhs2 - ix * rhs1) / det

    # Exact match
    if abs(x - x0) > 1e-12 or abs(y - y0) > 1e-12:
        return False

    # Parity check: opposite parity
    if int(round(x0)) % 2 == int(round(y0)) % 2:
        return False

    # Reasonable magnitude
    if abs(x0) > 20 or abs(y0) > 20:
        return False

    # Check auxiliary condition on x◎y
    real_xy = a1 * x + b1 * y + c1
    imag_xy = a2 * x + b2 * y + c2
    if aux == 'pure_imag':
        if abs(real_xy) > 1e-12:
            return False
    elif aux == 'pure_real':
        if abs(imag_xy) > 1e-12:
            return False
    elif aux == 'real_eq':
        if real_target is None or abs(real_xy - real_target) > 1e-12:
            return False
    else:
        if imag_target is None or abs(imag_xy - imag_target) > 1e-12:
            return False

    # Recompute R and I from x0,y0 and compare
    R_check = rx * x0 + ry * y0 + rconst
    I_check = ix * x0 + iy * y0 + iconst
    if abs(R_check - R) > 1e-12 or abs(I_check - I) > 1e-12:
        return False

    # Layered checks S and D
    real_ab = a1 * A + b1 * B + c1
    imag_ab = a2 * A + b2 * B + c2
    S_calc = real_xy + real_ab
    D_calc = imag_ab - imag_xy
    if abs(S_calc - s_real) > 1e-12 or abs(D_calc - d_imag) > 1e-12:
        return False

    return True