# operation_25_5.py

from typing import List, Dict, Any, Tuple
import random


def _check_same_shape(A: List[List[int]], B: List[List[int]]) -> Tuple[int, int]:
    """Internal: check A and B have same shape and are rectangular; return shape (rows, cols)."""
    if not A or not B:
        raise ValueError("Matrices A and B must be non-empty.")
    if len(A) != len(B):
        raise ValueError("Matrices A and B must have the same number of rows.")
    rows = len(A)
    cols = len(A[0])
    for r in A:
        if len(r) != cols:
            raise ValueError("Matrix A is not rectangular.")
    for r in B:
        if len(r) != cols:
            raise ValueError("Matrix B must have the same number of columns as A and be rectangular.")
    return rows, cols


def rand_matrix(n: int, low: int, high: int) -> List[List[int]]:
    """
    Generate an n x n integer matrix with entries in [low, high] inclusive.
    Ensures the matrix is rectangular and tries to avoid the all-zero matrix.
    """
    if n <= 0:
        raise ValueError("n must be positive.")
    if low > high:
        low, high = high, low
    # Try to avoid the all-zero matrix to make tasks nontrivial.
    for _ in range(12):
        M = [[random.randint(low, high) for _ in range(n)] for _ in range(n)]
        nonzero = any(M[i][j] != 0 for i in range(n) for j in range(n))
        if nonzero:
            return M
    # Fallback
    return [[random.randint(low, high) for _ in range(n)] for _ in range(n)]


def rand_perm(n: int) -> List[int]:
    """
    Return a random permutation of [0, 1, ..., n-1].
    """
    p = list(range(n))
    random.shuffle(p)
    return p


def rand_signs(n: int) -> List[int]:
    """
    Return a vector of length n with entries in {-1, 1}, not all 1 to ensure nontrivial transform.
    """
    while True:
        s = [random.choice([-1, 1]) for _ in range(n)]
        if any(x == -1 for x in s):
            return s


def compute_c(A: List[List[int]], B: List[List[int]], scale_a: int, scale_b: int) -> List[List[int]]:
    """
    Compute C = scale_a * A + scale_b * B element-wise.
    """
    _check_same_shape(A, B)
    rows = len(A)
    cols = len(A[0])
    C = []
    for i in range(rows):
        row = []
        for j in range(cols):
            row.append(scale_a * A[i][j] + scale_b * B[i][j])
        C.append(row)
    return C


def compute_trace(C: List[List[int]]) -> int:
    """
    Compute the trace of a square matrix C.
    """
    if not C or len(C) != len(C[0]):
        raise ValueError("Matrix C must be square to compute trace.")
    t = 0
    for i in range(len(C)):
        t += C[i][i]
    return t


def apply_perm_sign_congruence(C: List[List[int]], perm: List[int], signs: List[int]) -> List[List[int]]:
    """
    Compute T = S * P^T * C * P * S where:
    - P is the permutation matrix defined by perm (row/col reorder),
    - S = diag(signs) with signs[i] in {-1, 1}.
    Implementation detail with indices:
      C_perm[i][j] = C[perm[i]][perm[j]]
      T[i][j] = signs[i] * C_perm[i][j] * signs[j]
    """
    n = len(C)
    if len(C[0]) != n:
        raise ValueError("Matrix must be square for congruence transform.")
    if len(perm) != n or len(signs) != n:
        raise ValueError("perm and signs must have length n.")
    C_perm = [[C[perm[i]][perm[j]] for j in range(n)] for i in range(n)]
    T = [[signs[i] * C_perm[i][j] * signs[j] for j in range(n)] for i in range(n)]
    return T


def check_diag_dom(C: List[List[int]], axis: int = 0, strict: bool = False) -> bool:
    """
    General diagonal dominance checker.
    axis = 0: row-wise, axis = 1: column-wise
    strict = True: |diag| > sum(|off|); strict = False: |diag| >= sum(|off|)
    """
    if not C or len(C) != len(C[0]):
        raise ValueError("Matrix C must be square to check diagonal dominance.")
    n = len(C)
    if axis == 0:
        # Row-wise
        for i in range(n):
            diag = abs(C[i][i])
            off_sum = 0
            for j in range(n):
                if j != i:
                    off_sum += abs(C[i][j])
            if strict:
                if diag <= off_sum:
                    return False
            else:
                if diag < off_sum:
                    return False
        return True
    else:
        # Column-wise
        for j in range(n):
            diag = abs(C[j][j])
            off_sum = 0
            for i in range(n):
                if i != j:
                    off_sum += abs(C[i][j])
            if strict:
                if diag <= off_sum:
                    return False
            else:
                if diag < off_sum:
                    return False
        return True


def matrix_to_str(M: List[List[int]]) -> str:
    """
    Render matrix M as a compact string without spaces, like [[a,b],[c,d]].
    """
    return "[" + ",".join("[" + ",".join(str(x) for x in row) + "]" for row in M) + "]"


