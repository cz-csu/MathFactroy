# puzzle_18_9.py
from typing import List, Union, Tuple, Dict, Optional
import random

Cell = Union[str, int]  # 'X', '#', '~' or int

def parse_grid(rows: List[str]) -> List[List[Cell]]:
    """
    Parse a list of row strings into a 2D grid.
    Tokens are separated by whitespace.
    Tokens can be:
      - 'X' for empty irrigable cell
      - '#' for rock
      - '~' for pond
      - digits for numbers (converted to int)
    """
    grid: List[List[Cell]] = []
    for row in rows:
        tokens = row.strip().split()
        parsed_row: List[Cell] = []
        for t in tokens:
            if t.isdigit():
                parsed_row.append(int(t))
            else:
                parsed_row.append(t)
        grid.append(parsed_row)
    return grid

def format_grid(grid: List[List[Cell]]) -> List[str]:
    """
    Convert a 2D grid back to a list of row strings with space-separated tokens.
    """
    rows: List[str] = []
    for r in grid:
        tokens = []
        for v in r:
            if isinstance(v, int):
                tokens.append(str(v))
            else:
                tokens.append(v)
        rows.append(' '.join(tokens))
    return rows

def _is_blocker_token(v: Cell, blockers: set, numbers_block: bool) -> bool:
    if isinstance(v, int):
        return numbers_block
    return v in blockers

def visibility_sum(grid: List[List[Cell]]) -> int:
    """
    Legacy wrapper: sum of visibility with default rules:
    - directions: U, D, L, R
    - blockers: '#' and '~'
    - numbers do NOT block
    - no step limit
    - weight per direction = 1
    - count only 'X'
    """
    rule_config = {
        'dirs': ['U', 'D', 'L', 'R'],
        'blockers': ['#', '~'],
        'numbers_block': False,
        'max_step': None,
        'weights': {'U': 1, 'D': 1, 'L': 1, 'R': 1},
        'count_token': 'X',
        'edge_bonus_per': 0,
        'apply_bias': False,
        'bias_inc': 0
    }
    return compute_metric(grid, rule_config)

def _all_positions(rows: int, cols: int) -> List[Tuple[int, int]]:
    return [(r, c) for r in range(rows) for c in range(cols)]

def _calc_nonzero_visibility_positions(base_grid: List[List[Cell]]) -> List[Tuple[int, int]]:
    """
    On a grid containing only obstacles and 'X', return positions where a number placed there
    would have non-zero visibility to at least one 'X' cell under default rule
    (U, D, L, R; blockers '#' and '~'; numbers transparent).
    """
    rows = len(base_grid)
    cols = len(base_grid[0]) if rows > 0 else 0
    res: List[Tuple[int, int]] = []

    def has_visible_X(r: int, c: int) -> bool:
        # up
        rr = r - 1
        while rr >= 0 and base_grid[rr][c] not in ('#', '~'):
            if base_grid[rr][c] == 'X':
                return True
            rr -= 1
        # down
        rr = r + 1
        while rr < rows and base_grid[rr][c] not in ('#', '~'):
            if base_grid[rr][c] == 'X':
                return True
            rr += 1
        # left
        cc = c - 1
        while cc >= 0 and base_grid[r][cc] not in ('#', '~'):
            if base_grid[r][cc] == 'X':
                return True
            cc -= 1
        # right
        cc = c + 1
        while cc < cols and base_grid[r][cc] not in ('#', '~'):
            if base_grid[r][cc] == 'X':
                return True
            cc += 1
        return False

    for r in range(rows):
        for c in range(cols):
            if base_grid[r][c] == 'X' and has_visible_X(r, c):
                res.append((r, c))
    return res

