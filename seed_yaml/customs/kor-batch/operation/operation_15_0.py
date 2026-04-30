# operation_15_0.py
import random
import re
from typing import List, Tuple, Literal

# ----------------------------
# Random choices for g type and rule type
# ----------------------------
def choose_g_type() -> str:
    """
    Randomly choose the form of g(x): 'exp', 'poly', or 'affine'.
    """
    return random.choice(['exp', 'poly', 'affine'])

def choose_rule_type() -> str:
    """
    Randomly choose derivative rule for f△g:
    - 'd1'  => first derivative: (f∘g)'(x0)
    - 'd2'  => second derivative: (f∘g)''(x0)
    - 'd2c' => curvature-compensated second derivative:
               (f∘g)''(x0) + (sum of coefficients of f) * (f∘g)'(x0)
    """
    return random.choice(['d1', 'd2', 'd2c'])

# ----------------------------
# f(x) terms generation and description
# ----------------------------
def gen_f_terms(n: int) -> List[Tuple[int, int]]:
    """
    Generate n terms for f(x), each term is (k, p) meaning k * x^p.
    k in [1,6], p in {2,3,4} with distinct exponents.
    """
    exps_pool = [2, 3, 4]
    random.shuffle(exps_pool)
    chosen_exps = exps_pool[:n]
    terms: List[Tuple[int, int]] = []
    for p in chosen_exps:
        k = random.randint(1, 6)
        terms.append((k, p))
    return terms

def sum_coeffs(f_terms: List[Tuple[int, int]]) -> int:
    """
    Sum of coefficients of f(x).
    """
    return sum(k for k, _ in f_terms)

def compute_sigma_k(f_terms: List[Tuple[int, int]]) -> int:
    """
    Return Σk for f(x).
    """
    return sum_coeffs(f_terms)

def build_f_desc(f_terms: List[Tuple[int, int]]) -> str:
    """
    Render f(x) = sum(k x^p) as a readable string like '3 x^2 + 5 x^4 + 2 x^3'.
    """
    parts = [f"{k} x^{p}" for (k, p) in f_terms]
    return " + ".join(parts)

# ----------------------------
# g(x) description
# ----------------------------
def build_g_desc(g_type: Literal['exp', 'poly', 'affine'], m: int, t: int, s: int, u: int) -> str:
    """
    Render g(x) based on type:
      - 'exp'    : 'e^(m x)'
      - 'poly'   : 't x^s + |u|' or 't x^s - |u|' with explicit sign
      - 'affine' : 't x + |u|' or 't x - |u|' with explicit sign
    """
    if g_type == 'exp':
        return f"e^({m} x)"
    sign = '+' if u >= 0 else '-'
    abs_u = abs(u)
    if g_type == 'poly':
        return f"{t} x^{s} {sign} {abs_u}"
    return f"{t} x {sign} {abs_u}"

def build_rule_desc(rule_type: Literal['d1', 'd2', 'd2c'], x0: int, sigma_k: int) -> str:
    """
    Render the rule definition sentence for f△g.
    d1  : f△g 等于 (f∘g) 的一阶导 在点 x 等于 x0 处取值
    d2  : f△g 等于 (f∘g) 的二阶导 在点 x 等于 x0 处取值
    d2c : f△g 等于 (f∘g) 的二阶导 与 系数和 sigma_k 乘以 (f∘g) 的一阶导 的和 在点 x 等于 x0 处取值
    """
    if rule_type == 'd1':
        return f"定义自定义运算 f△g 为 f 复合 g 的一阶导数 在点 x 等于 {x0} 处取值"
    elif rule_type == 'd2':
        return f"定义自定义运算 f△g 为 f 复合 g 的二阶导数 在点 x 等于 {x0} 处取值"
    else:
        return f"定义自定义运算 f△g 为曲率补偿二阶导 在点 x 等于 {x0} 处取值 即计算二阶导值后再加上系数和 {sigma_k} 乘以一阶导值"

# ----------------------------
# Point selection to avoid trivial zero-only cases
# ----------------------------
def choose_x0(g_type: str, s: int, rule_type: str) -> int:
    """
    Choose x0 from a non-zero small integer set to reduce trivial zero derivatives:
    candidates = {-3, -2, -1, 1, 2, 3}
    """
    candidates = [-3, -2, -1, 1, 2, 3]
    return random.choice(candidates)

def choose_x1(x0: int, g_type: str, s: int, rule_type: str) -> int:
    """
    Choose x1 different from x0 from the same candidate set.
    """
    candidates = [-3, -2, -1, 1, 2, 3]
    others = [v for v in candidates if v != x0]
    return random.choice(others)

