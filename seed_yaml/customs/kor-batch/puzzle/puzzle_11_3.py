# puzzle_11_0.py
import random
from typing import List, Tuple, Dict, Optional

def format_answer(grid: List[List[int]]) -> str:
    """
    Format a 2D grid of integers into the required string:
    rows joined by ',', elements in a row separated by a single space, wrapped by [[ ]].
    Example: [[a b c d,e f g h,i j k l]]
    """
    rows_text = []
    for r in grid:
        rows_text.append(' '.join(str(x) for x in r))
    return '[[' + ','.join(rows_text) + ']]'

def random_givens(rows: int, cols: int, k: int) -> List[Tuple[int, int]]:
    """
    Pick k distinct given positions for a rows x cols grid.
    Heuristics:
    - Include anchors when possible to improve spread.
    - Spread over rows and columns, then fill remaining randomly.
    - Clamp k to [0, rows*cols].
    """
    total = rows * cols
    if k < 0:
        k = 0
    if k > total:
        k = total

    pos_set = set()

    # Anchors
    if k >= 1:
        pos_set.add((0, 0))
    if k >= 2 and rows > 0 and cols > 0:
        pos_set.add((rows - 1, cols - 1))

    # Spread rows
    if len(pos_set) < k and rows > 0 and cols > 0:
        row_order = list(range(rows))
        random.shuffle(row_order)
        for r in row_order:
            if len(pos_set) >= k:
                break
            c = random.randrange(cols)
            pos_set.add((r, c))

    # Spread cols
    if len(pos_set) < k and rows > 0 and cols > 0:
        col_order = list(range(cols))
        random.shuffle(col_order)
        for c in col_order:
            if len(pos_set) >= k:
                break
            r = random.randrange(rows)
            pos_set.add((r, c))

    # Fill the rest randomly
    all_pos = [(r, c) for r in range(rows) for c in range(cols)]
    random.shuffle(all_pos)
    for rc in all_pos:
        if len(pos_set) >= k:
            break
        pos_set.add(rc)

    return list(pos_set)

def choose_diag_mode() -> str:
    """
    Randomly choose diagonal constraint mode: 'none', 'main', 'anti', or 'both'.
    Prefer having at least one diagonal sometimes to enrich constraints.
    """
    modes = ['none', 'main', 'anti', 'both']
    weights = [2, 3, 3, 2]
    return random.choices(modes, weights=weights, k=1)[0]

def pick_reveal_counts(rows: int, cols: int) -> Tuple[int, int]:
    """
    Pick how many row sums and column sums to reveal.
    Use mid-to-strong range but avoid triviality:
    - rows: between max(1, floor(0.5*rows)) and max(1, rows-2)
    - cols: between max(1, floor(0.5*cols)) and max(1, cols-2)
    Avoid both reaching their respective maxima simultaneously.
    """
    import math
    max_r = max(1, rows - 2)
    max_c = max(1, cols - 2)
    base_r = max(1, math.floor(0.5 * rows))
    base_c = max(1, math.floor(0.5 * cols))
    rr = random.randint(base_r, max_r)
    cc = random.randint(base_c, max_c)
    if rr == max_r and cc == max_c and (max_r > 1 or max_c > 1):
        # back off one of them randomly
        if random.random() < 0.5 and rr > base_r:
            rr -= 1
        elif cc > base_c:
            cc -= 1
    return rr, cc

def pick_inequality_count(rows: int, cols: int, diag_mode: Optional[str] = None) -> int:
    """
    Pick adjacent inequalities count based on grid edges.
    Aim for 30%–50% of edges, clamp to [2, min(10, edges)].
    If no diagonal info, allow slightly higher cap within edges.
    """
    edges = rows * (cols - 1) + cols * (rows - 1)
    if edges <= 0:
        return 0
    low = max(2, int(0.30 * edges))
    high = max(low, int(0.50 * edges))
    cap = min(10, edges)
    if diag_mode == 'none':
        cap = min(edges, cap + 2)
    high = min(high, cap)
    if high < low:
        high = low
    return random.randint(low, high)

def pick_block_count(rows: int, cols: int) -> int:
    """
    Pick how many 2x2 block sum clues to reveal: at least 1, up to 3.
    """
    blocks = max(0, (rows - 1) * (cols - 1))
    if blocks <= 0:
        return 0
    return random.randint(1, min(3, blocks))

def select_indices(n: int, k: int) -> List[int]:
    """
    Uniformly sample k distinct indices from range(n), return sorted.
    Clamp k to [0, n].
    """
    if k < 0:
        k = 0
    if k > n:
        k = n
    if n == 0 or k == 0:
        return []
    return sorted(random.sample(list(range(n)), k))

