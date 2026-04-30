# puzzle_12_8.py
import random
import math
from typing import List, Tuple


def generate_col_multipliers(n: int) -> List[int]:
    """
    Generate a list of length n with column multipliers in {1,2,3},
    ensuring at least two distinct values to reduce degeneracy.
    """
    while True:
        mults = [random.choice([1, 2, 3]) for _ in range(n)]
        if len(set(mults)) >= 2:
            return mults


def generate_row_multipliers(n: int) -> List[int]:
    """
    Generate a list of length n with row multipliers in {1,2,3},
    ensuring at least two distinct values.
    """
    while True:
        mults = [random.choice([1, 2, 3]) for _ in range(n)]
        if len(set(mults)) >= 2:
            return mults


def sample_ones_count(n: int) -> int:
    """
    Sample the number of ones in the target grid.
    Use a moderate density band to avoid trivial instances and extreme densities.
    Guarantee at least n ones to allow non-empty rows/cols constraints if needed.
    """
    total = n * n
    lo = max(n, math.ceil(0.35 * total))
    hi = min(total - n, math.floor(0.65 * total)) if total - n > lo else max(lo, math.floor(0.65 * total))
    if lo > hi:
        lo = max(1, math.ceil(0.30 * total))
        hi = max(lo, math.floor(0.70 * total))
    return random.randint(lo, hi)


def choose_weight_modes() -> Tuple[str, str]:
    """
    Choose row and column weight modes.
    Row modes: 'c_index', 'col_mult', 'c_plus_mult', 'c_times_mult'
    Col modes: 'r_index', 'r_times_col_mult', 'r_plus_col_mult', 'col_mult_only',
               'r_times_row_mult', 'r_times_row_mult_times_col_mult', 'r_plus_row_mult'
    """
    row_modes = ['c_index', 'col_mult', 'c_plus_mult', 'c_times_mult']
    col_modes = [
        'r_index', 'r_times_col_mult', 'r_plus_col_mult', 'col_mult_only',
        'r_times_row_mult', 'r_times_row_mult_times_col_mult', 'r_plus_row_mult'
    ]
    row_mode = random.choice(row_modes)
    col_mode = random.choice(col_modes)
    return row_mode, col_mode


def compute_row_cell_weights(n: int, col_multipliers: List[int], row_mode: str) -> List[int]:
    """
    For each column c (0-based), return the weight contributed to the row sum
    by a selected cell in column c under row_mode.
    """
    weights = []
    for c in range(n):
        c_index = c + 1
        cm = col_multipliers[c]
        if row_mode == 'c_index':
            w = c_index
        elif row_mode == 'col_mult':
            w = cm
        elif row_mode == 'c_plus_mult':
            w = c_index + cm
        elif row_mode == 'c_times_mult':
            w = c_index * cm
        else:
            # Fallback to c_index
            w = c_index
        weights.append(int(w))
    return weights


def compute_col_cell_weights(n: int, col_multipliers: List[int], row_multipliers: List[int], col_mode: str) -> List[List[int]]:
    """
    For each cell (r, c) (0-based), return the weight contributed to the column sum
    by a selected cell under col_mode.
    """
    matrix = [[0 for _ in range(n)] for _ in range(n)]
    for r in range(n):
        r_index = r + 1
        rm = row_multipliers[r]
        for c in range(n):
            cm = col_multipliers[c]
            if col_mode == 'r_index':
                w = r_index
            elif col_mode == 'r_times_col_mult':
                w = r_index * cm
            elif col_mode == 'r_plus_col_mult':
                w = r_index + cm
            elif col_mode == 'col_mult_only':
                w = cm
            elif col_mode == 'r_times_row_mult':
                w = r_index * rm
            elif col_mode == 'r_times_row_mult_times_col_mult':
                w = r_index * rm * cm
            elif col_mode == 'r_plus_row_mult':
                w = r_index + rm
            else:
                w = r_index
            matrix[r][c] = int(w)
    return matrix


def compute_row_col_sums_weighted(grid: List[List[int]],
                                  row_cell_weights: List[int],
                                  col_cell_weights: List[List[int]]) -> Tuple[List[int], List[int]]:
    """
    Compute row_sums and col_sums given:
    - row_cell_weights[c]: weight per selected cell in column c for row sum
    - col_cell_weights[r][c]: weight per selected cell at (r,c) for column sum
    """
    n = len(grid)
    row_sums = []
    for r in range(n):
        s = 0
        for c in range(n):
            s += row_cell_weights[c] * grid[r][c]
        row_sums.append(int(s))
    col_sums = []
    for c in range(n):
        s = 0
        for r in range(n):
            s += col_cell_weights[r][c] * grid[r][c]
        col_sums.append(int(s))
    return row_sums, col_sums


