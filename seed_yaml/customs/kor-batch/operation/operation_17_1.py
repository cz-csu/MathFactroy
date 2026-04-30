# operation_17_5.py

from typing import Tuple

def _t_expr_mode(n: int, k: int, c: int, mode: int) -> str:
    """
    Canonical t string (no spaces):
      mode 0: t = (n*pi/c)
      mode 1: t = ((2*n+1)*pi/(2*c))
      mode 2: t = (k*pi/(2*c))
    """
    if mode == 0:
        return f'({n}*pi/{c})'
    elif mode == 1:
        return f'((2*{n}+1)*pi/(2*{c}))'
    else:
        return f'({k}*pi/(2*{c}))'

def _sin_cos_constants(n: int, k: int, mode: int):
    """
    Return (S, C) where S=sin(c*t), C=cos(c*t) at chosen t, each in {-1,0,1}.
      mode 0: ct = n*pi       => S=0,  C=(-1)^n
      mode 1: ct = (2n+1)pi/2 => S=(-1)^n, C=0
      mode 2: ct = k*pi/2     => table by k % 4
    """
    if mode == 0:
        S = 0
        C = 1 if n % 2 == 0 else -1
        return (S, C)
    elif mode == 1:
        S = 1 if n % 2 == 0 else -1
        C = 0
        return (S, C)
    else:
        r = k % 4
        if r == 0:
            return (0, 1)
        elif r == 1:
            return (1, 0)
        elif r == 2:
            return (0, -1)
        else:
            return (-1, 0)

def _phi_sc(phi_q: int):
    """
    Map phi_q in {0,1,2,3} to (sin(phi), cos(phi), phi_text)
      0 -> (0, 1, '0')
      1 -> (1, 0, 'pi/2')
      2 -> (0, -1, 'pi')
      3 -> (-1, 0, '3*pi/2')
    """
    if phi_q == 0:
        return (0, 1, '0')
    elif phi_q == 1:
        return (1, 0, 'pi/2')
    elif phi_q == 2:
        return (0, -1, 'pi')
    else:
        return (-1, 0, '3*pi/2')

# ---------- helpers for YAML variables ----------
def build_t_text(n_k: int, k_mult: int, c: int, mode_sel: int) -> str:
    """
    Construct canonical t text using mode_sel:
      mode 0: (n*pi/c)
      mode 1: ((2*n+1)*pi/(2*c))
      mode 2: (k*pi/(2*c))
    """
    return _t_expr_mode(n_k, k_mult, c, mode_sel)

def build_phi_text(phi_q: int) -> str:
    """
    Return canonical phi text in {'0','pi/2','pi','3*pi/2'}.
    """
    _, _, phi_txt = _phi_sc(phi_q)
    return phi_txt

def _format_trig_linear(A: int, B: int, trig1: str, trig2: str) -> str:
    """
    Return canonical 'A*trig1 [+/-] |B|*trig2' without spaces.
    Avoid '+-' pattern by explicit sign handling.
    """
    sign = '+' if B >= 0 else '-'
    return f'{A}*{trig1}{sign}{abs(B)}*{trig2}'

def build_g_text(b: int, A: int, B: int, c: int, use_exp: bool, swap_trig: bool, phi_q: int) -> str:
    """
    Canonical g(x) text:
      g(x) = exp(b*x)*(A*sin(c*x+phi) (+/-) |B|*cos(c*x+phi))  (or swapped)
      or   = (A*sin(...)(+/-)|B|*cos(...)) without exp if use_exp == False.
    No spaces inside the expression.
    """
    _, _, phi_txt = _phi_sc(phi_q)
    if not swap_trig:
        trig = _format_trig_linear(A, B, f'sin({c}*x+{phi_txt})', f'cos({c}*x+{phi_txt})')
    else:
        trig = _format_trig_linear(A, B, f'cos({c}*x+{phi_txt})', f'sin({c}*x+{phi_txt})')
    if use_exp:
        return f'exp({b}*x)*({trig})'
    else:
        return f'({trig})'

