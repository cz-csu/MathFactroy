# operation_21_5.py
import math
from typing import Tuple, List

PI = math.pi

def _J1(r: float) -> float:
    """
    Baseline primitive (alpha=1):
    J1(r) = ∫ r^2 e^{-r^2} dr = (sqrt(pi)/4) * erf(r) - 0.5 * r * e^{-r^2}
    """
    return (math.sqrt(math.pi) / 4.0) * math.erf(r) - 0.5 * r * math.exp(-r * r)

def _J1_alpha(r: float, alpha: float) -> float:
    """
    J1_alpha(r) = ∫ r^2 e^{-alpha * r^2} dr
                = (sqrt(pi) / (4 * alpha^(3/2))) * erf(sqrt(alpha) * r)
                  - (r / (2 * alpha)) * e^{-alpha * r^2}
    """
    sqrt_alpha = math.sqrt(alpha)
    return (math.sqrt(math.pi) / (4.0 * (alpha ** 1.5))) * math.erf(sqrt_alpha * r) - (r / (2.0 * alpha)) * math.exp(-alpha * r * r)

def _J3_alpha(r: float, alpha: float) -> float:
    """
    J3_alpha(r) = ∫ r^3 e^{-alpha * r^2} dr
                = -(r^2 * e^{-alpha * r^2}) / (2 * alpha) - e^{-alpha * r^2} / (2 * alpha^2)
    """
    return -(r * r * math.exp(-alpha * r * r)) / (2.0 * alpha) - math.exp(-alpha * r * r) / (2.0 * (alpha ** 2))

# -----------------------------
# Formatting helpers
# -----------------------------
def _format_number(x: float, digits: int) -> str:
    """
    Format a float to a fixed number of decimal places with no scientific notation.
    Also normalize negative zero to zero.
    """
    threshold = 10 ** (-digits)
    if abs(x) < threshold:
        x = 0.0
    s = f"{x:.{digits}f}"
    if s.startswith("-0."):
        s = s.replace("-0.", "0.", 1)
    return s

def _format_list(nums: List[float], digits: int) -> str:
    return "[" + ", ".join(_format_number(v, digits) for v in nums) + "]"

# -----------------------------
# Legacy baseline (alpha=1)
# -----------------------------
def compute_f_integral_and_partials(R1: float, R2: float, theta1: float, theta2: float, a: float, b: float) -> Tuple[float, float, float]:
    """
    Legacy function: alpha=1, phi=0, no c-term.
    Compute I, dI/da, dI/db for f(x,y) = exp(-(x^2+y^2)) * (1 + a*x + b*y) on the polar sector.
    """
    dtheta = theta2 - theta1
    sin_diff = math.sin(theta2) - math.sin(theta1)
    cos_diff = math.cos(theta1) - math.cos(theta2)
    delta_J1 = _J1(R2) - _J1(R1)

    base_term = 0.5 * (math.exp(-R1 * R1) - math.exp(-R2 * R2)) * dtheta
    dIda = delta_J1 * sin_diff
    dIdb = delta_J1 * cos_diff
    I = base_term + a * dIda + b * dIdb

    return (I, dIda, dIdb)

def compute_f_integral_and_partials_rounded(R1: float, R2: float, theta1: float, theta2: float, a: float, b: float, digits: int = 6) -> List[float]:
    """
    Legacy rounded output: [I, dI_da, dI_db] as numeric list (kept for compatibility).
    """
    I, dIda, dIdb = compute_f_integral_and_partials(R1, R2, theta1, theta2, a, b)
    return [round(I, digits), round(dIda, digits), round(dIdb, digits)]

def compute_base_and_delta_rounded(R1: float, R2: float, theta1: float, theta2: float, digits: int = 6) -> List[float]:
    """
    Legacy rounded output: [base_term, delta_J1] with alpha=1 as numeric list.
    """
    dtheta = theta2 - theta1
    base_term = 0.5 * (math.exp(-R1 * R1) - math.exp(-R2 * R2)) * dtheta
    delta_J1 = _J1(R2) - _J1(R1)
    return [round(base_term, digits), round(delta_J1, digits)]

