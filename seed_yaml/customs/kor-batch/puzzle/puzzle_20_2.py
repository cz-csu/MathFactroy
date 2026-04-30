# puzzle_20_6.py
from typing import List, Tuple
import random

def format_tent_positions(positions: List[Tuple[int, int]]) -> str:
    """
    Format a list of (row, col) positions into a canonical string.
    Sort by row-major to get deterministic order.
    """
    positions_sorted = sorted(positions, key=lambda x: (x[0], x[1]))
    return '[' + ', '.join([f'({r},{c})' for r, c in positions_sorted]) + ']'

def _shift_list(lst: List, k: int) -> List:
    """Circular shift (rotate) a list by k steps to the left."""
    if not lst:
        return lst
    k = k % len(lst)
    return lst[k:] + lst[:k]

def transform_grid(grid: List[List[str]], rot: int, flip_h: bool, flip_v: bool) -> List[List[str]]:
    """
    Apply rotation (0,1,2,3 * 90-degree clockwise) and flips.
    """
    n = len(grid)

    def rotate_once(g: List[List[str]]) -> List[List[str]]:
        # 90-degree clockwise: new[r][c] = g[n-1-c][r]
        return [[g[n - 1 - c][r] for c in range(n)] for r in range(n)]

    g = [row[:] for row in grid]
    rot = rot % 4
    for _ in range(rot):
        g = rotate_once(g)
    if flip_h:
        g = [list(reversed(row)) for row in g]
    if flip_v:
        g = list(reversed(g))
    return g

def transform_grid2(grid: List[List[str]], rot: int, flip_h: bool, flip_v: bool,
                    shift_r: int, shift_c: int) -> List[List[str]]:
    """
    Rotation + flips + circular shifts on rows and columns.
    Kept for compatibility but not used in the final YAML (rot/shift are zero).
    """
    g = transform_grid(grid, rot, flip_h, flip_v)
    n = len(g)
    # shift rows
    g = _shift_list(g, shift_r)
    # shift columns for each row
    g = [_shift_list(row, shift_c) for row in g]
    return g

def join_with_semicolon(rows: List[str]) -> str:
    """
    Join a list of strings with '; '.
    """
    return '; '.join(rows)

def join_ints_with_comma(nums: List[int]) -> str:
    """
    Join a list of integers into a comma-separated string.
    """
    return ', '.join(str(x) for x in nums)

def tplus_dirs(rot: int, flip_h: bool, flip_v: bool, base_mode: int = 0) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:
    """
    Compute allowed and forbidden direction vectors for T+ after applying rotation and flips.
    Base direction sets before transform by base_mode:
      0: allow [(-1, 0), (0, 1)]  -> 上 右
      1: allow [(-1, 0), (0, -1)] -> 上 左
      2: allow [(1, 0), (0, 1)]   -> 下 右
      3: allow [(1, 0), (0, -1)]  -> 下 左
    The forbidden set is the remaining two orthogonal directions.
    Then apply rotation (clockwise), horizontal and vertical flips.
    """
    orth = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    base_modes = {
        0: [(-1, 0), (0, 1)],
        1: [(-1, 0), (0, -1)],
        2: [(1, 0), (0, 1)],
        3: [(1, 0), (0, -1)]
    }
    allow = base_modes.get(base_mode % 4, [(-1, 0), (0, 1)])
    forbid = [v for v in orth if v not in allow]

    def rot_vec(v: Tuple[int, int]) -> Tuple[int, int]:
        dr, dc = v
        return (-dc, dr)  # 90-deg clockwise

    def flip_h_vec(v: Tuple[int, int]) -> Tuple[int, int]:
        dr, dc = v
        return (dr, -dc)

    def flip_v_vec(v: Tuple[int, int]) -> Tuple[int, int]:
        dr, dc = v
        return (-dr, dc)

    # apply rotation
    r = rot % 4
    for _ in range(r):
        allow = [rot_vec(v) for v in allow]
        forbid = [rot_vec(v) for v in forbid]
    # flips
    if flip_h:
        allow = [flip_h_vec(v) for v in allow]
        forbid = [flip_h_vec(v) for v in forbid]
    if flip_v:
        allow = [flip_v_vec(v) for v in allow]
        forbid = [flip_v_vec(v) for v in forbid]

    return allow, forbid

