# operation_19_6.py
import random

def compute_S(t1, t2, c, k, A, B):
    """
    Compute S_{k,c}^{A,B}(t1, t2) for the star operation defined by integral of (A*x + B):
      Star(a, b; A, B) = (A/2) * (b^2 - a^2) + B * (b - a)
    Here, a = t1 + c, b = t2 + c, and S = k * Star(a, b; A, B).
    Returns an integer when A is even and all inputs are integers.
    """
    a = t1 + c
    b = t2 + c
    s0 = b * b - a * a  # (b^2 - a^2)
    delta = b - a       # (b - a)
    # A chosen even -> star_val integer when a,b integers
    star_val = (A * s0) // 2
    star_val = star_val + B * delta
    S = k * star_val
    return int(S)

def _choose_interval(t_min, t_max):
    """
    Randomly choose an interval [t1, t2] with t_min <= t1 < t2 <= t_max.
    """
    if t_min >= t_max:
        raise ValueError("t_min must be less than t_max.")
    t1 = random.randint(t_min, t_max - 1)
    t2 = random.randint(t1 + 1, t_max)
    return t1, t2

def _make_intro_text(A, B, style_id):
    """
    Generate a readable Chinese intro text for the star operation with Ax加B.
    No quotes inside; only plain text.
    """
    if style_id == 0:
        return f"在本题中将星运算定义为在区间[a, b]对线性函数Ax加B作定积分 其中A为{A} B为{B} 星运算的值等于A除以2乘以括号b平方减a平方 再加上B乘以括号b减a"
    elif style_id == 1:
        return f"设星运算为线性函数Ax加B在区间[a, b]的定积分 这里A取值为{A} B取值为{B} 其结果为A的一半乘以括号b平方减a平方 再加B乘以括号b减a"
    else:
        return f"星运算定义为从a到b对Ax加B进行定积分 A为{A} B为{B} 星运算结果为A除以2乘以括号b平方减a平方 加上B乘以括号b减a"

def _make_s_text(style_id):
    """
    Generate the definition text for S with c and k, in one sentence clarifying a and b.
    """
    if style_id == 0:
        return "定义S为k乘以星运算 其中星运算的上下限分别为a等于t1加c与b等于t2加c"
    elif style_id == 1:
        return "记S等于k乘以星运算 星运算取[a, b]且a等于t1加c b等于t2加c"
    else:
        return "S定义为k与星运算相乘 且星运算上下限满足a等于t1加c b等于t2加c"

def verify_unique_ck(t1a, t2a, R1, t1b, t2b, R2, A, B):
    """
    Verify uniqueness and consistency of [c, k] by solving analytically
    and checking back with compute_S on both intervals.
    """
    try:
        c_k = solve_ck(t1a, t2a, R1, t1b, t2b, R2, A, B)
        c, k = c_k[0], c_k[1]
        r1_check = compute_S(t1a, t2a, c, k, A, B)
        r2_check = compute_S(t1b, t2b, c, k, A, B)
        return abs(r1_check - R1) == 0 and abs(r2_check - R2) == 0
    except Exception:
        return False

