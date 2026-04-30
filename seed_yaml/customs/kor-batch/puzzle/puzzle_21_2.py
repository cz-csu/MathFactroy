# puzzle_21_6.py
from typing import List, Tuple, Set, Dict
import random
from z3 import ModelRef, is_true

def orth_neighbors(R: int, C: int, r: int, c: int) -> List[Tuple[int, int]]:
    """Return valid 4-directional neighbors within [0..R-1]x[0..C-1]."""
    res = []
    if r - 1 >= 0:
        res.append((r - 1, c))
    if r + 1 < R:
        res.append((r + 1, c))
    if c - 1 >= 0:
        res.append((r, c - 1))
    if c + 1 < C:
        res.append((r, c + 1))
    return res

def king_neighbors(R: int, C: int, r: int, c: int) -> List[Tuple[int, int]]:
    """Return valid 8-directional neighbors (including diagonals) within [0..R-1]x[0..C-1]."""
    res = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C:
                res.append((nr, nc))
    return res

def get_neighbors(mode: str, R: int, C: int, r: int, c: int) -> List[Tuple[int, int]]:
    """Unified neighbor selector: 'orth' for 4-neighbor, 'king' for 8-neighbor."""
    if mode == 'king':
        return king_neighbors(R, C, r, c)
    return orth_neighbors(R, C, r, c)

def to_str(i: int) -> str:
    """Convert int to string for key building inside formulas."""
    return str(i)

# -----------------------
# Layout and clue generation helpers
# -----------------------
def gen_random_mine_layout(R: int, C: int) -> List[List[int]]:
    """
    Generate a random 0/1 mine layout with mine ratio in [0.28, 0.45].
    Ensures not all-zero and not all-one.
    """
    N = R * C
    min_m = max(1, int(0.28 * N))
    max_m = max(min_m + 1, int(0.45 * N))
    m = random.randint(min_m, max_m)
    cells = [(r, c) for r in range(R) for c in range(C)]
    random.shuffle(cells)
    chosen = set(cells[:m])
    grid = [[1 if (r, c) in chosen else 0 for c in range(C)] for r in range(R)]
    return grid

def _neighbor_count_in_layout(layout: List[List[int]], mode: str, r: int, c: int) -> int:
    R = len(layout)
    C = len(layout[0]) if R > 0 else 0
    cnt = 0
    for (nr, nc) in get_neighbors(mode, R, C, r, c):
        cnt += 1 if layout[nr][nc] == 1 else 0
    return cnt

def _king_set(R: int, C: int, r: int, c: int) -> Set[Tuple[int, int]]:
    """Neighbor set under king adjacency (does not include self)."""
    return set(king_neighbors(R, C, r, c))

def select_given_cells(layout: List[List[int]], R: int, C: int) -> List[Tuple[int, int]]:
    """
    Coverage-driven selection of numbered clue cells from SAFE (non-mine) cells only:
    - Target count between 50% and 70% of all cells.
    - Greedily select cells maximizing coverage of yet-uncovered cells under king adjacency.
    - Ensure that every cell is covered by at least one selected clue's neighbor set as much as possible.
    """
    N = R * C
    tgt_min = max(1, int(0.50 * N))
    tgt_max = max(tgt_min + 1, int(0.70 * N))
    tgt = random.randint(tgt_min, tgt_max)

    # Candidates restricted to non-mine cells
    all_safe_cells = [(r, c) for r in range(R) for c in range(C) if layout[r][c] == 0]
    # Prefer interior safe cells for better propagation
    interior = [(r, c) for (r, c) in all_safe_cells if 0 < r < R - 1 and 0 < c < C - 1]
    border = [rc for rc in all_safe_cells if rc not in interior]
    candidates = interior + border
    if not candidates:
        # Fallback: if no safe cells (extremely unlikely under ratios), pick nothing
        return []

    uncovered: Set[Tuple[int, int]] = {(r, c) for r in range(R) for c in range(C)}
    chosen: List[Tuple[int, int]] = []

    # Greedy coverage selection under king adjacency
    while uncovered and len(chosen) < tgt and candidates:
        best_cell = None
        best_gain = -1
        random.shuffle(candidates)  # inject randomness
        for rc in candidates:
            if rc in chosen:
                continue
            gain = len(_king_set(R, C, rc[0], rc[1]) & uncovered)
            if gain > best_gain:
                best_gain = gain
                best_cell = rc
        if best_cell is None:
            break
        chosen.append(best_cell)
        uncovered -= _king_set(R, C, best_cell[0], best_cell[1])

    # If still uncovered, keep adding until as much coverage as possible (may exceed tgt)
    idx = 0
    while uncovered and idx < len(candidates):
        rc = candidates[idx]
        if rc not in chosen:
            chosen.append(rc)
            uncovered -= _king_set(R, C, rc[0], rc[1])
        idx += 1

    return chosen