def choose_nonempty_flags(n: int, ones_count: int) -> Tuple[bool, bool]:
    """
    Randomly decide whether to enforce non-empty rows and non-empty columns.
    Ensure feasibility given ones_count >= n; choose with reasonable probabilities.
    """
    enforce_rows = random.random() < 0.7
    enforce_cols = random.random() < 0.5
    return enforce_rows, enforce_cols


def domain_for_nonempty(flag: bool, n: int) -> str:
    """
    Return domain string for dynamic constraints: '[n, n]' if flag else '[0, 0]'.
    Kept for backward compatibility, though current YAML avoids using variable domains.
    """
    if flag:
        return f'[{n}, {n}]'
    else:
        return '[0, 0]'


def format_row_weight_rule_text(row_mode: str) -> str:
    """
    Produce human-readable Chinese text describing row weight rule.
    """
    if row_mode == 'c_index':
        return '每一行的加权和为该行中被选中的单元格的列序号相加'
    elif row_mode == 'col_mult':
        return '每一行的加权和为该行中被选中的单元格的列乘数相加'
    elif row_mode == 'c_plus_mult':
        return '每一行的加权和为该行中被选中的单元格的列序号与列乘数之和相加'
    elif row_mode == 'c_times_mult':
        return '每一行的加权和为该行中被选中的单元格的列序号与该列的列乘数之积相加'
    return '每一行的加权和为该行中被选中的单元格的列序号相加'


def format_col_weight_rule_text(col_mode: str,
                                col_multipliers: List[int],
                                row_multipliers: List[int]) -> str:
    """
    Produce Chinese text describing column weight rule.
    If row multipliers are used, mention their list.
    """
    uses_row_mult = col_mode in ['r_times_row_mult', 'r_times_row_mult_times_col_mult', 'r_plus_row_mult']
    prefix = ''
    if col_mode == 'r_index':
        prefix = '每一列的加权和为该列中被选中的单元格的行序号相加'
    elif col_mode == 'r_times_col_mult':
        prefix = '每一列的加权和为该列中被选中的单元格的行序号乘以该列的列乘数相加'
    elif col_mode == 'r_plus_col_mult':
        prefix = '每一列的加权和为该列中被选中的单元格的行序号与该列的列乘数之和相加'
    elif col_mode == 'col_mult_only':
        prefix = '每一列的加权和为该列中被选中的单元格仅按该列的列乘数相加'
    elif col_mode == 'r_times_row_mult':
        prefix = '每一列的加权和为该列中被选中的单元格的行序号乘以该行的行乘数相加'
    elif col_mode == 'r_times_row_mult_times_col_mult':
        prefix = '每一列的加权和为该列中被选中的单元格的行序号乘以该行的行乘数再乘以该列的列乘数相加'
    elif col_mode == 'r_plus_row_mult':
        prefix = '每一列的加权和为该列中被选中的单元格的行序号与该行的行乘数之和相加'
    if uses_row_mult:
        return prefix + f' 行乘数列表为 {row_multipliers}'
    return prefix


def nonempty_constraints_text(enforce_rows: bool, enforce_cols: bool) -> str:
    """
    Produce a concise Chinese text describing non-empty constraints.
    """
    if enforce_rows and enforce_cols:
        return '此外每一行至少有一个被选中且每一列至少有一个被选中'
    elif enforce_rows and not enforce_cols:
        return '此外每一行至少有一个被选中'
    elif not enforce_rows and enforce_cols:
        return '此外每一列至少有一个被选中'
    else:
        return ''


def generate_target_grid(n: int,
                         ones_count: int,
                         ensure_rows_nonempty: bool,
                         ensure_cols_nonempty: bool) -> List[List[int]]:
    """
    Generate an n x n grid with exactly ones_count ones.
    If ensure_rows_nonempty or ensure_cols_nonempty is True,
    guarantee at least one 1 in every row/col respectively.
    Strategy:
    - If both flags are True: place a 1 on the diagonal to satisfy both, then fill remaining.
    - If only rows: place one per row; if only cols: place one per col.
    - Fill remaining ones randomly without duplicates.
    """
    grid = [[0 for _ in range(n)] for _ in range(n)]
    placed = 0

    if ensure_rows_nonempty and ensure_cols_nonempty:
        for i in range(n):
            if placed < ones_count:
                if grid[i][i] == 0:
                    grid[i][i] = 1
                    placed += 1

    elif ensure_rows_nonempty and not ensure_cols_nonempty:
        cols = list(range(n))
        random.shuffle(cols)
        for r in range(n):
            if placed < ones_count:
                c = cols[r % n]
                if grid[r][c] == 0:
                    grid[r][c] = 1
                    placed += 1

    elif not ensure_rows_nonempty and ensure_cols_nonempty:
        rows = list(range(n))
        random.shuffle(rows)
        for c in range(n):
            if placed < ones_count:
                r = rows[c % n]
                if grid[r][c] == 0:
                    grid[r][c] = 1
                    placed += 1

    all_cells = [(r, c) for r in range(n) for c in range(n)]
    random.shuffle(all_cells)
    for r, c in all_cells:
        if placed >= ones_count:
            break
        if grid[r][c] == 0:
            grid[r][c] = 1
            placed += 1

    return grid