def gen_grid(rows: int, cols: int, rock_pct: int, water_pct: int, num_count: int, seed: int) -> List[List[Cell]]:
    """
    Generate a grid with:
      - 'X' empty cells,
      - '#' rocks,
      - '~' ponds,
      - integers at some cells (numbers act as viewpoints; rule may set if they block or not).
    Inputs:
      rows, cols: board size
      rock_pct, water_pct: percentages (0-100) for obstacles, independently rounded
      num_count: number of number-cells to place
      seed: PRNG seed for reproducibility
    Heuristics:
      - Ensure obstacles + numbers do not exceed total cells (clip if needed).
      - Try to place at least ~30% of numbers on positions with non-zero potential visibility.
    """
    rnd = random.Random(seed)
    total = rows * cols
    # Clip counts to fit the board
    rock_count = int(round(total * (rock_pct / 100.0)))
    water_count = int(round(total * (water_pct / 100.0)))
    if num_count > total - 1:
        num_count = max(1, total - 1)
    max_obstacles = total - num_count
    if max_obstacles < 0:
        max_obstacles = 0
    if rock_count + water_count > max_obstacles:
        denom = (rock_pct + water_pct) if (rock_pct + water_pct) > 0 else 1
        rock_count = int(round(max_obstacles * (rock_pct / denom)))
        water_count = max_obstacles - rock_count
        if rock_count < 0:
            rock_count = 0
        if water_count < 0:
            water_count = 0

    # Start with all X
    grid: List[List[Cell]] = [['X' for _ in range(cols)] for _ in range(rows)]

    # Place obstacles
    positions = _all_positions(rows, cols)
    rnd.shuffle(positions)
    rock_positions = positions[:rock_count]
    remaining = positions[rock_count:]
    for (r, c) in rock_positions:
        grid[r][c] = '#'
    rnd.shuffle(remaining)
    water_positions = remaining[:water_count]
    remaining2 = remaining[water_count:]
    for (r, c) in water_positions:
        grid[r][c] = '~'

    # Compute candidate positions with non-zero potential visibility
    nonzero_candidates = _calc_nonzero_visibility_positions(grid)
    remaining_set = set(remaining2)  # free cells currently 'X'
    good_spots = [pos for pos in nonzero_candidates if pos in remaining_set]
    rnd.shuffle(good_spots)

    # Ensure at least some portion of numbers are placed on good spots
    target_good = int(round(max(1, num_count * 0.3)))
    chosen_numbers: List[Tuple[int, int]] = []
    take_good = min(len(good_spots), target_good)
    chosen_numbers.extend(good_spots[:take_good])

    # Fill the rest from any remaining free X cells
    free_cells = list(remaining_set - set(chosen_numbers))
    rnd.shuffle(free_cells)
    need_more = num_count - len(chosen_numbers)
    if need_more > 0:
        chosen_numbers.extend(free_cells[:need_more])
    chosen_numbers = chosen_numbers[:num_count]

    # Place numbers 1..9 randomly
    for (r, c) in chosen_numbers:
        grid[r][c] = rnd.randint(1, 9)

    return grid

def calc_num_min(rows: int, cols: int) -> int:
    base = (rows * cols) // 12
    return base if base >= 3 else 3

def calc_num_max(rows: int, cols: int) -> int:
    base = (rows * cols) // 4
    return base if base >= 4 else 4

def gen_rule_config(rows: int, cols: int, seed: int) -> Dict:
    """
    Randomly generate internal rule configuration for the visibility computation.
    Returns a dict with fields:
      - dirs: list of direction keys among U,D,L,R,UL,UR,DL,DR
      - blockers: list of tokens that block, subset of ['#','~']
      - numbers_block: bool, whether numbers block view
      - max_step: Optional[int], None for unlimited, otherwise step cap per direction
      - weights: dict mapping each direction in dirs to integer weight
      - count_token: token to count, fixed 'X'
      - edge_bonus_per: int, bonus per counted X on the board edge, not multiplied by weight
      - apply_bias: bool, whether odd-even local bias is applied per numbered cell
      - bias_inc: int, temporary increment amount applied under the odd-even rule
    """
    rnd = random.Random(seed ^ 0xA5A5_18_9)
    base_dirs = ['U', 'D', 'L', 'R']
    diag_dirs = ['UL', 'UR', 'DL', 'DR']

    # Pick a subset of base dirs with at least one vertical and one horizontal, size >= 3
    vertical = ['U', 'D']
    horizontal = ['L', 'R']
    # Ensure coverage
    v_choice = rnd.choice(vertical)
    h_choice = rnd.choice(horizontal)
    extra = base_dirs.copy()
    extra.remove(v_choice)
    extra.remove(h_choice)
    k_extra = rnd.randint(0, len(extra))  # add 0..2 extra base dirs
    dirs = [v_choice, h_choice] + rnd.sample(extra, k_extra)
    # If still < 3, pad randomly
    while len(dirs) < 3:
        cand = rnd.choice([d for d in base_dirs if d not in dirs])
        dirs.append(cand)
    # Maybe add some diagonals
    if rnd.random() < 0.5:
        kdiag = rnd.randint(1, 4)
        dirs += rnd.sample(diag_dirs, kdiag)
    # Deduplicate preserve order
    seen = set()
    dirs = [d for d in dirs if not (d in seen or seen.add(d))]

    # Blockers
    mode = rnd.random()
    if mode < 0.6:
        blockers = ['#', '~']
    elif mode < 0.8:
        blockers = ['#']
    else:
        blockers = ['~']

    # Numbers blocking
    numbers_block = rnd.random() < 0.3

    # Max step limit
    if rnd.random() < 0.5:
        max_step = None
    else:
        cap_upper = max(2, min(6, max(rows, cols) - 1))
        max_step = rnd.randint(2, cap_upper)

    # Weights
    weights: Dict[str, int] = {}
    if rnd.random() < 0.6:
        for d in dirs:
            weights[d] = 1
    else:
        for d in dirs:
            weights[d] = rnd.choice([1, 2])

    # Edge bonus
    edge_bonus_per = rnd.choice([0, 1])

    # Odd-even bias
    apply_bias = rnd.random() < 0.6
    bias_inc = 1 if apply_bias else 0

    rule = {
        'dirs': dirs,
        'blockers': blockers,
        'numbers_block': numbers_block,
        'max_step': max_step,
        'weights': weights,
        'count_token': 'X',
        'edge_bonus_per': edge_bonus_per,
        'apply_bias': apply_bias,
        'bias_inc': bias_inc,
    }
    return rule

