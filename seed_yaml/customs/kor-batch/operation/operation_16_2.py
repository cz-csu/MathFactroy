# operation_16_8.py
import math
import random
from typing import List, Tuple

def fixed_list_range(start: int, end: int) -> List[int]:
    """Return list [start, start+1, ..., end], inclusive."""
    if start > end:
        start, end = end, start
    return list(range(int(start), int(end) + 1))

def rand_unique_list(pool: List[int], k: int) -> List[int]:
    """Sample k distinct elements from pool; if k > len(pool) sample all."""
    if k <= 0:
        return []
    if k > len(pool):
        k = len(pool)
    return random.sample(pool, k)

def rand_int_list(n: int, low: int, high: int) -> List[int]:
    """Generate n random integers in [low, high], allowing duplicates."""
    if n <= 0:
        return []
    if low > high:
        low, high = high, low
    return [random.randint(low, high) for _ in range(n)]

def format_poly_text(coeffs: List[int], powers: List[int], c0: int) -> str:
    """
    Format polynomial text in Chinese, e.g., '3·t^2 + 2·t^1 + 5'.
    Terms are shown in descending order of power for readability.
    """
    pairs = list(zip(coeffs, powers))
    pairs.sort(key=lambda cp: cp[1], reverse=True)
    terms = [f"{c}·t^{p}" for c, p in pairs]
    if c0 != 0 or not terms:
        terms.append(str(c0))
    return " + ".join(terms)

def format_upper_text_general(upper_type: int, m: int, e: int, n: int) -> str:
    """
    Format upper bound text for the chosen template:
      0: m·y^e + n
      1: m·y + n
      2: m·y^2 + n
    """
    if upper_type == 0:
        return f"{m}·y^{e} + {n}"
    elif upper_type == 1:
        return f"{m}·y + {n}"
    else:
        return f"{m}·y^2 + {n}"

def format_g_text_general(g_type: int, a: int, b: int) -> str:
    """
    Format g(x) text by type:
      0: g(x) = 开方(a·x+b)
      1: g(x) = a·x+b
      2: g(x) = a·x^2+b
    """
    if g_type == 0:
        return f"开方({a}·x+{b})"
    elif g_type == 1:
        return f"{a}·x+{b}"
    else:
        return f"{a}·x^2+{b}"

def format_comp_text(comp_order: int) -> str:
    """
    Composition text:
      0: 先算g再代入f 即 f在g之后
      1: 先算f再代入g 即 g在f之后
    """
    return "f在g之后" if comp_order == 0 else "g在f之后"

def g_eval_by_type(x: float, g_type: int, a: int, b: int) -> float:
    """
    Evaluate g(x) by type:
      0: sqrt(a*x + b)
      1: a*x + b
      2: a*x^2 + b
    """
    if g_type == 0:
        val = a * x + b
        if val < 0:
            raise ValueError("Domain error: a*x + b must be nonnegative for sqrt.")
        return math.sqrt(val)
    elif g_type == 1:
        return a * x + b
    else:
        return a * (x ** 2) + b

def upper_value(y: float, upper_type: int, m: int, e: int, n: int) -> float:
    """
    Build the integral upper bound:
      0: m*y^e + n
      1: m*y + n
      2: m*y^2 + n
    """
    if upper_type == 0:
        return m * (y ** e) + n
    elif upper_type == 1:
        return m * y + n
    else:
        return m * (y ** 2) + n

def _integrand_value(t: float, coeffs: List[int], powers: List[int], c0: int) -> float:
    """P(t) = Σ c_i * t^{p_i} + c0"""
    s = 0.0
    for c, p in zip(coeffs, powers):
        s += c * (t ** p)
    s += c0
    return s

def integral_poly_0_to_T(coeffs: List[int], powers: List[int], c0: int, T: float) -> float:
    """
    Compute ∫_0^T [Σ c_i * t^{p_i} + c0] dt analytically.
    Result: Σ c_i * T^{p_i+1} / (p_i+1) + c0 * T
    """
    total = 0.0
    for c, p in zip(coeffs, powers):
        total += c * (T ** (p + 1)) / float(p + 1)
    total += c0 * T
    return float(total)

def abs_diff(v1: float, v2: float) -> float:
    """Absolute difference."""
    return v1 - v2 if v1 >= v2 else v2 - v1

