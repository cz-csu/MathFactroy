# operation_2_7.py
import random
from typing import Dict, List, Tuple

def _sample_pair(bound: int) -> Tuple[int, int]:
    """Sample a single (A, B) from [-bound, bound], avoiding (0, 0)."""
    while True:
        A = random.randint(-bound, bound)
        B = random.randint(-bound, bound)
        if not (A == 0 and B == 0):
            return A, B

def _valid_coeff(A: int, B: int, alpha: int, beta: int) -> bool:
    """Ensure scaled coefficient (alpha*A + beta*B) != 0 to keep equations informative."""
    return (alpha * A + beta * B) != 0

def _det(A1: int, B1: int, A2: int, B2: int) -> int:
    """
    Determinant w.r.t. linear system on (x, y):
      [A1 B1]
      [A2 B2]
    det = A1*B2 - A2*B1
    """
    return A1 * B2 - A2 * B1

def format_op_text(alpha: int, beta: int) -> str:
    """
    Pretty print the operator definition part:
      (alpha*A + beta*B) × (xA + yB)
    with proper sign formatting, e.g., (2A − 3B) × (xA + yB).
    """
    def term(c: int, v: str) -> str:
        if c == 0:
            return ""
        if c == 1:
            return f"{v}"
        if c == -1:
            return f"-{v}"
        return f"{c}{v}"
    A_part = term(alpha, "A")
    B_part = term(beta, "B")
    if A_part and B_part:
        # combine with proper sign spacing, turn "+ -" into "− "
        sign = " + " if beta > 0 else " − "
        core = f"{A_part}{sign}{abs(beta)}B" if beta not in (1, -1) else f"{A_part}{sign}{'B'}"
    elif A_part:
        core = A_part
    elif B_part:
        core = B_part
    else:
        # should not happen due to generation, fallback:
        core = "0"
    return f"({core}) × (xA + yB)"

def generate_linear_obs(obs_num: int, coef_bound: int, ab_bound: int, xy_bound: int) -> Dict[str, List[int]]:
    """
    Generate consistent observations and randomized rule mix:
        A○B = (alpha*A + beta*B) * (x*A + y*B)
    ensuring:
      - x > 0, y > 0 (integers), and x != y to allow a firm comparison hint
      - base has at least one non-degenerate pair to fix (x, y)
      - comparison hint between x and y is always provided (cmp_flag in {1, 2})
      - sum hint on bracket parts always provided
      - sign/order hints included with certain probability to avoid over-exposure
      - equality count biased to 2 (harder), small chance to be 3 (easier)
    """
    obs_num = max(3, obs_num)

    for _ in range(4000):
        # Sample x, y positive with x != y
        x = random.randint(1, max(1, xy_bound))
        y = random.randint(1, max(1, xy_bound))
        tries_xy = 0
        while x == y and tries_xy < 1000:
            tries_xy += 1
            x = random.randint(1, max(1, xy_bound))
            y = random.randint(1, max(1, xy_bound))
        if x == y:
            continue

        # Sample non-zero (alpha, beta), not both zero
        tries_coeff = 0
        while True:
            tries_coeff += 1
            alpha = random.randint(-coef_bound, coef_bound)
            beta = random.randint(-coef_bound, coef_bound)
            if not (alpha == 0 and beta == 0):
                break
            if tries_coeff > 1000:
                break
        if alpha == 0 and beta == 0:
            continue

        # Sample obs_num pairs (A, B) satisfying valid coeff
        As: List[int] = []
        Bs: List[int] = []
        tries_pairs = 0
        while len(As) < obs_num and tries_pairs < 10000:
            tries_pairs += 1
            A, B = _sample_pair(ab_bound)
            if not _valid_coeff(A, B, alpha, beta):
                continue
            As.append(A)
            Bs.append(B)
        if len(As) < obs_num:
            continue

        # At least one pair with non-zero determinant
        candidate_pairs = []
        for i in range(obs_num):
            for j in range(i + 1, obs_num):
                if _det(As[i], Bs[i], As[j], Bs[j]) != 0:
                    candidate_pairs.append((i, j))
        if not candidate_pairs:
            continue

        # Compute Rs and bracket parts s_i
        Rs: List[int] = []
        s_values: List[int] = []
        for i in range(obs_num):
            C = alpha * As[i] + beta * Bs[i]
            si = x * As[i] + y * Bs[i]
            s_values.append(si)
            Ri = C * si
            Rs.append(Ri)

        # Equality indices: bias to 2, occasional 3 if available
        base_i, base_j = random.choice(candidate_pairs)
        eq_indices_set = {base_i, base_j}
        want_three = (random.random() < 0.25)  # 25% chance to include a 3rd equality
        if want_three and obs_num >= 3:
            rest = [k for k in range(obs_num) if k not in eq_indices_set]
            random.shuffle(rest)
            if rest:
                eq_indices_set.add(rest[0])
        eq_indices = sorted(list(eq_indices_set))

        # Probabilistic inclusion of sign and order hints
        include_sign = random.random() < 0.7
        include_order = random.random() < 0.7

        # Sign hints from indices where s_i != 0
        sign_candidates = [i for i in range(obs_num) if s_values[i] != 0]
        random.shuffle(sign_candidates)
        ineq_idx: List[int] = []
        ineq_sgn: List[int] = []
        if include_sign and sign_candidates:
            max_take = min(2, len(sign_candidates))
            take = random.randint(1, max_take)
            for i in sign_candidates[:take]:
                sgn = 1 if s_values[i] > 0 else -1
                ineq_idx.append(i)
                ineq_sgn.append(sgn)

        # Comparison hint between x and y (always provided and true)
        cmp_flag = 1 if x < y else 2

        # Sum hint over a subset of eq_indices: size 2..min(3, len(eq_indices))
        eq_pool = eq_indices[:]
        random.shuffle(eq_pool)
        sum_size = random.randint(2, min(3, len(eq_pool))) if len(eq_pool) >= 2 else 2
        sum_indices = sorted(eq_pool[:sum_size])
        sum_value = sum(s_values[i] for i in sum_indices)

        # Order hints: choose up to 2 pairs across all indices where s_i != s_j
        pairs = []
        for i in range(obs_num):
            for j in range(i + 1, obs_num):
                if s_values[i] != s_values[j]:
                    pairs.append((i, j))
        random.shuffle(pairs)
        ord_left: List[int] = []
        ord_right: List[int] = []
        ord_sgn: List[int] = []
        if include_order and pairs:
            ord_num = random.randint(1, min(2, len(pairs)))
            for (li, lj) in pairs[:ord_num]:
                if s_values[li] < s_values[lj]:
                    ord_left.append(li)
                    ord_right.append(lj)
                    ord_sgn.append(1)
                else:
                    ord_left.append(li)
                    ord_right.append(lj)
                    ord_sgn.append(-1)

        # Ask index from eq_indices
        ask_idx = random.choice(eq_indices)

        return {
            'As': As,
            'Bs': Bs,
            'Rs': Rs,
            'alpha': alpha,
            'beta': beta,
            'eq_indices': eq_indices,
            'ineq_idx': ineq_idx,
            'ineq_sgn': ineq_sgn,
            'cmp_flag': cmp_flag,
            'sum_indices': sum_indices,
            'sum_value': sum_value,
            'ord_left': ord_left,
            'ord_right': ord_right,
            'ord_sgn': ord_sgn,
            'ask_idx': ask_idx
        }

    # Fallback deterministic configuration
    x, y = 2, 5
    alpha, beta = 1, 3
    As = [8, 3, 5]
    Bs = [1, 5, -2]
    s_values = [x * As[i] + y * Bs[i] for i in range(len(As))]
    Rs = []
    for i in range(len(As)):
        C = alpha * As[i] + beta * Bs[i]
        Rs.append(C * s_values[i])
    eq_indices = [0, 1]
    ineq_idx = []
    ineq_sgn = []
    cmp_flag = 1 if x < y else 2
    sum_indices = [0, 1]
    sum_value = s_values[0] + s_values[1]
    ord_left = []
    ord_right = []
    ord_sgn = []
    ask_idx = 0
    return {
        'As': As,
        'Bs': Bs,
        'Rs': Rs,
        'alpha': alpha,
        'beta': beta,
        'eq_indices': eq_indices,
        'ineq_idx': ineq_idx,
        'ineq_sgn': ineq_sgn,
        'cmp_flag': cmp_flag,
        'sum_indices': sum_indices,
        'sum_value': sum_value,
        'ord_left': ord_left,
        'ord_right': ord_right,
        'ord_sgn': ord_sgn,
        'ask_idx': ask_idx
    }