def compute_grad_norm_rounded(R1: float, R2: float, theta1: float, theta2: float, a: float, b: float, digits: int = 6) -> float:
    """
    Legacy rounded output: ||grad I|| over a,b as numeric float.
    """
    _, dIda, dIdb = compute_f_integral_and_partials(R1, R2, theta1, theta2, a, b)
    norm = math.sqrt(dIda * dIda + dIdb * dIdb)
    return round(norm, digits)

# -----------------------------
# Generalized model (extended)
# -----------------------------
def compute_f_integral_and_partials_variant(R1: float, R2: float, theta1: float, theta2: float,
                                            a: float, b: float, c: float,
                                            alpha: float, phi: float,
                                            include_c: bool,
                                            kappa: float,
                                            beta: float) -> Tuple[float, float, float]:
    """
    Generalized model with anisotropy kappa and base-term modifier beta:
      f(x,y) = exp(-alpha * r^2) * [1 + kappa * a * x' + (b / kappa) * y' + c * r^2 * I_c]
      x' = r * cos(theta - phi), y' = r * sin(theta - phi)
      Domain: R1 <= r <= R2, theta1 <= theta <= theta2
    """
    dtheta = theta2 - theta1
    sin_diff = math.sin(theta2) - math.sin(theta1)
    cos_diff = math.cos(theta1) - math.cos(theta2)

    base_term = (dtheta / (2.0 * alpha)) * (math.exp(-alpha * R1 * R1) - math.exp(-alpha * R2 * R2))
    base_beta = base_term * (1.0 - math.exp(-beta * (R2 - R1)))
    delta_J1 = _J1_alpha(R2, alpha) - _J1_alpha(R1, alpha)
    c_term = dtheta * c * (_J3_alpha(R2, alpha) - _J3_alpha(R1, alpha)) if include_c else 0.0

    dIda = kappa * delta_J1 * (math.cos(phi) * sin_diff + math.sin(phi) * cos_diff)
    dIdb = (1.0 / kappa) * delta_J1 * (-math.sin(phi) * sin_diff + math.cos(phi) * cos_diff)
    I = base_beta + c_term + a * dIda + b * dIdb
    return (I, dIda, dIdb)

def compute_f_integral_and_partials_variant_rounded(R1: float, R2: float, theta1: float, theta2: float,
                                                    a: float, b: float, c: float,
                                                    alpha: float, phi: float,
                                                    include_c: bool,
                                                    kappa: float,
                                                    beta: float,
                                                    digits: int = 6) -> str:
    """
    Returns a formatted string "[I, dI_da, dI_db]" with fixed 'digits' decimals and no scientific notation.
    """
    I, dIda, dIdb = compute_f_integral_and_partials_variant(R1, R2, theta1, theta2, a, b, c, alpha, phi, include_c, kappa, beta)
    return _format_list([I, dIda, dIdb], digits)

def compute_base_and_delta_variant_rounded(R1: float, R2: float, theta1: float, theta2: float,
                                           alpha: float,
                                           beta: float,
                                           digits: int = 6) -> str:
    """
    Returns a formatted string "[base_term_beta, delta_J1_alpha]" with fixed 'digits' decimals and no scientific notation:
      base_term    = (dtheta / (2 * alpha)) * (e^{-alpha R1^2} - e^{-alpha R2^2})
      base_beta    = base_term * (1 - e^{-beta * (R2 - R1)})
      delta_J1_alpha = J1_alpha(R2) - J1_alpha(R1)
    """
    dtheta = theta2 - theta1
    base_term = (dtheta / (2.0 * alpha)) * (math.exp(-alpha * R1 * R1) - math.exp(-alpha * R2 * R2))
    base_beta = base_term * (1.0 - math.exp(-beta * (R2 - R1)))
    delta_J1 = _J1_alpha(R2, alpha) - _J1_alpha(R1, alpha)
    return _format_list([base_beta, delta_J1], digits)