# -----------------------
# New dynamic-rule helpers
# -----------------------
def sum_list(lst: List[int]) -> int:
    """Sum a list of integers."""
    s = 0
    for x in lst:
        s += int(x)
    return s

def effective_e(coeffs: List[int], c0: int, e: int) -> int:
    """If sum(coeffs)+c0 is odd, return e+1; otherwise e."""
    S = sum_list(coeffs) + int(c0)
    return int(e + 1) if (S % 2 == 1) else int(e)

def effective_n(b: int, n: int, m: int) -> int:
    """If b is divisible by 3, return n+m; otherwise n."""
    return int(n + m) if (int(b) % 3 == 0) else int(n)

def effective_g_type(coeffs: List[int], c0: int, g_type: int) -> int:
    """If sum(coeffs)+c0 is odd, rotate g_type forward by one (0→1→2→0); otherwise unchanged."""
    S = sum_list(coeffs) + int(c0)
    return int((g_type + 1) % 3) if (S % 2 == 1) else int(g_type)

def format_rule_text_general() -> str:
    """
    Return human-facing mapping and rule explanation so players can compute after rules.
    """
    return (
        "参数编号映射如下 g类型编号0对应开方(a·x+b) 1对应a·x+b 2对应a·x^2+b 上限类型编号0对应m·y^e+n 1对应m·y+n 2对应m·y^2+n "
        "令S为P(t)中所有项的系数与常数项之和 若S为奇数则将指数e替换为e+1 并将g的类型沿编号循环前移一步 即0到1到2到0 "
        "同时若b可被3整除则上限的常量项n增加m 否则不变 注意若上限类型为m·y+n或m·y^2+n则e的调整不改变用于积分的上限 "
        "但e的生效值仍需计入列表B 最终用于积分的上限如为负则取其绝对值"
    )

# -----------------------
# Rule-aware evaluators
# -----------------------
def evaluate_composed_general(x: int, g_type: int, a: int, b: int,
                              m: int, n: int, e: int, upper_type: int, comp_order: int,
                              coeffs: List[int], powers: List[int], c0: int) -> float:
    """
    General composition evaluation:
      comp_order=0: f∘g. Compute y=g(x), upper=Upper(y), then ∫_0^upper P(t) dt.
      comp_order=1: g∘f. Compute y=f(x), then g(y).
    """
    if comp_order == 0:
        y = g_eval_by_type(float(x), g_type, a, b)
        upper = upper_value(y, upper_type, m, e, n)
        if upper < 0:
            upper = abs(upper)
        return integral_poly_0_to_T(coeffs, powers, c0, upper)
    else:
        y = upper_value(float(x), upper_type, m, e, n)
        if y < 0:
            y = abs(y)
        fx = integral_poly_0_to_T(coeffs, powers, c0, y)
        return g_eval_by_type(fx, g_type, a, b)

def evaluate_composed_with_rules(x: int, g_type: int, a: int, b: int,
                                 m: int, n: int, e: int, upper_type: int, comp_order: int,
                                 coeffs: List[int], powers: List[int], c0: int) -> float:
    """
    Apply dynamic rules to get effective parameters, then evaluate composition.
    """
    g_eff = effective_g_type(coeffs, c0, g_type)
    e_eff = effective_e(coeffs, c0, e)
    n_eff = effective_n(b, n, m)
    return evaluate_composed_general(x, g_eff, a, b, m, n_eff, e_eff, upper_type, comp_order, coeffs, powers, c0)

def evaluate_composed_numeric_general(x: int, g_type: int, a: int, b: int,
                                      m: int, n: int, e: int, upper_type: int, comp_order: int,
                                      coeffs: List[int], powers: List[int], c0: int,
                                      slices: int = 400) -> float:
    """
    Numeric evaluation for general composition (Simpson's rule).
    """
    if comp_order == 0:
        y = g_eval_by_type(float(x), g_type, a, b)
        upper = upper_value(y, upper_type, m, e, n)
        if upper < 0:
            upper = abs(upper)
        N = max(2, slices)
        if N % 2 == 1:
            N += 1
        h = upper / N
        total = _integrand_value(0.0, coeffs, powers, c0) + _integrand_value(upper, coeffs, powers, c0)
        for i in range(1, N):
            t = i * h
            coef = 4 if i % 2 == 1 else 2
            total += coef * _integrand_value(t, coeffs, powers, c0)
        return total * h / 3.0
    else:
        y = upper_value(float(x), upper_type, m, e, n)
        if y < 0:
            y = abs(y)
        N = max(2, slices)
        if N % 2 == 1:
            N += 1
        h = y / N
        total = _integrand_value(0.0, coeffs, powers, c0) + _integrand_value(y, coeffs, powers, c0)
        for i in range(1, N):
            t = i * h
            coef = 4 if i % 2 == 1 else 2
            total += coef * _integrand_value(t, coeffs, powers, c0)
        fx_num = total * h / 3.0
        return g_eval_by_type(fx_num, g_type, a, b)

