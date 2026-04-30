# filename: puzzle_14_0.py
import random
from collections import deque
from typing import List, Tuple, Dict, Any, Optional

Cell = Tuple[int, int]

def fmt_grid(grid: List[List[Any]]) -> str:
    """
    Format a 2D grid as a string:
    - Outer double brackets [[...]]
    - Rows separated by commas ','
    - Elements in a row separated by spaces
    Elements may be:
      - '#' for wall
      - '.' for island (non-clue)
      - 'X' for unknown in clue grid
      - int or str digits for numeric clues
    """
    rows = []
    for r in grid:
        row_elems = []
        for e in r:
            if isinstance(e, int):
                row_elems.append(str(e))
            else:
                row_elems.append(e)
        rows.append(' '.join(row_elems))
    return '[[' + ','.join(rows) + ']]'


def fmt_example(n: int) -> str:
    """
    Generate a formatting example string aligned with n:
    - Total rows exactly n.
    - Row1: '1' + (n-1) dots to demonstrate a numeric clue and ordinary island cells
    - Rows 2..n: all walls '#'
    示例仅用于格式说明非本题解。
    """
    if n < 2:
        n = 2
    row1 = ' '.join(['1'] + ['.'] * (n - 1))
    rows = [row1] + [' '.join(['#'] * n) for _ in range(n - 1)]
    return '[[' + ','.join(rows) + ']]'


def neighbors4(n: int, r: int, c: int):
    for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n:
            yield (nr, nc)


