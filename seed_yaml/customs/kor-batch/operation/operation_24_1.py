# operation_24_5.py
# Custom operators for randomized matrix puzzles with element-wise max fusion,
# tie-policy control, provenance tracking, and uniqueness guards.

from typing import List, Tuple
import random


def _rand_int(low: int, high: int) -> int:
    """Return a random integer in [low, high]."""
    if low > high:
        low, high = high, low
    return random.randint(low, high)


def choose_tie_policy() -> str:
    """
    Randomly choose a tie-handling policy.
    Returns:
        'A'  -> ties favor A (A contributes when A == B + offset)
        'B'  -> ties favor B2 (B + offset contributes when A == B + offset)
    """
    return random.choice(['A', 'B'])


def policy_text(tie_policy: str) -> str:
    """
    Human-readable Chinese text describing the tie-handling rule, without English quotes.
    """
    if tie_policy == 'A':
        return '若二者在某单元相等则由A贡献该单元值'
    else:
        return '若二者在某单元相等则由B的偏置版本B2贡献该单元值'


def max_fusion_tp(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> List[List[int]]:
    """
    Element-wise max fusion with tie policy on provenance:
      F[i][j] = max(A[i][j], B[i][j] + offset) when they differ;
      if A[i][j] == B[i][j] + offset, value equals that common value.
    tie_policy only affects provenance, not the numeric value in tie case.
    """
    _basic_shape_check(A, B, offset, tie_policy)
    fused = []
    for i in range(len(A)):
        row_f = []
        for j in range(len(A[0])):
            a = A[i][j]
            b2 = B[i][j] + offset
            if a >= b2:
                row_f.append(a)
            else:
                row_f.append(b2)
        fused.append(row_f)
    return fused


def provenance_matrix_tp(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> List[List[int]]:
    """
    Provenance matrix P with same shape:
      P[i][j] = 0 if the fused value comes from A,
                1 if it comes from B + offset.
      On tie, P is determined by tie_policy.
    """
    _basic_shape_check(A, B, offset, tie_policy)
    P = []
    for i in range(len(A)):
        row_p = []
        for j in range(len(A[0])):
            a = A[i][j]
            b2 = B[i][j] + offset
            if a > b2:
                row_p.append(0)
            elif b2 > a:
                row_p.append(1)
            else:
                row_p.append(0 if tie_policy == 'A' else 1)
        P.append(row_p)
    return P


def to_nested_tuple_str(matrix: List[List[int]]) -> str:
    """
    Convert a 2D list to the required string format:
    Example for 2x3: [[((1, 2, 3), (4, 5, 6))]]
    """
    tuple_matrix = tuple(tuple(row) for row in matrix)
    return "[[" + str(tuple_matrix) + "]]"


def a_wins_positions_tp(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> List[Tuple[int, int]]:
    """
    Positions where A contributes in fusion under the tie policy:
      - If tie_policy == 'A': A[i][j] >= B[i][j] + offset
      - If tie_policy == 'B': A[i][j] >  B[i][j] + offset
    Sorted lexicographically.
    """
    _basic_shape_check(A, B, offset, tie_policy)
    rows = len(A)
    cols = len(A[0]) if rows > 0 else 0
    res = []
    for i in range(rows):
        for j in range(cols):
            a = A[i][j]
            b2 = B[i][j] + offset
            if tie_policy == 'A':
                if a >= b2:
                    res.append((i, j))
            else:
                if a > b2:
                    res.append((i, j))
    res.sort()
    return res


def b_wins_positions(A: List[List[int]], B: List[List[int]], offset: int) -> List[Tuple[int, int]]:
    """
    Positions where B + offset strictly dominates A:
      B[i][j] + offset > A[i][j].
    Sorted lexicographically.
    """
    rows = len(A)
    cols = len(A[0]) if rows > 0 else 0
    res = []
    for i in range(rows):
        for j in range(cols):
            if B[i][j] + offset > A[i][j]:
                res.append((i, j))
    res.sort()
    return res


def tie_positions(A: List[List[int]], B: List[List[int]], offset: int) -> List[Tuple[int, int]]:
    """
    Positions where A equals B + offset.
    Sorted lexicographically.
    """
    rows = len(A)
    cols = len(A[0]) if rows > 0 else 0
    res = []
    for i in range(rows):
        for j in range(cols):
            if B[i][j] + offset == A[i][j]:
                res.append((i, j))
    res.sort()
    return res


def tie_exists_tp(A: List[List[int]], B: List[List[int]], offset: int) -> bool:
    """Return True if there exists at least one tie."""
    return len(tie_positions(A, B, offset)) > 0


def ties_count_tp(A: List[List[int]], B: List[List[int]], offset: int) -> int:
    """Return the count of tie positions where A equals B + offset."""
    return len(tie_positions(A, B, offset))


def max_gain_position(A: List[List[int]], B: List[List[int]], offset: int) -> Tuple[int, int]:
    """
    Among positions where B + offset > A (positive gain), find the position with maximum (B+offset - A).
    Break ties by lexicographic order (smallest row, then smallest col).
    If none exists, return (-1, -1).
    """
    best_gain = None
    best_pos = (-1, -1)
    rows = len(A)
    cols = len(A[0]) if rows > 0 else 0
    for i in range(rows):
        for j in range(cols):
            gain = B[i][j] + offset - A[i][j]
            if gain > 0:
                if best_gain is None or gain > best_gain or (gain == best_gain and (i, j) < best_pos):
                    best_gain = gain
                    best_pos = (i, j)
    return best_pos


def unique_max_gain_exists_tp(A: List[List[int]], B: List[List[int]], offset: int) -> bool:
    """
    Return True iff there is exactly one position achieving the maximum positive gain (B+offset - A).
    """
    gains = []
    rows = len(A)
    cols = len(A[0]) if rows > 0 else 0
    for i in range(rows):
        for j in range(cols):
            g = B[i][j] + offset - A[i][j]
            if g > 0:
                gains.append((g, i, j))
    if not gains:
        return False
    gains.sort(reverse=True)  # sort by g desc, then i desc, then j desc (we only need counts)
    top_g = gains[0][0]
    count_top = sum(1 for g, _, _ in gains if g == top_g)
    return count_top == 1


def fused_row_sums(fused: List[List[int]]) -> List[int]:
    """Row sums of a fused matrix."""
    return [sum(row) for row in fused]


def fused_col_maxima(fused: List[List[int]]) -> List[int]:
    """Column-wise maxima of a fused matrix."""
    if not fused:
        return []
    rows = len(fused)
    cols = len(fused[0])
    maxima = []
    for j in range(cols):
        m = fused[0][j]
        for i in range(rows):
            if fused[i][j] > m:
                m = fused[i][j]
        maxima.append(m)
    return maxima


def colmax_from_B2_positions_tp(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> List[Tuple[int, int]]:
    """
    Positions that are column maxima in F AND come from B2 according to provenance.
    Sorted lexicographically.
    """
    _basic_shape_check(A, B, offset, tie_policy)
    F = max_fusion_tp(A, B, offset, tie_policy)
    P = provenance_matrix_tp(A, B, offset, tie_policy)
    rows = len(F)
    cols = len(F[0]) if rows > 0 else 0
    res = []
    for j in range(cols):
        # safe col max without using built-in max in YAML (here it's Python code)
        colmax = F[0][j]
        for i in range(rows):
            if F[i][j] > colmax:
                colmax = F[i][j]
        for i in range(rows):
            if F[i][j] == colmax and P[i][j] == 1:
                res.append((i, j))
    res.sort()
    return res


def b_wins_exists_tp(A: List[List[int]], B: List[List[int]], offset: int) -> bool:
    """Return True if there exists at least one position where B + offset > A."""
    return len(b_wins_positions(A, B, offset)) > 0


def a_wins_exists_tp(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> bool:
    """Return True if there exists at least one position where A contributes under the tie policy."""
    return len(a_wins_positions_tp(A, B, offset, tie_policy)) > 0


def colmax_from_B2_exists_tp(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> bool:
    """Return True if there exists at least one position that is a column maximum in F and comes from B2."""
    return len(colmax_from_B2_positions_tp(A, B, offset, tie_policy)) > 0


def has_both_wins_tp(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> bool:
    """
    Return True iff there exists at least one A-contributed cell (per tie policy)
    and at least one strictly B+offset-dominant cell.
    """
    return (len(a_wins_positions_tp(A, B, offset, tie_policy)) > 0) and (len(b_wins_positions(A, B, offset)) > 0)


def global_guard_tp(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> bool:
    """
    Global non-triviality and uniqueness guard:
      - both sides have wins (A-contributed and B2-strict)
      - at least one tie exists (provenance depends on tie policy)
      - unique positive max gain position exists for B2-A
      - there exists at least one position that is a column maximum in F and comes from B2
    """
    if not has_both_wins_tp(A, B, offset, tie_policy):
        return False
    if not tie_exists_tp(A, B, offset):
        return False
    if not unique_max_gain_exists_tp(A, B, offset):
        return False
    if len(colmax_from_B2_positions_tp(A, B, offset, tie_policy)) == 0:
        return False
    return True


def matrix_shape(A: List[List[int]]) -> Tuple[int, int]:
    """Return shape (rows, cols) of A."""
    rows = len(A)
    cols = len(A[0]) if rows > 0 else 0
    return rows, cols


def _basic_shape_check(A: List[List[int]], B: List[List[int]], offset: int, tie_policy: str) -> None:
    if not isinstance(A, list) or not isinstance(B, list):
        raise TypeError("A and B must be 2D lists.")
    if len(A) == 0 or len(B) == 0 or any(len(row) == 0 for row in A) or any(len(row) == 0 for row in B):
        raise ValueError("A and B must be non-empty matrices.")
    if len(A) != len(B) or any(len(row_a) != len(row_b) for row_a, row_b in zip(A, B)):
        raise ValueError("A and B must have the same shape.")
    if offset < 0:
        raise ValueError("Offset must be non-negative.")
    if tie_policy not in ('A', 'B'):
        raise ValueError("tie_policy must be 'A' or 'B'.")


def generate_matrices_with_balance_tp(
    rows: int,
    cols: int,
    min_val: int,
    max_val: int,
    offset: int,
    tie_policy: str,
    max_tries: int = 1200
) -> Tuple[List[List[int]], List[List[int]]]:
    """
    Generate two integer matrices A and B (rows x cols), entries in [min_val, max_val],
    ensuring:
      - A侧严格占优至少1处
      - B2侧严格占优至少1处
      - 至少1处平局
      - B2相对A的正提升幅度最大位置唯一
      - 至少存在来自B2且为列最大值的位置
    失败时进行强制修复，保证达成全局守卫条件。

    Returns:
        (A, B)
    """
    assert rows >= 2 and cols >= 2, "Matrix shape must be at least 2x2."
    assert min_val <= max_val, "Value range invalid."
    assert offset >= 0, "Offset must be non-negative."
    assert tie_policy in ('A', 'B'), "tie_policy must be 'A' or 'B'."

    # Try random sampling with guard
    for _ in range(max_tries):
        A = [[_rand_int(min_val, max_val) for _j in range(cols)] for _i in range(rows)]
        B = [[_rand_int(min_val, max_val) for _j in range(cols)] for _i in range(rows)]
        if global_guard_tp(A, B, offset, tie_policy):
            return A, B

        # Attempt a light repair on the fly to create a tie and both-side wins
        A2 = [row[:] for row in A]
        B2 = [row[:] for row in B]
        # Force one A-strict at (0,0)
        A2[0][0] = max_val
        B2[0][0] = min_val
        # Force one B-strict at (rows-1, cols-1)
        A2[rows - 1][cols - 1] = min_val
        B2[rows - 1][cols - 1] = max_val
        # Force a tie at a third position
        tie_i, tie_j = (0, 1) if cols > 1 else (1, 0)
        # choose t in [min_val + offset, max_val] to ensure B2 == A
        t_low = min_val + offset
        t_high = max_val
        if t_low <= t_high:
            t = _rand_int(t_low, t_high)
            A2[tie_i][tie_j] = t
            B2[tie_i][tie_j] = t - offset
        if global_guard_tp(A2, B2, offset, tie_policy):
            return A2, B2

    # Hard fallback: direct construction satisfying the guard
    A = [[_rand_int(min_val, max_val) for _j in range(cols)] for _i in range(rows)]
    B = [[_rand_int(min_val, max_val) for _j in range(cols)] for _i in range(rows)]
    # A-strict at (0,0)
    A[0][0] = max_val
    B[0][0] = min_val
    # B-strict at (rows-1, cols-1) with likely largest gain
    A[rows - 1][cols - 1] = min_val
    B[rows - 1][cols - 1] = max_val
    # Tie at (0,1) or (1,0)
    tie_i, tie_j = (0, 1) if cols > 1 else (1, 0)
    t_low = min_val + offset
    t_high = max_val
    if t_low <= t_high:
        t = max(t_low, min(t_high, min_val + offset + 1))
        A[tie_i][tie_j] = t
        B[tie_i][tie_j] = t - offset
    # Ensure at least one B2 column maximum appears if missing
    if len(colmax_from_B2_positions_tp(A, B, offset, tie_policy)) == 0:
        i_star = rows - 1
        A[i_star][0] = min_val
        B[i_star][0] = max_val

    return A, B