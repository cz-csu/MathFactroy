# operation_2_6.py
import random
import math
from typing import List, Tuple, Optional


def pick_coeffs() -> List[int]:
    """
    Randomly pick coefficients [k, m] for the operator (A + kB)*(A + mB),
    ensuring k != m. Pools include negative and positive values to diversify instances.
    """
    k_pool = [2, 3, 4, 5, -2, -3, 6]
    m_pool = [1, 2, 3, 4, 5, -1, -2, -3, 7]
    random.shuffle(k_pool)
    random.shuffle(m_pool)
    for k in k_pool:
        for m in m_pool:
            if k != m:
                return [k, m]
    return [3, 1]


def pick_sign_policy() -> str:
    """
    Randomly pick a sign policy among 'any', 'same', 'opposite' with mild bias toward 'any'.
    """
    return random.choice(['any', 'any', 'opposite', 'same'])


def pick_parity_policy() -> str:
    """
    Randomly pick parity policy among 'any', 'even', 'odd'.
    """
    return random.choice(['any', 'even', 'odd'])


def pick_mod_pair() -> List[int]:
    """
    Pick a modulus-residue pair [M, R], where M in [3, 9] and R in [0, M - 1].
    """
    M = random.randint(3, 9)
    R = random.randint(0, M - 1)
    return [M, R]


def pick_positivity_policy(sign_policy: str, use_mod_rule: bool) -> str:
    """
    Pick positivity policy among:
      - 'none'      : no positivity restriction
      - 'A_pos'     : A > 0
      - 'B_pos'     : B > 0
      - 'both_pos'  : A > 0 and B > 0
    Coordination:
      If sign_policy == 'same' and use_mod_rule == False, avoid 'none' to break
      mirror symmetry (A, B) vs (-A, -B) which otherwise often creates non-unique minima.
    """
    if sign_policy == 'same' and not use_mod_rule:
        return random.choice(['A_pos', 'B_pos', 'both_pos'])
    return random.choice(['none', 'none', 'A_pos', 'B_pos', 'both_pos'])


# --------------------- Formatting helpers for readable text ---------------------

def _term_AB(coeff: int, var: str, leading: bool) -> str:
    """
    Build a term like 'A', '2A', '-A', '-3B' with proper sign.
    leading=True => no leading '+' sign; negative keeps '-'.
    leading=False => include ' + ' or ' - ' between terms.
    """
    abs_c = abs(coeff)
    if abs_c == 1:
        core = var
    else:
        core = f'{abs_c}{var}'
    if leading:
        return core if coeff >= 0 else f'-{core}'
    return f' + {core}' if coeff >= 0 else f' - {core}'


def format_linear_km(k: int, m: int) -> str:
    """
    Format 'kA + mB' with proper signs and omitting coefficient 1.
    Examples:
      k=1, m=2 => 'A + 2B'
      k=-1, m=3 => '-A + 3B'
      k=2, m=-3 => '2A - 3B'
    """
    s1 = _term_AB(k, 'A', leading=True)
    s2 = _term_AB(m, 'B', leading=False)
    return f'{s1}{s2}'


def _A_plus_kB(k: int) -> str:
    """
    Format 'A + kB' with proper signs and omitting coefficient 1.
    Examples:
      k=1  => 'A + B'
      k=-1 => 'A - B'
      k=2  => 'A + 2B'
      k=-3 => 'A - 3B'
    """
    if k == 1:
        return 'A + B'
    if k == -1:
        return 'A - B'
    if k > 0:
        return f'A + {k}B'
    return f'A - {abs(k)}B'


def format_binom(k: int) -> str:
    """
    Format '(A + kB)' with friendly signs, e.g., '(A + B)', '(A - 2B)'.
    """
    return f'({_A_plus_kB(k)})'


def format_uv_def(k: int, m: int) -> str:
    """
    Format 'u = A + kB，v = A + mB' with friendly signs.
    """
    return f'u = {_A_plus_kB(k)}，v = {_A_plus_kB(m)}'


# -------------------------- Core solving utilities -----------------------------

