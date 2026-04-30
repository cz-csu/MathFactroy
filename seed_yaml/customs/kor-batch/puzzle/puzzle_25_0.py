# puzzle_25_0.py
# Helper functions for formatting the grid answer, computing visibility clues,
# and generating randomized rule types and textual descriptions.
import random

def format_grid_str(model, grid, rows, cols, n):
    """
    Format the solved grid from the given Z3 model into the required answer string:
    [[r1c1 r1c2 ... r1cN,r2c1 r2c2 ... r2cN,...,rNc1 ... rNcN]]
    """
    lines = []
    for r in range(n):
        row_vals = []
        for c in range(n):
            val = model.evaluate(grid[(rows[r], cols[c])], model_completion=True)
            try:
                iv = val.as_long()
            except Exception:
                iv = int(str(val))
            row_vals.append(str(iv))
        lines.append(' '.join(row_vals))
    return '[[' + ','.join(lines) + ']]'


def _visible_count_from_list(seq):
    """
    Count visible skyscrapers scanning in one direction for a single row/col list.
    A building is visible if its height is strictly greater than all previously seen.
    """
    maxh = 0
    cnt = 0
    for h in seq:
        if h > maxh:
            cnt += 1
            maxh = h
    return cnt


def compute_left(sol_grid):
    """
    Compute left-side visibility clues for each row from the solved grid (list of lists of ints).
    """
    return [_visible_count_from_list(row) for row in sol_grid]


def compute_right(sol_grid):
    """
    Compute right-side visibility clues for each row from the solved grid (list of lists of ints),
    scanning from right to left.
    """
    return [_visible_count_from_list(list(reversed(row))) for row in sol_grid]


def compute_top(sol_grid):
    """
    Compute top-side visibility clues for each column from the solved grid.
    """
    n = len(sol_grid)
    clues = []
    for c in range(n):
        col = [sol_grid[r][c] for r in range(n)]
        clues.append(_visible_count_from_list(col))
    return clues


def compute_bottom(sol_grid):
    """
    Compute bottom-side visibility clues for each column from the solved grid, scanning bottom-to-top.
    """
    n = len(sol_grid)
    clues = []
    for c in range(n):
        col = [sol_grid[r][c] for r in range(n)]
        clues.append(_visible_count_from_list(list(reversed(col))))
    return clues


def choose_types(n, axis='row', eq_ratio=0.7):
    """
    Choose visibility rule types per line:
    - 'eq': exact equals
    - 'ge': at least
    - 'le': at most
    eq_ratio controls the proportion of 'eq' to encourage uniqueness.
    Ensure at least two 'eq' per side.
    """
    types = []
    for _ in range(n):
        r = random.random()
        if r < eq_ratio:
            types.append('eq')
        elif r < (eq_ratio + (1 - eq_ratio) / 2):
            types.append('ge')
        else:
            types.append('le')
    # Safety: ensure at least two exact constraints to stabilize uniqueness
    if types.count('eq') < 2:
        need = 2 - types.count('eq')
        idxs = list(range(n))
        random.shuffle(idxs)
        for i in idxs[:need]:
            types[i] = 'eq'
    return types


def select_fixed_cells(sol_grid, n, max_hints=2):
    """
    Randomly select up to max_hints fixed cells from the solved grid.
    Return list of triples (r, c, v).
    """
    k = random.randint(0, max_hints)
    hints = []
    positions = [(r, c) for r in range(n) for c in range(n)]
    random.shuffle(positions)
    for (r, c) in positions:
        if len(hints) >= k:
            break
        hints.append((r, c, sol_grid[r][c]))
    return hints


def build_vis_text(left, right, top, bottom, left_type, right_type, top_type, bottom_type):
    """
    Build human-readable visibility rule text in Chinese, with clear rule verbs and indexing.
    """
    def side_desc(name, clues, types, is_col):
        words = []
        for t, x in zip(types, clues):
            if t == 'eq':
                words.append(f'恰为{x}')
            elif t == 'ge':
                words.append(f'至少{x}')
            else:
                words.append(f'至多{x}')
        index_text = f'第1列到第{len(clues)}列' if is_col else f'第1行到第{len(clues)}行'
        return f'{name}{index_text}依次为[' + ','.join(words) + ']'
    return (
        side_desc('上侧每列可见楼数规则', top, top_type, True) + '；' +
        side_desc('下侧每列可见楼数规则', bottom, bottom_type, True) + '；' +
        side_desc('左侧每行可见楼数规则', left, left_type, False) + '；' +
        side_desc('右侧每行可见楼数规则', right, right_type, False)
    )