def pick_adjacent_inequalities(grid: List[List[int]], count: int) -> List[Tuple[int, int, int, int, str]]:
    """
    From a solved grid, pick 'count' distinct adjacent pairs and generate an inequality
    consistent with the grid. Adjacency considers 4-neighbors (up, down, left, right).
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    candidates = []

    # Horizontal neighbors
    for r in range(rows):
        for c in range(cols - 1):
            a = grid[r][c]
            b = grid[r][c + 1]
            if a > b:
                candidates.append((r, c, r, c + 1, '>'))
            else:
                candidates.append((r, c, r, c + 1, '<'))

    # Vertical neighbors
    for r in range(rows - 1):
        for c in range(cols):
            a = grid[r][c]
            b = grid[r + 1][c]
            if a > b:
                candidates.append((r, c, r + 1, c, '>'))
            else:
                candidates.append((r, c, r + 1, c, '<'))

    random.shuffle(candidates)
    count = max(0, min(count, len(candidates)))
    chosen = []
    used_pairs = set()
    for t in candidates:
        key = (t[0], t[1], t[2], t[3])  # ignore sign for uniqueness
        if key in used_pairs:
            continue
        used_pairs.add(key)
        chosen.append(t)
        if len(chosen) >= count:
            break
    return chosen

def select_blocks(rows: int, cols: int, count: int) -> List[Tuple[int, int]]:
    """
    Select 'count' distinct 2x2 block top-left coordinates (r, c),
    where r in [0, rows-2], c in [0, cols-2].
    """
    positions = [(r, c) for r in range(max(0, rows - 1)) for c in range(max(0, cols - 1))]
    random.shuffle(positions)
    count = max(0, min(count, len(positions)))
    return positions[:count]

def pick_giv_count(rows: int, cols: int) -> int:
    """
    Pick a number of givens based on grid size: roughly 18% to 35% of cells,
    but at least rows+cols-2 and at most rows*cols-3 to avoid trivial full lock.
    """
    n = rows * cols
    lo_ratio = 0.18
    hi_ratio = 0.35
    lo = max(rows + cols - 2, int(lo_ratio * n))
    hi = max(lo, int(hi_ratio * n))
    hi = min(hi, n - 3) if n >= 4 else min(hi, n - 1 if n >= 2 else n)
    if hi < lo:
        hi = lo
    return random.randint(lo, hi)

def pick_row_mods(grid: List[List[int]]) -> List[Tuple[int, int, int]]:
    """
    Deprecated in YAML usage: kept for compatibility.
    """
    return []

def pick_col_mods(grid: List[List[int]]) -> List[Tuple[int, int, int]]:
    """
    Deprecated in YAML usage: kept for compatibility.
    """
    return []

def pick_balance_constraints(grid: List[List[int]]) -> List[Tuple[int, int]]:
    """
    Pick at least 1 and up to 2 rows with left-right half sum difference: left_sum - right_sum = delta.
    Left half is columns [0 .. cols//2 - 1], right half is [cols//2 .. cols-1].
    If cols < 2, returns [].
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    if cols < 2:
        return []
    k = random.randint(1, min(2, rows))
    r_idx = list(range(rows))
    random.shuffle(r_idx)
    r_idx = r_idx[:k]
    out = []
    L = list(range(0, cols // 2))
    R = list(range(cols // 2, cols))
    for r in r_idx:
        left_sum = sum(grid[r][c] for c in L) if len(L) > 0 else 0
        right_sum = sum(grid[r][c] for c in R) if len(R) > 0 else 0
        out.append((r, left_sum - right_sum))
    return out

def pick_mono_triplets(grid: List[List[int]]) -> Tuple[List[Tuple[int, int, int, int, str]], List[Tuple[int, int, int, int, str]]]:
    """
    Pick up to 2 row monotone triplets and up to 2 column monotone triplets.
    Ensure at least 1 exists across rows or cols if possible.
    Row triplet: (r, c1, c2, c3, dir) where dir in {'inc','dec'} and c1<c2<c3.
    Column triplet: (c, r1, r2, r3, dir) with r1<r2<r3.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    row_list: List[Tuple[int, int, int, int, str]] = []
    col_list: List[Tuple[int, int, int, int, str]] = []

    # Row triplets
    if cols >= 3:
        candidates = []
        for r in range(rows):
            for i in range(cols - 2):
                for j in range(i + 1, cols - 1):
                    for k in range(j + 1, cols):
                        a, b, c = grid[r][i], grid[r][j], grid[r][k]
                        if a < b < c:
                            candidates.append((r, i, j, k, 'inc'))
                        elif a > b > c:
                            candidates.append((r, i, j, k, 'dec'))
        random.shuffle(candidates)
        if len(candidates) > 0:
            row_list = candidates[:random.randint(1, min(2, len(candidates)))]

    # Column triplets
    if rows >= 3:
        candidates = []
        for c in range(cols):
            for i in range(rows - 2):
                for j in range(i + 1, rows - 1):
                    for k in range(j + 1, rows):
                        a, b, d = grid[i][c], grid[j][c], grid[k][c]
                        if a < b < d:
                            candidates.append((c, i, j, k, 'inc'))
                        elif a > b > d:
                            candidates.append((c, i, j, k, 'dec'))
        random.shuffle(candidates)
        if len(candidates) > 0:
            col_list = candidates[:random.randint(1, min(2, len(candidates)))]

    return row_list, col_list

def pick_knight_inequalities(grid: List[List[int]]) -> List[Tuple[int, int, int, int, str]]:
    """
    Pick at least 1 and up to 2 knight-move inequalities: (r1,c1,r2,c2,sign) where knight steps
    (|dr|, |dc|) in {(1,2),(2,1)}. 'sign' is '>' if cell1 > cell2 else '<'.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    moves = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
    pairs = []
    used = set()
    for r in range(rows):
        for c in range(cols):
            for dr, dc in moves:
                r2, c2 = r + dr, c + dc
                if 0 <= r2 < rows and 0 <= c2 < cols:
                    key = tuple(sorted([(r, c), (r2, c2)]))
                    if key in used:
                        continue
                    used.add(key)
                    a = grid[r][c]
                    b = grid[r2][c2]
                    sign = '>' if a > b else '<'
                    pairs.append((r, c, r2, c2, sign))
    random.shuffle(pairs)
    if len(pairs) == 0:
        return []
    return pairs[:random.randint(1, min(2, len(pairs)))]

def permute_grid(grid: List[List[int]]) -> Tuple[List[List[int]], Dict[int, int]]:
    """
    Apply a random bijection on values 1..n (n=rows*cols) to the grid.
    Return (new_grid, mapping_dict). Mapping is value -> permuted_value.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    n = rows * cols
    if n == 0:
        return grid, {}
    perm = list(range(1, n + 1))
    random.shuffle(perm)
    mapping = {i + 1: perm[i] for i in range(n)}
    new_grid = [[mapping[grid[r][c]] for c in range(cols)] for r in range(rows)]
    return new_grid, mapping

def build_rules_desc(rows: int,
                     cols: int,
                     row_sums: List[int],
                     reveal_rows: List[int],
                     col_sums: List[int],
                     reveal_cols: List[int],
                     diag_mode: str,
                     diag_len: int,
                     main_diag_sum: int,
                     anti_diag_sum: int,
                     ineqs: List[Tuple[int, int, int, int, str]],
                     block_positions: List[Tuple[int, int]],
                     block_sums: List[int],
                     balances: List[Tuple[int, int]],
                     row_mono_triplets: List[Tuple[int, int, int, int, str]],
                     col_mono_triplets: List[Tuple[int, int, int, int, str]],
                     knight_ineqs: List[Tuple[int, int, int, int, str]]) -> str:
    """
    Build the rules description text: only list clues, no repeated environment info.
    """
    lines = []
    # row sums
    for r in reveal_rows:
        lines.append(f'第 {r+1} 行的元素和为 {row_sums[r]}')
    # col sums
    for c in reveal_cols:
        lines.append(f'第 {c+1} 列的元素和为 {col_sums[c]}')
    # diagonals
    if diag_mode in ('main', 'both'):
        lines.append(f'主对角线元素和为 {main_diag_sum}')
    if diag_mode in ('anti', 'both'):
        lines.append(f'副对角线元素和为 {anti_diag_sum}')
    # adjacent inequalities
    for (r1, c1, r2, c2, s) in ineqs:
        lines.append(f'第 {r1+1} 行第 {c1+1} 列 ' + ('大于' if s == '>' else '小于') + f' 第 {r2+1} 行第 {c2+1} 列')
    # 2x2 blocks
    for i, (r, c) in enumerate(block_positions):
        lines.append(f'以 第 {r+1} 行第 {c+1} 列 为左上角的 2x2 方块的元素和为 {block_sums[i]}')
    # balances
    for (r, d) in balances:
        lines.append(f'第 {r+1} 行左半部分之和减去右半部分之和等于 {d}')
    # row mono triplets
    for (r, c1, c2, c3, t) in row_mono_triplets:
        lines.append(f'第 {r+1} 行中 第 {c1+1} 列 第 {c2+1} 列 第 {c3+1} 列 构成严格' + ('递增' if t == 'inc' else '递减') + '序列')
    # col mono triplets
    for (c, r1, r2, r3, t) in col_mono_triplets:
        lines.append(f'第 {c+1} 列中 第 {r1+1} 行 第 {r2+1} 行 第 {r3+1} 行 构成严格' + ('递增' if t == 'inc' else '递减') + '序列')
    # knight inequalities
    for (r1, c1, r2, c2, s) in knight_ineqs:
        lines.append(f'位置 第 {r1+1} 行第 {c1+1} 列 ' + ('大于' if s == '>' else '小于') + f' 与其相隔马步的 第 {r2+1} 行第 {c2+1} 列')
    return '\n'.join(lines)