def assign_local_modes_random(given_cells: List[Tuple[int, int]]) -> Dict[Tuple[int, int], str]:
    """
    Old random mode assigner (kept for compatibility).
    """
    modes: Dict[Tuple[int, int], str] = {}
    for rc in given_cells:
        modes[rc] = 'king' if random.random() < 0.5 else 'orth'
    return modes

def assign_local_modes_covering(given_cells: List[Tuple[int, int]], R: int, C: int) -> Dict[Tuple[int, int], str]:
    """
    Assign per-number-cell adjacency letters to ensure coverage:
    - Start with 'orth' for all.
    - While there exist cells not covered by any selected clue under its current mode,
      upgrade some neighbor clue's mode to 'king' to include that cell.
    """
    modes: Dict[Tuple[int, int], str] = {rc: 'orth' for rc in given_cells}

    def covered_cells() -> Set[Tuple[int, int]]:
        cov: Set[Tuple[int, int]] = set()
        for (r, c) in given_cells:
            if modes[(r, c)] == 'king':
                cov |= set(king_neighbors(R, C, r, c))
            else:
                cov |= set(orth_neighbors(R, C, r, c))
        return cov

    all_cells = {(r, c) for r in range(R) for c in range(C)}
    cov_now = covered_cells()
    tries = 0
    # Upgrade strategy: for any uncovered cell, upgrade one of its king-neighbor clues to king
    while (all_cells - cov_now) and tries < 2 * R * C:
        uncovered = list(all_cells - cov_now)
        rc = random.choice(uncovered)
        # Find clue neighbors (king)
        neighbors = [(gr, gc) for (gr, gc) in given_cells if (rc in king_neighbors(R, C, gr, gc))]
        if neighbors:
            target = random.choice(neighbors)
            modes[target] = 'king'
        # Recompute coverage
        cov_now = covered_cells()
        tries += 1

    return modes

def build_clue_grid_from_layout(layout: List[List[int]],
                                given_cells: List[Tuple[int, int]],
                                local_modes: Dict[Tuple[int, int], str]) -> List[List[int]]:
    """
    Build a grid of -1 (unknown) or integer digit for given cells,
    where digit equals the number of neighboring mines under the cell's mode.
    """
    R = len(layout)
    C = len(layout[0]) if R > 0 else 0
    grid = [[-1 for _ in range(C)] for _ in range(R)]
    for (r, c) in given_cells:
        mode = local_modes.get((r, c), 'orth')
        grid[r][c] = _neighbor_count_in_layout(layout, mode, r, c)
    return grid

def format_grid2(clue_grid: List[List[int]], local_modes: Dict[Tuple[int, int], str]) -> str:
    """
    Format grid with per-cell mode suffix:
      - number followed by 'o' for orth
      - number followed by 'k' for king
      - 'X' for unknown cells
    Rows separated by \n, trailing \n included.
    """
    lines = []
    R = len(clue_grid)
    C = len(clue_grid[0]) if R > 0 else 0
    for r in range(R):
        tokens = []
        for c in range(C):
            v = clue_grid[r][c]
            if isinstance(v, int) and v >= 0:
                m = local_modes.get((r, c), 'orth')
                suffix = 'k' if m == 'king' else 'o'
                tokens.append(f'{v}{suffix}')
            else:
                tokens.append('X')
        lines.append(' '.join(tokens))
    return '\n'.join(lines) + '\n'

def row_counts_from_layout(layout: List[List[int]]) -> List[int]:
    """Return list of mine counts per row from raw layout."""
    return [sum(row) for row in layout]

def col_counts_from_layout(layout: List[List[int]]) -> List[int]:
    """Return list of mine counts per column from raw layout."""
    if not layout:
        return []
    R, C = len(layout), len(layout[0])
    out = []
    for c in range(C):
        s = 0
        for r in range(R):
            s += layout[r][c]
        out.append(s)
    return out

def select_row_indices(n: int) -> List[int]:
    """Select 3 to min(5, n) distinct row indices as hints."""
    if n <= 2:
        return sorted(list(range(n)))
    low = 3
    high = max(low, min(5, n))
    k = random.randint(low, high)
    return sorted(random.sample(list(range(n)), k))

def select_col_indices(n: int) -> List[int]:
    """Select 3 to min(5, n) distinct col indices as hints."""
    if n <= 2:
        return sorted(list(range(n)))
    low = 3
    high = max(low, min(5, n))
    k = random.randint(low, high)
    return sorted(random.sample(list(range(n)), k))

