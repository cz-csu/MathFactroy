# operation_16_7.py
import math
from typing import Union, Tuple
from decimal import Decimal, ROUND_HALF_UP

Number = Union[int, float]


def compute_wronskian_general(amp_f: Number, amp_g: Number, a: Number, b: Number, x0: Number, n: int, order_type: int) -> float:
    """
    Compute the Wronskian W(f,g)(x0) for:
      f(x) = amp_f * x^n * e^(a x) * trig1(b x + phi)
      g(x) = amp_g * x^n * e^(a x) * trig2(b x + phi)
    where trig1,trig2 is (cos, sin) if order_type=0, or (sin, cos) if order_type=1.
    Closed form:
      W(x0) = s * amp_f * amp_g * b * x0^(2 n) * e^(2 a x0)
    with s = +1 if (cos, sin), s = -1 if (sin, cos).
    """
    s = 1 if int(order_type) == 0 else -1
    amp_f_f = float(amp_f)
    amp_g_f = float(amp_g)
    a_f = float(a)
    b_f = float(b)
    x0_f = float(x0)
    n_i = int(n)
    x_power = (x0_f ** (2 * n_i)) if n_i >= 0 else 1.0
    return s * amp_f_f * amp_g_f * b_f * x_power * math.exp(2.0 * a_f * x0_f)


def compute_w_div_e2ax(amp_f: Number, amp_g: Number, b: Number, x0: Number, n: int, order_type: int) -> float:
    """
    Compute the normalized quantity:
      W(x0) / e^(2 a x0) = s * amp_f * amp_g * b * x0^(2 n)
    independent of 'a' and 'phi'.
    """
    s = 1 if int(order_type) == 0 else -1
    amp_f_f = float(amp_f)
    amp_g_f = float(amp_g)
    b_f = float(b)
    x0_f = float(x0)
    n_i = int(n)
    x_power = (x0_f ** (2 * n_i)) if n_i >= 0 else 1.0
    return s * amp_f_f * amp_g_f * b_f * x_power


def canonical_float(x: Number, decimals: int = 6) -> str:
    """
    Format a number into a canonical fixed-decimal string with exactly `decimals` digits.
    Use ROUND_HALF_UP to match standard '四舍五入'. Normalize negative zero to positive zero.
    """
    if decimals < 0:
        raise ValueError('decimals must be non-negative')
    d = Decimal(str(float(x)))
    quant = Decimal('1e-{0}'.format(decimals))
    q = d.quantize(quant, rounding=ROUND_HALF_UP)
    if q == 0:
        # force positive zero with exact decimals
        return str(Decimal('0').quantize(quant))
    return str(q)


def verify_fixed_decimals_format(ans_string: str, decimals: int) -> bool:
    """
    Verify the answer is a fixed-decimal numeric string:
      - optional leading minus
      - at least one digit before decimal point
      - exactly `decimals` digits after decimal point
      - no spaces, no units, no scientific notation
    """
    try:
        s = str(ans_string)
        if 'e' in s.lower():
            return False
        if ' ' in s:
            return False
        if s.count('.') != 1:
            return False
        neg = 1 if s.startswith('-') else 0
        body = s[neg:]
        left, right = body.split('.')
        if not left.isdigit():
            return False
        if len(right) != int(decimals):
            return False
        # parseability check
        float(s)
        return True
    except Exception:
        return False


def verify_wronskian_general(
    amp_f: Number,
    amp_g: Number,
    a: Number,
    b: Number,
    x0: Number,
    n: int,
    order_type: int,
    ans_string: str,
    decimals: int = 6
) -> bool:
    """
    Verify canonical string for W(f,g)(x0) matches the computed value.
    """
    try:
        w = compute_wronskian_general(amp_f, amp_g, a, b, x0, n, order_type)
        canon = canonical_float(w, decimals)
        return ans_string == canon
    except Exception:
        return False


def verify_w_div_e2ax(
    amp_f: Number,
    amp_g: Number,
    b: Number,
    x0: Number,
    n: int,
    order_type: int,
    ans_string: str,
    decimals: int = 6
) -> bool:
    """
    Verify canonical string for W(x0)/e^(2 a x0) matches the computed value.
    """
    try:
        w_norm = compute_w_div_e2ax(amp_f, amp_g, b, x0, n, order_type)
        canon = canonical_float(w_norm, decimals)
        return ans_string == canon
    except Exception:
        return False


def verify_puzzle_uniqueness(amp_f: Number, amp_g: Number, b: Number, x0: Number, n: int) -> bool:
    """
    Guard for non-degenerate scenario:
      - b != 0
      - if n > 0 then x0 != 0
      - amp_f > 0 and amp_g > 0
    """
    try:
        b_f = float(b)
        x0_f = float(x0)
        n_i = int(n)
        af = float(amp_f)
        ag = float(amp_g)
        if b_f == 0.0:
            return False
        if n_i > 0 and abs(x0_f) < 1e-9:
            return False
        if af <= 0.0 or ag <= 0.0:
            return False
        return True
    except Exception:
        return False


def compute_scale_ratio(kappa: int) -> int:
    """
    For g̃(x) = kappa * g(x), W(f, g̃) = kappa * W(f, g). Ratio = kappa.
    """
    return int(kappa)


def verify_scale_ratio(kappa: int, ans: Union[str, Number]) -> bool:
    """
    Verify the ratio equals kappa.
    """
    try:
        s = str(ans).strip()
        return s == str(int(kappa))
    except Exception:
        return False


def compute_alpha_beta(amp_relation: int, order_type: int, phi_num: int, n: int) -> Tuple[int, int]:
    """
    Hidden rule used internally to generate (alpha, beta).
      - base_alpha = 1 if amp_relation==0 else 2
      - sigma = (-1)^(n + order_type)
      - alpha = base_alpha * sigma
      - beta = 1 + ((abs(phi_num) + n + order_type) % 3)
    """
    base_alpha = 1 if int(amp_relation) == 0 else 2
    parity = (int(n) + int(order_type)) % 2
    sigma = 1 if parity == 0 else -1
    alpha = base_alpha * sigma
    beta = 1 + ((abs(int(phi_num)) + int(n) + int(order_type)) % 3)
    return alpha, beta


def compute_gamma_delta(alpha: int, beta: int) -> Tuple[int, int]:
    """
    Generate (gamma, delta) for the second linear combination k(x) = gamma f(x) + delta g(x).
      gamma = beta + 1
      delta = alpha + 2
    """
    return int(beta) + 1, int(alpha) + 2


def compute_linear_combo_pair_ratio(alpha: int, beta: int, gamma: int, delta: int) -> int:
    """
    For h = alpha f + beta g and k = gamma f + delta g:
      W(h, k) = (alpha * delta - beta * gamma) * W(f, g).
    Ratio = alpha * delta - beta * gamma.
    """
    a = int(alpha)
    b = int(beta)
    c = int(gamma)
    d = int(delta)
    return a * d - b * c


def verify_linear_combo_pair_ratio(alpha: int, beta: int, gamma: int, delta: int, ans: Union[str, Number]) -> bool:
    """
    Verify the pair ratio equals (alpha * delta - beta * gamma).
    """
    try:
        expected = compute_linear_combo_pair_ratio(alpha, beta, gamma, delta)
        s = str(ans).strip()
        return s == str(expected)
    except Exception:
        return False