def compute_grad_norm_variant_rounded(R1: float, R2: float, theta1: float, theta2: float,
                                      alpha: float, phi: float,
                                      kappa: float,
                                      digits: int = 6) -> str:
    """
    Returns a formatted string for ||grad I|| = sqrt( (dI/da)^2 + (dI/db)^2 ) with fixed 'digits' decimals and no scientific notation.
    """
    dtheta = theta2 - theta1
    sin_diff = math.sin(theta2) - math.sin(theta1)
    cos_diff = math.cos(theta1) - math.cos(theta2)
    delta_J1 = _J1_alpha(R2, alpha) - _J1_alpha(R1, alpha)

    dIda = kappa * delta_J1 * (math.cos(phi) * sin_diff + math.sin(phi) * cos_diff)
    dIdb = (1.0 / kappa) * delta_J1 * (-math.sin(phi) * sin_diff + math.cos(phi) * cos_diff)
    norm = math.sqrt(dIda * dIda + dIdb * dIdb)
    return _format_number(norm, digits)

# -----------------------------
# Validation and description
# -----------------------------
def validate_params(R1: float, R2: float, theta1: float, theta2: float) -> bool:
    """
    Basic geometry:
      - radii positive and R2 > R1
      - angles within [-pi, pi], theta2 > theta1
      - angular span >= 0.3 rad (to avoid degeneracy)
    """
    if not (R1 > 0.0 and R2 > 0.0 and R2 > R1):
        return False
    if not (-PI <= theta1 <= PI and -PI <= theta2 <= PI and theta2 > theta1):
        return False
    if (theta2 - theta1) < 0.3:
        return False
    return True

def validate_params_extended(R1: float, R2: float, theta1: float, theta2: float, alpha: float) -> bool:
    """
    Extended validation for generalized model:
      - validate_params checks basic sector geometry
      - alpha > 0, alpha <= 10
    """
    if not validate_params(R1, R2, theta1, theta2):
        return False
    if not (alpha > 0.0 and alpha <= 10.0):
        return False
    return True

def validate_params_full(R1: float, R2: float, theta1: float, theta2: float,
                         alpha: float, kappa: float, beta: float, digits: int, phi: float) -> bool:
    """
    Full-range validation for all key parameters to ensure robust generation:
      - geometry via validate_params
      - alpha > 0
      - kappa in (0, 10]
      - beta in [0, 10]
      - digits in [1, 12]
      - phi in [-pi, pi]
    """
    if not validate_params_extended(R1, R2, theta1, theta2, alpha):
        return False
    if not (kappa > 0.0 and kappa <= 10.0):
        return False
    if not (beta >= 0.0 and beta <= 10.0):
        return False
    if not (isinstance(digits, int) and 1 <= digits <= 12):
        return False
    if not (-PI <= phi <= PI):
        return False
    return True

def validate_uniqueness_extended(R1: float, R2: float, theta1: float, theta2: float,
                                 a: float, b: float, c: float,
                                 alpha: float, phi: float,
                                 include_c: bool,
                                 kappa: float,
                                 beta: float,
                                 digits: int) -> bool:
    """
    Numeric uniqueness guard:
      - ensure delta_J1 != 0 (avoid linear parts collapsing)
      - ensure gradient norm > tiny threshold after anisotropy (avoid flat sensitivity)
      - ensure after rounding to 'digits', [I, dI_da, dI_db] are not all zeros
      - ensure base_term_beta magnitude is not trivially zero
    """
    dtheta = theta2 - theta1
    if dtheta < 0.3:
        return False
    delta_J1 = _J1_alpha(R2, alpha) - _J1_alpha(R1, alpha)
    if abs(delta_J1) < 1e-12:
        return False

    I, dIda, dIdb = compute_f_integral_and_partials_variant(R1, R2, theta1, theta2, a, b, c, alpha, phi, include_c, kappa, beta)
    norm = math.sqrt(dIda * dIda + dIdb * dIdb)
    if norm < 1e-8:
        return False

    ri, rda, rdb = round(I, digits), round(dIda, digits), round(dIdb, digits)
    if abs(ri) < 10 ** (-digits) and abs(rda) < 10 ** (-digits) and abs(rdb) < 10 ** (-digits):
        return False

    base_term = (dtheta / (2.0 * alpha)) * (math.exp(-alpha * R1 * R1) - math.exp(-alpha * R2 * R2))
    base_beta = base_term * (1.0 - math.exp(-beta * (R2 - R1)))
    if abs(base_beta) < 1e-12:
        return False

    return True