def build_hint_text(hints, rows, cols):
    """
    Build human-readable fixed-cell hint text in Chinese (R行C列为1基编号).
    """
    if not hints:
        return '无已知单元格提示'
    parts = []
    for (r, c, v) in hints:
        parts.append(f'{rows[r]}与{cols[c]}位置的高度为{v}')
    return '，'.join(parts)


def choose_cages(sol_grid, n, max_cages=2, eq_ratio=0.7):
    """
    Choose up to max_cages non-overlapping 2x2 cages.
    Each cage is represented as (cells, total, type), where:
      - cells: list of (r, c)
      - total: sum of values in those cells
      - type: 'eq' / 'ge' / 'le'
    """
    corners = [(r, c) for r in range(n - 1) for c in range(n - 1)]
    random.shuffle(corners)
    cages = []
    used = set()
    def type_pick(eq_ratio):
        r = random.random()
        if r < eq_ratio:
            return 'eq'
        elif r < eq_ratio + (1 - eq_ratio) / 2:
            return 'ge'
        else:
            return 'le'
    for (r, c) in corners:
        cells = [(r, c), (r, c + 1), (r + 1, c), (r + 1, c + 1)]
        if any(cell in used for cell in cells):
            continue
        total = sum(sol_grid[rr][cc] for (rr, cc) in cells)
        cages.append((cells, total, type_pick(eq_ratio)))
        for cell in cells:
            used.add(cell)
        if len(cages) >= max_cages:
            break
    return cages


def build_cage_text(cages, rows, cols):
    """
    Render cage sum rules in Chinese.
    """
    if not cages:
        return '无区域总和规则'
    parts = []
    for idx, (cells, total, t) in enumerate(cages, 1):
        tword = '恰为' if t == 'eq' else ('至少' if t == 'ge' else '至多')
        cell_names = [f'{rows[r]}与{cols[c]}' for (r, c) in cells]
        parts.append(f'区域{idx}包含' + '、'.join(cell_names) + f'的总和{tword}{total}')
    return '；'.join(parts)


def compute_peaks(sol_grid):
    """
    Compute peak positions (height n) for each row and each column.
    Returns (row_peaks, col_peaks) where each is a list of indices (0-based).
    """
    n = len(sol_grid)
    row_peaks = []
    for r in range(n):
        pos = sol_grid[r].index(n)
        row_peaks.append(pos)
    col_peaks = []
    for c in range(n):
        col_vals = [sol_grid[r][c] for r in range(n)]
        pos = col_vals.index(n)
        col_peaks.append(pos)
    return row_peaks, col_peaks


def choose_peaks(row_peaks, col_peaks, n, max_peaks=2):
    """
    Choose up to max_peaks peak-location hints across rows and columns.
    Each hint is a tuple ('row', r, pos) or ('col', c, pos).
    """
    candidates = []
    for r in range(n):
        candidates.append(('row', r, row_peaks[r]))
    for c in range(n):
        candidates.append(('col', c, col_peaks[c]))
    random.shuffle(candidates)
    return candidates[:random.randint(0, max_peaks)]


def build_peak_text(peaks, rows, cols):
    """
    Render peak-location (tallest building position) rules in Chinese.
    """
    if not peaks:
        return '无峰值位置规则'
    parts = []
    for kind, a, pos in peaks:
        if kind == 'row':
            parts.append(f'{rows[a]}的最高楼在第{pos + 1}列')
        else:
            parts.append(f'{cols[a]}的最高楼在第{pos + 1}行')
    return '；'.join(parts)


def select_adj_diffs(sol_grid, n, max_adjs=2):
    """
    Select up to max_adjs adjacent pairs (row-wise or column-wise).
    Return list of ((r1, c1), (r2, c2), d).
    """
    candidates = []
    # Row adjacencies
    for r in range(n):
        for c in range(n - 1):
            d = abs(sol_grid[r][c] - sol_grid[r][c + 1])
            candidates.append(((r, c), (r, c + 1), d))
    # Column adjacencies
    for c in range(n):
        for r in range(n - 1):
            d = abs(sol_grid[r][c] - sol_grid[r + 1][c])
            candidates.append(((r, c), (r + 1, c), d))
    random.shuffle(candidates)
    return candidates[:random.randint(0, max_adjs)]


def build_adj_text(adjs, rows, cols):
    """
    Render adjacency-difference rules in Chinese.
    """
    if not adjs:
        return '无相邻差值规则'
    parts = []
    for (a, b, d) in adjs:
        (r1, c1) = a
        (r2, c2) = b
        parts.append(f'{rows[r1]}与{cols[c1]}和{rows[r2]}与{cols[c2]}相邻两格的高度差为{d}')
    return '；'.join(parts)