def format_rules(rule: Dict) -> str:
    """
    Produce a human readable Chinese rule description consistent with rule config.
    使用分号分隔要点，避免歧义。
    """
    # Direction names
    name_map = {
        'U': '上', 'D': '下', 'L': '左', 'R': '右',
        'UL': '左上', 'UR': '右上', 'DL': '左下', 'DR': '右下'
    }
    dir_names = [name_map[d] for d in rule['dirs']]
    dir_part = '方向集合为' + '、'.join(dir_names)

    # Blockers
    blk = set(rule['blockers'])
    if blk == {'#', '~'}:
        blk_part = '阻挡物为岩石井号与水塘波浪'
    elif blk == {'#'}:
        blk_part = '阻挡物仅为岩石井号水塘波浪不阻挡'
    elif blk == {'~'}:
        blk_part = '阻挡物仅为水塘波浪岩石井号不阻挡'
    else:
        blk_part = '阻挡物以棋盘显示为准'

    # Numbers block or not
    nb_part = '数字格不阻挡视线' if not rule['numbers_block'] else '数字格也阻挡视线数字格视为障碍'

    # Step cap
    if rule['max_step'] is None:
        step_part = '每个方向不设步数上限'
    else:
        step_part = f'每个方向至多前进{rule["max_step"]}格'

    # Weights
    weights = rule['weights']
    if all(w == 1 for w in weights.values()):
        w_part = '各方向权重均为1'
    else:
        pairs = [f'{name_map[d]}乘以{weights[d]}' for d in rule['dirs']]
        w_part = '方向权重为' + '、'.join(pairs)

    # What is counted
    count_part = '仅计数X空地格数字格不计数'

    # Observation points
    obs_part = '观察点为棋盘上的所有数字格'

    # Odd-even local bias
    if rule.get('apply_bias', False):
        bias_part = '奇偶临时加权开启 若数字为奇数则上与下两个方向的本地权重临时加1 若数字为偶数则左与右两个方向的本地权重临时加1 对角方向不受此规则影响'
    else:
        bias_part = '奇偶临时加权关闭'

    # Edge bonus
    eb = int(rule.get('edge_bonus_per', 0))
    if eb > 0:
        edge_part = f'边界加成开启 每次在可见路径上遇到位于棋盘边界的X格额外加{eb} 此加成为平加不乘以方向权重'
    else:
        edge_part = '边界加成关闭'

    # Counting process reminder
    flow_part = '计数流程 从每个数字格按允许方向逐格前进遇到阻挡或越界立即停止数字格是否视为阻挡按上述说明执行'

    # Diagonal movement clarification
    diag_part = '对角方向每步同时改变一行与一列各一格'

    text = (
        f'{obs_part}；{dir_part}；{blk_part}；{nb_part}；{step_part}；'
        f'{count_part}；{w_part}；{bias_part}；{edge_part}；{diag_part}；{flow_part}'
    )
    return text

