# puzzle_21_7.py
from typing import List, Optional, Dict, Any, Tuple
import random
import math

# Try importing is_true; provide a fallback if unavailable
try:
    from z3 import is_true
except Exception:
    def is_true(val) -> bool:
        try:
            return str(val) == 'True'
        except Exception:
            try:
                d = getattr(val, 'decl', lambda: None)()
                n = getattr(d, 'name', lambda: '')()
                return n == 'true'
            except Exception:
                return bool(val)

def knight_neighbors(rows: int, cols: int) -> List[List[int]]:
    """
    For each cell index in a rows x cols grid (row-major index r*cols + c),
    return the list of indices reachable by a chess knight move.
    """
    moves = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
             (1, -2), (1, 2), (2, -1), (2, 1)]
    nbrs: List[List[int]] = [[] for _ in range(rows * cols)]
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            adj = []
            for dr, dc in moves:
                rr, cc = r + dr, c + dc
                if 0 <= rr < rows and 0 <= cc < cols:
                    adj.append(rr * cols + cc)
            nbrs[i] = adj
    return nbrs

def king_neighbors(rows: int, cols: int) -> List[List[int]]:
    """
    For each cell index, return the list of indices in the 8-direction king neighborhood.
    """
    nbrs: List[List[int]] = [[] for _ in range(rows * cols)]
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            adj = []
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < rows and 0 <= cc < cols:
                        adj.append(rr * cols + cc)
            nbrs[i] = adj
    return nbrs

def format_grid(clues: List[Optional[int]], rows: int, cols: int) -> str:
    """
    Pretty print the grid using X for unknown and numbers for clues.
    Returns a multi-line string with rows separated by newline.
    """
    tokens = []
    for r in range(rows):
        row_tokens = []
        for c in range(cols):
            v = clues[r * cols + c]
            row_tokens.append('X' if v is None else str(v))
        tokens.append(' '.join(row_tokens))
    return '\n'.join(tokens)

def format_grid_mixed(types: List[int],
                      eq_vals: List[Optional[int]],
                      ge_vals: List[Optional[int]],
                      le_vals: List[Optional[int]],
                      lo_vals: List[Optional[int]],
                      hi_vals: List[Optional[int]],
                      parity_vals: List[Optional[int]],
                      rows: int,
                      cols: int) -> str:
    """
    Render mixed-rule grid:
      - 0: unknown -> 'X'
      - 1: eq -> number k
      - 2: ge -> '≥k'
      - 3: le -> '≤k'
      - 4: range -> 'a-b'
      - 5: parity -> 'E' if even else 'O'
    """
    tokens = []
    for r in range(rows):
        row_tokens = []
        for c in range(cols):
            i = r * cols + c
            t = types[i]
            if t == 0:
                row_tokens.append('X')
            elif t == 1:
                row_tokens.append(str(eq_vals[i]))
            elif t == 2:
                row_tokens.append('≥' + str(ge_vals[i]))
            elif t == 3:
                row_tokens.append('≤' + str(le_vals[i]))
            elif t == 4:
                row_tokens.append(str(lo_vals[i]) + '-' + str(hi_vals[i]))
            elif t == 5:
                row_tokens.append('E' if (parity_vals[i] or 0) == 0 else 'O')
            else:
                row_tokens.append('X')
        tokens.append(' '.join(row_tokens))
    return '\n'.join(tokens)

def z3_mod(a, b):
    """
    Wrapper for Z3 modulo using Python's overloaded '%' operator on Z3 expressions.
    Avoids importing Mod from z3.
    """
    return a % b

def count_mines(solutions, mine_s, cells: List[int]) -> int:
    """
    Given all solutions (expecting exactly one), count total mines in that solution.
    Uses z3 model evaluation with model_completion=True.
    """
    if solutions is None or len(solutions) == 0:
        return 0
    model = solutions[0]
    cnt = 0
    for i in cells:
        try:
            val = model.evaluate(mine_s[i], model_completion=True)
        except Exception:
            val = False
        if is_true(val):
            cnt += 1
    return cnt

def _choose_by_weights(weights: Dict[str, int]) -> str:
    """
    Randomly choose a key from weights dict where values are non-negative integer weights.
    """
    items = list(weights.items())
    total = sum(w for _, w in items)
    if total <= 0:
        return random.choice(list(weights.keys()))
    r = random.randint(1, total)
    acc = 0
    for k, w in items:
        acc += w
        if r <= acc:
            return k
    return items[-1][0]

