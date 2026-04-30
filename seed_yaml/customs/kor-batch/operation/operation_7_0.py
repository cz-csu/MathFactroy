# operation_7_0.py

from typing import Any, Union, Tuple
import math


def compute_female(a: float, b: float) -> float:
    """
    Legacy female operator: a ♀ b = (a + b) / 2
    """
    return (a + b) / 2.0


def compute_male(a: float, b: float, coef: float) -> float:
    """
    Legacy male operator: a ♂ b = coef * a + b
    """
    return coef * a + b


def _female_params(f_mode: int, f_weight: int, f_offset: int) -> Tuple[float, float, float, float]:
    """
    Return parameters fAX, fBB, fC, fD such that:
      female(a, b) = (fAX * a + fBB * b + fC) / fD
    """
    if f_mode == 1:
        # (a + b)/2
        return 1.0, 1.0, 0.0, 2.0
    elif f_mode == 2:
        # (f_weight * a + b) / (f_weight + 1)
        return float(f_weight), 1.0, 0.0, float(f_weight + 1)
    elif f_mode == 3:
        # (a + b + f_offset) / 2
        return 1.0, 1.0, float(f_offset), 2.0
    else:
        raise ValueError("Unsupported f_mode")


def _male_params(m_mode: int, m_coef_a: int, m_coef_b: int, m_offset: int) -> Tuple[float, float, float]:
    """
    Return parameters mA, mB, mC such that:
      male(a, b) = mA * a + mB * b + mC
    """
    if m_mode == 1:
        # m_coef_a * a + b
        return float(m_coef_a), 1.0, 0.0
    elif m_mode == 2:
        # m_coef_a * a + m_coef_b * b
        return float(m_coef_a), float(m_coef_b), 0.0
    elif m_mode == 3:
        # m_coef_a * a + b + m_offset
        return float(m_coef_a), 1.0, float(m_offset)
    else:
        raise ValueError("Unsupported m_mode")


def compute_female_general(a: float, b: float, f_mode: int, f_weight: int, f_offset: int) -> float:
    """
    General female operator families, all linear and invertible in X when used as (X ♀ rhs_b):
    mode 1: (a + b) / 2
    mode 2: (f_weight * a + b) / (f_weight + 1)    with f_weight >= 1
    mode 3: (a + b + f_offset) / 2
    """
    fAX, fBB, fC, fD = _female_params(f_mode, f_weight, f_offset)
    return (fAX * a + fBB * b + fC) / fD


def compute_male_general(a: float, b: float, m_mode: int, m_coef_a: int, m_coef_b: int, m_offset: int) -> float:
    """
    General male operator families, all linear in both a and b:
    mode 1: m_coef_a * a + b
    mode 2: m_coef_a * a + m_coef_b * b    with m_coef_b != 0
    mode 3: m_coef_a * a + b + m_offset
    """
    mA, mB, mC = _male_params(m_mode, m_coef_a, m_coef_b, m_offset)
    return mA * a + mB * b + mC


def solve_x_male_female(target: float, a_male: float, rhs_b: float, coef: float) -> float:
    """
    Legacy solver for: a_male ♂ (X ♀ rhs_b) = target with legacy rules.
    """
    return 2.0 * (target - coef * a_male) - rhs_b


def solve_x_general(
    target: float,
    a_male: float,
    rhs_b: float,
    f_mode: int,
    f_weight: int,
    f_offset: int,
    m_mode: int,
    m_coef_a: int,
    m_coef_b: int,
    m_offset: int
) -> float:
    """
    Solve for X in target = male_general(a_male, female_general(X, rhs_b, f_params), m_params).

    female_general(a, b) = (fAX * a + fBB * b + fC) / fD
    male_general(a, b) = mA * a + mB * b + mC

    Then y = (target - mA * a_male - mC) / mB
    X = (fD * y - fBB * rhs_b - fC) / fAX
    """
    mA, mB, mC = _male_params(m_mode, m_coef_a, m_coef_b, m_offset)
    if abs(mB) < 1e-12:
        raise ZeroDivisionError("mB must be nonzero for invertibility")

    fAX, fBB, fC, fD = _female_params(f_mode, f_weight, f_offset)
    if abs(fAX) < 1e-12:
        raise ZeroDivisionError("fAX must be nonzero for invertibility")

    y = (target - mA * a_male - mC) / mB
    x = (fD * y - fBB * rhs_b - fC) / fAX
    return x


