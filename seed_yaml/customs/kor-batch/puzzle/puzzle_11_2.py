# puzzle_11_6.py
import random
from typing import List, Tuple, Set, Dict

def _all_cells(row_num: int, col_num: int) -> List[Tuple[int, int]]:
    """Return list of all (row, col) zero-based index pairs."""
    return [(r, c) for r in range(row_num) for c in range(col_num)]

def pick_fixed_positions(row_num: int, col_num: int, k: int) -> List[Tuple[int, int]]:
    """
    Pick k distinct cells as fixed clue positions.
    Bias toward inner area when possible for diversity and to avoid trivial corner-only clues.
    """
    candidates = _all_cells(row_num, col_num)
    # Prefer inner area on larger grids
    inner = [(r, c) for (r, c) in candidates if 0 < r < row_num - 1 and 0 < c < col_num - 1]
    if len(inner) >= k and row_num >= 3 and col_num >= 3:
        candidates = inner
    k = min(k, len(candidates))
    return random.sample(candidates, k) if k > 0 else []

def pick_question_position(row_num: int, col_num: int, fixed_positions: List[Tuple[int, int]]) -> Tuple[int, int]:
    """
    Pick one cell for the query that is not in fixed_positions.
    """
    fixed_set: Set[Tuple[int, int]] = set(fixed_positions)
    candidates = [(r, c) for r in range(row_num) for c in range(col_num) if (r, c) not in fixed_set]
    if not candidates:
        candidates = _all_cells(row_num, col_num)
    return random.choice(candidates)

def choose_parity_type(row_num: int, col_num: int) -> int:
    """
    Retained for compatibility; not used.
    """
    return random.choice([0, 1])

def choose_diag_sum_type(row_num: int, col_num: int) -> int:
    """
    Keep revealing both main and anti diagonals to strengthen uniqueness in the final puzzle.
    """
    return 3

def choose_gap_limits(row_num: int, col_num: int) -> Tuple[int, int]:
    """
    Minimal adjacent gaps for rows and columns: (row_gap_min, col_gap_min).
    Use (1, 1) as a baseline to ensure feasibility.
    """
    return (1, 1)

def choose_edge_band_type(row_num: int, col_num: int) -> int:
    """
    Edge band type for puzzle text:
    0: none
    5: corners sum
    Keep corners sum as a stable auxiliary clue.
    """
    return 5

def choose_subblock_clues(row_num: int, col_num: int) -> List[Tuple[int, int]]:
    """
    Choose a subset of anchors (r, c) for 2x2 subblocks (top-left corners).
    Use a random subset (roughly up to half) to avoid over-constraining while keeping solvability.
    """
    max_r = row_num - 1
    max_c = col_num - 1
    if max_r <= 0 or max_c <= 0:
        return []
    all_anchors = [(r, c) for r in range(max_r) for c in range(max_c)]
    total = len(all_anchors)
    # choose between 1 and max(1, total // 2)
    upper = max(1, total // 2)
    k = random.randint(1, upper)
    k = min(k, total)
    return random.sample(all_anchors, k)

def choose_parity_count_targets(row_num: int, col_num: int) -> Dict[str, List[int]]:
    """
    Choose subsets of rows and columns to reveal their odd-number counts.
    Use small random subsets to keep challenge while aiding uniqueness.
    """
    rows_idx = list(range(row_num))
    cols_idx = list(range(col_num))
    max_r = max(1, row_num // 2)
    max_c = max(1, col_num // 2)
    r_k = random.randint(1, max_r)
    c_k = random.randint(1, max_c)
    r_k = min(r_k, len(rows_idx))
    c_k = min(c_k, len(cols_idx))
    rows_sample = random.sample(rows_idx, r_k) if r_k > 0 else []
    cols_sample = random.sample(cols_idx, c_k) if c_k > 0 else []
    return {"rows": rows_sample, "cols": cols_sample}