def _border_cells(rows: int, cols: int) -> List[int]:
    cells = []
    for r in range(rows):
        for c in range(cols):
            if r == 0 or c == 0 or r == rows - 1 or c == cols - 1:
                cells.append(r * cols + c)
    return sorted(set(cells))

def _main_diag_cells(rows: int, cols: int) -> List[int]:
    n = min(rows, cols)
    return [i * cols + i for i in range(n)]

def _anti_diag_cells(rows: int, cols: int) -> List[int]:
    n = min(rows, cols)
    cells = []
    for i in range(n):
        r = i
        c = (n - 1) - i
        if r < rows and c < cols:
            cells.append(r * cols + c)
    return cells

def _checker_cells(rows: int, cols: int) -> List[int]:
    cells = []
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                cells.append(r * cols + c)
    return cells

def _region_cells(rows: int, cols: int, r0: int, c0: int, h: int, w: int) -> List[int]:
    cells = []
    for dr in range(h):
        for dc in range(w):
            rr = r0 + dr
            cc = c0 + dc
            if 0 <= rr < rows and 0 <= cc < cols:
                cells.append(rr * cols + cc)
    return cells

def _mine_count_in_set(mines: set, idxs: List[int]) -> int:
    return sum(1 for i in idxs if i in mines)

def generate_consistent_sweeper_puzzle(rows: int,
                                       cols: int,
                                       ensure_zero_reveal: bool) -> Dict[str, Any]:
    """
    Generate a consistent Custom-Sweeper puzzle with mixed rule types and meta constraints.
    All randomness and parameter selection are handled internally to ensure yaml formulas
    do not depend on Python built-ins.

    Returns a dict including:
      - mode, neighbor_desc, nbrs, cells
      - types, eq_vals, ge_vals, le_vals, lo_vals, hi_vals, parity
      - grid, legend, clue_indices
      - row_eq_indices, row_sums, col_eq_indices, col_sums
      - border_cells, active_border, border_parity
      - main_diag_cells, active_main_diag, main_diag_parity
      - anti_diag_cells, active_anti_diag, anti_diag_parity
      - checker_cells, active_checker, checker_parity
      - regions, region_sums, region_num
      - unk_num
    """
    N = rows * cols
    # Choose neighbor mode and description
    neighbor_mode = random.choice(['knight', 'king'])
    neighbor_desc = 'chess knight move positions' if neighbor_mode == 'knight' else 'eight surrounding cells'
    nbrs = knight_neighbors(rows, cols) if neighbor_mode == 'knight' else king_neighbors(rows, cols)

    # Cells list
    cells = list(range(N))

    # Random densities (sanitized)
    # We keep these internal; no yaml-side random functions
    mine_low = 0.15 + random.randint(0, 5) * 0.02
    mine_high = mine_low + 0.12 + random.randint(0, 4) * 0.02
    clue_low = 0.35 + random.randint(0, 4) * 0.02
    clue_high = clue_low + 0.12 + random.randint(0, 4) * 0.02

    mine_low = max(0.05, min(0.9, float(mine_low)))
    mine_high = max(mine_low + 0.01, min(0.95, float(mine_high)))
    clue_low = max(0.30, min(0.9, float(clue_low)))
    clue_high = max(clue_low + 0.01, min(0.95, float(clue_high)))

    # Rule mix profile weights
    profiles = [
        {'eq': 6, 'ge': 3, 'le': 3, 'range': 2, 'parity': 2},
        {'eq': 7, 'ge': 2, 'le': 2, 'range': 3, 'parity': 2},
        {'eq': 6, 'ge': 2, 'le': 2, 'range': 2, 'parity': 3}
    ]
    rule_mix_profile = random.choice(profiles)

    # Choose mine count
    min_mines = max(1, int(math.floor(N * mine_low)))
    max_mines = min(N - 1, int(math.ceil(N * mine_high)))
    if max_mines < min_mines:
        max_mines = min_mines
    mine_count = random.randint(min_mines, max_mines)

    # Random mine placement
    all_cells = list(range(N))
    mines = set(random.sample(all_cells, mine_count))
    safe = [i for i in all_cells if i not in mines]

    # Compute neighbor counts for each cell
    deg = [len(nbrs[i]) for i in range(N)]
    counts: List[int] = [0] * N
    for i in all_cells:
        c = 0
        for j in nbrs[i]:
            if j in mines:
                c += 1
        counts[i] = c

    # Choose number of clues
    lower = max(1, int(math.floor(N * clue_low)))
    upper = max(lower, int(math.ceil(N * clue_high)))
    clue_target = random.randint(lower, upper)
    clue_target = min(clue_target, len(safe))
    if clue_target == 0 and len(safe) > 0:
        clue_target = 1

    # Select clue indices from safe cells
    safe_pool = safe.copy()
    clue_indices: List[int] = []

    # Optionally ensure at least one zero revealed (if any exist)
    if ensure_zero_reveal:
        zeros = [i for i in safe_pool if counts[i] == 0]
        if zeros:
            choose_zero = random.choice(zeros)
            clue_indices.append(choose_zero)
            safe_pool.remove(choose_zero)

    # Fill the rest randomly
    remaining = clue_target - len(clue_indices)
    if remaining > 0:
        add_more = safe_pool if remaining >= len(safe_pool) else random.sample(safe_pool, remaining)
        clue_indices.extend(add_more)

    clue_indices = sorted(clue_indices)

    # Prepare type arrays
    types: List[int] = [0] * N
    eq_vals: List[Optional[int]] = [None] * N
    ge_vals: List[Optional[int]] = [None] * N
    le_vals: List[Optional[int]] = [None] * N
    lo_vals: List[Optional[int]] = [None] * N
    hi_vals: List[Optional[int]] = [None] * N
    parity_vals: List[Optional[int]] = [None] * N

    # Assign a rule type to each clue index according to weights
    for idx in clue_indices:
        if deg[idx] == 0:
            chosen = 'eq' if counts[idx] == 0 else 'parity'
        else:
            chosen = _choose_by_weights(rule_mix_profile)

        if chosen == 'eq':
            types[idx] = 1
            eq_vals[idx] = counts[idx]
        elif chosen == 'ge':
            types[idx] = 2
            base = counts[idx]
            t = base if random.random() < 0.6 else max(0, base - 1)
            ge_vals[idx] = t
        elif chosen == 'le':
            types[idx] = 3
            base = counts[idx]
            t = base if random.random() < 0.6 else min(deg[idx], base + 1)
            le_vals[idx] = t
        elif chosen == 'range':
            types[idx] = 4
            base = counts[idx]
            d_low = random.choice([0, 1])
            d_high = random.choice([0, 1])
            lo = max(0, base - d_low)
            hi = min(deg[idx], base + d_high)
            if lo > base:
                lo = base
            if hi < base:
                hi = base
            lo_vals[idx] = lo
            hi_vals[idx] = hi
        elif chosen == 'parity':
            types[idx] = 5
            parity_vals[idx] = 0 if (counts[idx] % 2) == 0 else 1
        else:
            types[idx] = 1
            eq_vals[idx] = counts[idx]

    # Meta constraints preparation
    # Row sums
    row_sums = [0] * rows
    for r in range(rows):
        row_cells = [r * cols + c for c in range(cols)]
        row_sums[r] = _mine_count_in_set(mines, row_cells)
    row_eq_indices = sorted(random.sample(list(range(rows)), random.randint(1, min(rows, 3))))

    # Column sums
    col_sums = [0] * cols
    for c in range(cols):
        col_cells = [r * cols + c for r in range(rows)]
        col_sums[c] = _mine_count_in_set(mines, col_cells)
    col_sample_num = random.randint(0, min(2, cols))
    col_eq_indices = sorted(random.sample(list(range(cols)), col_sample_num)) if col_sample_num > 0 else []

    # Border parity
    border_cells = _border_cells(rows, cols)
    active_border = random.random() < 0.7
    border_parity = (_mine_count_in_set(mines, border_cells) % 2) if active_border else None

    # Diagonal parity
    main_diag_cells = _main_diag_cells(rows, cols)
    active_main_diag = random.random() < 0.6 and len(main_diag_cells) > 0
    main_diag_parity = (_mine_count_in_set(mines, main_diag_cells) % 2) if active_main_diag else None

    anti_diag_cells = _anti_diag_cells(rows, cols)
    active_anti_diag = random.random() < 0.6 and len(anti_diag_cells) > 0
    anti_diag_parity = (_mine_count_in_set(mines, anti_diag_cells) % 2) if active_anti_diag else None

    # Checkerboard parity (cells where r+c is even)
    checker_cells = _checker_cells(rows, cols)
    active_checker = random.random() < 0.6 and len(checker_cells) > 0
    checker_parity = (_mine_count_in_set(mines, checker_cells) % 2) if active_checker else None

    # Regions: choose up to 2 rectangular regions
    regions: List[List[int]] = []
    region_sums: List[int] = []
    region_shapes: List[Tuple[int, int]] = [(2, 2), (1, 3), (3, 1)]
    num_regions = random.randint(0, 2)
    used_cells: set = set()
    for _ in range(num_regions):
        h, w = random.choice(region_shapes)
        r0 = random.randint(0, max(0, rows - h))
        c0 = random.randint(0, max(0, cols - w))
        rcells = _region_cells(rows, cols, r0, c0, h, w)
        # avoid overlapping too much with previous regions
        if sum(1 for x in rcells if x in used_cells) > len(rcells) // 2:
            continue
        regions.append(rcells)
        region_sums.append(_mine_count_in_set(mines, rcells))
        for x in rcells:
            used_cells.add(x)

    # Build legend string (English, no quotes)
    legend_parts = []
    legend_parts.append('Digits show exact neighboring mine counts ≥k means at least k ≤k means at most k a-b means inclusive range E means even and O means odd')
    if row_eq_indices:
        row_descs = ['Row ' + str(r + 1) + ' has total mines ' + str(row_sums[r]) for r in row_eq_indices]
        legend_parts.append('Row constraints ' + ' ; '.join(row_descs))
    if col_eq_indices:
        col_descs = ['Column ' + str(c + 1) + ' has total mines ' + str(col_sums[c]) for c in col_eq_indices]
        legend_parts.append('Column constraints ' + ' ; '.join(col_descs))
    if active_border and border_parity is not None:
        legend_parts.append('The border has an ' + ('even' if border_parity == 0 else 'odd') + ' number of mines')
    if active_main_diag and main_diag_parity is not None:
        legend_parts.append('The main diagonal has an ' + ('even' if main_diag_parity == 0 else 'odd') + ' number of mines')
    if active_anti_diag and anti_diag_parity is not None:
        legend_parts.append('The anti diagonal has an ' + ('even' if anti_diag_parity == 0 else 'odd') + ' number of mines')
    if active_checker and checker_parity is not None:
        legend_parts.append('On cells where row plus column is even the total number of mines over those cells is ' + ('even' if checker_parity == 0 else 'odd') + ' such cells are the black squares')
    if regions:
        rdescs = []
        for rcells, rsum in zip(regions, region_sums):
            rs = [x // cols for x in rcells]
            cs = [x % cols for x in rcells]
            rmin, rmax = min(rs) + 1, max(rs) + 1
            cmin, cmax = min(cs) + 1, max(cs) + 1
            rdescs.append('From row ' + str(rmin) + ' col ' + str(cmin) + ' to row ' + str(rmax) + ' col ' + str(cmax) + ' the rectangular region has total mines ' + str(rsum))
        legend_parts.append('Region constraints ' + ' ; '.join(rdescs))

    grid = format_grid_mixed(types, eq_vals, ge_vals, le_vals, lo_vals, hi_vals, parity_vals, rows, cols)

    return {
        'mode': neighbor_mode,
        'neighbor_desc': neighbor_desc,
        'nbrs': nbrs,
        'cells': cells,
        'types': types,
        'eq_vals': eq_vals,
        'ge_vals': ge_vals,
        'le_vals': le_vals,
        'lo_vals': lo_vals,
        'hi_vals': hi_vals,
        'parity': parity_vals,
        'grid': grid,
        'clue_indices': clue_indices,
        'legend': ' ; '.join(legend_parts),
        # meta constraints
        'row_eq_indices': row_eq_indices,
        'row_sums': row_sums,
        'col_eq_indices': col_eq_indices,
        'col_sums': col_sums,
        'border_cells': border_cells,
        'active_border': active_border,
        'border_parity': border_parity,
        'main_diag_cells': main_diag_cells,
        'active_main_diag': active_main_diag,
        'main_diag_parity': main_diag_parity,
        'anti_diag_cells': anti_diag_cells,
        'active_anti_diag': active_anti_diag,
        'anti_diag_parity': anti_diag_parity,
        'checker_cells': checker_cells,
        'active_checker': active_checker,
        'checker_parity': checker_parity,
        'regions': regions,
        'region_sums': region_sums,
        'region_num': len(regions),
        'unk_num': rows * cols - len(clue_indices)
    }