def has_allowed_grass(grid: List[List[str]], r: int, c: int,
                      dirs: List[Tuple[int, int]], n: int,
                      river_touch_forbidden: bool = False) -> bool:
    """
    Check if at least one allowed direction from (r,c) points to a valid grass cell 'X' within bounds.
    If river_touch_forbidden is True, additionally require that the candidate grass cell is NOT orthogonally adjacent to any 'R'.
    """
    for dr, dc in dirs:
        rr = r + dr
        cc = c + dc
        if not (0 <= rr < n and 0 <= cc < n):
            continue
        if grid[rr][cc] != 'X':
            continue
        if river_touch_forbidden:
            up_ok = (rr - 1 < 0) or (grid[rr - 1][cc] != 'R')
            down_ok = (rr + 1 >= n) or (grid[rr + 1][cc] != 'R')
            left_ok = (cc - 1 < 0) or (grid[rr][cc - 1] != 'R')
            right_ok = (cc + 1 >= n) or (grid[rr][cc + 1] != 'R')
            if not (up_ok and down_ok and left_ok and right_ok):
                continue
        return True
    return False

def _place_river_segment(g: List[List[str]], n: int, length: int) -> None:
    """
    Place one river segment of a given length either horizontally or vertically.
    May overlap partially; merges naturally.
    """
    horizontal = random.choice([True, False])
    if horizontal:
        r = random.randrange(n)
        c0 = random.randrange(n)
        step = 1 if random.choice([True, False]) else -1
        c = c0
        placed = 0
        while 0 <= c < n and placed < length:
            g[r][c] = 'R'
            c += step
            placed += 1
    else:
        c = random.randrange(n)
        r0 = random.randrange(n)
        step = 1 if random.choice([True, False]) else -1
        r = r0
        placed = 0
        while 0 <= r < n and placed < length:
            g[r][c] = 'R'
            r += step
            placed += 1

def _tent_cell_ok(rr: int, cc: int, reserved: List[Tuple[int,int]], g: List[List[str]]) -> bool:
    """
    Check Chebyshev distance >=2 to any reserved tent cell and avoid orthogonal river adjacency.
    """
    # spacing from other reserved tent cells (king-distance >= 2)
    for tr, tc in reserved:
        if abs(rr - tr) <= 1 and abs(cc - tc) <= 1:
            return False
    n = len(g)
    # avoid orthogonal adjacency to river to make 'forbid_river_touch' more likely satisfiable
    for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
        r2, c2 = rr + dr, cc + dc
        if 0 <= r2 < n and 0 <= c2 < n and g[r2][c2] == 'R':
            return False
    return True

def _unique_to_this_tree(rr: int, cc: int, r: int, c: int, g: List[List[str]]) -> bool:
    """
    Ensure the candidate tent cell (rr,cc) is not orthogonally adjacent to any existing tree
    other than the current candidate position (r,c). At the time of check, g[r][c] is still 'X'.
    """
    n = len(g)
    # Check 4-neighbors of (rr,cc); if any is 'T' or 'T+' -> invalid (would be adjacent to multiple trees)
    for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
        r2, c2 = rr + dr, cc + dc
        if 0 <= r2 < n and 0 <= c2 < n:
            if g[r2][c2] in ('T', 'T+'):
                return False
    return True