def solve_x_nested_general(
    target: float,
    a_male: float,
    rhs_b: float,
    c_aux: float,
    f_mode: int,
    f_weight: int,
    f_offset: int,
    m_mode: int,
    m_coef_a: int,
    m_coef_b: int,
    m_offset: int
) -> float:
    """
    Solve for X in:
      target = male(a_male, female(female(X, rhs_b), c_aux))

    female(a, b) = (fAX * a + fBB * b + fC) / fD
    Let y1 = female(X, rhs_b) = (fAX * X + fBB * rhs_b + fC) / fD
    Let y  = female(y1, c_aux) = (fAX * y1 + fBB * c_aux + fC) / fD
                               = (fAX^2 / fD^2) * X + (fAX * fBB / fD^2) * rhs_b
                                 + (fBB / fD) * c_aux
                                 + (fAX * fC / fD^2 + fC / fD)
      So y = A_x * X + B_b * rhs_b + C_c * c_aux + K

    male(a, b) = mA * a + mB * b + mC
    So X = ( (target - mA * a_male - mC) / mB - (B_b * rhs_b + C_c * c_aux + K) ) / A_x
    """
    mA, mB, mC = _male_params(m_mode, m_coef_a, m_coef_b, m_offset)
    if abs(mB) < 1e-12:
        raise ZeroDivisionError("mB must be nonzero for invertibility")

    fAX, fBB, fC, fD = _female_params(f_mode, f_weight, f_offset)
    if abs(fAX) < 1e-12:
        raise ZeroDivisionError("fAX must be nonzero for invertibility")

    A_x = (fAX * fAX) / (fD * fD)
    B_b = (fAX * fBB) / (fD * fD)
    C_c = fBB / fD
    K = (fAX * fC) / (fD * fD) + (fC / fD)

    if abs(A_x) < 1e-12:
        raise ZeroDivisionError("A_x must be nonzero for invertibility")

    y_expr = (target - mA * a_male - mC) / mB
    x = (y_expr - (B_b * rhs_b + C_c * c_aux + K)) / A_x
    return x