def compute_metric(grid: List[List[Cell]], rule: Dict) -> int:
    """
    Compute the sum of weighted visible X cells for all numbered cells
    according to the rule config, including optional odd-even local bias
    and optional edge bonus.
    """
    if not grid or not grid[0]:
        return 0
    n_rows = len(grid)
    n_cols = len(grid[0])

    # Direction deltas
    delta = {
        'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1),
        'UL': (-1, -1), 'UR': (-1, 1), 'DL': (1, -1), 'DR': (1, 1)
    }

    blockers = set(rule.get('blockers', ['#', '~']))
    numbers_block = bool(rule.get('numbers_block', False))
    max_step: Optional[int] = rule.get('max_step', None)
    weights: Dict[str, int] = dict(rule.get('weights', {}))
    dirs: List[str] = list(rule.get('dirs', ['U', 'D', 'L', 'R']))
    count_token: str = rule.get('count_token', 'X')
    edge_bonus_per: int = int(rule.get('edge_bonus_per', 0))
    apply_bias: bool = bool(rule.get('apply_bias', False))
    bias_inc: int = int(rule.get('bias_inc', 0))

    # Helper sets for bias
    vertical = {'U', 'D'}
    horizontal = {'L', 'R'}

    total = 0
    for r in range(n_rows):
        for c in range(n_cols):
            cell = grid[r][c]
            if isinstance(cell, int):
                v = cell
                sum_dir = 0
                for d in dirs:
                    dr, dc = delta[d]
                    # local weight with odd-even bias
                    w_base = weights.get(d, 1)
                    w_local = w_base
                    if apply_bias and bias_inc > 0:
                        if (v % 2 == 1) and (d in vertical):
                            w_local = w_base + bias_inc
                        elif (v % 2 == 0) and (d in horizontal):
                            w_local = w_base + bias_inc
                    steps = 0
                    edge_hits = 0
                    moved = 0
                    rr = r + dr
                    cc = c + dc
                    while 0 <= rr < n_rows and 0 <= cc < n_cols:
                        val = grid[rr][cc]
                        # Stop if blocker
                        if _is_blocker_token(val, blockers, numbers_block):
                            break
                        # Count if matches
                        if val == count_token:
                            steps += 1
                            if edge_bonus_per > 0 and (rr == 0 or rr == n_rows - 1 or cc == 0 or cc == n_cols - 1):
                                edge_hits += 1
                        moved += 1
                        if max_step is not None and moved >= max_step:
                            break
                        rr += dr
                        cc += dc
                    sum_dir += w_local * steps + edge_bonus_per * edge_hits
                total += sum_dir
    return total

def _has_number(grid: List[List[Cell]]) -> bool:
    for row in grid:
        for v in row:
            if isinstance(v, int):
                return True
    return False

def _count_numbers(grid: List[List[Cell]]) -> int:
    cnt = 0
    for row in grid:
        for v in row:
            if isinstance(v, int):
                cnt += 1
    return cnt

def _exists_visible_path(grid: List[List[Cell]], rule: Dict) -> bool:
    """
    Check if there exists at least one numbered cell that can see at least one X
    under the given rule in at least one direction.
    """
    if not grid or not grid[0]:
        return False
    n_rows = len(grid)
    n_cols = len(grid[0])
    delta = {
        'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1),
        'UL': (-1, -1), 'UR': (-1, 1), 'DL': (1, -1), 'DR': (1, 1)
    }
    blockers = set(rule.get('blockers', ['#', '~']))
    numbers_block = bool(rule.get('numbers_block', False))
    max_step: Optional[int] = rule.get('max_step', None)
    dirs: List[str] = list(rule.get('dirs', ['U', 'D', 'L', 'R']))
    if len(dirs) == 0:
        return False

    for r in range(n_rows):
        for c in range(n_cols):
            if isinstance(grid[r][c], int):
                for d in dirs:
                    dr, dc = delta[d]
                    moved = 0
                    rr = r + dr
                    cc = c + dc
                    while 0 <= rr < n_rows and 0 <= cc < n_cols:
                        val = grid[rr][cc]
                        if _is_blocker_token(val, blockers, numbers_block):
                            break
                        if val == 'X':
                            return True
                        moved += 1
                        if max_step is not None and moved >= max_step:
                            break
                        rr += dr
                        cc += dc
    return False

