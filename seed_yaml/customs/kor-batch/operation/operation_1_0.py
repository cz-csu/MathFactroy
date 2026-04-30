# operation_1_1.py
import random
from typing import List, Set, Tuple

def op_star(a: int, b: int, C: int = 2, K: int = 0, offset_mode: int = 0, F: int = 24) -> int:
    """
    Parametric custom operation ※ with parameters:
    - offset_mode == 0: offset = C
    - offset_mode == 1: offset = K
    Rule priority:
      If a is a multiple of b (including the case a == b): return a // b + offset
      Else if b is a multiple of a: return b // a + offset
      Else: return F (fallback)
    """
    if not all(isinstance(x, int) for x in [a, b, C, K, offset_mode, F]):
        raise ValueError("op_star requires integer inputs")
    if offset_mode not in (0, 1):
        raise ValueError("offset_mode must be 0 or 1")
    offset = C if offset_mode == 0 else K

    if b != 0 and a % b == 0:
        return a // b + offset
    if a != 0 and b % a == 0:
        return b // a + offset
    return F

def eval_chain(a1: int, a2: int, a3: int, a4: int, b: int, C: int, K: int, offset_mode: int, F: int) -> int:
    """
    Evaluate ((a1※a2)※a3)※(a4※b) under the parametric operator.
    Computation order: left to right on the left chain, respecting parentheses for (a4※b).
    """
    t1 = op_star(a1, a2, C=C, K=K, offset_mode=offset_mode, F=F)
    t2 = op_star(t1, a3, C=C, K=K, offset_mode=offset_mode, F=F)
    t3 = op_star(a4, b, C=C, K=K, offset_mode=offset_mode, F=F)
    return op_star(t2, t3, C=C, K=K, offset_mode=offset_mode, F=F)