def solve_x_pair_general(
    t1: float, a1: float, b1: float,
    t2: float, a2: float, b2: float,
    f_mode: int, f_weight: int, f_offset: int,
    m_mode: int, m_coef_a: int, m_coef_b: int, m_offset: int
) -> float:
    """
    Solve for X given two equalities simultaneously hold:
      t1 = male(a1, female(X, b1))
      t2 = male(a2, female(X, b2))
    Uses the first equality to compute X and checks consistency with the second.
    """
    x = solve_x_general(t1, a1, b1, f_mode, f_weight, f_offset, m_mode, m_coef_a, m_coef_b, m_offset)
    # Consistency check via forward recomputation on second equation
    y2 = compute_female_general(x, b2, f_mode, f_weight, f_offset)
    lhs2 = compute_male_general(a2, y2, m_mode, m_coef_a, m_coef_b, m_offset)
    if not math.isclose(lhs2, t2, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError("Inconsistent two-equation system for X")
    return x


def male_given_pair(a: float, b: float, ga: float, gb: float, gv: float) -> float:
    """
    Special male operator override for Q3:
    If (a, b) matches the given pair (ga, gb), return gv; else raise an error.
    Float-safe comparison for b and gb with a small tolerance.
    """
    if a == ga and math.isclose(b, gb, rel_tol=1e-12, abs_tol=1e-12):
        return gv
    raise ValueError("Undefined male operation for the given pair in Q3")


def compute_male_with_override(
    a: float, b: float,
    ga: float, gb: float, gv: float,
    m_mode: int, m_coef_a: int, m_coef_b: int, m_offset: int
) -> float:
    """
    Compute male(a, b) with a single special override:
      - If (a, b) equals (ga, gb) (with tolerance on b), return gv;
      - Else return the general male value.
    """
    if a == ga and math.isclose(b, gb, rel_tol=1e-12, abs_tol=1e-12):
        return gv
    return compute_male_general(a, b, m_mode, m_coef_a, m_coef_b, m_offset)


def verify_unique_inverse_nested(
    f_mode: int, f_weight: int, f_offset: int,
    m_mode: int, m_coef_a: int, m_coef_b: int, m_offset: int
) -> bool:
    """
    Verify that the nested inversion is uniquely solvable:
      - mB != 0 for male
      - fAX != 0 for female
      - A_x = (fAX^2 / fD^2) != 0 for nested case
    """
    mA, mB, mC = _male_params(m_mode, m_coef_a, m_coef_b, m_offset)
    if abs(mB) < 1e-12:
        return False
    fAX, fBB, fC, fD = _female_params(f_mode, f_weight, f_offset)
    if abs(fAX) < 1e-12:
        return False
    A_x = (fAX * fAX) / (fD * fD)
    if abs(A_x) < 1e-12:
        return False
    return True


def equal_close(a: Union[int, float], b: Union[int, float], tol: float = 1e-9) -> bool:
    """
    Compare two numbers with given tolerance, avoiding direct use of abs in YAML.
    """
    try:
        return math.isclose(float(a), float(b), rel_tol=tol, abs_tol=tol)
    except Exception:
        return False


def format_bracketed(x: Union[int, float, Any]) -> str:
    """
    Format answer into the required form: [[value]]
    - If x is within tolerance of an integer, output [[int(x)]]
    - Else output [[x]] preserving decimal part.
    """
    try:
        xf = float(x)
        xi = int(round(xf))
        if math.isclose(xf, float(xi), rel_tol=1e-12, abs_tol=1e-12):
            return f"[[{xi}]]"
        return f"[[{xf}]]"
    except Exception:
        return f"[[{x}]]"


def make_rule_text_female(f_mode: int, f_weight: int, f_offset: int) -> str:
    """
    Human readable female rule text without quotes.
    """
    if f_mode == 1:
        return "a female b equals a plus b divided by 2"
    elif f_mode == 2:
        return f"a female b equals f_weight times a plus b divided by f_weight plus 1 where f_weight equals {f_weight}"
    elif f_mode == 3:
        return f"a female b equals a plus b plus f_offset then divided by 2 where f_offset equals {f_offset}"
    else:
        return "unsupported female rule"


def make_rule_text_male(m_mode: int, m_coef_a: int, m_coef_b: int, m_offset: int) -> str:
    """
    Human readable male rule text without quotes.
    """
    if m_mode == 1:
        return f"a male b equals m_coef_a times a plus b where m_coef_a equals {m_coef_a}"
    elif m_mode == 2:
        return f"a male b equals m_coef_a times a plus m_coef_b times b where m_coef_a equals {m_coef_a} and m_coef_b equals {m_coef_b}"
    elif m_mode == 3:
        return f"a male b equals m_coef_a times a plus b then plus m_offset where m_coef_a equals {m_coef_a} and m_offset equals {m_offset}"
    else:
        return "unsupported male rule"


def pick_match_index(
    a: float, b1: float, b2: float, b3: float, target: float,
    m_mode: int, m_coef_a: int, m_coef_b: int, m_offset: int
) -> int:
    """
    Among three candidates b1, b2, b3 with the same left argument a,
    find which index i in {1,2,3} satisfies male_general(a, bi) == target within tolerance.
    Returns 1, 2 or 3.
    """
    v1 = compute_male_general(a, b1, m_mode, m_coef_a, m_coef_b, m_offset)
    v2 = compute_male_general(a, b2, m_mode, m_coef_a, m_coef_b, m_offset)
    v3 = compute_male_general(a, b3, m_mode, m_coef_a, m_coef_b, m_offset)
    if math.isclose(v1, target, rel_tol=1e-9, abs_tol=1e-9):
        return 1
    if math.isclose(v2, target, rel_tol=1e-9, abs_tol=1e-9):
        return 2
    # fall back to 3, assuming uniqueness enforced elsewhere
    return 3


def validate_unique_match(
    a: float, b1: float, b2: float, b3: float, target: float,
    m_mode: int, m_coef_a: int, m_coef_b: int, m_offset: int
) -> bool:
    """
    Validate that exactly one of male(a, b1), male(a, b2), male(a, b3) equals target within tolerance,
    and the three values are pairwise distinguishable (no accidental duplicates).
    """
    vals = [
        compute_male_general(a, b1, m_mode, m_coef_a, m_coef_b, m_offset),
        compute_male_general(a, b2, m_mode, m_coef_a, m_coef_b, m_offset),
        compute_male_general(a, b3, m_mode, m_coef_a, m_coef_b, m_offset),
    ]
    matches = [math.isclose(v, target, rel_tol=1e-9, abs_tol=1e-9) for v in vals]
    if sum(matches) != 1:
        return False
    # pairwise distinguishability
    if math.isclose(vals[0], vals[1], rel_tol=1e-9, abs_tol=1e-9):
        return False
    if math.isclose(vals[0], vals[2], rel_tol=1e-9, abs_tol=1e-9):
        return False
    if math.isclose(vals[1], vals[2], rel_tol=1e-9, abs_tol=1e-9):
        return False
    return True


def build_final_answer(a1: Union[int, float], a2: Union[int, float], a3: Union[int, float], a4: Union[int, float]) -> str:
    """
    Build the final submission string: [[x1]]====[[x2]]====[[x3]]====[[x4]]
    Each component uses format_bracketed for consistent formatting.
    """
    return (
        f"{format_bracketed(a1)}===="
        f"{format_bracketed(a2)}===="
        f"{format_bracketed(a3)}===="
        f"{format_bracketed(a4)}"
    )