def verify_instance(grid: List[List[Cell]], rule: Dict) -> bool:
    """
    Verify:
      - rectangular non-empty grid
      - dirs non-empty and covered by weights
      - weights positive
      - edge_bonus_per non-negative
      - bias_inc non-negative if apply_bias True
      - at least one numbered cell
      - at least one potential visible X exists given the rule
    """
    if not grid or not grid[0]:
        return False
    n_cols0 = len(grid[0])
    for row in grid:
        if len(row) != n_cols0:
            return False
    dirs: List[str] = list(rule.get('dirs', []))
    weights: Dict[str, int] = dict(rule.get('weights', {}))
    if len(dirs) == 0:
        return False
    for d in dirs:
        w = weights.get(d, None)
        if w is None or not isinstance(w, int) or w <= 0:
            return False
    eb = rule.get('edge_bonus_per', 0)
    if not isinstance(eb, int) or eb < 0:
        return False
    if bool(rule.get('apply_bias', False)):
        bi = rule.get('bias_inc', 0)
        if not isinstance(bi, int) or bi < 0:
            return False
    if not _has_number(grid):
        return False
    if not _exists_visible_path(grid, rule):
        return False
    return True

def verify_unique_answer(grid: List[List[Cell]], rule: Dict) -> bool:
    """
    For deterministic metric computation, uniqueness of the numeric result
    follows from rule and grid being fixed. This function recomputes and
    performs simple invariants to ensure no ambiguity.
    """
    if not verify_instance(grid, rule):
        return False
    a1 = compute_metric(grid, rule)
    a2 = compute_metric([row[:] for row in grid], dict(rule))
    if not isinstance(a1, int) or not isinstance(a2, int):
        return False
    if a1 != a2:
        return False
    if a1 < 0:
        return False
    return True

def verify_depth(grid: List[List[Cell]], rule: Dict) -> bool:
    """
    Ensure puzzle has sufficient logical depth:
      - at least two numbered cells
      - at least three directions and contains both vertical(U/D) and horizontal(L/R)
      - visibility covers at least two different directions
      - if edge bonus is enabled, at least one counted X on the edge exists
      - if odd-even bias is enabled, both vertical and horizontal dirs exist so it can apply
    """
    if not verify_instance(grid, rule):
        return False
    if _count_numbers(grid) < 2:
        return False

    dirs: List[str] = list(rule.get('dirs', []))
    if len(dirs) < 3:
        return False
    vertical = {'U', 'D'}
    horizontal = {'L', 'R'}
    has_vert = any(d in vertical for d in dirs)
    has_hori = any(d in horizontal for d in dirs)
    if not (has_vert and has_hori):
        return False
    if bool(rule.get('apply_bias', False)) and not (has_vert and has_hori):
        return False

    # Direction deltas
    delta = {
        'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1),
        'UL': (-1, -1), 'UR': (-1, 1), 'DL': (1, -1), 'DR': (1, 1)
    }
    blockers = set(rule.get('blockers', ['#', '~']))
    numbers_block = bool(rule.get('numbers_block', False))
    max_step: Optional[int] = rule.get('max_step', None)

    n_rows = len(grid)
    n_cols = len(grid[0])

    # Check at least two dirs have visible X
    dirs_with_visibility = set()
    edge_bonus_per: int = int(rule.get('edge_bonus_per', 0))
    has_edge_count = False

    for r in range(n_rows):
        for c in range(n_cols):
            if isinstance(grid[r][c], int):
                for d in dirs:
                    dr, dc = delta[d]
                    moved = 0
                    rr = r + dr
                    cc = c + dc
                    while 0 <= rr < n_rows and 0 <= cc < n_cols:
                        val = grid[rr][cc]
                        if _is_blocker_token(val, blockers, numbers_block):
                            break
                        if val == 'X':
                            dirs_with_visibility.add(d)
                            if edge_bonus_per > 0 and (rr == 0 or rr == n_rows - 1 or cc == 0 or cc == n_cols - 1):
                                has_edge_count = True
                        moved += 1
                        if max_step is not None and moved >= max_step:
                            break
                        rr += dr
                        cc += dc
    if len(dirs_with_visibility) < 2:
        return False
    if edge_bonus_per > 0 and not has_edge_count:
        return False

    return True