def build_expr2_template(b: int, t_text: str, a: int, m: int, use_exp: bool) -> str:
    """
    Build the exact canonical template of W(t) used in wronskian_pair_flex, with X and Y kept as placeholders:
      If use_exp:
        exp(b*t)*(ln(1+a*(t)**m)*(X)-(a*m*(t)**(m-1))/(1+a*(t)**m)*(Y))
      Else:
        (ln(1+a*(t)**m)*(X)-(a*m*(t)**(m-1))/(1+a*(t)**m)*(Y))
    No spaces anywhere.
    """
    f_t = f'ln(1+{a}*({t_text})**{m})'
    fprime_t = f'({a}*{m}*({t_text})**({m-1}))/(1+{a}*({t_text})**{m})'
    base = f'({f_t}*(X)-{fprime_t}*(Y))'
    if use_exp:
        return f'exp({b}*{t_text})*{base}'
    else:
        return base

# ---------- core computation ----------
def wronskian_pair_flex(
    a: int,
    b: int,
    c: int,
    A: int,
    B: int,
    m: int,
    n: int,
    k: int,
    mode_sel: int,
    use_exp: bool,
    swap_trig: bool,
    phi_q: int
) -> Tuple[str, str]:
    """
    Return canonical strings (W(0), W(t)) with no inner spaces.
    W(x) = f(x)*g'(x) - f'(x)*g(x)
    f(x) = ln(1 + a*x^m)
    g(x) = (exp(bx) if use_exp else 1) * G(x)
      G(x) = A*sin(cx+phi)+B*cos(cx+phi) if not swap_trig
           = A*cos(cx+phi)+B*sin(cx+phi) if swap_trig
    phi in {0,pi/2,pi,3*pi/2}
    t follows mode_sel via _t_expr_mode.
    """
    # Phase at x=0
    Sphi, Cphi, _ = _phi_sc(phi_q)

    # g(0) without exp wrapper (exp(b*0)=1)
    if not swap_trig:
        g0_noexp = A * Sphi + B * Cphi
    else:
        g0_noexp = A * Cphi + B * Sphi

    # W(0) -> integer string, or '0' if m > 1
    if m == 1:
        W0 = str(-a * g0_noexp)
    else:
        W0 = '0'

    # t and sin/cos at c*t
    t = _t_expr_mode(n, k, c, mode_sel)
    S, C = _sin_cos_constants(n, k, mode_sel)

    # Angle addition phi
    Sphi, Cphi, _ptxt = _phi_sc(phi_q)
    S_ct_phi = S * Cphi + C * Sphi
    C_ct_phi = C * Cphi - S * Sphi

    # Compute Y and X per definitions
    if not swap_trig:
        # G = A*sin(ct+phi) + B*cos(ct+phi)
        Y = A * S_ct_phi + B * C_ct_phi
        # G' = c*(A*cos(ct+phi) - B*sin(ct+phi))
        Gprime_noexp = c * (A * C_ct_phi - B * S_ct_phi)
        X = (b * Y + Gprime_noexp) if use_exp else Gprime_noexp
    else:
        # G = A*cos(ct+phi) + B*sin(ct+phi)
        Y = A * C_ct_phi + B * S_ct_phi
        # G' = c*(-A*sin(ct+phi) + B*cos(ct+phi))
        Gprime_noexp = c * (-A * S_ct_phi + B * C_ct_phi)
        X = (b * Y + Gprime_noexp) if use_exp else Gprime_noexp

    # f(t) and f'(t)
    f_t = f'ln(1+{a}*({t})**{m})'
    fprime_t = f'({a}*{m}*({t})**({m-1}))/(1+{a}*({t})**{m})'

    base = f'({f_t}*({X})-{fprime_t}*({Y}))'
    if use_exp:
        Wt = f'exp({b}*{t})*{base}'
    else:
        Wt = base

    return (W0, Wt)