def choose_query_cell(grid: List[List[int]]) -> Tuple[int, int]:
    """
    Choose a random cell to query. Return 1-based indices (r_idx, c_idx).
    """
    n = len(grid)
    r = random.randint(1, n)
    c = random.randint(1, n)
    return r, c


# ---------------- New advanced helpers for global and structural constraints ----------------

def choose_global_weight_mode() -> str:
    """
    Choose a global weight mode for an extra weighted-sum constraint.
    """
    modes = [
        'r_plus_c',
        'r_times_c',
        'r_plus_colmult',
        'r_times_colmult',
        'r_times_rowmult_plus_c',
        'c_times_colmult_plus_r'
    ]
    return random.choice(modes)


def compute_global_weights(n: int,
                           col_multipliers: List[int],
                           row_multipliers: List[int],
                           mode: str) -> List[List[int]]:
    """
    For each cell (r,c) (0-based), produce a weight according to the global mode.
    """
    W = [[0 for _ in range(n)] for _ in range(n)]
    for r in range(n):
        r_index = r + 1
        rm = row_multipliers[r]
        for c in range(n):
            c_index = c + 1
            cm = col_multipliers[c]
            if mode == 'r_plus_c':
                w = r_index + c_index
            elif mode == 'r_times_c':
                w = r_index * c_index
            elif mode == 'r_plus_colmult':
                w = r_index + cm
            elif mode == 'r_times_colmult':
                w = r_index * cm
            elif mode == 'r_times_rowmult_plus_c':
                w = r_index * rm + c_index
            elif mode == 'c_times_colmult_plus_r':
                w = c_index * cm + r_index
            else:
                w = r_index + c_index
            W[r][c] = int(w)
    return W


def format_global_weight_rule_text(mode: str) -> str:
    """
    Produce a human-readable Chinese text for the global weighted-sum rule.
    """
    if mode == 'r_plus_c':
        return '全局加权和规则为对所有被选中单元格按 行序号加列序号 之和相加'
    elif mode == 'r_times_c':
        return '全局加权和规则为对所有被选中单元格按 行序号乘以列序号 相加'
    elif mode == 'r_plus_colmult':
        return '全局加权和规则为对所有被选中单元格按 行序号加该列的列乘数 相加'
    elif mode == 'r_times_colmult':
        return '全局加权和规则为对所有被选中单元格按 行序号乘以该列的列乘数 相加'
    elif mode == 'r_times_rowmult_plus_c':
        return '全局加权和规则为对所有被选中单元格按 行序号乘以该行的行乘数再加列序号 相加'
    elif mode == 'c_times_colmult_plus_r':
        return '全局加权和规则为对所有被选中单元格按 列序号乘以该列的列乘数再加行序号 相加'
    return '全局加权和规则为对所有被选中单元格按 行序号加列序号 之和相加'


def compute_weighted_sum(grid: List[List[int]], weights: List[List[int]]) -> int:
    """
    Compute sum_{r,c} grid[r][c] * weights[r][c]
    """
    n = len(grid)
    s = 0
    for r in range(n):
        for c in range(n):
            s += grid[r][c] * weights[r][c]
    return int(s)


def compute_checkerboard_mask(n: int) -> List[List[int]]:
    """
    Produce a chessboard mask with top-left cell black (value 1 for black, 0 for white).
    Black cells: (r + c) % 2 == 0
    """
    M = [[0 for _ in range(n)] for _ in range(n)]
    for r in range(n):
        for c in range(n):
            M[r][c] = 1 if (r + c) % 2 == 0 else 0
    return M


def compute_masked_sum(grid: List[List[int]], mask: List[List[int]]) -> int:
    """
    Compute sum of grid on positions where mask==1
    """
    n = len(grid)
    s = 0
    for r in range(n):
        for c in range(n):
            if mask[r][c] == 1:
                s += grid[r][c]
    return int(s)


def format_checker_rule_text() -> str:
    """
    Human-readable text for the checkerboard rule.
    """
    return '将网格按棋盘方式染色 左上角为黑色 黑格指行列索引之和为偶数的位置'


def compute_main_diag_sum(grid: List[List[int]]) -> int:
    """
    Count selected cells on the main diagonal (r == c).
    """
    n = len(grid)
    s = 0
    for i in range(n):
        s += grid[i][i]
    return int(s)


def choose_query_row(grid: List[List[int]]) -> int:
    """
    Choose a random row to ask for its selected columns. Return 1-based index.
    """
    n = len(grid)
    return random.randint(1, n)