def gen_params(t_min, t_max, c_min, c_max, k_min, k_max):
    """
    Forward-generate valid puzzle parameters ensuring unique solvability and integer outputs.
    Returns a dict with:
      t1a, t2a, R1, t1b, t2b, R2, t1c, t2c, c, k, A, B, d, e, mod_m,
      intro_text, s_text, diff_index
    Constraints:
      - t1a < t2a, t1b < t2b, t1c < t2c within [t_min, t_max]
      - determinant of the 2x2 system for [u, v] nonzero to ensure unique solution
      - A is even to keep integer star values; B integer
      - c != 0; k positive
      - d in [2, 5], e in [-50, 50], mod_m in primes from {7, 11, 13, 17, 19, 23}
    """
    if c_min >= c_max or k_min > k_max or t_min >= t_max:
        raise ValueError("Invalid ranges for generation.")
    attempts = 0
    primes = [7, 11, 13, 17, 19, 23]
    while True:
        attempts += 1
        if attempts > 5000:
            raise RuntimeError("Failed to generate valid parameters.")

        # Choose A even and B integer in a reasonable range
        A = random.choice([2, 4, 6, 8])
        B = random.randint(-8, 8)

        c = random.randint(c_min, c_max)
        if c == 0:
            continue
        k = random.randint(k_min, k_max)
        if k <= 0:
            continue

        t1a, t2a = _choose_interval(t_min, t_max)
        t1b, t2b = _choose_interval(t_min, t_max)
        if (t1a == t1b) and (t2a == t2b):
            continue

        # Determinant check with integer arithmetic:
        S10 = t2a * t2a - t1a * t1a
        S20 = t2b * t2b - t1b * t1b
        d1 = t2a - t1a
        d2 = t2b - t1b
        m1 = (A // 2) * S10  # A is even -> integer
        m2 = (A // 2) * S20
        det = m1 * d2 - m2 * d1
        if det == 0:
            continue

        R1 = compute_S(t1a, t2a, c, k, A, B)
        R2 = compute_S(t1b, t2b, c, k, A, B)

        # Keep results reasonable in magnitude
        if abs(R1) > 10**7 or abs(R2) > 10**7:
            continue

        t1c, t2c = _choose_interval(t_min, t_max)
        if (t1c, t2c) in [(t1a, t2a), (t1b, t2b)]:
            continue

        # Additional hidden parameters for composite queries
        d = random.randint(2, 5)
        e = random.randint(-50, 50)
        mod_m = random.choice(primes)

        # Text style selection
        style_id = random.randint(0, 2)
        intro_text = _make_intro_text(A, B, style_id)
        s_text = _make_s_text(style_id)

        diff_index = abs(c) + k + abs(A) + abs(B) + abs(t2a - t1a) + abs(t2b - t1b)

        # Uniqueness verification
        if not verify_unique_ck(t1a, t2a, R1, t1b, t2b, R2, A, B):
            continue

        return {
            't1a': t1a, 't2a': t2a, 'R1': R1,
            't1b': t1b, 't2b': t2b, 'R2': R2,
            't1c': t1c, 't2c': t2c,
            'c': c, 'k': k,
            'A': A, 'B': B,
            'd': d, 'e': e, 'mod_m': mod_m,
            'intro_text': intro_text,
            's_text': s_text,
            'diff_index': diff_index
        }

def solve_ck(t1a, t2a, R1, t1b, t2b, R2, A, B):
    """
    Solve for [c, k] under star operation with integrand Ax + B using exact integer arithmetic.

    Model:
      Star(a, b; A, B) = (A/2) * (b^2 - a^2) + B * (b - a)
      a = t1 + c, b = t2 + c, Δ = (t2 - t1), S0 = (t2^2 - t1^2)
      R = k * [ (A/2) * (S0 + 2*c*Δ) + B * Δ ]
        = k * [ (A/2)*S0 + Δ*(A*c + B) ]

    Let u = k, v = k*(A*c + B).
    Two observations give:
      R1 = u*m1 + v*d1,  R2 = u*m2 + v*d2
    where m1 = (A/2)*S10, m2 = (A/2)*S20, d1 = Δ1, d2 = Δ2.

    Solve with integers:
      det = m1*d2 - m2*d1 != 0
      u_num = R1*d2 - R2*d1
      v_num = m1*R2 - m2*R1
      u = u_num / det  -> k must be integer
      c = (v/u - B) / A = (v_num - u_num*B) / (u_num*A)

    Enforce integer outputs for this puzzle; raise ValueError if non-integer or invalid.
    """
    if A == 0:
        raise ValueError("A must be nonzero.")
    # Integer pre-computation
    S10 = t2a * t2a - t1a * t1a
    S20 = t2b * t2b - t1b * t1b
    d1 = t2a - t1a
    d2 = t2b - t1b

    # m1, m2 are integers because A is even in generation
    m1 = (A // 2) * S10
    m2 = (A // 2) * S20

    det = m1 * d2 - m2 * d1
    if det == 0:
        raise ValueError("Degenerate system: determinant is zero.")

    u_num = R1 * d2 - R2 * d1
    v_num = m1 * R2 - m2 * R1

    # k must be integer: det divides u_num
    if u_num % det != 0:
        raise ValueError("Non-integer k encountered.")
    k = u_num // det

    if k == 0:
        raise ValueError("Invalid k equals zero.")

    # c must be integer: u_num*A divides (v_num - u_num*B)
    denom_c = u_num * A
    numer_c = v_num - u_num * B
    if denom_c == 0:
        raise ValueError("Invalid denominator for c.")
    if numer_c % denom_c != 0:
        raise ValueError("Non-integer c encountered.")
    c = numer_c // denom_c

    # Consistency check via recomputation
    r1_check = compute_S(t1a, t2a, c, k, A, B)
    r2_check = compute_S(t1b, t2b, c, k, A, B)
    if r1_check != R1 or r2_check != R2:
        raise ValueError("Inconsistent inputs after exact solve.")

    return [int(c), int(k)]

def solve_and_compute_S(t1, t2, t1a, t2a, R1, t1b, t2b, R2, A, B):
    """
    Solve [c, k] from two observations and compute S(t1, t2).
    Returns integer S.
    """
    c, k = solve_ck(t1a, t2a, R1, t1b, t2b, R2, A, B)
    return compute_S(t1, t2, c, k, A, B)

def solve_and_compute_T(t1a, t2a, t1b, t2b, R1, R2, A, B, d, e):
    """
    Solve [c, k], compute S on intervals [t1a, t2a] and [t1b, t2b],
    then return T = d * (S_a - S_b) - e as integer.
    """
    c, k = solve_ck(t1a, t2a, R1, t1b, t2b, R2, A, B)
    Sa = compute_S(t1a, t2a, c, k, A, B)
    Sb = compute_S(t1b, t2b, c, k, A, B)
    T = d * (Sa - Sb) - e
    return int(T)

def solve_and_checksum(t1a, t2a, R1, t1b, t2b, R2, A, B, mod_m):
    """
    Solve [c, k], then compute checksum:
      K = (k*(A + B) + c*A) mod mod_m
    """
    c, k = solve_ck(t1a, t2a, R1, t1b, t2b, R2, A, B)
    val = k * (A + B) + c * A
    K = val % mod_m
    return int(K)