def build_desc_prefix(alpha: float, phi: float, f_variant: int, include_c: bool) -> str:
    """
    Original concise prefix (kept for backward compatibility).
    """
    parts = []
    parts.append(f"函数族采用 exp 负号 α 乘 r 的二次 即 exp 负号 {alpha} 乘 r 的平方")
    parts.append(f"线性项在旋转角 φ = {phi} 下采用坐标 x 撇 与 y 撇 其中 x 撇 等于 x 乘 cos φ 加 y 乘 sin φ y 撇 等于 负号 x 乘 sin φ 加 y 乘 cos φ")
    if include_c:
        parts.append("同时加入径向二次项 c 乘 r 的平方")
    else:
        parts.append("不加入径向二次项")
    parts.append(f"本题使用的模板编号为 {f_variant}")
    return "；".join(parts)

def build_desc_prefix_extended(alpha: float, phi: float, f_variant: int, include_c: bool,
                               kappa: float, beta: float) -> str:
    """
    Extended human-readable Chinese prefix describing rotation, anisotropy and base modifier.
    No quotes in returned text. Also clarifies geometry and I_c rule.
    """
    parts = []
    parts.append(f"函数族采用 exp 负号 α 乘 r 的二次 即 exp 负号 {alpha} 乘 r 的平方")
    parts.append(f"在线性项中采用旋转坐标 x 撇 与 y 撇 旋转角为 φ 等于 {phi} x 撇 等于 r 乘 cos 括号 θ 减 φ 括号 y 撇 等于 r 乘 sin 括号 θ 减 φ 括号")
    parts.append(f"各向异性系数 κ 等于 {kappa} 其作用为 a 对应项按 κ 缩放 b 对应项按 一除以 κ 缩放")
    parts.append(f"基础项引入修正因子 β 等于 {beta} 其效果等价于将基础项乘以 一减 exp 负号 β 乘 括号 R2 减 R1 括号")
    parts.append("几何条件满足 R2 大于 R1 且 θ2 大于 θ1")
    parts.append(f"I_c 的取值规则为 若 include_c 为真则 I_c 等于 1 否则 I_c 等于 0 当前 I_c 为 {1 if include_c else 0}")
    parts.append(f"本题使用的模板编号为 {f_variant}")
    return "；".join(parts)

# -----------------------------
# Answer format validators
# -----------------------------
def check_number_format(s: str, digits: int) -> bool:
    """
    Check a numeric string has exactly 'digits' decimals, no scientific notation, no spaces.
    Example: '0.123456' for digits=6
    """
    if not isinstance(s, str):
        return False
    if "e" in s.lower():
        return False
    if " " in s:
        return False
    if s.count(".") != 1:
        return False
    left, right = s.split(".")
    if len(right) != digits:
        return False
    if left == "" or any(ch not in "-0123456789" for ch in left):
        return False
    if any(ch not in "0123456789" for ch in right):
        return False
    return True

def check_list_format(s: str, n: int, digits: int) -> bool:
    """
    Check a list string like '[x1, x2, ...]' has n numbers,
    each with exactly 'digits' decimals, single space after comma, no extra spaces, no scientific notation.
    """
    if not isinstance(s, str):
        return False
    if len(s) < 3:
        return False
    if s[0] != "[" or s[-1] != "]":
        return False
    inner = s[1:-1]
    parts = inner.split(", ")
    if len(parts) != n:
        return False
    if ",  " in inner or ",," in inner:
        return False
    for p in parts:
        if " " in p:
            return False
        if not check_number_format(p, digits):
            return False
    return True