def generate_base_grid(n: int,
                       tree_min: int,
                       tree_max: int,
                       river_seg_min: int,
                       river_seg_max: int,
                       tplus_ratio_num: int,
                       tplus_ratio_den: int,
                       allowed_dirs: List[Tuple[int, int]] = None,
                       river_touch_forbidden: bool = True) -> List[List[str]]:
    """
    Generate a base grid that is highly likely solvable.
    Key robustness improvements:
    - Never place a new tree adjacent to any previously reserved tent cell.
    - The reserved tent cell for a new tree must not be adjacent to any existing tree.
    - Final sanitize pass removes trees that end up with no unique legal tent position.
    """
    # initialize empty grass
    g = [['X' for _ in range(n)] for _ in range(n)]
    # rivers
    seg_count = random.randint(max(0, river_seg_min), max(max(0, river_seg_min), river_seg_max))
    for _ in range(seg_count):
        seg_len = random.randint(2, max(2, n // 2))
        _place_river_segment(g, n, seg_len)

    # compute feasible tree count (slightly sparser than before)
    space = sum(1 for r in range(n) for c in range(n) if g[r][c] == 'X')
    tmin = max(1, min(space // 10, tree_min))
    tmax = max(tmin, min(space // 6, tree_max))
    tcount = random.randint(tmin, tmax)

    reserved_tents: List[Tuple[int,int]] = []
    attempts = 0
    placed = 0
    max_attempts = n * n * 30
    dirs = [(1,0), (-1,0), (0,1), (0,-1)]
    while placed < tcount and attempts < max_attempts:
        attempts += 1
        r = random.randrange(n)
        c = random.randrange(n)
        if g[r][c] != 'X':
            continue
        # New rule: do not place a tree adjacent to any previously reserved tent cell
        adj_to_reserved = False
        for tr, tc in reserved_tents:
            if abs(tr - r) + abs(tc - c) == 1:
                adj_to_reserved = True
                break
        if adj_to_reserved:
            continue

        # gather candidate tent cells that are unique to this tree and satisfy spacing/river
        cand = []
        for dr, dc in dirs:
            rr, cc = r + dr, c + dc
            if not (0 <= rr < n and 0 <= cc < n):
                continue
            if g[rr][cc] != 'X':
                continue
            if not _tent_cell_ok(rr, cc, reserved_tents, g):
                continue
            # ensure the tent cell is not adjacent to other existing trees
            if not _unique_to_this_tree(rr, cc, r, c, g):
                continue
            cand.append((dr, dc, rr, cc))
        if not cand:
            continue

        # choose a candidate; prefer allowed_dirs for T+ if provided
        choose = random.choice(cand)
        is_tplus = (random.randrange(max(1, tplus_ratio_den)) < max(0, tplus_ratio_num))
        if is_tplus and allowed_dirs:
            # filter candidates whose direction matches allowed_dirs
            cand_match = [item for item in cand if (item[0], item[1]) in allowed_dirs]
            if cand_match:
                choose = random.choice(cand_match)
            else:
                # downgrade to normal T to avoid contradictions later
                is_tplus = False

        dr, dc, rr, cc = choose
        # set tree
        g[r][c] = 'T+' if is_tplus else 'T'
        reserved_tents.append((rr, cc))
        placed += 1
        # block the other 3 orthogonal neighbors to reduce ambiguity, but DO NOT
        # overwrite previously reserved tent cells
        for ddr, ddc in dirs:
            r2, c2 = r + ddr, c + ddc
            if (ddr, ddc) == (dr, dc):
                continue
            if 0 <= r2 < n and 0 <= c2 < n and g[r2][c2] == 'X':
                if (r2, c2) in reserved_tents:
                    continue
                g[r2][c2] = 'R'

    # Sanitize pass: remove trees that have no unique legal tent neighbor
    def tent_neighbors_ok(rr: int, cc: int) -> bool:
        # must be grass and not adjacent to any river orthogonally
        if g[rr][cc] != 'X':
            return False
        n2 = len(g)
        for ddr, ddc in [(1,0), (-1,0), (0,1), (0,-1)]:
            r2, c2 = rr + ddr, cc + ddc
            if 0 <= r2 < n2 and 0 <= c2 < n2 and g[r2][c2] == 'R':
                return False
        # must not be adjacent to any other tree than the target one (checked outside)
        return True

    changed = True
    while changed:
        changed = False
        for r in range(n):
            for c in range(n):
                if g[r][c] not in ('T', 'T+'):
                    continue
                # collect legal tent cells around (r,c) that are adjacent only to this tree
                legal = []
                for dr, dc in [(1,0), (-1,0), (0,1), (0,-1)]:
                    rr, cc = r + dr, c + dc
                    if not (0 <= rr < n and 0 <= cc < n):
                        continue
                    if not tent_neighbors_ok(rr, cc):
                        continue
                    # count adjacent trees around (rr,cc)
                    neighbor_trees = 0
                    for ddr, ddc in [(1,0), (-1,0), (0,1), (0,-1)]:
                        r2, c2 = rr + ddr, cc + ddc
                        if 0 <= r2 < n and 0 <= c2 < n and g[r2][c2] in ('T', 'T+'):
                            neighbor_trees += 1
                    if neighbor_trees == 1:
                        # unique to exactly one tree
                        legal.append((rr, cc))
                if not legal:
                    # remove this problematic tree to avoid UNSAT
                    g[r][c] = 'X'
                    changed = True
    return g

def format_dirs_zh(dirs: List[Tuple[int, int]]) -> str:
    """
    Convert direction vectors to Chinese text using row-col coordinate convention:
    (-1,0)->上, (1,0)->下, (0,-1)->左, (0,1)->右, joined with '或'.
    """
    mapping = {(-1,0): '上', (1,0): '下', (0,-1): '左', (0,1): '右'}
    words = [mapping.get(v, f'{v}') for v in dirs]
    # Unique and stable order by a custom ranking for readability
    rank = {'上': 0, '右': 1, '下': 2, '左': 3}
    words_sorted = sorted(set(words), key=lambda w: rank.get(w, 99))
    if not words_sorted:
        return ''
    if len(words_sorted) == 1:
        return words_sorted[0]
    return '或'.join(words_sorted)