def _passes_constraints(A: int, B: int,
                        require_coprime: bool,
                        forbid_equal_abs: bool,
                        sign_policy: str,
                        parity_policy: str,
                        use_mod_rule: bool,
                        mod_base: int,
                        mod_residue: int,
                        k: int,
                        m: int,
                        positivity_policy: str) -> bool:
    """
    Check optional constraints for a candidate pair (A, B).
    """
    if A == 0 or B == 0:
        return False

    # positivity
    if positivity_policy == 'A_pos' and not (A > 0):
        return False
    if positivity_policy == 'B_pos' and not (B > 0):
        return False
    if positivity_policy == 'both_pos' and not (A > 0 and B > 0):
        return False

    # sign policy
    if sign_policy == 'same' and A * B <= 0:
        return False
    if sign_policy == 'opposite' and A * B >= 0:
        return False

    # abs equality / coprime
    if forbid_equal_abs and abs(A) == abs(B):
        return False
    if require_coprime and math.gcd(abs(A), abs(B)) != 1:
        return False

    # parity
    if parity_policy == 'even' and ((A + B) & 1) != 0:
        return False
    if parity_policy == 'odd' and ((A + B) & 1) != 1:
        return False

    # modular rule
    if use_mod_rule:
        lhs = k * A + m * B
        if lhs % mod_base != mod_residue % mod_base:
            return False

    return True