def neighbors8(n: int, r: int, c: int):
    for dr, dc in ((1,0),(-1,0),(0,1),(0,-1), (1,1),(1,-1),(-1,1),(-1,-1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n:
            yield (nr, nc)


def has_2x2_black(grid: List[List[str]]) -> bool:
    n = len(grid)
    for r in range(n-1):
        for c in range(n-1):
            block = [grid[r][c], grid[r][c+1], grid[r+1][c], grid[r+1][c+1]]
            if all(ch == '#' for ch in block):
                return True
    return False


def connected_count(grid: List[List[str]], target: str) -> int:
    n = len(grid)
    visited = [[False]*n for _ in range(n)]
    start = None
    for r in range(n):
        for c in range(n):
            if grid[r][c] == target:
                start = (r, c)
                break
        if start:
            break
    if not start:
        return 0
    q = deque([start])
    visited[start[0]][start[1]] = True
    cnt = 1
    while q:
        r, c = q.popleft()
        for nr, nc in neighbors4(n, r, c):
            if not visited[nr][nc] and grid[nr][nc] == target:
                visited[nr][nc] = True
                q.append((nr, nc))
                cnt += 1
    return cnt


def sea_touches_border(grid: List[List[str]]) -> bool:
    n = len(grid)
    if any(grid[0][c] == '#' for c in range(n)):
        return True
    if any(grid[n-1][c] == '#' for c in range(n)):
        return True
    if any(grid[r][0] == '#' for r in range(n)):
        return True
    if any(grid[r][n-1] == '#' for r in range(n)):
        return True
    return False


def sea_spans(grid: List[List[str]], mode: str = 'none') -> bool:
    """
    mode in {'none','any','vertical','horizontal'}
    With global sea connectivity enforced, touching both opposite edges implies a spanning path.
    """
    if mode == 'none':
        return True
    n = len(grid)
    top = any(grid[0][c] == '#' for c in range(n))
    bottom = any(grid[n-1][c] == '#' for c in range(n))
    left = any(grid[r][0] == '#' for r in range(n))
    right = any(grid[r][n-1] == '#' for r in range(n))
    vert = top and bottom
    horiz = left and right
    if mode == 'vertical':
        return vert
    if mode == 'horizontal':
        return horiz
    return vert or horiz


def clues_not_diagonal_adjacent(clues: List[Tuple[int, int, int]]) -> bool:
    k = len(clues)
    for i in range(k):
        r1, c1, _ = clues[i]
        for j in range(i+1, k):
            r2, c2, _ = clues[j]
            if abs(r1 - r2) == 1 and abs(c1 - c2) == 1:
                return False
    return True


def gen_island_sizes(n: int) -> List[int]:
    # Aim for about 33%-66% island coverage
    total_cells = n * n
    target_white = random.randint(total_cells // 3, total_cells * 2 // 3)
    k = random.randint(3, min(7, max(3, n + 1)))
    sizes = []
    remaining = target_white
    for i in range(k - 1):
        max_piece = max(1, min(5, remaining - (k - i - 1)))
        s = random.randint(1, max_piece)
        sizes.append(s)
        remaining -= s
    sizes.append(max(1, remaining))
    random.shuffle(sizes)
    return sizes


def place_islands(n: int, sizes: List[int], cfg: Dict[str, Any], max_tries: int = 600) -> Optional[List[List[int]]]:
    """
    Return a grid of island IDs:
      -1 for black (unassigned at placement time, will be black later)
      >=0 for island id
    Ensures islands satisfy adjacency rules:
      - Orthogonal adjacency between different islands is forbidden (always).
      - Diagonal adjacency forbidden if cfg['allow_diagonal_touch'] == False.
    Validates black region rules according to cfg.
    """
    allow_diag = cfg.get('allow_diagonal_touch', True)
    require_black_conn = cfg.get('require_black_connected', True)
    ban_2x2_black = cfg.get('ban_2x2_black', True)

    for _ in range(max_tries):
        grid = [[-1 for _ in range(n)] for __ in range(n)]
        ok = True
        for idx, s in enumerate(sizes):
            placed = False
            for _try in range(120):
                r0, c0 = random.randrange(n), random.randrange(n)
                if grid[r0][c0] != -1:
                    continue
                # no orth adjacency to other islands
                orth_conflict = any(grid[nr][nc] >= 0 for nr, nc in neighbors4(n, r0, c0))
                if orth_conflict:
                    continue
                # diagonal check if needed
                if not allow_diag:
                    diag_conflict = any(grid[nr][nc] >= 0 for nr, nc in neighbors8(n, r0, c0) if (abs(nr - r0) + abs(nc - c0) == 2))
                    if diag_conflict:
                        continue
                # grow island via random expansion
                cells = [(r0, c0)]
                used = set(cells)
                while len(cells) < s:
                    frontier = []
                    for (r, c) in cells:
                        for nr, nc in neighbors4(n, r, c):
                            if (nr, nc) in used:
                                continue
                            if grid[nr][nc] != -1:
                                continue
                            # cannot be adjacent to other islands orthogonally
                            if any(grid[ar][ac] >= 0 for ar, ac in neighbors4(n, nr, nc)):
                                continue
                            # diagonal adjacency check if forbidden
                            if not allow_diag:
                                if any(grid[ar][ac] >= 0 for ar, ac in neighbors8(n, nr, nc) if (abs(ar - nr) + abs(ac - nc) == 2)):
                                    continue
                            frontier.append((nr, nc))
                    if not frontier:
                        break
                    choice = random.choice(frontier)
                    used.add(choice)
                    cells.append(choice)
                if len(cells) == s:
                    for (r, c) in cells:
                        grid[r][c] = idx
                    placed = True
                    break
            if not placed:
                ok = False
                break
        if not ok:
            continue
        # Fill rest as black
        black_grid = [['#' if grid[r][c] == -1 else '.' for c in range(n)] for r in range(n)]
        # 2x2 black rule
        if ban_2x2_black and has_2x2_black(black_grid):
            continue
        # black connectivity rule
        total_black = sum(1 for r in range(n) for c in range(n) if black_grid[r][c] == '#')
        if require_black_conn and total_black > 0:
            if connected_count(black_grid, '#') != total_black:
                continue
        return grid
    return None


def build_solution_and_clues(n: int, id_grid: List[List[int]], sizes: List[int], cfg: Dict[str, Any]) -> Tuple[List[List[str]], List[List[Any]]]:
    """
    Build:
      - solution grid: '#' for wall, '.' for island non-clue, digit at clue position
      - clue grid: 'X' unknown everywhere except a single digit clue per island
      - if cfg['forbid_clue_diagonal'] True, choose clue cells without diagonal adjacency
    """
    k = len(sizes)
    cells_by_id: Dict[int, List[Cell]] = {i: [] for i in range(k)}
    for r in range(n):
        for c in range(n):
            if id_grid[r][c] >= 0:
                cells_by_id[id_grid[r][c]].append((r, c))

    forbid_diag = cfg.get('forbid_clue_diagonal', False)

    # choose clue cells
    clue_positions: Dict[int, Cell] = {}
    if not forbid_diag:
        for i in range(k):
            clue_positions[i] = random.choice(cells_by_id[i])
    else:
        # greedy with restarts
        idxs = list(range(k))
        for _attempt in range(200):
            random.shuffle(idxs)
            chosen: Dict[int, Cell] = {}
            ok = True
            for i in idxs:
                candidates = cells_by_id[i][:]
                random.shuffle(candidates)
                picked = None
                for r, c in candidates:
                    conflict = False
                    for j, (rr, cc) in chosen.items():
                        if abs(r - rr) == 1 and abs(c - cc) == 1:
                            conflict = True
                            break
                    if not conflict:
                        picked = (r, c)
                        break
                if picked is None:
                    ok = False
                    break
                chosen[i] = picked
            if ok:
                clue_positions = chosen
                break
        if not clue_positions:
            for i in range(k):
                clue_positions[i] = random.choice(cells_by_id[i])

    sol: List[List[str]] = [['' for _ in range(n)] for __ in range(n)]
    for r in range(n):
        for c in range(n):
            if id_grid[r][c] == -1:
                sol[r][c] = '#'
            else:
                island_id = id_grid[r][c]
                if (r, c) == clue_positions[island_id]:
                    sol[r][c] = str(sizes[island_id])
                else:
                    sol[r][c] = '.'

    clue: List[List[Any]] = [['X' for _ in range(n)] for __ in range(n)]
    for i in range(k):
        r, c = clue_positions[i]
        clue[r][c] = sizes[i]
    return sol, clue


def solve_nurikabe_unique(n: int, clue_grid: List[List[Any]], cfg: Dict[str, Any]) -> Tuple[int, Optional[List[List[str]]]]:
    """
    Return (solution_count, solution_grid_if_unique) under the given cfg.
    Final solution grid uses:
      - '#' for wall
      - '.' for island non-clue
      - digit str at clue cells
    cfg keys:
      - ban_2x2_black: bool
      - require_black_connected: bool
      - allow_diagonal_touch: bool
      - require_sea_touch_border: bool
      - require_sea_span: one of {'none','any','vertical','horizontal'}
      - forbid_clue_diagonal: bool
    """
    ban_2x2_black = cfg.get('ban_2x2_black', True)
    require_black_conn = cfg.get('require_black_connected', True)
    allow_diag = cfg.get('allow_diagonal_touch', True)
    require_touch_border = cfg.get('require_sea_touch_border', False)
    span_mode = cfg.get('require_sea_span', 'none')
    forbid_clue_diag = cfg.get('forbid_clue_diagonal', False)

    clues: List[Tuple[int, int, int]] = []  # (r, c, size)
    for r in range(n):
        for c in range(n):
            if isinstance(clue_grid[r][c], int):
                clues.append((r, c, clue_grid[r][c]))
    island_count = len(clues)
    clues_sorted = clues[:]
    assign = [[-2 for _ in range(n)] for __ in range(n)]
    for idx, (r, c, _) in enumerate(clues_sorted):
        assign[r][c] = idx

    def can_assign_island(r: int, c: int, idx: int) -> bool:
        if (r, c) == (clues_sorted[idx][0], clues_sorted[idx][1]):
            base_adj_ok = True
        else:
            base_adj_ok = any(assign[nr][nc] == idx for nr, nc in neighbors4(n, r, c))
            if not base_adj_ok:
                return False
        for nr, nc in neighbors4(n, r, c):
            if assign[nr][nc] >= 0 and assign[nr][nc] != idx:
                return False
        if not allow_diag:
            for nr, nc in neighbors8(n, r, c):
                if abs(nr - r) + abs(nc - c) == 2:
                    if assign[nr][nc] >= 0 and assign[nr][nc] != idx:
                        return False
        return True

    def violates_2x2_black() -> bool:
        if not ban_2x2_black:
            return False
        char_grid = [['?' for _ in range(n)] for __ in range(n)]
        for r in range(n):
            for c in range(n):
                if assign[r][c] == -1:
                    char_grid[r][c] = '#'
                elif assign[r][c] >= 0:
                    char_grid[r][c] = '.'
                else:
                    char_grid[r][c] = '?'
        for r in range(n-1):
            for c in range(n-1):
                block = [char_grid[r][c], char_grid[r][c+1], char_grid[r+1][c], char_grid[r+1][c+1]]
                if all(ch == '#' for ch in block):
                    return True
        return False

    def island_sizes_ok_partial() -> bool:
        counts = [0]*island_count
        for r in range(n):
            for c in range(n):
                if assign[r][c] >= 0:
                    counts[assign[r][c]] += 1
        for i in range(island_count):
            if counts[i] > clues_sorted[i][2]:
                return False
        return True

    def islands_reachability_ok() -> bool:
        for i, (cr, cc, size_i) in enumerate(clues_sorted):
            assigned_cells = [(r, c) for r in range(n) for c in range(n) if assign[r][c] == i]
            ai = len(assigned_cells)
            if ai > size_i:
                return False
            if ai == size_i:
                continue
            q = deque(assigned_cells)
            seen = set(assigned_cells)
            reachable_unknown = 0
            while q:
                r, c = q.popleft()
                for nr, nc in neighbors4(n, r, c):
                    if (nr, nc) in seen:
                        continue
                    if assign[nr][nc] == -2:
                        seen.add((nr, nc))
                        q.append((nr, nc))
                        reachable_unknown += 1
                    elif assign[nr][nc] == i:
                        seen.add((nr, nc))
                        q.append((nr, nc))
            if ai + reachable_unknown < size_i:
                return False
        return True

    solutions: List[List[List[str]]] = []

    def build_solution_grid() -> List[List[str]]:
        g = [['' for _ in range(n)] for __ in range(n)]
        for r in range(n):
            for c in range(n):
                if assign[r][c] == -1:
                    g[r][c] = '#'
                else:
                    idx = assign[r][c]
                    if (r, c) == (clues_sorted[idx][0], clues_sorted[idx][1]):
                        g[r][c] = str(clues_sorted[idx][2])
                    else:
                        g[r][c] = '.'
        return g

    def final_checks() -> bool:
        for i, (cr, cc, s) in enumerate(clues_sorted):
            members = [(r, c) for r in range(n) for c in range(n) if assign[r][c] == i]
            if len(members) != s:
                return False
            visited = set()
            q = deque([(cr, cc)])
            visited.add((cr, cc))
            while q:
                r, c = q.popleft()
                for nr, nc in neighbors4(n, r, c):
                    if assign[nr][nc] == i and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        q.append((nr, nc))
            if len(visited) != s:
                return False
        for r in range(n):
            for c in range(n):
                if assign[r][c] >= 0:
                    for nr, nc in neighbors4(n, r, c):
                        if assign[nr][nc] >= 0 and assign[nr][nc] != assign[r][c]:
                            return False
        allow_diag_local = allow_diag
        if not allow_diag_local:
            for r in range(n):
                for c in range(n):
                    if assign[r][c] >= 0:
                        for nr, nc in neighbors8(n, r, c):
                            if (abs(nr - r) + abs(nc - c) == 2 and
                                assign[nr][nc] >= 0 and assign[nr][nc] != assign[r][c]):
                                return False
        solg = build_solution_grid()
        if ban_2x2_black and has_2x2_black(solg):
            return False
        total_black = sum(1 for r in range(n) for c in range(n) if solg[r][c] == '#')
        if require_black_conn and total_black > 0 and connected_count(solg, '#') != total_black:
            return False
        if require_touch_border:
            if total_black == 0 or not sea_touches_border(solg):
                return False
        if span_mode not in ('none', 'any', 'vertical', 'horizontal'):
            return False
        if span_mode != 'none':
            if not sea_spans(solg, span_mode):
                return False
        if forbid_clue_diag:
            clues_list = []
            for r in range(n):
                for c in range(n):
                    if isinstance(solg[r][c], str) and solg[r][c].isdigit():
                        clues_list.append((r, c, int(solg[r][c])))
            if not clues_not_diagonal_adjacent(clues_list):
                return False
        return True

    def select_next_cell() -> Optional[Cell]:
        best_cell = None
        best_dom_size = 10**9
        for r in range(n):
            for c in range(n):
                if assign[r][c] == -2:
                    dom = set()
                    dom.add(-1)
                    for i in range(island_count):
                        if can_assign_island(r, c, i):
                            cnt_i = sum(1 for rr in range(n) for cc in range(n) if assign[rr][cc] == i)
                            if cnt_i < clues_sorted[i][2]:
                                dom.add(i)
                    ds = len(dom)
                    if ds == 0:
                        return (r, c)
                    if ds < best_dom_size:
                        best_dom_size = ds
                        best_cell = (r, c)
        return best_cell

    def backtrack(limit: int = 2):
        if len(solutions) >= limit:
            return
        next_cell = select_next_cell()
        if next_cell is None:
            if final_checks():
                solutions.append(build_solution_grid())
            return
        r, c = next_cell
        domain = []
        for i in range(island_count):
            if can_assign_island(r, c, i):
                cnt_i = sum(1 for rr in range(n) for cc in range(n) if assign[rr][cc] == i)
                if cnt_i < clues_sorted[i][2]:
                    domain.append(i)
        domain.append(-1)
        for val in sorted(domain, key=lambda x: 0 if x >= 0 else 1):
            assign[r][c] = val
            if not island_sizes_ok_partial():
                assign[r][c] = -2
                continue
            if val == -1 and violates_2x2_black():
                assign[r][c] = -2
                continue
            if not islands_reachability_ok():
                assign[r][c] = -2
                continue
            backtrack(limit=limit)
            assign[r][c] = -2
            if len(solutions) >= limit:
                return

    backtrack(limit=2)
    if len(solutions) == 1:
        return 1, solutions[0]
    elif len(solutions) == 0:
        return 0, None
    else:
        return 2, None


def count_sea(grid: List[List[str]]) -> int:
    """Count number of wall cells '#' in the final solution grid."""
    return sum(1 for r in grid for e in r if e == '#')


def make_rules_text(n: int, cfg: Dict[str, Any]) -> str:
    """
    Render a numbered Chinese rules text consistent with cfg and n.
    """
    items = []
    items.append('每个数字所在岛屿由该数字及若干相邻岛格组成岛格以四向连通计算每个数字表示该岛屿的格子总数且每座岛恰有且仅有一个数字')
    items.append('不同岛屿之间四向不能相邻' + ('仅可斜角接触' if cfg.get('allow_diagonal_touch', True) else '斜角也不能相邻'))
    if cfg.get('require_black_connected', True):
        items.append('所有墙格需整体四向连通')
    else:
        items.append('墙格允许分散但仍需满足其他约束')
    if cfg.get('ban_2x2_black', True):
        items.append('棋盘中任何2x2的完全由墙格组成的方块不允许出现')
    else:
        items.append('允许出现2x2的墙块')
    if cfg.get('require_sea_touch_border', False):
        items.append('海洋即所有墙格的整体必须至少与棋盘边界的某一条边相接触')
    span_mode = cfg.get('require_sea_span', 'none')
    if span_mode == 'vertical':
        items.append('海洋需自上边界连通至下边界')
    elif span_mode == 'horizontal':
        items.append('海洋需自左边界连通至右边界')
    elif span_mode == 'any':
        items.append('海洋需贯通一对相对边可为上下或左右')
    if cfg.get('forbid_clue_diagonal', False):
        items.append('任意两个数字线索格不得以对角方式相邻')
    items.append(f'输出格式要求使用双方括号包裹整体各行之间用逗号分隔行内各元素以空格分隔每行恰含{n}个元素总计{n}行用#表示墙用.表示非数字的岛格数字格保留其数字')
    lines = []
    for i, t in enumerate(items, start=1):
        lines.append(f'{i} ' + t)
    return '\n'.join(lines)


def gen_nurikabe_var(n: int) -> Dict[str, Any]:
    """
    Generate a random rule configuration and a unique Nurikabe instance for given n.
    Always returns an instance whose size equals the input n.
    Returns:
      {
        'solution_grid': List[List[str]],
        'clue_grid': List[List[Any]],
        'rules_text': str
      }
    """
    # Clamp n to a safe range for performance; input YAML uses [5, 6]
    n = max(5, min(6, n))

    def try_with_cfg(cfg: Dict[str, Any], attempts: int) -> Optional[Dict[str, Any]]:
        for _ in range(attempts):
            sizes = gen_island_sizes(n)
            id_grid = place_islands(n, sizes, cfg)
            if id_grid is None:
                continue
            solution_grid, clue_grid = build_solution_and_clues(n, id_grid, sizes, cfg)
            sol_count, sol_res = solve_nurikabe_unique(n, clue_grid, cfg)
            if sol_count == 1 and sol_res is not None:
                rules_text = make_rules_text(n, cfg)
                return {
                    'solution_grid': sol_res,
                    'clue_grid': clue_grid,
                    'rules_text': rules_text
                }
        return None

    def gen_candidate_cfgs() -> List[Dict[str, Any]]:
        cfgs = []
        for _ in range(8):
            require_span = random.choice([False, False, True])
            span_mode = random.choice(['any', 'vertical', 'horizontal']) if require_span else 'none'
            cfgs.append({
                'ban_2x2_black': True,
                'require_black_connected': True,
                'allow_diagonal_touch': random.choice([False, True]),
                'require_sea_touch_border': random.choice([False, True]),
                'require_sea_span': span_mode,
                'forbid_clue_diagonal': random.choice([False, True])
            })
        # Easier configurations to increase success rate without changing n
        easy_cfgs = [
            {
                'ban_2x2_black': True,
                'require_black_connected': True,
                'allow_diagonal_touch': True,
                'require_sea_touch_border': False,
                'require_sea_span': 'none',
                'forbid_clue_diagonal': False
            },
            {
                'ban_2x2_black': True,
                'require_black_connected': True,
                'allow_diagonal_touch': True,
                'require_sea_touch_border': True,
                'require_sea_span': 'none',
                'forbid_clue_diagonal': False
            }
        ]
        cfgs.extend(easy_cfgs)
        return cfgs

    # Multi-round attempts: random cfgs first, then easier cfgs if needed; keep n unchanged.
    for _round in range(20):
        for cfg in gen_candidate_cfgs():
            res = try_with_cfg(cfg, attempts=240)
            if res is not None:
                return res

    # As a last resort, loop on the easiest config until a unique instance emerges (still size n).
    fallback_cfg = {
        'ban_2x2_black': True,
        'require_black_connected': True,
        'allow_diagonal_touch': True,
        'require_sea_touch_border': False,
        'require_sea_span': 'none',
        'forbid_clue_diagonal': False
    }
    while True:
        res = try_with_cfg(fallback_cfg, attempts=600)
        if res is not None:
            return res