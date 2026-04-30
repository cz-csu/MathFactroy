# puzzle_25_5.py
from typing import List, Any, Tuple
from z3 import If

def vis_count(line: List):
    """
    Z3-visible tower count for a line:
    - First element is visible.
    - Any element strictly greater than the current max becomes visible and updates the max.
    Returns a Z3 Int expression constructed from the input Z3 Ints.
    """
    if len(line) == 0:
        return 0
    count = 1
    max_so_far = line[0]
    for h in line[1:]:
        inc = If(h > max_so_far, 1, 0)
        count = count + inc
        max_so_far = If(h > max_so_far, h, max_so_far)
    return count

def format_grid(solutions, cells, row_keys, col_keys):
    """
    Format the unique solution grid as:
    [[row1 space-separated, row2 space-separated, ..., rowN space-separated]]
    """
    if not solutions or len(solutions) == 0:
        return '[[]]'
    model = solutions[0]
    row_strs = []
    for rk in row_keys:
        vals = []
        for ck in col_keys:
            v = model.evaluate(cells[(rk, ck)], model_completion=True)
            try:
                vals.append(str(v.as_long()))
            except Exception:
                try:
                    vals.append(str(int(str(v))))
                except Exception:
                    vals.append('0')
        row_strs.append(' '.join(vals))
    return '[[' + ', '.join(row_strs) + ']]'

def format_sides(give_up: bool, up_str: str,
                 give_down: bool, down_str: str,
                 give_left: bool, left_str: str,
                 give_right: bool, right_str: str) -> str:
    """
    Join enabled side clues into a clean string without leading/trailing separators.
    Example output:
    '上方 3 2 2 1；左侧 2 2 1 3；右侧 1 3 2 2'
    If none enabled, return '无'.
    """
    parts = []
    if give_up and up_str and up_str.strip():
        parts.append('上方 ' + up_str.strip())
    if give_down and down_str and down_str.strip():
        parts.append('下方 ' + down_str.strip())
    if give_left and left_str and left_str.strip():
        parts.append('左侧 ' + left_str.strip())
    if give_right and right_str and right_str.strip():
        parts.append('右侧 ' + right_str.strip())
    return '；'.join(parts) if parts else '无'

# ---------- Model extraction utilities ----------
def get_int_value(model, expr: Any) -> int:
    """
    Robustly evaluate a Z3 expression to a Python int.
    """
    try:
        ev = model.evaluate(expr, model_completion=True)
    except Exception:
        ev = expr
    try:
        return int(ev.as_long())
    except Exception:
        s = str(ev)
        try:
            return int(s)
        except Exception:
            return 0

def extract_grid(model, cells, row_keys, col_keys) -> List[List[int]]:
    """
    Extract the solved grid from the model as a 2D list of ints.
    """
    grid = []
    for rk in row_keys:
        row = []
        for ck in col_keys:
            row.append(get_int_value(model, cells[(rk, ck)]))
        grid.append(row)
    return grid

def visible_count_ints(line: List[int]) -> int:
    """
    Pure-Python visible tower count on integer lists.
    """
    count = 0
    max_so_far = 0
    for h in line:
        if h > max_so_far:
            count += 1
            max_so_far = h
    return count

def build_left_clues(model, cells, row_keys, col_keys) -> List[int]:
    grid = extract_grid(model, cells, row_keys, col_keys)
    return [visible_count_ints(row) for row in grid]

def build_right_clues(model, cells, row_keys, col_keys) -> List[int]:
    grid = extract_grid(model, cells, row_keys, col_keys)
    return [visible_count_ints(list(reversed(row))) for row in grid]

def build_up_clues(model, cells, row_keys, col_keys) -> List[int]:
    grid = extract_grid(model, cells, row_keys, col_keys)
    n_rows = len(grid)
    n_cols = len(grid[0]) if n_rows > 0 else 0
    clues = []
    for c in range(n_cols):
        col = [grid[r][c] for r in range(n_rows)]
        clues.append(visible_count_ints(col))
    return clues

def build_down_clues(model, cells, row_keys, col_keys) -> List[int]:
    grid = extract_grid(model, cells, row_keys, col_keys)
    n_rows = len(grid)
    n_cols = len(grid[0]) if n_rows > 0 else 0
    clues = []
    for c in range(n_cols):
        col = [grid[r][c] for r in range(n_rows)]
        clues.append(visible_count_ints(list(reversed(col))))
    return clues

