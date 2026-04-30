# puzzle_22_0.py

import random
from typing import List, Tuple, Dict, Optional

# Direction utilities
DIRS = ['U', 'D', 'L', 'R', 'UL', 'UR', 'DL', 'DR']
AXIS_DIRS = ['U', 'D', 'L', 'R']
VEC = {
    'U': (-1, 0),
    'D': (1, 0),
    'L': (0, -1),
    'R': (0, 1),
    'UL': (-1, -1),
    'UR': (-1, 1),
    'DL': (1, -1),
    'DR': (1, 1),
}

def choose_path_style() -> str:
    """
    Randomly choose a path style to diversify puzzles.
    Styles:
      - 'axis': move only orthogonally, alternating row/col moves
      - 'diag': prefer diagonal moves when both deltas available
      - 'zigzag': force alternation of orientations to create many turns
      - 'mix': mix axis and diagonal moves
    """
    return random.choice(['axis', 'diag', 'zigzag', 'mix'])

def _sign(x: int) -> int:
    if x > 0:
        return 1
    if x < 0:
        return -1
    return 0

def _random_start_end(rows: int, cols: int) -> Tuple[Tuple[int, int], Tuple[int, int]]:
    """
    Choose distinct start and end cells with Manhattan distance >= 2 for non-trivial paths.
    """
    for _ in range(100):
        sr, sc = random.randrange(rows), random.randrange(cols)
        er, ec = random.randrange(rows), random.randrange(cols)
        if (sr, sc) != (er, ec) and abs(sr - er) + abs(sc - ec) >= 2:
            return (sr, sc), (er, ec)
    # Fallback if not found quickly
    return (0, 0), (rows - 1, cols - 1)