def wronskian_guard(
    a: int,
    b: int,
    c: int,
    A: int,
    B: int,
    m: int,
    n: int,
    k: int,
    mode_sel: int,
    use_exp: bool,
    swap_trig: bool,
    phi_q: int,
    ans_pair
) -> bool:
    """
    Guard for validity:
      1) Type checks on ans_pair and no-space enforcement; expr1 must be parseable as int.
      2) Non-degenerate filters:
         - If m==1 then g(0) != 0 to avoid redundant zero-by-two routes.
         - At t: forbid X==0 and Y==0 simultaneously.
      3) Canonical recomputation and exact string-equality match.
      4) Shape checks for exp wrapper and core substrings; ensure (X) and (Y) are replaced by concrete integers.
    """
    if not (isinstance(ans_pair, tuple) and len(ans_pair) == 2 and all(isinstance(x, str) for x in ans_pair)):
        return False
    # no inner spaces in both expressions
    if (' ' in ans_pair[0]) or (' ' in ans_pair[1]):
        return False
    # expr1 must be an integer string
    try:
        _ = int(ans_pair[0])
    except Exception:
        return False

    # Phase at x=0
    Sphi, Cphi, _ = _phi_sc(phi_q)

    # g(0) non-degeneracy for m==1
    if not swap_trig:
        g0_noexp = A * Sphi + B * Cphi
    else:
        g0_noexp = A * Cphi + B * Sphi
    if m == 1 and g0_noexp == 0:
        return False

    # t-side quick check
    t = _t_expr_mode(n, k, c, mode_sel)
    S, C = _sin_cos_constants(n, k, mode_sel)
    S_ct_phi = S * Cphi + C * Sphi
    C_ct_phi = C * Cphi - S * Sphi

    if not swap_trig:
        Y = A * S_ct_phi + B * C_ct_phi
        Gprime_noexp = c * (A * C_ct_phi - B * S_ct_phi)
        X = (b * Y + Gprime_noexp) if use_exp else Gprime_noexp
    else:
        Y = A * C_ct_phi + B * S_ct_phi
        Gprime_noexp = c * (-A * S_ct_phi + B * C_ct_phi)
        X = (b * Y + Gprime_noexp) if use_exp else Gprime_noexp

    if X == 0 and Y == 0:
        return False

    # Canonical recomputation
    expected = wronskian_pair_flex(a, b, c, A, B, m, n, k, mode_sel, use_exp, swap_trig, phi_q)
    if expected != ans_pair:
        return False

    # Quick shape checks for exp wrapper and core substrings
    Wt = ans_pair[1]
    f_t_core = f'ln(1+{a}*({t})**{m})'
    fprime_t_core = f'({a}*{m}*({t})**({m-1}))/(1+{a}*({t})**{m})'
    # wrapper
    if use_exp:
        if not Wt.startswith(f'exp({b}*{t})*'):
            return False
    else:
        if Wt.startswith('exp('):
            return False
    # core substrings must appear
    if f_t_core not in Wt:
        return False
    if fprime_t_core not in Wt:
        return False
    # X, Y must be concretely substituted integers
    if f'({X})' not in Wt:
        return False
    if f'({Y})' not in Wt:
        return False

    return True

def wronskian_xy(
    a: int,  # kept for signature consistency (unused in computation)
    b: int,
    c: int,
    A: int,
    B: int,
    m: int,  # kept for signature consistency (unused in computation)
    n: int,
    k: int,
    mode_sel: int,
    use_exp: bool,
    swap_trig: bool,
    phi_q: int
) -> Tuple[int, int]:
    """
    Return (X, Y) integers used in the canonical W(t) expression:
      G(x) = A*sin(cx+phi)+B*cos(cx+phi) or swapped
      Y = G(t) in integers
      Gprime_noexp = G'(t) in integers
      X = b*Y + Gprime_noexp if use_exp else Gprime_noexp
    """
    # t and sin/cos at c*t
    S, C = _sin_cos_constants(n, k, mode_sel)
    Sphi, Cphi, _ = _phi_sc(phi_q)
    S_ct_phi = S * Cphi + C * Sphi
    C_ct_phi = C * Cphi - S * Sphi

    if not swap_trig:
        Y = A * S_ct_phi + B * C_ct_phi
        Gprime_noexp = c * (A * C_ct_phi - B * S_ct_phi)
        X = (b * Y + Gprime_noexp) if use_exp else Gprime_noexp
    else:
        Y = A * C_ct_phi + B * S_ct_phi
        Gprime_noexp = c * (-A * S_ct_phi + B * C_ct_phi)
        X = (b * Y + Gprime_noexp) if use_exp else Gprime_noexp

    return (X, Y)

def wronskian_guard_xy(
    a: int,
    b: int,
    c: int,
    A: int,
    B: int,
    m: int,
    n: int,
    k: int,
    mode_sel: int,
    use_exp: bool,
    swap_trig: bool,
    phi_q: int,
    ans_pair
) -> bool:
    """
    Guard for (X, Y):
      - Type check: pair of two ints
      - Non-degeneracy: not both zero
      - Exact recomputation match
    """
    if not (isinstance(ans_pair, tuple) and len(ans_pair) == 2 and isinstance(ans_pair[0], int) and isinstance(ans_pair[1], int)):
        return False
    X, Y = wronskian_xy(a, b, c, A, B, m, n, k, mode_sel, use_exp, swap_trig, phi_q)
    if X == 0 and Y == 0:
        return False
    return ans_pair == (X, Y)