# ----------------------------
# Helper: canonical formatting for exponential sums
# ----------------------------
def _format_exp_terms(terms: List[Tuple[int, int]]) -> str:
    """
    terms: list of (coeff, exponent) pairs for A*e^(B).
    Combine same exponents, drop zero coeffs, then sort by exponent ascending.
    Return a canonical no-space string like 'A*e^(B)+C*e^(D)' or 'E*e^(F)'. If empty, return '0'.
    """
    combined = {}
    for c, e in terms:
        combined[e] = combined.get(e, 0) + c
    combined = {e: c for e, c in combined.items() if c != 0}
    if not combined:
        return "0"
    items = sorted(combined.items(), key=lambda kv: kv[0])
    parts = [f"{c}*e^({e})" for e, c in items]
    return "+".join(parts)

def _parse_exp_string(ans: str) -> List[Tuple[int, int]]:
    """
    Parse a canonical exponential string 'A*e^(B)+C*e^(D)' into a list of (A,B).
    Return empty on parse failure; if ans == '0', return [].
    """
    if ans == "0":
        return []
    term_pat = r'(-?\d+)\*e\^\((-?\d+)\)'
    parts = ans.split('+')
    res: List[Tuple[int, int]] = []
    for p in parts:
        m = re.fullmatch(term_pat, p)
        if not m:
            return []
        a = int(m.group(1))
        b = int(m.group(2))
        res.append((a, b))
    return res

# ----------------------------
# Core computation
# ----------------------------
def compute_comp_derivative_value(
    f_terms: List[Tuple[int, int]],
    g_type: str, m: int, t: int, s: int, u: int,
    x0: int, rule_type: str
) -> str:
    """
    Compute canonical answer string for f△g evaluated at x = x0 with rule_type in {'d1','d2','d2c'}.
    f(x) = Σ k_i x^(p_i), p_i ∈ {2,3,4}
    g(x) ∈ {'exp','poly','affine'}.
    Returns:
      - If g is 'exp' : 'A*e^(B)+C*e^(D)' (or single 'E*e^(F)'), no spaces; if all terms cancel, return '0'
      - Else          : integer value as string
    """
    # Auxiliary for f
    def f_prime_at(v: int) -> int:
        total = 0
        for k, p in f_terms:
            total += k * p * (v ** (p - 1))
        return total

    def f_double_prime_at(v: int) -> int:
        total = 0
        for k, p in f_terms:
            total += k * p * (p - 1) * (v ** (p - 2))
        return total

    sigma_k = sum_coeffs(f_terms)

    if g_type == 'exp':
        # g(x) = e^(m x)
        if rule_type == 'd1':
            exp_terms = []
            for k, p in f_terms:
                coeff = m * k * p
                expo = p * m * x0
                exp_terms.append((coeff, expo))
            return _format_exp_terms(exp_terms)
        elif rule_type == 'd2':
            exp_terms = []
            for k, p in f_terms:
                coeff = (m ** 2) * k * (p ** 2)
                expo = p * m * x0
                exp_terms.append((coeff, expo))
            return _format_exp_terms(exp_terms)
        else:
            exp_terms = []
            for k, p in f_terms:
                coeff2 = (m ** 2) * k * (p ** 2)
                expo = p * m * x0
                exp_terms.append((coeff2, expo))
            for k, p in f_terms:
                coeff1 = sigma_k * m * k * p
                expo = p * m * x0
                exp_terms.append((coeff1, expo))
            return _format_exp_terms(exp_terms)

    elif g_type == 'poly':
        gx0 = t * (x0 ** s) + u
        gp0 = t * s * (x0 ** (s - 1))
        if rule_type == 'd1':
            val = f_prime_at(gx0) * gp0
            return str(int(val))
        elif rule_type == 'd2':
            gpp0 = t * s * (s - 1) * (x0 ** (s - 2))
            val = f_double_prime_at(gx0) * (gp0 ** 2) + f_prime_at(gx0) * gpp0
            return str(int(val))
        else:
            gpp0 = t * s * (s - 1) * (x0 ** (s - 2))
            first_val = f_prime_at(gx0) * gp0
            second_val = f_double_prime_at(gx0) * (gp0 ** 2) + f_prime_at(gx0) * gpp0
            val = second_val + sigma_k * first_val
            return str(int(val))

    else:
        # affine: g(x)=t x + u
        gx0 = t * x0 + u
        if rule_type == 'd1':
            val = t * f_prime_at(gx0)
            return str(int(val))
        elif rule_type == 'd2':
            val = (t ** 2) * f_double_prime_at(gx0)
            return str(int(val))
        else:
            first_val = t * f_prime_at(gx0)
            second_val = (t ** 2) * f_double_prime_at(gx0)
            val = second_val + sum_coeffs(f_terms) * first_val
            return str(int(val))