def find_min_pairs(target: int,
                   k: int,
                   m: int,
                   wA: int,
                   wB: int,
                   require_coprime: bool,
                   forbid_equal_abs: bool,
                   sign_policy: str,
                   parity_policy: str,
                   use_mod_rule: bool,
                   mod_base: int,
                   mod_residue: int,
                   positivity_policy: str) -> List[Tuple[int, int]]:
    """
    Find all nonzero integer pairs (A, B) satisfying (A + kB)(A + mB) = target,
    subject to optional constraints, minimizing wA*|A| + wB*|B|, and return all pairs achieving the minimum.
    """
    if target == 0:
        return []

    delta = k - m
    if delta == 0:
        return []

    pairs = set()
    abs_t = abs(target)

    # Enumerate divisors of |target|
    divisors = []
    d = 1
    while d * d <= abs_t:
        if abs_t % d == 0:
            divisors.append(d)
            if d * d != abs_t:
                divisors.append(abs_t // d)
        d += 1

    # Consider signed factor pairs (u, v): u * v = target
    for d in divisors:
        for sign_u in (1, -1):
            u = sign_u * d
            if target % u != 0:
                continue
            v = target // u

            # Require integer A,B: (u - v) divisible by (k - m)
            diff = u - v
            if diff % delta != 0:
                continue
            B = diff // delta
            A = (k * v - m * u) // delta

            if not _passes_constraints(A, B,
                                       require_coprime,
                                       forbid_equal_abs,
                                       sign_policy,
                                       parity_policy,
                                       use_mod_rule,
                                       mod_base,
                                       mod_residue,
                                       k, m,
                                       positivity_policy):
                continue

            if (A + k * B) * (A + m * B) != target:
                continue

            pairs.add((A, B))

    if not pairs:
        return []

    # Weighted minimization
    min_weight = min(wA * abs(a) + wB * abs(b) for (a, b) in pairs)
    best = [p for p in pairs if wA * abs(p[0]) + wB * abs(p[1]) == min_weight]

    best.sort(key=lambda x: (wA * abs(x[0]) + wB * abs(x[1]), x[0], x[1]))
    return best


def is_unique(pairs: List[Tuple[int, int]]) -> bool:
    """
    Check whether the minimal-sum solution set is uniquely one pair.
    """
    return len(pairs) == 1


def format_pairs(pairs: List[Tuple[int, int]]) -> str:
    """
    Format a list of (A, B) pairs into a strict evaluable string: '[(a, b)]' or '[]'.
    """
    if not pairs:
        return '[]'
    return '[' + ', '.join([f'({a}, {b})' for a, b in pairs]) + ']'


def generate_unique_target(min_abs: int,
                           max_abs: int,
                           allow_negative_target: bool,
                           k: int,
                           m: int,
                           wA: int,
                           wB: int,
                           require_coprime: bool,
                           forbid_equal_abs: bool,
                           sign_policy: str,
                           parity_policy: str,
                           use_mod_rule: bool,
                           mod_base: int,
                           mod_residue: int,
                           positivity_policy: str) -> int:
    """
    Construct a target value t ensuring:
    - Exists feasible (A, B) (both nonzero) satisfying all constraints;
    - The minimal-sum solution set is unique (size == 1);
    - Respect allow_negative_target for t's sign.
    """
    delta = k - m
    if delta == 0:
        delta = 1  # robustness

    # Stage 1: Direct sampling within requested abs ranges
    max_attempts = 8000
    for _ in range(max_attempts):
        a_abs = random.randint(min_abs, max_abs)
        b_abs = random.randint(min_abs, max_abs)
        if forbid_equal_abs and a_abs == b_abs:
            continue

        # Assign signs according to sign_policy
        if sign_policy == 'same':
            s = random.choice([1, -1])
            A0 = s * a_abs
            B0 = s * b_abs
        elif sign_policy == 'opposite':
            sA = random.choice([1, -1])
            A0 = sA * a_abs
            B0 = -sA * b_abs
        else:
            sA = random.choice([1, -1])
            sB = random.choice([1, -1])
            A0 = sA * a_abs
            B0 = sB * b_abs

        # Positivity
        if positivity_policy == 'A_pos' and not (A0 > 0):
            continue
        if positivity_policy == 'B_pos' and not (B0 > 0):
            continue
        if positivity_policy == 'both_pos' and not (A0 > 0 and B0 > 0):
            continue

        # Parity
        if parity_policy == 'even' and ((A0 + B0) & 1) != 0:
            continue
        if parity_policy == 'odd' and ((A0 + B0) & 1) != 1:
            continue

        # Modular rule
        if use_mod_rule:
            lhs = k * A0 + m * B0
            if lhs % mod_base != mod_residue % mod_base:
                continue

        # Coprime if required
        if require_coprime and math.gcd(abs(A0), abs(B0)) != 1:
            continue

        t = (A0 + k * B0) * (A0 + m * B0)
        if not allow_negative_target and t < 0:
            continue

        best = find_min_pairs(t, k, m, wA, wB, require_coprime, forbid_equal_abs,
                              sign_policy, parity_policy, use_mod_rule, mod_base, mod_residue,
                              positivity_policy)
        if is_unique(best):
            return t

    # Stage 2: Grid search over A, B with expanding bounds
    for grid in [10, 20, 30, 40, 60, 80]:
        for A in range(-grid, grid + 1):
            if A == 0:
                continue
            for B in range(-grid, grid + 1):
                if B == 0:
                    continue
                if not _passes_constraints(A, B,
                                           require_coprime,
                                           forbid_equal_abs,
                                           sign_policy,
                                           parity_policy,
                                           use_mod_rule,
                                           mod_base,
                                           mod_residue,
                                           k, m,
                                           positivity_policy):
                    continue
                t = (A + k * B) * (A + m * B)
                if not allow_negative_target and t < 0:
                    continue
                best = find_min_pairs(t, k, m, wA, wB, require_coprime, forbid_equal_abs,
                                      sign_policy, parity_policy, use_mod_rule, mod_base, mod_residue,
                                      positivity_policy)
                if is_unique(best):
                    return t

    # Stage 3: Constructive search on u, v ensuring divisibility by (k - m)
    bound_uv = 160
    for u in range(-bound_uv, bound_uv + 1):
        if u == 0:
            continue
        for d in range(-bound_uv, bound_uv + 1):
            v = u + d * (k - m)
            if v == 0:
                continue
            diff = u - v
            delta = k - m
            if diff % delta != 0:
                continue
            B = diff // delta
            A = (k * v - m * u) // delta
            if not _passes_constraints(A, B,
                                       require_coprime,
                                       forbid_equal_abs,
                                       sign_policy,
                                       parity_policy,
                                       use_mod_rule,
                                       mod_base,
                                       mod_residue,
                                       k, m,
                                       positivity_policy):
                continue
            t = u * v
            if not allow_negative_target and t < 0:
                continue
            best = find_min_pairs(t, k, m, wA, wB, require_coprime, forbid_equal_abs,
                                  sign_policy, parity_policy, use_mod_rule, mod_base, mod_residue,
                                  positivity_policy)
            if is_unique(best):
                return t

    # Stage 4: Scan t across symmetric ranges with expanding bounds
    for scan_bound in [2000, 4000, 8000, 16000, 24000]:
        candidates = list(range(-scan_bound, scan_bound + 1))
        random.shuffle(candidates)
        for t in candidates:
            if t == 0:
                continue
            if not allow_negative_target and t < 0:
                continue
            best = find_min_pairs(t, k, m, wA, wB, require_coprime, forbid_equal_abs,
                                  sign_policy, parity_policy, use_mod_rule, mod_base, mod_residue,
                                  positivity_policy)
            if is_unique(best):
                return t

    # Stage 5: Wide random retry that guarantees eventual success under constraints
    for _ in range(60000):
        a_abs = random.randint(1, max(120, max_abs + 60))
        b_abs = random.randint(1, max(120, max_abs + 60))
        if sign_policy == 'same':
            s = random.choice([1, -1])
            A = s * a_abs
            B = s * b_abs
        elif sign_policy == 'opposite':
            sA = random.choice([1, -1])
            A = sA * a_abs
            B = -sA * b_abs
        else:
            sA = random.choice([1, -1])
            sB = random.choice([1, -1])
            A = sA * a_abs
            B = sB * b_abs

        if positivity_policy == 'A_pos' and not (A > 0):
            continue
        if positivity_policy == 'B_pos' and not (B > 0):
            continue
        if positivity_policy == 'both_pos' and not (A > 0 and B > 0):
            continue

        if not _passes_constraints(A, B,
                                   require_coprime,
                                   forbid_equal_abs,
                                   sign_policy,
                                   parity_policy,
                                   use_mod_rule,
                                   mod_base,
                                   mod_residue,
                                   k, m,
                                   positivity_policy):
            continue
        t = (A + k * B) * (A + m * B)
        if not allow_negative_target and t < 0:
            continue
        best = find_min_pairs(t, k, m, wA, wB, require_coprime, forbid_equal_abs,
                              sign_policy, parity_policy, use_mod_rule, mod_base, mod_residue,
                              positivity_policy)
        if is_unique(best):
            return t

    # Final deterministic fallback
    for scan_bound in [30000, 50000, 80000]:
        start = 1 if not allow_negative_target else -scan_bound
        for t in range(start, scan_bound + 1):
            if t == 0:
                continue
            best = find_min_pairs(t, k, m, wA, wB, require_coprime, forbid_equal_abs,
                                  sign_policy, parity_policy, use_mod_rule, mod_base, mod_residue,
                                  positivity_policy)
            if is_unique(best):
                return t

    raise RuntimeError('Failed to generate a unique-target value under current policies.')


def build_rule_text(k: int,
                    m: int,
                    wA: int,
                    wB: int,
                    require_coprime: bool,
                    forbid_equal_abs: bool,
                    sign_policy: str,
                    parity_policy: str,
                    use_mod_rule: bool,
                    mod_base: int,
                    mod_residue: int,
                    positivity_policy: str) -> str:
    """
    Build a Chinese rule text describing the active constraints (only constraints, not the optimization goal).
    """
    parts = []
    parts.append('A 与 B 为非零整数')
    # Sign policy
    if sign_policy == 'same':
        parts.append('A 与 B 同号（同号指符号相同）')
    elif sign_policy == 'opposite':
        parts.append('A 与 B 异号（异号指符号相反）')
    else:
        parts.append('不限制符号')
    # Parity policy
    if parity_policy == 'even':
        parts.append('A + B 为偶数')
    elif parity_policy == 'odd':
        parts.append('A + B 为奇数')
    else:
        parts.append('不限制 A + B 奇偶')
    # Positivity policy
    if positivity_policy == 'A_pos':
        parts.append('A 为正整数')
    elif positivity_policy == 'B_pos':
        parts.append('B 为正整数')
    elif positivity_policy == 'both_pos':
        parts.append('A 与 B 均为正整数')
    else:
        parts.append('不限制正负')
    # Coprime and abs-equality rules
    if require_coprime:
        parts.append('A 与 B 互质')
    if forbid_equal_abs:
        parts.append('禁止 |A| 与 |B| 相等')
    # Modular rule
    if use_mod_rule:
        expr = format_linear_km(k, m)
        parts.append(f'在模 {mod_base} 意义下要求 {expr} 的余数为 {mod_residue}')
    return '，'.join(parts)


def get_unique_solution_uv(target: int,
                           k: int,
                           m: int,
                           wA: int,
                           wB: int,
                           require_coprime: bool,
                           forbid_equal_abs: bool,
                           sign_policy: str,
                           parity_policy: str,
                           use_mod_rule: bool,
                           mod_base: int,
                           mod_residue: int,
                           positivity_policy: str) -> Optional[Tuple[int, int, int]]:
    """
    Compute the unique minimal solution (A, B) and return (u, v, w) where
    u = A + kB, v = A + mB, w = wA*|A| + wB*|B|.
    Return None if there is no solution or if uniqueness fails.
    """
    best = find_min_pairs(target, k, m, wA, wB, require_coprime, forbid_equal_abs,
                          sign_policy, parity_policy, use_mod_rule, mod_base, mod_residue,
                          positivity_policy)
    if len(best) != 1:
        return None
    A, B = best[0]
    u = A + k * B
    v = A + m * B
    w = wA * abs(A) + wB * abs(B)
    return (u, v, w)


def format_uv_triplet(triple: Optional[Tuple[int, int, int]]) -> str:
    """
    Format (u, v, w) into the strict evaluable string '[(u, v, w)]' or '[]' if None.
    """
    if triple is None:
        return '[]'
    u, v, w = triple
    return f'[({u}, {v}, {w})]'