def _divisors(n: int) -> List[int]:
    """
    Return all positive divisors of n.
    """
    if n <= 0:
        return []
    divs: List[int] = []
    for d in range(1, int(n**0.5) + 1):
        if n % d == 0:
            divs.append(d)
            if d * d != n:
                divs.append(n // d)
    return sorted(divs)

def _compute_B(a1: int, a2: int, a3: int, C: int, K: int, offset_mode: int, F: int) -> int:
    """
    Compute B = (a1※a2)※a3 with parameters.
    """
    return op_star(op_star(a1, a2, C=C, K=K, offset_mode=offset_mode, F=F), a3, C=C, K=K, offset_mode=offset_mode, F=F)

def gen_unique_target(a1: int, a2: int, a3: int, b: int, C: int, K: int, offset_mode: int, F: int) -> int:
    """
    Generate a target for ((a1※a2)※a3)※(X※b) = target that ensures a unique positive integer X.
    """
    off = C if offset_mode == 0 else K
    B = _compute_B(a1, a2, a3, C, K, offset_mode, F)

    if B <= 0:
        m = random.randint(2, 4)
        T = max(1, m * abs(B))
        target = op_star(B, T, C=C, K=K, offset_mode=offset_mode, F=F)
        if target == F:
            target = off + 1
        return target

    for d in _divisors(B):
        k = d - off
        if k > 0 and (b % k != 0):
            T = d
            target = op_star(B, T, C=C, K=K, offset_mode=offset_mode, F=F)
            if target != F:
                return target

    for m in random.sample(list(range(2, 7)), k=5):
        T = m * B
        k = T - off
        if k > 0 and (b % k != 0):
            target = op_star(B, T, C=C, K=K, offset_mode=offset_mode, F=F)
            if target != F:
                return target

    valid_ds = [d for d in _divisors(B) if (d - off) > 0]
    if valid_ds:
        d = random.choice(valid_ds)
        T = d
        target = op_star(B, T, C=C, K=K, offset_mode=offset_mode, F=F)
        if target == F:
            target = off + 1
        return target

    return off + 1

def solve_for_x(a1: int, a2: int, a3: int, b: int, target: int, C: int, K: int, offset_mode: int, F: int) -> int:
    """
    Solve X in ((a1※a2)※a3)※(X※b) = target under parametric operator.
    Return the unique positive integer X; raise ValueError otherwise.
    """
    if not all(isinstance(v, int) for v in [a1, a2, a3, b, target, C, K, offset_mode, F]):
        raise ValueError("solve_for_x requires integers")
    if offset_mode not in (0, 1):
        raise ValueError("offset_mode must be 0 or 1")
    off = C if offset_mode == 0 else K
    B = _compute_B(a1, a2, a3, C, K, offset_mode, F)
    candidates_T: Set[int] = set()

    denom = target - off
    if denom > 0 and (B % denom == 0):
        T1 = B // denom
        if T1 > 0:
            candidates_T.add(T1)
    if denom > 0:
        T2 = denom * B
        if T2 > 0:
            candidates_T.add(T2)

    solutions: Set[int] = set()
    for T in candidates_T:
        if op_star(B, T, C=C, K=K, offset_mode=offset_mode, F=F) != target:
            continue
        k = T - off
        if k <= 0:
            continue
        x1 = k * b
        if x1 > 0 and op_star(x1, b, C=C, K=K, offset_mode=offset_mode, F=F) == T:
            solutions.add(x1)
        if b % k == 0:
            x2 = b // k
            if x2 > 0 and op_star(x2, b, C=C, K=K, offset_mode=offset_mode, F=F) == T:
                solutions.add(x2)

    if len(solutions) == 1:
        return next(iter(solutions))
    raise ValueError("No unique positive integer solution X found")

def assert_unique_x(a1: int, a2: int, a3: int, b: int, target: int, C: int, K: int, offset_mode: int, F: int) -> bool:
    """
    Return True iff there is exactly one positive integer X solving
    ((a1※a2)※a3)※(X※b) = target.
    """
    try:
        _ = solve_for_x(a1, a2, a3, b, target, C, K, offset_mode, F)
        return True
    except Exception:
        return False

def make_v(base: int, ratio: int, mode: int, first: bool) -> int:
    """
    Deterministically generate a pair (vA, vB) that ensures one divides the other:
    - mode == 1: pair = (base * ratio, base)
    - mode == 0: pair = (base, base * ratio)
    'first' selects which of the pair to return.
    """
    if not all(isinstance(v, int) for v in [base, ratio, mode]):
        raise ValueError("make_v requires integers")
    if ratio <= 1 or base <= 0:
        raise ValueError("Invalid base/ratio")
    if mode not in (0, 1):
        raise ValueError("Invalid mode")
    a = base * ratio if mode == 1 else base
    b = base if mode == 1 else base * ratio
    return a if first else b

def gen_res_for_offset(a: int, b: int, C: int, K: int, offset_mode: int, F: int) -> int:
    """
    Compute result via op_star(a, b, ...).
    """
    return op_star(a, b, C=C, K=K, offset_mode=offset_mode, F=F)

def find_theta(a: int, b: int, res: int, offset_mode: int) -> int:
    """
    Given a※b = res and non-fallback case, return the active offset off.
    """
    if b != 0 and a % b == 0:
        return res - (a // b)
    if a != 0 and b % a == 0:
        return res - (b // a)
    raise ValueError("Offset parameter is undetermined when result comes from fallback")

def assert_theta(a: int, b: int, res: int, offset_mode: int) -> bool:
    """
    Assert that theta (active offset) can be determined from a※b = res.
    """
    try:
        _ = find_theta(a, b, res, offset_mode)
        return True
    except Exception:
        return False

def compute_left_chain(a1: int, a2: int, a3: int, t1: int, C: int, K: int, offset_mode: int, F: int) -> int:
    """
    Compute L = (a1※a2)※(a3※t1).
    """
    left = op_star(a1, a2, C=C, K=K, offset_mode=offset_mode, F=F)
    right = op_star(a3, t1, C=C, K=K, offset_mode=offset_mode, F=F)
    return op_star(left, right, C=C, K=K, offset_mode=offset_mode, F=F)

def solve_y_from_target(a1: int, a2: int, a3: int, b: int, target: int, C: int, K: int, offset_mode: int, F: int) -> int:
    """
    Solve Y in ((a1※a2)※a3)※(Y※b) = target.
    Wrapper over solve_for_x for clarity.
    """
    return solve_for_x(a1, a2, a3, b, target, C, K, offset_mode, F)

def assert_unique_y(a1: int, a2: int, a3: int, b: int, target: int, C: int, K: int, offset_mode: int, F: int) -> bool:
    """
    Return True iff there is exactly one positive integer Y solving
    ((a1※a2)※a3)※(Y※b) = target.
    """
    return assert_unique_x(a1, a2, a3, b, target, C, K, offset_mode, F)

# New functions aligned with Q4 text: R = (u1※u2)※(Y※t2)
def solve_y_two_step(u1: int, u2: int, b: int, target: int, C: int, K: int, offset_mode: int, F: int) -> int:
    """
    Solve Y in ( (u1※u2) ) ※ ( Y※b ) = target.
    Return the unique positive integer Y; raise ValueError otherwise.
    """
    if not all(isinstance(v, int) for v in [u1, u2, b, target, C, K, offset_mode, F]):
        raise ValueError("solve_y_two_step requires integers")
    if offset_mode not in (0, 1):
        raise ValueError("offset_mode must be 0 or 1")
    off = C if offset_mode == 0 else K
    L = op_star(u1, u2, C=C, K=K, offset_mode=offset_mode, F=F)

    candidates_T: Set[int] = set()
    denom = target - off
    if denom > 0 and (L % denom == 0):
        T1 = L // denom
        if T1 > 0:
            candidates_T.add(T1)
    if denom > 0:
        T2 = denom * L
        if T2 > 0:
            candidates_T.add(T2)

    solutions: Set[int] = set()
    for T in candidates_T:
        if op_star(L, T, C=C, K=K, offset_mode=offset_mode, F=F) != target:
            continue
        k = T - off
        if k <= 0:
            continue
        y1 = k * b
        if y1 > 0 and op_star(y1, b, C=C, K=K, offset_mode=offset_mode, F=F) == T:
            solutions.add(y1)
        if b % k == 0:
            y2 = b // k
            if y2 > 0 and op_star(y2, b, C=C, K=K, offset_mode=offset_mode, F=F) == T:
                solutions.add(y2)

    if len(solutions) == 1:
        return next(iter(solutions))
    raise ValueError("No unique positive integer solution Y found")

def assert_unique_y_two_step(u1: int, u2: int, b: int, target: int, C: int, K: int, offset_mode: int, F: int) -> bool:
    """
    Return True iff there is exactly one positive integer Y solving
    (u1※u2)※(Y※b) = target.
    """
    try:
        _ = solve_y_two_step(u1, u2, b, target, C, K, offset_mode, F)
        return True
    except Exception:
        return False

# Backward-compatibility helper names (not used by YAML but safe to export)
def gen_res_for_c(a: int, b: int, C: int) -> int:
    return op_star(a, b, C=C, K=0, offset_mode=0, F=24)

def find_c(a: int, b: int, res: int) -> int:
    if b != 0 and a % b == 0:
        return res - (a // b)
    if a != 0 and b % a == 0:
        return res - (b // a)
    raise ValueError("C is undetermined when result is fallback")

# -----------------------------
# New helper generators
# -----------------------------
def gen_q1_args(C: int, K: int, offset_mode: int, F: int) -> List[int]:
    """
    Generate (a1, a2, a3, a4, b1) for Q1 such that:
    - At least two of t1=(a1※a2), t2=(t1※a3), t3=(a4※b1) are non-fallback
    - Prefer final result ((t2)※(t3)) non-fallback (if possible)
    """
    for _ in range(1000):
        a1 = random.randint(12, 150)
        a2 = random.randint(12, 150)
        a3 = random.randint(3, 40)
        a4 = random.randint(50, 160)
        b1 = random.randint(5, 120)

        t1 = op_star(a1, a2, C=C, K=K, offset_mode=offset_mode, F=F)
        t2 = op_star(t1, a3, C=C, K=K, offset_mode=offset_mode, F=F)
        t3 = op_star(a4, b1, C=C, K=K, offset_mode=offset_mode, F=F)
        nf = (t1 != F) + (t2 != F) + (t3 != F)
        final_val = op_star(t2, t3, C=C, K=K, offset_mode=offset_mode, F=F)
        if nf >= 2 and final_val != F:
            return [a1, a2, a3, a4, b1]
    # Fallback: still ensure nf >= 2 even if final may be F
    for _ in range(1000):
        a1 = random.randint(12, 150)
        a2 = random.randint(12, 150)
        a3 = random.randint(3, 40)
        a4 = random.randint(50, 160)
        b1 = random.randint(5, 120)

        t1 = op_star(a1, a2, C=C, K=K, offset_mode=offset_mode, F=F)
        t2 = op_star(t1, a3, C=C, K=K, offset_mode=offset_mode, F=F)
        t3 = op_star(a4, b1, C=C, K=K, offset_mode=offset_mode, F=F)
        nf = (t1 != F) + (t2 != F) + (t3 != F)
        if nf >= 2:
            return [a1, a2, a3, a4, b1]
    # Last resort: any random
    return [random.randint(12, 150), random.randint(12, 150), random.randint(3, 40),
            random.randint(50, 160), random.randint(5, 120)]

def gen_q4_params(C: int, K: int, offset_mode: int, F: int) -> List[int]:
    """
    Generate (u1, u2, u3, t1, t2, target4) for Q4 such that:
    - T = (u3※t1) is non-fallback and k = T - theta > 0
    - Choose t2 s.t. t2 % k != 0, so Y = k * t2 is the unique positive solution
    - Prefer L = (u1※u2) non-fallback and target4 = L※T non-fallback
    """
    theta = C if offset_mode == 0 else K
    for _ in range(2000):
        base_u = random.randint(3, 80)
        ratio = random.randint(2, 9)
        mode = random.randint(0, 1)
        u1 = make_v(base_u, ratio, mode, True)
        u2 = make_v(base_u, ratio, mode, False)

        u3 = random.randint(4, 90)
        t1 = random.randint(2, 12)

        T = op_star(u3, t1, C=C, K=K, offset_mode=offset_mode, F=F)
        if T == F:
            continue
        k = T - theta
        if k <= 0:
            continue

        t2 = random.randint(3, 90)
        if t2 % k == 0:
            continue

        L = op_star(u1, u2, C=C, K=K, offset_mode=offset_mode, F=F)
        if L == F:
            continue

        target4 = op_star(L, T, C=C, K=K, offset_mode=offset_mode, F=F)
        if target4 == F:
            continue

        return [u1, u2, u3, t1, t2, target4]

    # Fallback: Relax non-fallback on target4 (still unique Y)
    for _ in range(2000):
        base_u = random.randint(3, 80)
        ratio = random.randint(2, 9)
        mode = random.randint(0, 1)
        u1 = make_v(base_u, ratio, mode, True)
        u2 = make_v(base_u, ratio, mode, False)

        u3 = random.randint(4, 90)
        t1 = random.randint(2, 12)

        T = op_star(u3, t1, C=C, K=K, offset_mode=offset_mode, F=F)
        if T == F:
            continue
        k = T - theta
        if k <= 0:
            continue

        t2 = random.randint(3, 90)
        if t2 % k == 0:
            continue

        L = op_star(u1, u2, C=C, K=K, offset_mode=offset_mode, F=F)
        target4 = op_star(L, T, C=C, K=K, offset_mode=offset_mode, F=F)
        return [u1, u2, u3, t1, t2, target4]

    # Last resort: simple construction with fixed small values to guarantee constraints
    u1, u2, u3, t1 = 6, 3, 8, 2
    T = op_star(u3, t1, C=C, K=K, offset_mode=offset_mode, F=F)
    k = (T - theta) if T != F else 1
    t2 = 7 if k != 0 and (7 % k != 0) else 5
    L = op_star(u1, u2, C=C, K=K, offset_mode=offset_mode, F=F)
    target4 = op_star(L, T, C=C, K=K, offset_mode=offset_mode, F=F)
    return [u1, u2, u3, t1, t2, target4]