def evaluate_composed_numeric_with_rules(x: int, g_type: int, a: int, b: int,
                                         m: int, n: int, e: int, upper_type: int, comp_order: int,
                                         coeffs: List[int], powers: List[int], c0: int,
                                         slices: int = 400) -> float:
    """
    Numeric evaluation after applying dynamic rules.
    """
    g_eff = effective_g_type(coeffs, c0, g_type)
    e_eff = effective_e(coeffs, c0, e)
    n_eff = effective_n(b, n, m)
    return evaluate_composed_numeric_general(x, g_eff, a, b, m, n_eff, e_eff, upper_type, comp_order, coeffs, powers, c0, slices=slices)

# -----------------------
# Assertions and checks
# -----------------------
def close_check_general(x: int, g_type: int, a: int, b: int,
                        m: int, n: int, e: int, upper_type: int, comp_order: int,
                        coeffs: List[int], powers: List[int], c0: int, eps: float) -> bool:
    """
    General: Check closeness between analytic and numeric composition within eps.
    """
    v_ana = evaluate_composed_general(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0)
    v_num = evaluate_composed_numeric_general(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0, slices=400)
    return abs_diff(v_ana, v_num) <= float(eps)

def close_check_rules_general(x: int, g_type: int, a: int, b: int,
                              m: int, n: int, e: int, upper_type: int, comp_order: int,
                              coeffs: List[int], powers: List[int], c0: int, eps: float) -> bool:
    """
    Check closeness for rule-adjusted analytic vs numeric within eps.
    """
    v_ana = evaluate_composed_with_rules(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0)
    v_num = evaluate_composed_numeric_with_rules(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0, slices=400)
    return abs_diff(v_ana, v_num) <= float(eps)

def uniqueness_check_general(x: int, g_type: int, a: int, b: int,
                             m: int, n: int, e: int, upper_type: int, comp_order: int,
                             coeffs: List[int], powers: List[int], c0: int) -> bool:
    """
    Lightweight local injectivity check around x:
    Evaluate at x-1, x, x+1 (clamped at 0 when needed) and ensure distinct outputs.
    """
    pts = []
    for dx in (-1, 0, 1):
        xi = int(x) + dx
        if xi < 0:
            xi = 0
        try:
            val = evaluate_composed_with_rules(xi, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0)
            pts.append(val)
        except Exception:
            return False
    return (pts[0] != pts[1]) and (pts[1] != pts[2]) and (pts[0] != pts[2])

def compute_upper_after_rules(x: int, g_type: int, a: int, b: int,
                              m: int, n: int, e: int, upper_type: int, comp_order: int,
                              coeffs: List[int], powers: List[int], c0: int) -> float:
    """
    Return the actual upper bound U used in the integral under rules:
      - If comp_order=0 (f∘g): U = Upper(g_eff(x))
      - If comp_order=1 (g∘f): U = Upper(x), the upper used inside f(x)
    """
    g_eff = effective_g_type(coeffs, c0, g_type)
    e_eff = effective_e(coeffs, c0, e)
    n_eff = effective_n(b, n, m)
    if comp_order == 0:
        y = g_eval_by_type(float(x), g_eff, a, b)
        U = upper_value(y, upper_type, m, e_eff, n_eff)
    else:
        U = upper_value(float(x), upper_type, m, e_eff, n_eff)
    if U < 0:
        U = abs(U)
    return float(U)