def pack_result(A: List[List[int]],
                B: List[List[int]],
                scale_a: int,
                scale_b: int,
                dom_axis: int,
                dom_strict: bool,
                perm: List[int],
                signs: List[int]) -> Dict[str, Any]:
    """
    Compute:
      - C = scale_a * A + scale_b * B
      - T = S * P^T * C * P * S with given perm and signs
      - traceC, traceT
      - dominant = diagonal dominance of T according to dom_axis and dom_strict
    Return a dict with keys: 'C', 'T', 'traceC', 'traceT', 'dominant'
    """
    C = compute_c(A, B, scale_a, scale_b)
    T = apply_perm_sign_congruence(C, perm, signs)
    trC = compute_trace(C)
    trT = compute_trace(T)
    dominant = check_diag_dom(T, axis=dom_axis, strict=dom_strict)
    return {"C": C, "T": T, "traceC": trC, "traceT": trT, "dominant": dominant}


def format_answer(ans: Dict[str, Any]) -> str:
    """
    Convert the answer dict into a strict grading string:
      C|T|traceC|traceT|dominant
    - matrices are printed without spaces, e.g., [[1,0],[0,1]]
    - traces are integers
    - dominant: 1 for True, 0 for False
    """
    C_str = matrix_to_str(ans["C"])
    T_str = matrix_to_str(ans["T"])
    trC = ans["traceC"]
    trT = ans["traceT"]
    dom = 1 if ans["dominant"] else 0
    return f"{C_str}|{T_str}|{trC}|{trT}|{dom}"


def instance_ok(A: List[List[int]],
                B: List[List[int]],
                scale_a: int,
                scale_b: int,
                dom_axis: int,
                dom_strict: bool,
                perm: List[int],
                signs: List[int]) -> bool:
    """
    Quality gate to ensure nontrivial and educational instances:
    - At least one of scale_a, scale_b is non-zero.
    - The combined matrix C has at least one off-diagonal non-zero element.
    - Transformed matrix T is valid and computed.
    - The chosen rule matters: the classification under the chosen rule differs
      from at least one of:
         (1) the other axis with same strictness,
         (2) the same axis with flipped strictness.
      This avoids trivial cases and encourages careful reading of rules.
    """
    if scale_a == 0 and scale_b == 0:
        return False
    try:
        C = compute_c(A, B, scale_a, scale_b)
    except Exception:
        return False
    n = len(C)
    if len(C[0]) != n:
        return False
    off_nonzero = any(C[i][j] != 0 for i in range(n) for j in range(n) if i != j)
    if not off_nonzero:
        return False
    try:
        T = apply_perm_sign_congruence(C, perm, signs)
    except Exception:
        return False
    chosen = check_diag_dom(T, axis=dom_axis, strict=dom_strict)
    other_axis = check_diag_dom(T, axis=1 - dom_axis, strict=dom_strict)
    flip_strict = check_diag_dom(T, axis=dom_axis, strict=not dom_strict)
    # Require chosen to differ from at least one of the two comparators:
    if (chosen == other_axis) and (chosen == flip_strict):
        return False
    return True


def dominance_rule_text(dom_axis: int, dom_strict: bool) -> str:
    """
    Concise dominance rule text in Chinese, with explicit output convention for dominant.
    """
    axis_txt = "按行" if dom_axis == 0 else "按列"
    cmp_txt = "大于" if dom_strict else "大于等于"
    unit_txt = "每一行" if dom_axis == 0 else "每一列"
    strict_txt = "严格" if dom_strict else "非严格"
    templates = [
        f"判定采用{axis_txt}{strict_txt}对角占优 标准为 对{unit_txt}均满足 对角线元素的绝对值{cmp_txt}该{unit_txt}其余元素绝对值之和 若全部满足则dominant取1 否则取0",
        f"dominant表示{axis_txt}{strict_txt}对角占优 即逐一检查{unit_txt} 若对角线元素绝对值{cmp_txt}该{unit_txt}非对角元素绝对值之和 则通过 全部通过时dominant为1 否则为0",
        f"本题使用{axis_txt}{strict_txt}对角占优判定 对{unit_txt}都需满足 对角绝对值{cmp_txt}该{unit_txt}其余绝对值之和 全部满足则记dominant为1 否则为0"
    ]
    return random.choice(templates)


def transform_rule_text(dom_axis: int, dom_strict: bool, perm: List[int], signs: List[int]) -> str:
    """
    Generate a clear Chinese explanation for the transform-plus-dominance rule:
    - First build C = scale_a乘A加scale_b乘B
    - Then build T by simultaneously permuting rows and columns by perm,
      and flipping the sign of the i行与i列 by signs[i] in {-1, 1}.
    - Finally check diagonal dominance on T using dom_axis and dom_strict.
    The returned text contains no English quotes and explicitly states 0-based indexing.
    """
    axis_txt = "按行" if dom_axis == 0 else "按列"
    strict_txt = "严格" if dom_strict else "非严格"
    perm_txt = "[" + ",".join(str(x) for x in perm) + "]"
    signs_txt = "[" + ",".join(str(x) for x in signs) + "]"
    n = len(perm)
    return (
        f"先构造C为scale_a乘A加scale_b乘B 随后按置换向量perm对C同时进行行与列重排并得到C_perm 其中perm为{perm_txt} "
        f"perm长度为{n} 下标从0计数 再按符号向量signs对C_perm做符号同位共轭得到T 即对第i行与第i列同时乘以signs[i] 其中signs为{signs_txt} "
        f"最终在T上判定{axis_txt}{strict_txt}对角占优"
    )