def row_sum_values(model, cells, row_keys, col_keys) -> List[int]:
    """
    Compute per-row sums from the model.
    """
    grid = extract_grid(model, cells, row_keys, col_keys)
    return [sum(row) for row in grid]

def col_sum_values(model, cells, row_keys, col_keys) -> List[int]:
    """
    Compute per-column sums from the model.
    """
    grid = extract_grid(model, cells, row_keys, col_keys)
    if not grid:
        return []
    n_rows = len(grid)
    n_cols = len(grid[0])
    sums = []
    for c in range(n_cols):
        s = 0
        for r in range(n_rows):
            s += grid[r][c]
        sums.append(s)
    return sums

# ---------- Composite constraints helpers (killer cages, inequalities, diagonals, borders) ----------
def build_cages(row_keys: List[str], col_keys: List[str], cage_num: int) -> List[List[Tuple[str, str]]]:
    """
    Build a list of non-overlapping contiguous cages (size 2 or 3) in a deterministic pattern.
    Contiguity is 4-neighborhood adjacency (up, down, left, right).
    """
    n_rows = len(row_keys)
    n_cols = len(col_keys)
    used = set()
    cages: List[List[Tuple[str, str]]] = []
    orientation = 0  # 0: horizontal, 1: vertical alternating
    r = 0
    c = 0
    while len(cages) < cage_num and r < n_rows:
        # Find next unused starting cell
        while r < n_rows and (row_keys[r], col_keys[c]) in used:
            c += 1
            if c >= n_cols:
                c = 0
                r += 1
        if r >= n_rows:
            break
        start = (row_keys[r], col_keys[c])
        if start in used:
            break
        cage = [start]
        used.add(start)
        if orientation % 2 == 0:
            # horizontal if possible
            if c + 1 < n_cols and (row_keys[r], col_keys[c + 1]) not in used:
                cage.append((row_keys[r], col_keys[c + 1]))
                used.add((row_keys[r], col_keys[c + 1]))
                # size 3 if possible every 4th cage
                if (len(cages) % 4 == 0) and (c + 2 < n_cols) and ((row_keys[r], col_keys[c + 2]) not in used):
                    cage.append((row_keys[r], col_keys[c + 2]))
                    used.add((row_keys[r], col_keys[c + 2]))
            else:
                # fallback vertical
                if r + 1 < n_rows and (row_keys[r + 1], col_keys[c]) not in used:
                    cage.append((row_keys[r + 1], col_keys[c]))
                    used.add((row_keys[r + 1], col_keys[c]))
        else:
            # vertical if possible
            if r + 1 < n_rows and (row_keys[r + 1], col_keys[c]) not in used:
                cage.append((row_keys[r + 1], col_keys[c]))
                used.add((row_keys[r + 1], col_keys[c]))
                if (len(cages) % 4 == 0) and (r + 2 < n_rows) and ((row_keys[r + 2], col_keys[c]) not in used):
                    cage.append((row_keys[r + 2], col_keys[c]))
                    used.add((row_keys[r + 2], col_keys[c]))
            else:
                # fallback horizontal
                if c + 1 < n_cols and (row_keys[r], col_keys[c + 1]) not in used:
                    cage.append((row_keys[r], col_keys[c + 1]))
                    used.add((row_keys[r], col_keys[c + 1]))
        if len(cage) >= 2:
            cages.append(cage)
        orientation += 1
        # advance
        c += 2
        if c >= n_cols:
            c = 0
            r += 1
    return cages[:cage_num]

def cage_sum_values(model, cells, cages: List[List[Tuple[str, str]]]) -> List[int]:
    grid_sums = []
    for cage in cages:
        s = 0
        for rk, ck in cage:
            s += get_int_value(model, cells[(rk, ck)])
        grid_sums.append(s)
    return grid_sums

def cages_to_text(cages: List[List[Tuple[str, str]]], sums: List[int]) -> str:
    """
    Human-readable text for cages and sums.
    """
    parts = []
    n = len(cages)
    for i in range(n):
        cells_str = ' '.join([f"{rk}{ck}" for rk, ck in cages[i]])
        parts.append(f"区域{i + 1}由 {cells_str} 组成 高度和为 {sums[i]}")
    return '；'.join(parts)

