# puzzle_21_5.py
import random
from typing import List, Tuple, Dict, Any


def _neighbors_of(r: int, c: int, n_rows: int, n_cols: int, offsets: List[Tuple[int, int]], wrap_mode: str) -> List[Tuple[int, int]]:
    res: List[Tuple[int, int]] = []
    if wrap_mode == 'torus':
        for dr, dc in offsets:
            rr = (r + dr) % n_rows
            cc = (c + dc) % n_cols
            res.append((rr, cc))
    else:
        for dr, dc in offsets:
            rr = r + dr
            cc = c + dc
            if 0 <= rr < n_rows and 0 <= cc < n_cols:
                res.append((rr, cc))
    return res


def make_postgen(
    rows: List[int],
    cols: List[int],
    n_rows: int,
    n_cols: int,
    nbr_kind: int,
    wrap_mode: str,
    given_count: int,
    coverage_hint: bool,
    safe_cells: List[Tuple[int, int]],
    mine_coords: List[Tuple[int, int]],
    mine_total: int,
    use_row_sums: bool,
    use_col_sums: bool,
    use_diag_main: bool,
    use_diag_anti: bool,
    use_blocks: bool,
    block_size: int,
    use_row_parity: bool,
    use_col_parity: bool,
    # 新增复合规则开关
    use_border_sum: bool = False,
    use_corner_sum: bool = False,
    use_checkerboard_weight: bool = False,
    use_top_half: bool = False,
    use_left_half: bool = False,
    use_region_sum: bool = False,
    use_adjacent_forbid: bool = False,
) -> Dict[str, Any]:
    """
    Compute post-generation data from a solved seed and assemble the final rule text.

    Returns a dict with keys (subset may be empty if disabled):
      - 'clue_positions', 'clues', 'clue_nbr_lists'
      - 'row_mines', 'col_mines'
      - 'diag_main_cells', 'diag_anti_cells', 'diag_main_mines', 'diag_anti_mines'
      - 'block_cells', 'block_mines'
      - 'row_parities', 'col_parities'
      - 'grid_rows', 'grid_display'
      - 'border_cells', 'border_mines'
      - 'corner_cells', 'corner_mines'
      - 'checker_sum'
      - 'top_half_cells', 'top_half_mines', 'top_half_range'
      - 'left_half_cells', 'left_half_mines', 'left_half_range'
      - 'region_kind', 'region_cells', 'region_mines', 'region_range'
      - 'adjacent_quads'
      - 'rule_desc_block'
    """
    rnd = random.Random()

    # Neighbor offsets
    if nbr_kind == 4:
        offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    else:
        offsets = [(-1, -1), (-1, 0), (-1, 1),
                   (0, -1),            (0, 1),
                   (1, -1),  (1, 0),   (1, 1)]

    mine_set = set(mine_coords)

    # Choose clue positions from safe cells
    k = max(0, min(given_count, len(safe_cells)))
    chosen: List[Tuple[int, int]] = []
    if coverage_hint and k > 0:
        row_buckets: Dict[int, List[Tuple[int, int]]] = {r: [] for r in rows}
        col_buckets: Dict[int, List[Tuple[int, int]]] = {c: [] for c in cols}
        for (r, c) in safe_cells:
            row_buckets[r].append((r, c))
            col_buckets[c].append((r, c))
        # One per row (if possible)
        for r in rows:
            if k == 0:
                break
            if row_buckets[r]:
                cell = rnd.choice(row_buckets[r])
                if cell not in chosen:
                    chosen.append(cell)
                    k -= 1
        # One per column (if possible and remaining)
        for c in cols:
            if k == 0:
                break
            candidates = [x for x in col_buckets[c] if x not in chosen]
            if candidates:
                cell = rnd.choice(candidates)
                chosen.append(cell)
                k -= 1
        # Fill remaining randomly
        remain = [x for x in safe_cells if x not in chosen]
        rnd.shuffle(remain)
        chosen.extend(remain[:k])
    else:
        pool = list(safe_cells)
        rnd.shuffle(pool)
        chosen = pool[:k]

    clue_positions = chosen

    # Neighbors and clues
    clue_nbr_lists: List[List[Tuple[int, int]]] = []
    clues: List[Tuple[int, int, int]] = []
    for (r, c) in clue_positions:
        nbrs = _neighbors_of(r, c, n_rows, n_cols, offsets, wrap_mode)
        v = sum((rr, cc) in mine_set for (rr, cc) in nbrs)
        clue_nbr_lists.append(nbrs)
        clues.append((r, c, int(v)))

    # Row and column mine totals
    row_mines = [0 for _ in range(n_rows)]
    col_mines = [0 for _ in range(n_cols)]
    for (r, c) in mine_coords:
        if 0 <= r < n_rows:
            row_mines[r] += 1
        if 0 <= c < n_cols:
            col_mines[c] += 1

    # Diagonals
    diag_main_cells: List[Tuple[int, int]] = []
    diag_anti_cells: List[Tuple[int, int]] = []
    m = min(n_rows, n_cols)
    for i in range(m):
        diag_main_cells.append((i, i))
    for i in range(m):
        diag_anti_cells.append((i, n_cols - 1 - i))

    diag_main_mines = sum((r, c) in mine_set for (r, c) in diag_main_cells)
    diag_anti_mines = sum((r, c) in mine_set for (r, c) in diag_anti_cells)

    # Non-overlapping k x k blocks (only if divisible)
    block_cells: List[List[Tuple[int, int]]] = []
    block_mines: List[int] = []
    if use_blocks and block_size > 0 and n_rows % block_size == 0 and n_cols % block_size == 0:
        for br in range(0, n_rows, block_size):
            for bc in range(0, n_cols, block_size):
                cells: List[Tuple[int, int]] = []
                for dr in range(block_size):
                    for dc in range(block_size):
                        cells.append((br + dr, bc + dc))
                block_cells.append(cells)
                block_mines.append(sum((r, c) in mine_set for (r, c) in cells))
    else:
        use_blocks = False

    # Parity (0 even, 1 odd)
    row_parities = [x % 2 for x in row_mines]
    col_parities = [x % 2 for x in col_mines]

    # Border and corners
    border_cells: List[Tuple[int, int]] = []
    corner_cells: List[Tuple[int, int]] = []
    for r in rows:
        for c in cols:
            if r in (0, n_rows - 1) or c in (0, n_cols - 1):
                border_cells.append((r, c))
    corners = [(0, 0), (0, n_cols - 1), (n_rows - 1, 0), (n_rows - 1, n_cols - 1)]
    for p in corners:
        rr, cc = p
        if 0 <= rr < n_rows and 0 <= cc < n_cols:
            corner_cells.append((rr, cc))
    border_mines = sum((r, c) in mine_set for (r, c) in border_cells)
    corner_mines = sum((r, c) in mine_set for (r, c) in corner_cells)

    # Checkerboard weighted sum (black=2, white=1; black iff (r+c) % 2 == 0)
    checker_sum = 0
    if use_checkerboard_weight:
        for r in rows:
            for c in cols:
                if (r, c) in mine_set:
                    w = 2 if ((r + c) % 2 == 0) else 1
                    checker_sum += w

    # Top half and left half
    top_half_cells: List[Tuple[int, int]] = []
    top_half_mines = 0
    left_half_cells: List[Tuple[int, int]] = []
    left_half_mines = 0
    top_end = max(1, n_rows // 2) - 1  # ensure non-empty
    left_end = max(1, n_cols // 2) - 1
    if use_top_half:
        for r in range(0, top_end + 1):
            for c in cols:
                top_half_cells.append((r, c))
        top_half_mines = sum((r, c) in mine_set for (r, c) in top_half_cells)
    if use_left_half:
        for r in rows:
            for c in range(0, left_end + 1):
                left_half_cells.append((r, c))
        left_half_mines = sum((r, c) in mine_set for (r, c) in left_half_cells)

    # Region band (row-band or col-band)
    region_kind = None
    region_cells: List[Tuple[int, int]] = []
    region_range = None
    region_mines = 0
    if use_region_sum:
        if rnd.randint(0, 1) == 0:
            # row band
            width_r = max(1, n_rows // 3)
            start_r = rnd.randint(0, n_rows - width_r)
            for r in range(start_r, start_r + width_r):
                for c in cols:
                    region_cells.append((r, c))
            region_mines = sum((r, c) in mine_set for (r, c) in region_cells)
            region_kind = 'row_band'
            region_range = (start_r, start_r + width_r - 1)
        else:
            # col band
            width_c = max(1, n_cols // 3)
            start_c = rnd.randint(0, n_cols - width_c)
            for r in rows:
                for c in range(start_c, start_c + width_c):
                    region_cells.append((r, c))
            region_mines = sum((r, c) in mine_set for (r, c) in region_cells)
            region_kind = 'col_band'
            region_range = (start_c, start_c + width_c - 1)

    # Adjacent forbid pairs (according to same neighbor definition)
    adjacent_quads: List[Tuple[int, int, int, int]] = []
    if use_adjacent_forbid:
        seen = set()
        for r in rows:
            for c in cols:
                nbrs = _neighbors_of(r, c, n_rows, n_cols, offsets, wrap_mode)
                for (rr, cc) in nbrs:
                    a = (r, c)
                    b = (rr, cc)
                    if a < b:
                        if (a, b) not in seen:
                            seen.add((a, b))
                            adjacent_quads.append((r, c, rr, cc))

    # Grid rendering: clues as numbers, others 'X'
    clue_map = {(r, c): v for (r, c, v) in clues}
    grid_rows = []
    for r in rows:
        row_vals = []
        for c in cols:
            if (r, c) in clue_map:
                row_vals.append(str(clue_map[(r, c)]))
            else:
                row_vals.append('X')
        grid_rows.append(' '.join(row_vals))
    grid_display = '\n'.join(grid_rows)

    # Assemble rule text block: only include enabled rules (plus global total)
    lines: List[str] = []
    lines.append(f'全局地雷总数为 {mine_total}')
    if use_row_sums:
        lines.append(f'各行地雷总数从上到下依次为 {row_mines}')
    if use_col_sums:
        lines.append(f'各列地雷总数从左到右依次为 {col_mines}')
    if use_diag_main or use_diag_anti:
        lines.append('对角线说明 主对角线指满足 行号等于列号 的格子 副对角线指满足 行号加列号等于 n_cols 减 1 的格子 若行列不等则仅取重叠范围内的对角线')
    if use_diag_main:
        lines.append(f'主对角线地雷总数为 {diag_main_mines}')
    if use_diag_anti:
        lines.append(f'副对角线地雷总数为 {diag_anti_mines}')
    if use_blocks:
        bcount = len(block_mines)
        lines.append(f'将网格划分为 {block_size} x {block_size} 的不重叠小块 共 {bcount} 个 各块地雷总数按行优先顺序依次为 {block_mines}')
    if use_row_parity:
        lines.append(f'行奇偶约束 0 表示偶数 1 表示奇数 从上到下依次为 {row_parities}')
    if use_col_parity:
        lines.append(f'列奇偶约束 0 表示偶数 1 表示奇数 从左到右依次为 {col_parities}')
    if use_border_sum:
        lines.append(f'边界总数约束 位于网格四周边界的格子中地雷总数为 {border_mines}')
    if use_corner_sum:
        lines.append(f'角落总数约束 四个角落位置的地雷总数为 {corner_mines}')
    if use_checkerboard_weight:
        lines.append(f'棋盘加权约束 黑格记 2 分 白格记 1 分 黑白由行列索引之和的奇偶确定 黑为偶 白为奇 加权总分为 {checker_sum}')
    if use_top_half:
        lines.append(f'半平面约束 上半区行范围为 [0, {top_end}] 该区域地雷总数为 {top_half_mines}')
    if use_left_half:
        lines.append(f'半平面约束 左半区列范围为 [0, {left_end}] 该区域地雷总数为 {left_half_mines}')
    if use_region_sum and region_kind == 'row_band':
        lines.append(f'条带约束 横向条带行范围为 [{region_range[0]}, {region_range[1]}] 该区域地雷总数为 {region_mines}')
    if use_region_sum and region_kind == 'col_band':
        lines.append(f'条带约束 纵向条带列范围为 [{region_range[0]}, {region_range[1]}] 该区域地雷总数为 {region_mines}')
    if use_adjacent_forbid:
        lines.append('相邻禁配约束 在本题所用邻域定义下 任意一对相邻格子不得同时为地雷')

    rule_desc_block = '\n'.join(lines)

    return {
        'clue_positions': clue_positions,
        'clues': clues,
        'clue_nbr_lists': clue_nbr_lists,
        'row_mines': row_mines,
        'col_mines': col_mines,
        'diag_main_cells': diag_main_cells,
        'diag_anti_cells': diag_anti_cells,
        'diag_main_mines': diag_main_mines,
        'diag_anti_mines': diag_anti_mines,
        'block_cells': block_cells,
        'block_mines': block_mines,
        'row_parities': row_parities,
        'col_parities': col_parities,
        'grid_rows': grid_rows,
        'grid_display': grid_display,
        'border_cells': border_cells,
        'border_mines': border_mines,
        'corner_cells': corner_cells,
        'corner_mines': corner_mines,
        'checker_sum': checker_sum,
        'top_half_cells': top_half_cells,
        'top_half_mines': top_half_mines,
        'top_half_range': (0, top_end),
        'left_half_cells': left_half_cells,
        'left_half_mines': left_half_mines,
        'left_half_range': (0, left_end),
        'region_kind': region_kind,
        'region_cells': region_cells,
        'region_mines': region_mines,
        'region_range': region_range,
        'adjacent_quads': adjacent_quads,
        'rule_desc_block': rule_desc_block,
    }