def format_rules_desc(As: List[int], Bs: List[int], Rs: List[int],
                      alpha: int, beta: int,
                      eq_indices: List[int],
                      ineq_idx: List[int], ineq_sgn: List[int],
                      cmp_flag: int,
                      sum_indices: List[int], sum_value: int,
                      ord_left: List[int], ord_right: List[int], ord_sgn: List[int]) -> str:
    """
    Compose a human-friendly rule description in Chinese, no quotes:
      - list all observations with indices and their (A, B)
      - equality list with indices: 第i条 Ai○Bi = Ri
      - sign hints: 括号部分为正或为负
      - comparison hint: x < y / x > y
      - order hints on bracket parts across any indices
      - sum hint on a subset of bracket parts
    """
    parts: List[str] = []

    n = len(As)
    obs_items = [f"第{i + 1}条 A={As[i]}，B={Bs[i]}" for i in range(n)]
    if obs_items:
        parts.append(f"共有{n}条观测，参数如下：" + "；".join(obs_items))

    eq_items = [f"第{i + 1}条 {As[i]}○{Bs[i]} = {Rs[i]}" for i in eq_indices]
    if eq_items:
        parts.append("给出等式：" + "，".join(eq_items))

    sign_items = []
    for idx, sgn in zip(ineq_idx, ineq_sgn):
        if sgn == 1:
            sign_items.append(f"第{idx + 1}条括号部分为正")
        else:
            sign_items.append(f"第{idx + 1}条括号部分为负")
    if sign_items:
        parts.append("符号线索：" + "，".join(sign_items))

    if cmp_flag == 1:
        parts.append("另有关系约束：x 小于 y")
    elif cmp_flag == 2:
        parts.append("另有关系约束：x 大于 y")

    order_items = []
    for li, ri, sg in zip(ord_left, ord_right, ord_sgn):
        if sg == 1:
            order_items.append(f"第{li + 1}条括号部分小于第{ri + 1}条")
        else:
            order_items.append(f"第{li + 1}条括号部分大于第{ri + 1}条")
    if order_items:
        parts.append("大小关系线索：" + "，".join(order_items))

    if sum_indices:
        idx_text = "、".join(str(i + 1) for i in sum_indices)
        parts.append(f"和值线索：第{idx_text}条括号部分之和等于 {sum_value}")

    return "；".join(parts)