def choose_rule_bundle(rows: int, cols: int, path_style: str, turn_bias: int) -> Dict[str, object]:
    """
    Randomly choose a base rule configuration.
    Ensures at least one base rule (turn constraint or checkpoints), and non-trivial difficulty.
    allow_diagonal is randomized to increase variety.
    """
    # Randomize diagonal allowance for diversity (bias towards allowing to keep q9 meaningful often)
    allow_diagonal = random.random() < 0.7

    # Turn constraint mode
    turn_mode = random.choice(['none', 'max', 'exact'])
    base = max(1, (rows + cols) // 3 - 1)
    turn_limit = None
    exact_turns = None
    if turn_mode == 'max':
        turn_limit = random.randint(1, base + 2)
    elif turn_mode == 'exact':
        exact_turns = random.randint(1, base + 2)

    # Minimum difficulty constraints
    min_turns = random.randint(1, min(3, base + 1))
    min_steps = random.randint(4, max(5, min(rows * cols - 1, (rows + cols) + 2)))

    # Checkpoints: ensure at least 1 when feasible
    cp_max = max(0, min(3, (rows * cols) // 6))
    if cp_max > 0:
        checkpoint_count = random.randint(1, cp_max)
    else:
        checkpoint_count = 0
    if turn_mode == 'none' and checkpoint_count == 0 and cp_max > 0:
        checkpoint_count = 1

    return {
        'allow_diagonal': allow_diagonal,
        'turn_limit': turn_limit,
        'exact_turns': exact_turns,
        'checkpoint_count': checkpoint_count,
        'checkpoints': [],
        'min_turns': min_turns,
        'min_steps': min_steps,
    }

def _arrow_to_delta(a: str) -> Tuple[int, int]:
    return VEC[a]

def _delta_to_code(d_r: int, d_c: int) -> str:
    mapping = {
        (-1, 0): 'U',
        (1, 0): 'D',
        (0, -1): 'L',
        (0, 1): 'R',
        (-1, -1): 'UL',
        (-1, 1): 'UR',
        (1, -1): 'DL',
        (1, 1): 'DR',
    }
    return mapping[(d_r, d_c)]

def _build_path(rows: int, cols: int, start: Tuple[int, int], end: Tuple[int, int],
                path_style: str, turn_bias: int, allow_diagonal: bool) -> Optional[List[Tuple[int, int]]]:
    """
    Construct a simple, non-self-intersecting path from start to end according to style, bias, and diagonal allowance.
    Returns None if construction fails.
    """
    sr, sc = start
    er, ec = end
    r, c = sr, sc
    path = [(r, c)]
    visited = {(r, c)}
    last_orientation = None  # 'h', 'v', 'd'
    max_steps = rows * cols * 2

    def choose_step(r: int, c: int, last_or: Optional[str]) -> Tuple[int, int]:
        dr_need = _sign(er - r)
        dc_need = _sign(ec - c)

        # When diagonal moves not allowed, suppress diagonal outputs
        if not allow_diagonal:
            if path_style in ('diag', 'mix'):
                path_mode = 'axis'
            else:
                path_mode = path_style
        else:
            path_mode = path_style

        if path_mode == 'axis':
            cand = []
            if dr_need != 0:
                cand.append('v')
            if dc_need != 0:
                cand.append('h')
            if not cand:
                return (0, 0)
            if last_or in cand and len(cand) == 2:
                p_switch = 0.5 + 0.1 * turn_bias
                or_pick = ('h' if last_or == 'v' else 'v') if random.random() < p_switch else last_or
            else:
                or_pick = random.choice(cand)
            return (dr_need, 0) if or_pick == 'v' else (0, dc_need)

        elif path_mode == 'diag':
            if dr_need != 0 and dc_need != 0 and allow_diagonal:
                return (dr_need, dc_need)
            if dr_need != 0:
                return (dr_need, 0)
            if dc_need != 0:
                return (0, dc_need)
            return (0, 0)

        elif path_mode == 'zigzag':
            if last_or is None:
                if dr_need != 0 and dc_need != 0 and allow_diagonal:
                    start_or = random.choice(['h', 'v'])
                    return (dr_need, 0) if start_or == 'v' else (0, dc_need)
                if dr_need != 0:
                    return (dr_need, 0)
                if dc_need != 0:
                    return (0, dc_need)
                return (0, 0)
            target_or = 'h' if last_or == 'v' else 'v'
            if target_or == 'v' and dr_need != 0:
                return (dr_need, 0)
            if target_or == 'h' and dc_need != 0:
                return (0, dc_need)
            if dr_need != 0:
                return (dr_need, 0)
            if dc_need != 0:
                return (0, dc_need)
            return (0, 0)

        else:  # 'mix'
            modes = []
            if dr_need != 0 and dc_need != 0 and allow_diagonal:
                modes.append('d')
            if dr_need != 0:
                modes.append('v')
            if dc_need != 0:
                modes.append('h')
            if not modes:
                return (0, 0)
            pick = random.choice(modes)
            if pick == 'd':
                return (dr_need, dc_need)
            if pick == 'v':
                return (dr_need, 0)
            return (0, dc_need)

    r, c = start
    steps = 0
    visited = {(r, c)}
    while (r, c) != end and steps < max_steps:
        dr, dc = choose_step(r, c, last_orientation)
        if dr == 0 and dc == 0:
            break
        nr, nc = r + dr, c + dc
        if not (0 <= nr < rows and 0 <= nc < cols):
            if dr != 0 and dc != 0:
                alt = (dr, 0) if 0 <= r + dr < rows else (0, dc)
                nr, nc = r + alt[0], c + alt[1]
                if not (0 <= nr < rows and 0 <= nc < cols):
                    break
                dr, dc = alt
            else:
                break
        if (nr, nc) in visited:
            if dr != 0 and dc != 0:
                alt = (dr, 0)
                if (r + alt[0], c + alt[1]) not in visited and 0 <= r + alt[0] < rows and 0 <= c + alt[1] < cols:
                    nr, nc = r + alt[0], c + alt[1]
                    dc = 0
                else:
                    alt2 = (0, dc)
                    if (r + alt2[0], c + alt2[1]) not in visited and 0 <= r + alt2[0] < rows and 0 <= c + alt2[1] < cols:
                        nr, nc = r + alt2[0], c + alt2[1]
                        dr = 0
                    else:
                        break
            else:
                if dr == 0:
                    dr_need = _sign(er - r)
                    if dr_need != 0 and (r + dr_need, c) not in visited and 0 <= r + dr_need < rows:
                        nr, nc = r + dr_need, c
                        dr, dc = dr_need, 0
                    else:
                        break
                else:
                    dc_need = _sign(ec - c)
                    if dc_need != 0 and (r, c + dc_need) not in visited and 0 <= c + dc_need < cols:
                        nr, nc = r, c + dc_need
                        dr, dc = 0, dc_need
                    else:
                        break
        path.append((nr, nc))
        visited.add((nr, nc))
        if dr != 0 and dc != 0:
            last_orientation = 'd'
        elif dr != 0:
            last_orientation = 'v'
        else:
            last_orientation = 'h'
        r, c = nr, nc
        steps += 1

    if (r, c) != end:
        return None
    return path

def compute_inflection_points_str(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> str:
    """
    Mark cells where the current move direction differs from the previous move direction.
    Labels are 1,2,3,... in the order the turns are encountered.
    Non-turn cells are 0. Output like [[row1,row2,...]] with rows space-separated.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    labels = [[0 for _ in range(cols)] for _ in range(rows)]
    visited = set()
    r, c = start
    prev_dir = None
    order = 1
    max_steps = rows * cols * 4 if rows and cols else 100
    steps = 0
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited:
            break
        visited.add(state)
        if prev_dir is not None and (dr, dc) != prev_dir:
            labels[r][c] = order
            order += 1
        prev_dir = (dr, dc)
        r, c = r + dr, c + dc
        steps += 1
    row_strs = []
    for rr in range(rows):
        row_strs.append(' '.join(str(labels[rr][cc]) for cc in range(cols)))
    return '[[' + ','.join(row_strs) + ']]'

def compute_turn_count(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> int:
    """
    Count inflection points by comparing consecutive directions.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    prev_dir = None
    count = 0
    visited = set()
    max_steps = rows * cols * 4 if rows and cols else 100
    steps = 0
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited:
            break
        visited.add(state)
        if prev_dir is not None and (dr, dc) != prev_dir:
            count += 1
        prev_dir = (dr, dc)
        r, c = r + dr, c + dc
        steps += 1
    return count

def compute_step_count(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> int:
    """
    Count steps from start until reaching end.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    visited = set()
    steps = 0
    max_steps = rows * cols * 4 if rows and cols else 100
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited:
            break
        visited.add(state)
        r, c = r + dr, c + dc
        steps += 1
    return steps

def path_directions_str(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int], sep: str = '-') -> str:
    """
    Return the sequence of arrow codes encountered along the path from S to ○,
    wrapped in square brackets with given separator. The goal cell ○ has no code and is not included.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    codes: List[str] = []
    visited = set()
    max_steps = rows * cols * 4 if rows and cols else 100
    steps = 0
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited:
            break
        visited.add(state)
        codes.append(code)
        r, c = r + dr, c + dc
        steps += 1
    return '[' + sep.join(codes) + ']'

def compute_orientation_counts(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> Tuple[int, int, int]:
    """
    Count number of horizontal (L,R), vertical (U,D), and diagonal (UL,UR,DL,DR) steps along the path.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    h = v = d = 0
    visited = set()
    max_steps = rows * cols * 4 if rows and cols else 100
    steps = 0
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited:
            break
        visited.add(state)
        if code in ('L', 'R'):
            h += 1
        elif code in ('U', 'D'):
            v += 1
        else:
            d += 1
        r, c = r + dr, c + dc
        steps += 1
    return h, v, d

def orientation_counts_str(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> str:
    """
    Return orientation counts in a dict-like string without quotes: {H:x,V:y,D:z}
    """
    h, v, d = compute_orientation_counts(grid, start, end)
    return '{H:' + str(h) + ',V:' + str(v) + ',D:' + str(d) + '}'

def compute_checkpoint_steps_str(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int],
                                 checkpoints: List[Tuple[int, int]]) -> str:
    """
    Return the step indices at which checkpoints are visited, in path order, as a bracket string: [i1-i2-...].
    If no checkpoints, return [].
    Step index starts at 1 for the first move from S.
    Recording rule: when executing the k-th move starting from a cell, if that cell is a checkpoint, record k.
    """
    if not checkpoints:
        return '[]'
    cp_set = set(checkpoints)
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    visited_states = set()
    indices: List[int] = []
    step = 0
    max_steps = rows * cols * 4 if rows and cols else 100
    while step < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited_states:
            break
        visited_states.add(state)
        step += 1
        if (r, c) in cp_set:
            indices.append(step)
        r, c = r + dr, c + dc
    return '[' + ('-'.join(str(x) for x in indices)) + ']'

def _max_turn_gap(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> int:
    """
    Compute the maximum distance (in steps) between consecutive turns along the path.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    prev_dir = None
    visited = set()
    max_gap = 0
    current_gap = 0
    max_steps = rows * cols * 4 if rows and cols else 100
    steps = 0
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            max_gap = max(max_gap, current_gap)
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited:
            break
        visited.add(state)
        if prev_dir is not None and (dr, dc) != prev_dir:
            max_gap = max(max_gap, current_gap)
            current_gap = 0
        else:
            current_gap += 1
        prev_dir = (dr, dc)
        r, c = r + dr, c + dc
        steps += 1
    return max_gap

def _has_consecutive_same_diagonal(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> bool:
    """
    Check if there exist two identical diagonal codes consecutively along the path.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    prev_code = None
    visited = set()
    max_steps = rows * cols * 4 if rows and cols else 100
    steps = 0
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited:
            break
        visited.add(state)
        if prev_code is not None and code == prev_code and code in ('UL', 'UR', 'DL', 'DR'):
            return True
        prev_code = code
        r, c = r + dr, c + dc
        steps += 1
    return False

def generate_maze_config(rows: int, cols: int, path_style: str, turn_bias: int,
                         rule_plan: Dict[str, object]) -> Dict[str, object]:
    """
    Generate a maze with a guaranteed deterministic path from start to end that satisfies rule_plan.
    Modified to:
      - randomize diagonal usage per rule_plan
      - ensure checkpoints are actually placeable when required
    """
    allow_diagonal = bool(rule_plan.get('allow_diagonal', True))
    exact_turns = rule_plan.get('exact_turns')
    turn_limit = rule_plan.get('turn_limit')
    checkpoint_count = int(rule_plan.get('checkpoint_count', 0))
    min_turns = rule_plan.get('min_turns', 1)
    min_steps = rule_plan.get('min_steps', 4)

    for _ in range(300):
        start, end = _random_start_end(rows, cols)
        path = _build_path(rows, cols, start, end, path_style, turn_bias, allow_diagonal)
        if path is None or len(path) < 2:
            continue
        # Provisional grid to compute turns and extras
        grid_tmp: List[List[str]] = [[random.choice(AXIS_DIRS if not allow_diagonal else DIRS) for _ in range(cols)]
                                     for _ in range(rows)]
        for i in range(len(path) - 1):
            r0, c0 = path[i]
            r1, c1 = path[i + 1]
            code = _delta_to_code(r1 - r0, c1 - c0)
            grid_tmp[r0][c0] = code
        turns = compute_turn_count(grid_tmp, start, end)
        steps_total = compute_step_count(grid_tmp, start, end)
        if exact_turns is not None and turns != exact_turns:
            continue
        if turn_limit is not None and turns > turn_limit:
            continue
        if turns < int(min_turns):
            continue
        if steps_total < int(min_steps):
            continue

        # Place checkpoints along path excluding start and end
        checkpoints: List[Tuple[int, int]] = []
        inner_len = max(0, len(path) - 2)
        if checkpoint_count > 0 and inner_len == 0:
            # cannot place checkpoints, try again
            continue
        if checkpoint_count > 0 and inner_len > 0:
            k = min(checkpoint_count, inner_len)
            for t in range(1, k + 1):
                idx = 1 + (t * inner_len) // (k + 1)
                cell = path[idx]
                if cell != start and cell != end and cell not in checkpoints:
                    checkpoints.append(cell)

        # Build final grid (codes, not unicode)
        grid: List[List[str]] = [[random.choice(AXIS_DIRS if not allow_diagonal else DIRS) for _ in range(cols)]
                                 for _ in range(rows)]
        for i in range(len(path) - 1):
            r0, c0 = path[i]
            r1, c1 = path[i + 1]
            code = _delta_to_code(r1 - r0, c1 - c0)
            grid[r0][c0] = code

        # Compute extras from the path so they are true and informative
        h, v, d = compute_orientation_counts(grid, start, end)
        steps_total = compute_step_count(grid, start, end)
        max_gap = _max_turn_gap(grid, start, end)
        has_same_diag = _has_consecutive_same_diagonal(grid, start, end)

        extras: Dict[str, object] = {}
        candidates: List[Tuple[str, object, bool]] = [
            ('require_even_steps', True, steps_total % 2 == 0),
            ('require_h_more_than_v', True, h > v),
            # only meaningful when diagonals are allowed
            ('forbid_same_diagonal_consecutive', True, allow_diagonal and not has_same_diag),
        ]
        feasible_bounds = [b for b in [2, 3, 4] if max_gap <= b]
        if feasible_bounds:
            candidates.append(('turn_gap_max', random.choice(feasible_bounds), True))
        if len(checkpoints) > 0:
            candidates.append(('checkpoint_order', 'lr', True))
        first_code = grid[start[0]][start[1]]
        first_or = 'h' if first_code in ('L', 'R') else ('v' if first_code in ('U', 'D') else 'd')
        if first_or in ('h', 'v'):
            candidates.append(('first_move_orientation', first_or, True))

        valid_extras = [(k, v) for (k, v, ok) in candidates if ok]
        random.shuffle(valid_extras)
        pick_n = min(len(valid_extras), random.randint(2, 4))
        for i in range(pick_n):
            k, v = valid_extras[i]
            extras[k] = v

        rule_config = {
            'allow_diagonal': allow_diagonal,
            'exact_turns': exact_turns,
            'turn_limit': turn_limit,
            'checkpoint_count': checkpoint_count,
            'checkpoints': checkpoints,
            'min_turns': min_turns,
            'min_steps': min_steps,
            'extra': extras
        }

        if validate_unique_path(grid, start, end, rule_config):
            return {'grid': grid, 'start': start, 'end': end, 'rule_config': rule_config}

    # Fallback: axis-only simple path (rarely used, but keep consistent)
    start = (0, 0)
    end = (rows - 1, cols - 1)
    path = [(0, 0)]
    r, c = 0, 0
    while (r, c) != end:
        moves = []
        if r < end[0]:
            moves.append((1, 0))
        if c < end[1]:
            moves.append((0, 1))
        if r < end[0] and c < end[1]:
            moves.append((1, 1))
        dr, dc = random.choice(moves)
        if dr != 0 and dc != 0:
            dr, dc = (dr, 0)
        r, c = r + dr, c + dc
        path.append((r, c))
    grid: List[List[str]] = [[random.choice(AXIS_DIRS) for _ in range(cols)] for _ in range(rows)]
    for i in range(len(path) - 1):
        r0, c0 = path[i]
        r1, c1 = path[i + 1]
        code = _delta_to_code(r1 - r0, c1 - c0)
        grid[r0][c0] = code
    rule_config = {
        'allow_diagonal': False,
        'exact_turns': None,
        'turn_limit': None,
        'checkpoint_count': 0,
        'checkpoints': [],
        'min_turns': 1,
        'min_steps': 4,
        'extra': {}
    }
    return {'grid': grid, 'start': start, 'end': end, 'rule_config': rule_config}

def format_rules_text(rule_config: Dict[str, object]) -> str:
    """
    Human-readable rules text shown in the puzzle, including extras.
    """
    lines = []
    # Core movement rule emphasized for clarity
    lines.append('行进规则为每一步必须沿当前格子的箭头指示移动到下一格，不得偏离')
    allow_diag = bool(rule_config.get('allow_diagonal'))
    if allow_diag:
        lines.append('路径可以使用八个方向的箭头编码')
    else:
        lines.append('路径只能使用上下左右四个方向的箭头编码，不得使用对角方向')
    if rule_config.get('min_steps') is not None:
        lines.append(f"从S到○的总步数至少为 {int(rule_config['min_steps'])}")
    if rule_config.get('min_turns') is not None:
        lines.append(f"路径拐点数至少为 {int(rule_config['min_turns'])}")
    if rule_config.get('exact_turns') is not None:
        lines.append(f"路径拐点数必须等于 {int(rule_config['exact_turns'])}")
    elif rule_config.get('turn_limit') is not None:
        lines.append(f"路径拐点数不得超过 {int(rule_config['turn_limit'])}")
    if rule_config.get('checkpoint_count', 0) > 0:
        lines.append('路径必须经过所有带星标的格子，星标以★表示')
    extras = rule_config.get('extra') or {}
    if extras.get('require_even_steps'):
        lines.append('从S到○的总步数必须为偶数')
    if extras.get('require_h_more_than_v'):
        lines.append('水平步数严格多于垂直步数')
    if allow_diag and extras.get('forbid_same_diagonal_consecutive'):
        lines.append('不得出现两个完全相同的对角箭头连续使用')
    if 'turn_gap_max' in extras:
        lines.append(f"任意相邻拐点之间的步数不超过 {int(extras['turn_gap_max'])}")
    if extras.get('checkpoint_order') == 'lr':
        lines.append('必须按从左到右的列顺序经过所有星标格子')
    if extras.get('first_move_orientation') == 'h':
        lines.append('第一步为水平方向')
    elif extras.get('first_move_orientation') == 'v':
        lines.append('第一步为垂直方向')
    return '\n'.join(lines)

def format_grid_text(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int],
                     checkpoints: List[Tuple[int, int]]) -> str:
    """
    Render the grid with codes; S:code for start, ○ for goal; overlay ★ on checkpoint cells with code like ★R.
    Cells separated by two spaces; rows separated by newline.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    cp_set = set(checkpoints or [])
    lines = []
    for r in range(rows):
        row_items = []
        for c in range(cols):
            if (r, c) == start:
                code = grid[r][c]
                row_items.append('S:' + code)
            elif (r, c) == end:
                row_items.append('○')
            else:
                code = grid[r][c]
                if (r, c) in cp_set:
                    row_items.append('★' + code)
                else:
                    row_items.append(code)
        lines.append('  '.join(row_items))
    return '\n'.join(lines)

def validate_unique_path(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int],
                         rule_config: Dict[str, object]) -> bool:
    """
    Verify that following arrows from S deterministically reaches ○ without loops and satisfies rules.
    """
    allow_diagonal = bool(rule_config.get('allow_diagonal', True))
    exact_turns = rule_config.get('exact_turns')
    turn_limit = rule_config.get('turn_limit')
    min_turns = rule_config.get('min_turns')
    min_steps = rule_config.get('min_steps')
    checkpoints: List[Tuple[int, int]] = rule_config.get('checkpoints', [])
    cp_set = set(checkpoints)
    extras = rule_config.get('extra') or {}

    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    visited_states = set()
    visited_cells = []
    prev_dir = None
    turns = 0
    steps = 0
    max_steps = rows * cols * 4 if rows and cols else 100

    first_code_seen = None
    last_code = None
    has_same_diag = False
    turn_gaps: List[int] = []
    current_gap = 0

    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            return False
        if (r, c) == end:
            if min_turns is not None and turns < int(min_turns):
                return False
            if exact_turns is not None and turns != int(exact_turns):
                return False
            if turn_limit is not None and turns > int(turn_limit):
                return False
            if not cp_set.issubset(set(visited_cells)):
                return False
            steps_total = steps
            if min_steps is not None and steps_total < int(min_steps):
                return False
            if extras.get('require_even_steps') and steps_total % 2 != 0:
                return False
            h, v, d = compute_orientation_counts(grid, start, end)
            if extras.get('require_h_more_than_v') and not (h > v):
                return False
            # only meaningful to check if diagonals allowed
            if allow_diagonal and extras.get('forbid_same_diagonal_consecutive') and has_same_diag:
                return False
            if 'turn_gap_max' in extras:
                turn_gaps.append(current_gap)
                if max(turn_gaps) > int(extras['turn_gap_max']):
                    return False
            if extras.get('checkpoint_order') == 'lr' and len(checkpoints) > 0:
                cp_cols = [col for (row, col) in visited_cells if (row, col) in cp_set]
                for i in range(1, len(cp_cols)):
                    if cp_cols[i] < cp_cols[i-1]:
                        return False
            if extras.get('first_move_orientation') == 'h':
                if first_code_seen not in ('L', 'R'):
                    return False
            elif extras.get('first_move_orientation') == 'v':
                if first_code_seen not in ('U', 'D'):
                    return False
            return True

        code = grid[r][c]
        if not allow_diagonal and code in ('UL', 'UR', 'DL', 'DR'):
            return False
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited_states:
            return False
        visited_states.add(state)
        visited_cells.append((r, c))
        if first_code_seen is None:
            first_code_seen = code
        if allow_diagonal and last_code is not None and code == last_code and code in ('UL', 'UR', 'DL', 'DR'):
            has_same_diag = True
        last_code = code
        if prev_dir is not None and (dr, dc) != prev_dir:
            turns += 1
            turn_gaps.append(current_gap)
            current_gap = 0
        else:
            current_gap += 1
        prev_dir = (dr, dc)
        r, c = r + dr, c + dc
        steps += 1
    return False

def first_move_code(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> str:
    """
    Return the first move code taken from S. If S==end (degenerate), return empty string.
    """
    if start == end:
        return ''
    r, c = start
    code = grid[r][c]
    return code

def max_turn_gap_value(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> int:
    """
    Expose the maximum steps between adjacent turns along the path. If no turn, this equals total steps.
    """
    return _max_turn_gap(grid, start, end)

def has_same_diagonal_str(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> str:
    """
    Return 'true' if two identical diagonal arrows occur consecutively along the path, else 'false'.
    Note: if diagonals are not allowed by rule, this will naturally be 'false'.
    """
    return 'true' if _has_consecutive_same_diagonal(grid, start, end) else 'false'

def compute_first_turn_coord_str(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int]) -> str:
    """
    Return the coordinate [r,c] (1-based) of the first turn encountered along the path.
    A turn occurs when the current move direction differs from the previous move direction.
    If no turn exists along the path, return [].
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    prev_dir = None
    visited = set()
    max_steps = rows * cols * 4 if rows and cols else 100
    steps = 0
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited:
            break
        visited.add(state)
        if prev_dir is not None and (dr, dc) != prev_dir:
            # 1-based indexing for output
            return '[' + str(r + 1) + ',' + str(c + 1) + ']'
        prev_dir = (dr, dc)
        r, c = r + dr, c + dc
        steps += 1
    return '[]'

def checkpoint_cols_str(grid: List[List[str]], start: Tuple[int, int], end: Tuple[int, int],
                        checkpoints: List[Tuple[int, int]]) -> str:
    """
    Output the 1-based column indices of checkpoints in the order they are encountered along the path.
    Return [] if no checkpoints exist.
    """
    if not checkpoints:
        return '[]'
    cp_set = set(checkpoints)
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = start
    visited_states = set()
    cols_out: List[int] = []
    max_steps = rows * cols * 4 if rows and cols else 100
    steps = 0
    while steps < max_steps:
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c) == end:
            break
        code = grid[r][c]
        dr, dc = _arrow_to_delta(code)
        state = (r, c, code)
        if state in visited_states:
            break
        visited_states.add(state)
        if (r, c) in cp_set:
            cols_out.append(c + 1)  # 1-based column
        r, c = r + dr, c + dc
        steps += 1
    return '[' + ('-'.join(str(x) for x in cols_out)) + ']'