def _enumerate_adj_pairs(model, cells, row_keys, col_keys) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]], List[int]]:
    """
    Enumerate adjacency pairs and their direction from the model:
    returns (left_list, right_list, gt_flags) where gt_flags[i] == 1 implies left > right else -1 implies left < right.
    """
    left_list: List[Tuple[str, str]] = []
    right_list: List[Tuple[str, str]] = []
    gt_flags: List[int] = []
    n_rows = len(row_keys)
    n_cols = len(col_keys)
    # Horizontal adjacencies
    for r in range(n_rows):
        for c in range(n_cols - 1):
            rk1, ck1 = row_keys[r], col_keys[c]
            rk2, ck2 = row_keys[r], col_keys[c + 1]
            v1 = get_int_value(model, cells[(rk1, ck1)])
            v2 = get_int_value(model, cells[(rk2, ck2)])
            left_list.append((rk1, ck1))
            right_list.append((rk2, ck2))
            gt_flags.append(1 if v1 > v2 else -1)
    # Vertical adjacencies
    for c in range(n_cols):
        for r in range(n_rows - 1):
            rk1, ck1 = row_keys[r], col_keys[c]
            rk2, ck2 = row_keys[r + 1], col_keys[c]
            v1 = get_int_value(model, cells[(rk1, ck1)])
            v2 = get_int_value(model, cells[(rk2, ck2)])
            left_list.append((rk1, ck1))
            right_list.append((rk2, ck2))
            gt_flags.append(1 if v1 > v2 else -1)
    return left_list, right_list, gt_flags

def build_ineq_left(model, cells, row_keys, col_keys, ineq_num: int):
    left_list, _, _ = _enumerate_adj_pairs(model, cells, row_keys, col_keys)
    return left_list[:ineq_num]

def build_ineq_right(model, cells, row_keys, col_keys, ineq_num: int):
    _, right_list, _ = _enumerate_adj_pairs(model, cells, row_keys, col_keys)
    return right_list[:ineq_num]

def build_ineq_flags(model, cells, row_keys, col_keys, ineq_num: int):
    _, _, gt_flags = _enumerate_adj_pairs(model, cells, row_keys, col_keys)
    return gt_flags[:ineq_num]

def ineq_pairs_to_text(left_list: List[Tuple[str, str]], right_list: List[Tuple[str, str]], gt_flags: List[int]) -> str:
    """
    Human-readable text for inequality pairs.
    """
    parts = []
    m = min(len(left_list), len(right_list), len(gt_flags))
    for i in range(m):
        lk = f"{left_list[i][0]}{left_list[i][1]}"
        rk = f"{right_list[i][0]}{right_list[i][1]}"
        op = '>' if gt_flags[i] == 1 else '<'
        parts.append(f"{lk} {op} {rk}")
    return '；'.join(parts)

def count_main_even(model, cells, row_keys, col_keys) -> int:
    """
    Count even numbers on the main diagonal.
    """
    n = min(len(row_keys), len(col_keys))
    cnt = 0
    for i in range(n):
        v = get_int_value(model, cells[(row_keys[i], col_keys[i])])
        if v % 2 == 0:
            cnt += 1
    return cnt

def count_anti_even(model, cells, row_keys, col_keys) -> int:
    """
    Count even numbers on the anti-diagonal (top-right to bottom-left).
    """
    n = min(len(row_keys), len(col_keys))
    cnt = 0
    for i in range(n):
        v = get_int_value(model, cells[(row_keys[i], col_keys[n - 1 - i])])
        if v % 2 == 0:
            cnt += 1
    return cnt

def edge_diff_value(model, cells, row_keys, col_keys) -> int:
    """
    Compute sum(row 1) - sum(last column).
    """
    grid = extract_grid(model, cells, row_keys, col_keys)
    if not grid:
        return 0
    s_row1 = sum(grid[0])
    s_last_col = sum(row[-1] for row in grid)
    return s_row1 - s_last_col

def corner_sum_value(model, cells, row_keys, col_keys) -> int:
    """
    Compute sum of four corners.
    """
    n_rows = len(row_keys)
    n_cols = len(col_keys)
    if n_rows == 0 or n_cols == 0:
        return 0
    v11 = get_int_value(model, cells[(row_keys[0], col_keys[0])])
    v1n = get_int_value(model, cells[(row_keys[0], col_keys[-1])])
    vn1 = get_int_value(model, cells[(row_keys[-1], col_keys[0])])
    vnn = get_int_value(model, cells[(row_keys[-1], col_keys[-1])])
    return v11 + v1n + vn1 + vnn