def gen_instance(n: int,
                 a_low: int,
                 a_high: int,
                 b_low: int,
                 b_high: int) -> Dict[str, Any]:
    """
    Generate an instance package dict with keys:
      'A', 'B', 'scale_a', 'scale_b', 'perm', 'signs', 'dom_axis', 'dom_strict'
    Subject to the quality gate instance_ok.

    Strategy:
    - Randomly sample A, B from given ranges.
    - Sample nontrivial integer scales (not both zero), permutation perm, and signs in {-1, 1}.
    - Construct C and T, then choose (dom_axis, dom_strict) from {(0,False),(0,True),(1,False),(1,True)}
      such that the chosen rule's classification differs from at least one comparator as per instance_ok.
    - Retry up to a reasonable cap to ensure stability.
    """
    if n <= 0:
        raise ValueError("n must be positive.")
    tries = 0
    max_tries = 2000

    # Candidate scale pools: allow zeros but forbid both zero simultaneously
    scale_pool = list(range(-3, 4))  # -3..3
    if 0 in scale_pool and len(scale_pool) > 1:
        random.shuffle(scale_pool)

    while tries < max_tries:
        tries += 1
        try:
            A = rand_matrix(n, a_low, a_high)
            B = rand_matrix(n, b_low, b_high)

            # Sample nontrivial scales
            scale_a = random.choice(scale_pool)
            scale_b = random.choice(scale_pool)
            if scale_a == 0 and scale_b == 0:
                # Force at least one non-zero
                scale_a = random.choice([x for x in scale_pool if x != 0])

            # Quick check C and off-diagonal nonzero
            C = compute_c(A, B, scale_a, scale_b)
            if len(C) != len(C[0]):
                continue
            nC = len(C)
            off_nonzero = any(C[i][j] != 0 for i in range(nC) for j in range(nC) if i != j)
            if not off_nonzero:
                continue

            perm = rand_perm(n)
            signs = rand_signs(n)
            T = apply_perm_sign_congruence(C, perm, signs)

            # Evaluate four combos and pick a rule that satisfies the distinctiveness requirement
            candidates = [(0, False), (0, True), (1, False), (1, True)]
            random.shuffle(candidates)
            chosen_axis = None
            chosen_strict = None
            for axis, strict in candidates:
                chosen = check_diag_dom(T, axis=axis, strict=strict)
                other_axis = check_diag_dom(T, axis=1 - axis, strict=strict)
                flip_strict = check_diag_dom(T, axis=axis, strict=not strict)
                if (chosen != other_axis) or (chosen != flip_strict):
                    chosen_axis = axis
                    chosen_strict = strict
                    break
            if chosen_axis is None:
                # No rule passes distinctiveness; resample
                continue

            # Final gate
            if instance_ok(A, B, scale_a, scale_b, chosen_axis, chosen_strict, perm, signs):
                return {
                    "A": A,
                    "B": B,
                    "scale_a": scale_a,
                    "scale_b": scale_b,
                    "perm": perm,
                    "signs": signs,
                    "dom_axis": chosen_axis,
                    "dom_strict": chosen_strict
                }
        except Exception:
            # Any unexpected failure: retry
            continue

    # Fallback: deterministic mild instance (last attempt), try to craft a simple yet valid one
    # This fallback tries stronger scales to induce nontrivial T and distinctiveness.
    A = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    B = rand_matrix(n, b_low, b_high)
    scale_a = 2
    scale_b = 1
    perm = rand_perm(n)
    signs = rand_signs(n)
    C = compute_c(A, B, scale_a, scale_b)
    T = apply_perm_sign_congruence(C, perm, signs)
    # Choose a rule by brute check
    candidates = [(0, False), (0, True), (1, False), (1, True)]
    chosen_axis, chosen_strict = candidates[0]
    for axis, strict in candidates:
        chosen = check_diag_dom(T, axis=axis, strict=strict)
        other_axis = check_diag_dom(T, axis=1 - axis, strict=strict)
        flip_strict = check_diag_dom(T, axis=axis, strict=not strict)
        if (chosen != other_axis) or (chosen != flip_strict):
            chosen_axis = axis
            chosen_strict = strict
            break
    return {
        "A": A,
        "B": B,
        "scale_a": scale_a,
        "scale_b": scale_b,
        "perm": perm,
        "signs": signs,
        "dom_axis": chosen_axis,
        "dom_strict": chosen_strict
    }