def upper_consistency_check_general(x: int, g_type: int, a: int, b: int,
                                    m: int, n: int, e: int, upper_type: int, comp_order: int,
                                    coeffs: List[int], powers: List[int], c0: int, eps: float) -> bool:
    """
    Verify that using the computed U inside the integral reproduces the same analytic result.
    """
    U = compute_upper_after_rules(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0)
    if comp_order == 0:
        v_int = integral_poly_0_to_T(coeffs, powers, c0, U)
        v_ana = evaluate_composed_with_rules(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0)
        return abs_diff(v_int, v_ana) <= float(eps)
    else:
        g_eff = effective_g_type(coeffs, c0, g_type)
        fx = integral_poly_0_to_T(coeffs, powers, c0, U)
        v_ana = evaluate_composed_with_rules(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0)
        v_cons = g_eval_by_type(fx, g_eff, a, b)
        return abs_diff(v_cons, v_ana) <= float(eps)

def check_effective_params_list(params: List[int]) -> bool:
    """
    Basic validation on [g_type_eff, e_eff, n_eff].
    """
    if not isinstance(params, list):
        return False
    if len(params) != 3:
        return False
    gt, ee, nn = params
    try:
        gt = int(gt)
        ee = int(ee)
        nn = int(nn)
    except Exception:
        return False
    if gt < 0 or gt > 2:
        return False
    if ee < 1:
        return False
    if nn < 0:
        return False
    return True

def final_assertion_general(x: int, g_type: int, a: int, b: int,
                            m: int, n: int, e: int, upper_type: int, comp_order: int,
                            coeffs: List[int], powers: List[int], c0: int, eps: float) -> bool:
    """
    Composite assertion: numeric-analytic closeness AND local uniqueness-injectivity.
    """
    return close_check_rules_general(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0, eps) and \
           uniqueness_check_general(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0)

def format_float_fixed(value: float, prec: int) -> str:
    """Format float with exactly prec decimal places as string."""
    if prec < 0:
        prec = 0
    fmt = "{:." + str(prec) + "f}"
    return fmt.format(float(value))

# -----------------------
# New helpers for answer formatting
# -----------------------
def _format_list_compact_int(lst: List[int]) -> str:
    """Format integer list as [a,b,c] without spaces."""
    return "[" + ",".join(str(int(x)) for x in lst) + "]"

def build_answer_string_general(x: int, g_type: int, a: int, b: int,
                                m: int, n: int, e: int, upper_type: int, comp_order: int,
                                coeffs: List[int], powers: List[int], c0: int, prec: int) -> str:
    """
    Build final answer string 'A====[g_type_eff,e_eff,n_eff]====C'
    where:
      A = formatted evaluate_composed_with_rules(...)
      B = compact list of effective params [g_type_eff, e_eff, n_eff]
      C = formatted compute_upper_after_rules(...)
    """
    A = format_float_fixed(
        evaluate_composed_with_rules(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0),
        prec
    )
    B_list = [
        effective_g_type(coeffs, c0, g_type),
        effective_e(coeffs, c0, e),
        effective_n(b, n, m)
    ]
    B = _format_list_compact_int(B_list)
    C = format_float_fixed(
        compute_upper_after_rules(x, g_type, a, b, m, n, e, upper_type, comp_order, coeffs, powers, c0),
        prec
    )
    return A + "====" + B + "====" + C

# -----------------------
# New helper: format parameter summary for clarity in desc
# -----------------------
def format_param_text(a: int, b: int, m: int, n: int, e: int,
                      upper_type: int, g_type: int, comp_order: int,
                      x: int, prec: int) -> str:
    """
    Return a compact parameter summary for human readers.
    """
    return (
        f"a={int(a)} b={int(b)} m={int(m)} n={int(n)} e={int(e)} "
        f"g类型={int(g_type)} 上限类型={int(upper_type)} 复合顺序={'f在g之后' if int(comp_order)==0 else 'g在f之后'} "
        f"x={int(x)} 保留位数={int(prec)}"
    )

# -----------------------
# New helper: example answer string matching prec
# -----------------------
def format_example_answer(prec: int) -> str:
    """
    Build an example answer string consistent with required decimal places:
    e.g., '0.000====[1,2,3]====0.000' when prec=3.
    """
    a = format_float_fixed(0.0, prec)
    c = format_float_fixed(0.0, prec)
    return a + "====[1,2,3]====" + c