def compute_pair_value(
    f_terms: List[Tuple[int, int]],
    g_type: str, m: int, t: int, s: int, u: int,
    x0: int, x1: int, rule_type: str
) -> str:
    """
    Compute the two-component answer 'ans0|ans1' for x=x0 and x=x1 respectively.
    """
    a0 = compute_comp_derivative_value(f_terms, g_type, m, t, s, u, x0, rule_type)
    a1 = compute_comp_derivative_value(f_terms, g_type, m, t, s, u, x1, rule_type)
    return f"{a0}|{a1}"

# ----------------------------
# Answer format validation
# ----------------------------
def _is_single_component_valid(ans: str) -> bool:
    """
    Validate single component:
      - integer string (e.g., '-48', '0'), or
      - canonical exponential linear combination without spaces: A*e^(B)+C*e^(D) or single E*e^(F)
    """
    if ans is None or not isinstance(ans, str) or len(ans) == 0:
        return False
    if re.fullmatch(r'-?\d+', ans):
        return True
    term_pat = r'-?\d+\*e\^\(-?\d+\)'
    full_pat = rf'^{term_pat}(?:\+{term_pat})*$'
    return re.fullmatch(full_pat, ans) is not None

def is_valid_answer(ans: str) -> bool:
    """
    Validate answer format:
      - Two-component answer 'comp0|comp1' with both components valid.
      - No spaces or quotes/braces allowed.
    """
    if ans is None or not isinstance(ans, str) or len(ans) == 0:
        return False
    if any(ch in ans for ch in [' ', '{', '}', '\'', '"']):
        return False
    if '|' in ans:
        parts = ans.split('|')
        if len(parts) != 2:
            return False
        return _is_single_component_valid(parts[0]) and _is_single_component_valid(parts[1])
    # single-component not allowed for this puzzle
    return False

def is_valid_integer_answer(ans: str) -> bool:
    """
    Validate integer answer without spaces, braces, quotes.
    """
    if ans is None or not isinstance(ans, str) or len(ans) == 0:
        return False
    if any(ch in ans for ch in [' ', '{', '}', '\'', '"', '|']):
        return False
    return re.fullmatch(r'-?\d+', ans) is not None

# ----------------------------
# Uniqueness verification
# ----------------------------
def ensure_unique_answer(
    f_terms: List[Tuple[int, int]],
    g_type: str, m: int, t: int, s: int, u: int,
    x0: int, x1: int, rule_type: str, ans: str
) -> bool:
    """
    Ensure the two-component answer string is unique and canonical for the given parameters.
    - Recompute answer(s) and compare equality.
    - Reject any answer that contains spaces, braces or quotes.
    - For exponential components: check strict ascending exponents and non-zero coefficients, allow '0' only when recomputed is '0'.
    - For integer components: validate integer format and equality.
    """
    # Helper checks for exponential component canonicality
    def _exp_component_ok(comp: str, recomputed: str) -> bool:
        if comp == "0":
            return recomputed == "0"
        terms = _parse_exp_string(comp)
        if not terms:
            return False
        exps = [e for _, e in terms]
        coeffs = [c for c, _ in terms]
        if any(c == 0 for c in coeffs):
            return False
        for i in range(1, len(exps)):
            if exps[i] <= exps[i - 1]:
                return False
        # If recomputed is '0', comp should not be non-zero list
        if recomputed == "0" and terms:
            return False
        return True

    if any(ch in ans for ch in [' ', '{', '}', '\'', '"']):
        return False

    if '|' not in ans:
        return False

    comp0, comp1 = ans.split('|')
    recomputed_pair = compute_pair_value(f_terms, g_type, m, t, s, u, x0, x1, rule_type)
    rec0, rec1 = recomputed_pair.split('|')
    if comp0 != rec0 or comp1 != rec1:
        return False

    # Per-component canonical checks
    if g_type == 'exp':
        if not _exp_component_ok(comp0, rec0):
            return False
        if not _exp_component_ok(comp1, rec1):
            return False
    else:
        if not re.fullmatch(r'-?\d+', comp0):
            return False
        if not re.fullmatch(r'-?\d+', comp1):
            return False
    return True