def format_hints(row_idx: List[int], row_vals: List[int],
                 col_idx: List[int], col_vals: List[int]) -> str:
    """
    Format hint text like:
    Row hints r0=3; Column hints c1=2; c4=5.
    """
    r_parts = [f'r{ri}={rv}' for ri, rv in zip(row_idx, row_vals)]
    c_parts = [f'c{ci}={cv}' for ci, cv in zip(col_idx, col_vals)]
    return f'Row hints {"; ".join(r_parts)}; Column hints {"; ".join(c_parts)}.'

# -----------------------
# Rectangular area hints
# -----------------------
def select_blocks(R: int, C: int) -> List[Tuple[int, int, int, int]]:
    """
    Select 2 to 3 rectangular areas with moderate size and limited overlap.
    Each block is (r0, c0, r1, c1) inclusive, with 2<=height<=R//2 or R, 2<=width<=C//2 or C.
    """
    blocks: List[Tuple[int, int, int, int]] = []
    k = random.randint(2, 3)
    tries = 0
    def area(b):
        return (b[2] - b[0] + 1) * (b[3] - b[1] + 1)
    while len(blocks) < k and tries < 200:
        h_max = max(2, R // 2)
        w_max = max(2, C // 2)
        h = random.randint(2, h_max)
        w = random.randint(2, w_max)
        r0 = random.randint(0, R - h)
        c0 = random.randint(0, C - w)
        r1 = r0 + h - 1
        c1 = c0 + w - 1
        cand = (r0, c0, r1, c1)
        ok = True
        for b in blocks:
            # limit heavy overlap: intersection area should be <= half of smaller block
            ir0 = max(b[0], cand[0])
            ic0 = max(b[1], cand[1])
            ir1 = min(b[2], cand[2])
            ic1 = min(b[3], cand[3])
            inter = 0
            if ir0 <= ir1 and ic0 <= ic1:
                inter = (ir1 - ir0 + 1) * (ic1 - ic0 + 1)
            if inter > min(area(b), area(cand)) // 2:
                ok = False
                break
        if ok:
            blocks.append(cand)
        tries += 1
    if len(blocks) < k:
        # Fallback: add simple corner blocks
        blocks.append((0, 0, max(1, R // 3), max(1, C // 3)))
        if len(blocks) < k:
            blocks.append((max(0, R - 1 - max(1, R // 3)), max(0, C - 1 - max(1, C // 3)), R - 1, C - 1))
    return blocks

def cells_in_block(block: Tuple[int, int, int, int]) -> List[Tuple[int, int]]:
    """Return list of (r, c) cells within block inclusive."""
    r0, c0, r1, c1 = block
    return [(r, c) for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]

def block_counts_from_layout(layout: List[List[int]], blocks: List[Tuple[int, int, int, int]]) -> List[int]:
    """Compute mine counts per block from raw layout."""
    vals: List[int] = []
    for b in blocks:
        cnt = 0
        for (r, c) in cells_in_block(b):
            cnt += 1 if layout[r][c] == 1 else 0
        vals.append(cnt)
    return vals

def format_block_hints(blocks: List[Tuple[int, int, int, int]], vals: List[int]) -> str:
    """
    Format area hint text like:
    Area r0c0 to r1c1 has N mines; ...
    """
    parts = []
    for b, v in zip(blocks, vals):
        parts.append(f'Area r{b[0]}c{b[1]} to r{b[2]}c{b[3]} has {v} mines')
    return '; '.join(parts) + '.'

# -----------------------
# Model-based answer helpers
# -----------------------
def count_mines(model: ModelRef, rows: List[int], cols: List[int], mine) -> int:
    """Count how many cells are mines under the given model."""
    cnt = 0
    for r in rows:
        for c in cols:
            key = (str(r), str(c))
            sym = mine[key]
            val = model.eval(sym, model_completion=True)
            if is_true(val):
                cnt += 1
    return cnt

def count_border_mines(model: ModelRef, R: int, C: int, mine) -> int:
    """Count mines on border cells."""
    cnt = 0
    for r in range(R):
        for c in range(C):
            if r == 0 or r == R - 1 or c == 0 or c == C - 1:
                key = (str(r), str(c))
                val = model.eval(mine[key], model_completion=True)
                if is_true(val):
                    cnt += 1
    return cnt

def row_mine_counts(model: ModelRef, R: int, C: int, mine) -> List[int]:
    """Return list of mine counts per row."""
    out = []
    for r in range(R):
        cnt = 0
        for c in range(C):
            key = (str(r), str(c))
            val = model.eval(mine[key], model_completion=True)
            if is_true(val):
                cnt += 1
        out.append(cnt)
    return out

def col_mine_counts(model: ModelRef, R: int, C: int, mine) -> List[int]:
    """Return list of mine counts per column."""
    out = []
    for c in range(C):
        cnt = 0
        for r in range(R):
            key = (str(r), str(c))
            val = model.eval(mine[key], model_completion=True)
            if is_true(val):
                cnt += 1
        out.append(cnt)
    return out