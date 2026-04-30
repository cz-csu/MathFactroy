# puzzle_22_6.py
# Generalized dungeon key-lock arrow maze with turn-gates and parity-gates, plus uniqueness verification
from typing import List, Tuple, Dict, Any, Deque, Optional, Set
from collections import deque
import random
import time

# Direction deltas and glyphs
ARROW_DELTAS = {
    'U': (-1, 0),
    'D': (1, 0),
    'L': (0, -1),
    'R': (0, 1),
    'UR': (-1, 1),
    'UL': (-1, -1),
    'DR': (1, 1),
    'DL': (1, -1),
}

ARROW_TO_CHAR = {
    'U': '↑',
    'D': '↓',
    'L': '←',
    'R': '→',
    'UR': '↗',
    'UL': '↖',
    'DR': '↘',
    'DL': '↙',
}

def randint_incl(a: int, b: int) -> int:
    """Inclusive randint(a, b)."""
    return random.randint(a, b)

def dir_set_text(allow_diagonals: bool) -> str:
    """Return Chinese text describing the arrow direction set."""
    if allow_diagonals:
        return '上下左右以及四个对角方向共八个方向'
    else:
        return '上下左右四个方向'

def arrow_legend(allow_diagonals: bool) -> str:
    """Return a legend line describing glyphs for directions."""
    if allow_diagonals:
        return '箭头字符说明：上为↑，下为↓，左为←，右为→，右上为↗，左上为↖，右下为↘，左下为↙'
    else:
        return '箭头字符说明：上为↑，下为↓，左为←，右为→'

def _dir_code_from_step(dr: int, dc: int) -> str:
    if dr == -1 and dc == 0:
        return 'U'
    if dr == 1 and dc == 0:
        return 'D'
    if dr == 0 and dc == -1:
        return 'L'
    if dr == 0 and dc == 1:
        return 'R'
    if dr == -1 and dc == 1:
        return 'UR'
    if dr == -1 and dc == -1:
        return 'UL'
    if dr == 1 and dc == 1:
        return 'DR'
    if dr == 1 and dc == -1:
        return 'DL'
    raise ValueError("Invalid step delta")

def _neighbors(r: int, c: int, rows: int, cols: int, diag: bool) -> List[Tuple[int, int]]:
    res: List[Tuple[int, int]] = []
    base = [(-1,0),(1,0),(0,-1),(0,1)]
    diag_dirs = [(-1,1),(-1,-1),(1,1),(1,-1)]
    dirs = base + (diag_dirs if diag else [])
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            res.append((nr, nc))
    random.shuffle(res)
    return res

def _build_random_spanning_tree(rows: int, cols: int, diag: bool) -> Dict[Tuple[int,int], List[Tuple[int,int]]]:
    """Return adjacency of a random spanning tree over the grid graph."""
    total = rows * cols
    start = (random.randrange(rows), random.randrange(cols))
    visited = set([start])
    stack = [start]
    adj: Dict[Tuple[int,int], List[Tuple[int,int]]] = {}
    for r in range(rows):
        for c in range(cols):
            adj[(r,c)] = []
    while len(visited) < total:
        if not stack:
            unvisited = [(r, c) for r in range(rows) for c in range(cols) if (r,c) not in visited]
            if not unvisited:
                break
            start = random.choice(unvisited)
            visited.add(start)
            stack.append(start)
        cur = stack[-1]
        nbrs = [p for p in _neighbors(cur[0], cur[1], rows, cols, diag) if p not in visited]
        if not nbrs:
            stack.pop()
            continue
        nxt = random.choice(nbrs)
        adj[cur].append(nxt)
        adj[nxt].append(cur)
        visited.add(nxt)
        stack.append(nxt)
    return adj

def _tree_path(adj: Dict[Tuple[int,int], List[Tuple[int,int]]],
               s: Tuple[int,int],
               e: Tuple[int,int]) -> List[Tuple[int,int]]:
    """Unique simple path in a tree from s to e (BFS)."""
    from collections import deque
    q: Deque[Tuple[int,int]] = deque([s])
    prev: Dict[Tuple[int,int], Optional[Tuple[int,int]]] = {s: None}
    while q:
        u = q.popleft()
        if u == e:
            break
        for v in adj[u]:
            if v not in prev:
                prev[v] = u
                q.append(v)
    if e not in prev:
        return []
    path: List[Tuple[int,int]] = []
    cur: Optional[Tuple[int,int]] = e
    while cur is not None:
        path.append(cur)
        cur = prev[cur]  # type: ignore
    path.reverse()
    return path

def _format_turn_matrix(turn_grid: List[List[int]]) -> str:
    return "\n".join(" ".join(str(x) for x in row) for row in turn_grid)

def format_grid_text(lines: List[str]) -> str:
    """Join grid lines into a single string with line breaks."""
    return "\n".join(lines)

def pretty_grid(dir_grid: List[List[str]], special_grid: List[List[str]]) -> List[str]:
    """Produce text lines describing each row, with each cell as mark+arrow, e.g., K1→ or S→。"""
    rows = len(dir_grid)
    cols = len(dir_grid[0]) if rows > 0 else 0
    out_lines: List[str] = []
    for r in range(rows):
        tokens: List[str] = []
        for c in range(cols):
            arrow = ARROW_TO_CHAR[dir_grid[r][c]]
            mark = special_grid[r][c]
            if mark == '':
                tokens.append(arrow)
            else:
                tokens.append(f"{mark}{arrow}")
        out_lines.append(f"第{r+1}行: " + " ".join(tokens))
    return out_lines

def _find_unique(special_grid: List[List[str]], mark: str) -> Tuple[int, int]:
    pos = None
    for r in range(len(special_grid)):
        for c in range(len(special_grid[0])):
            if special_grid[r][c] == mark:
                if pos is not None:
                    raise ValueError(f"Multiple cells marked {mark}")
                pos = (r, c)
    if pos is None:
        raise ValueError(f"Missing cell marked {mark}")
    return pos

def _collect_marks(special_grid: List[List[str]]) -> Dict[str, List[Tuple[int,int]]]:
    """Collect positions for marks like Kx, Lx, ALx, Gk, P, O, S, E."""
    rows = len(special_grid)
    cols = len(special_grid[0]) if rows > 0 else 0
    marks: Dict[str, List[Tuple[int,int]]] = {}
    for r in range(rows):
        for c in range(cols):
            m = special_grid[r][c]
            if m == '':
                continue
            marks.setdefault(m, []).append((r, c))
    return marks

def _parse_rule_mode_and_ids(marks: Dict[str, List[Tuple[int,int]]]) -> Tuple[str, List[int], List[int], List[int], bool, bool]:
    """
    Return (mode, key_ids, lock_ids, gate_ks, has_parity_P, has_parity_O).
    mode: 'paired' or 'all_keys_before_any_lock'
    For 'paired': locks are 'L1', 'L2', ...
    For 'all': locks are 'AL1', 'AL2', ...
    Gate Gk: integer k extracted from 'Gk'.
    Parity gates: 'P' (even), 'O' (odd).
    """
    key_ids: List[int] = []
    lock_ids: List[int] = []
    gate_ks: Set[int] = set()
    has_P = False
    has_O = False
    mode = 'paired'
    for m in marks.keys():
        if m.startswith('K'):
            try:
                key_ids.append(int(m[1:]))
            except Exception:
                pass
        elif m.startswith('AL'):
            mode = 'all_keys_before_any_lock'
            try:
                lock_ids.append(int(m[2:]))
            except Exception:
                pass
        elif m.startswith('L'):
            if mode != 'all_keys_before_any_lock':
                mode = 'paired'
            try:
                lock_ids.append(int(m[1:]))
            except Exception:
                pass
        elif m.startswith('G'):
            try:
                gate_ks.add(int(m[1:]))
            except Exception:
                pass
        elif m == 'P':
            has_P = True
        elif m == 'O':
            has_O = True
    key_ids = sorted(set(key_ids))
    lock_ids = sorted(set(lock_ids))
    gate_ks_list = sorted(gate_ks)
    return mode, key_ids, lock_ids, gate_ks_list, has_P, has_O

def solve_path_raw(dir_grid: List[List[str]], special_grid: List[List[str]]) -> Dict[str, Any]:
    """
    Follow arrows from S to E obeying rule modes and gates:
    - Paired mode: Each Lx requires picking up Kx first; all locks must be passed before E.
    - All-keys-before-any-lock mode: Collect all keys Kx before entering any ALx; all locks must be passed before E.
    - Turn-gate Gk: You may enter a cell marked Gk only if the number of turns that have ALREADY occurred before entering that cell is >= k.
    - Parity-gate P/O: You may enter P only if turn_count_so_far is even; enter O only if turn_count_so_far is odd.
    - Stop condition: As soon as you reach E and all required locks have been passed, the traversal stops (E's arrow is not followed).
    Returns turn grid and path details. Raises ValueError if unsolvable.
    """
    rows = len(dir_grid)
    cols = len(dir_grid[0]) if rows > 0 else 0

    for r in range(rows):
        for c in range(cols):
            code = dir_grid[r][c]
            if code not in ARROW_DELTAS:
                raise ValueError(f"Invalid direction code at ({r},{c}): {code}")

    s_pos = _find_unique(special_grid, 'S')
    e_pos = _find_unique(special_grid, 'E')

    marks = _collect_marks(special_grid)
    mode, key_ids, lock_ids, gate_ks, has_P, has_O = _parse_rule_mode_and_ids(marks)
    if len(key_ids) == 0 or len(lock_ids) == 0:
        raise ValueError("Missing keys or locks; unsolvable.")

    def cell_mark(r: int, c: int) -> str:
        return special_grid[r][c]

    # State
    r, c = s_pos
    keys_state: Dict[int, bool] = {kid: False for kid in key_ids}
    locks_state: Dict[int, bool] = {lid: False for lid in lock_ids}
    path: List[Tuple[int, int]] = [(r, c)]
    turn_positions: List[Tuple[int, int]] = []
    turn_count_so_far = 0
    prev_dir: Optional[Tuple[int,int]] = None

    # Record gate and parity entries at the moment of entering them (before counting the current step's turn)
    gate_entries: List[Tuple[int, int, Tuple[int,int], int]] = []     # (k_gate, turns_before_enter, (r,c), step_index)
    parity_entries: List[Tuple[str, int, Tuple[int,int], int]] = []   # ('P'/'O', turns_before_enter, (r,c), step_index)

    visited_states = set()
    max_steps = rows * cols * 16
    steps = 0
    while steps < max_steps:
        steps += 1
        # Check end condition: at E and all locks passed
        if (r, c) == e_pos and all(locks_state.values()):
            break

        # Build a hashable state key
        keys_tuple = tuple(keys_state[k] for k in sorted(keys_state.keys()))
        locks_tuple = tuple(locks_state[l] for l in sorted(locks_state.keys()))
        state = (r, c, mode, keys_tuple, locks_tuple, turn_count_so_far, prev_dir)
        if state in visited_states:
            raise ValueError("Loop detected; puzzle unsolvable under the given rules.")
        visited_states.add(state)

        # Move according to current arrow
        code = dir_grid[r][c]
        dr, dc = ARROW_DELTAS[code]
        nr, nc = r + dr, c + dc
        if not (0 <= nr < rows and 0 <= nc < cols):
            raise ValueError("Moved out of bounds; puzzle unsolvable under the given rules.")

        next_mark = cell_mark(nr, nc)

        # Enforce rule gates BEFORE entering next cell; also record gate/parity entries with turns_so_far
        # Locks
        if next_mark.startswith('AL'):  # all-keys-before-any-lock
            if not all(keys_state.values()):
                raise ValueError("Attempted to enter a lock before collecting all keys; unsolvable.")
        elif next_mark.startswith('L'):  # paired lock Lx
            try:
                lid = int(next_mark[1:])
            except Exception:
                raise ValueError("Invalid lock mark")
            if not keys_state.get(lid, False):
                raise ValueError("Attempted to enter Lx without its key; unsolvable.")

        # Gk turn-gate
        if next_mark.startswith('G'):
            try:
                k_gate = int(next_mark[1:])
            except Exception:
                raise ValueError("Invalid Gk mark")
            if turn_count_so_far < k_gate:
                raise ValueError("Attempted to enter Gk without enough turns; unsolvable.")
            # Record gate entry with turns BEFORE entering
            gate_entries.append((k_gate, turn_count_so_far, (nr, nc), len(path)))

        # Parity gates P/O on turn_count_so_far
        if next_mark == 'P':
            if (turn_count_so_far % 2) != 0:
                raise ValueError("Attempted to enter P with odd turns; unsolvable.")
            parity_entries.append(('P', turn_count_so_far, (nr, nc), len(path)))
        if next_mark == 'O':
            if (turn_count_so_far % 2) != 1:
                raise ValueError("Attempted to enter O with even turns; unsolvable.")
            parity_entries.append(('O', turn_count_so_far, (nr, nc), len(path)))

        # Enter next cell
        r, c = nr, nc

        # Update turns (compare with prev_dir after moving)
        cur_dir = (dr, dc)
        if prev_dir is not None and cur_dir != prev_dir:
            turn_count_so_far += 1
            turn_positions.append((r, c))
        prev_dir = cur_dir

        # Update keys/locks state
        if next_mark.startswith('K'):
            try:
                kid = int(next_mark[1:])
                keys_state[kid] = True
            except Exception:
                pass
        elif next_mark.startswith('L'):
            try:
                lid = int(next_mark[1:])
                locks_state[lid] = True
            except Exception:
                pass
        elif next_mark.startswith('AL'):
            try:
                lid = int(next_mark[2:])
                locks_state[lid] = True
            except Exception:
                pass

        path.append((r, c))

        if (r, c) == e_pos and all(locks_state.values()):
            break

    if not ((r, c) == e_pos and all(locks_state.values())):
        raise ValueError("Did not reach E with required lock passes; unsolvable.")

    # Build turn grid
    rows_n = len(dir_grid)
    cols_n = len(dir_grid[0]) if rows_n > 0 else 0
    turn_grid = [[0 for _ in range(cols_n)] for __ in range(rows_n)]
    for idx, (tr, tc) in enumerate(turn_positions, start=1):
        turn_grid[tr][tc] = idx

    return {
        'turn_grid': turn_grid,
        'path': path,
        'turn_positions': turn_positions,
        'turn_count': len(turn_positions),
        'gate_entries': gate_entries,       # list of (k_gate, turns_before, (r,c), step_index)
        'parity_entries': parity_entries,   # list of ('P'/'O', turns_before, (r,c), step_index)
    }

def count_turns(dir_grid: List[List[str]], special_grid: List[List[str]]) -> int:
    res = solve_path_raw(dir_grid, special_grid)
    return res['turn_count']

def solve_and_format(dir_grid: List[List[str]], special_grid: List[List[str]]) -> str:
    """Solve and return the formatted matrix string of turn indices."""
    res = solve_path_raw(dir_grid, special_grid)
    return _format_turn_matrix(res['turn_grid'])

def suggest_turn_bounds(rows: int, cols: int, allow_diagonals: bool) -> List[int]:
    """
    Suggest a reasonable [min_turns, max_turns] range given size and move model.
    Larger grids and 4-dir tend to allow more turns; 8-dir can reduce turns on average.
    """
    base = (rows + cols) // 2
    if allow_diagonals:
        min_t = max(1, base // 3)
        max_t = max(min_t + 1, base)
    else:
        min_t = max(1, base // 2)
        max_t = max(min_t + 2, base + (rows + cols) // 3)
    return [min_t, max_t]

def _place_marks_on_path(path: List[Tuple[int,int]],
                         mode: str,
                         key_count: int,
                         gate_ks: List[int],
                         parity_flags: List[str]) -> Dict[str, List[Tuple[int,int]]]:
    """
    Choose positions for keys, locks, gates along the path.
    Returns marks dict: {'S': [...], 'E': [...], 'K1': [...], 'L1' or 'AL1': [...], 'Gk': [...], 'P': [...], 'O': [...]}
    """
    n = len(path)
    if n < 7:
        raise ValueError("Path too short to place S,E,keys,locks,gates")

    marks: Dict[str, List[Tuple[int,int]]] = {}

    # Always: S at path[0], E at path[-1]
    marks['S'] = [path[0]]
    marks['E'] = [path[-1]]

    # Reserve candidate indices excluding endpoints
    rng = list(range(1, n-1))

    # Place keys and locks
    if mode == 'all_keys_before_any_lock':
        k_positions = sorted(random.sample(rng[:max(2, len(rng)//2)], key_count))
        l_rng = [i for i in rng if i > max(k_positions)]
        if len(l_rng) < key_count:
            l_rng = rng
        l_positions = sorted(random.sample(l_rng, key_count))
        for i, kp in enumerate(k_positions, start=1):
            marks[f'K{i}'] = [path[kp]]
        for i, lp in enumerate(l_positions, start=1):
            marks[f'AL{i}'] = [path[lp]]
    else:
        used = set()
        for i in range(1, key_count+1):
            candidates_k = [idx for idx in rng if idx not in used and idx < n-2]
            if not candidates_k:
                raise ValueError("No place for keys")
            k_idx = random.choice(candidates_k)
            used.add(k_idx)
            candidates_l = [idx for idx in rng if idx not in used and idx > k_idx]
            if not candidates_l:
                raise ValueError("No place for locks after key")
            l_idx = random.choice(candidates_l)
            used.add(l_idx)
            marks[f'K{i}'] = [path[k_idx]]
            marks[f'L{i}'] = [path[l_idx]]

    # Place Gk gates (if any), in mid-to-late path segments, avoiding occupied
    occupied = {pos for locs in marks.values() for pos in locs}
    for k in gate_ks:
        candidates_g = [idx for idx in rng if path[idx] not in occupied]
        if not candidates_g:
            break
        g_idx = random.choice(candidates_g)
        occupied.add(path[g_idx])
        marks[f'G{k}'] = [path[g_idx]]

    # Place parity gates P/O (if any), single each at most
    for flag in parity_flags:
        candidates_p = [idx for idx in rng if path[idx] not in occupied]
        if not candidates_p:
            break
        p_idx = random.choice(candidates_p)
        occupied.add(path[p_idx])
        marks[flag] = [path[p_idx]]

    return marks

def gen_maze(rows: int, cols: int, allow_diagonals: bool, min_turns: int, max_turns: int) -> Dict[str, Any]:
    """
    Generate an arrow maze:
    - Build a random spanning tree on the grid (4-dir or 8-dir).
    - Choose random S and E; use unique tree path between them.
    - Randomize rule mode: paired vs all-keys-before-any-lock; bias towards having 2 keys/locks.
    - Ensure at least one Gk gate with k in [1, min(4, max_turns)] to keep gate logic present; parity gate count is 0..2 randomly.
    - Place Kx, Lx/ALx, Gk, P/O along the path respecting mode constraints.
    - Set arrows along the path to follow the path; off-path arrows randomized。
    - Validate traversal under all rules并进行唯一解验证。
    - Try to meet turn bounds; if failed, relax bounds。
    Returns dict with dir_grid, special_grid, grid_lines, turn_count, rules。
    """
    if rows < 2 or cols < 2:
        raise ValueError("Grid must be at least 2x2.")

    def attempt(bounded: bool) -> Dict[str, Any]:
        adj = _build_random_spanning_tree(rows, cols, allow_diagonals)
        trials = 80
        for _ in range(trials):
            s = (random.randrange(rows), random.randrange(cols))
            e = (random.randrange(rows), random.randrange(cols))
            if e == s:
                continue
            path = _tree_path(adj, s, e)
            if len(path) < 7:
                continue

            # Prepare dir grid: make arrows follow path; off-path random
            allowed_codes = ['U','D','L','R'] + (['UR','UL','DR','DL'] if allow_diagonals else [])
            dir_grid = [[random.choice(allowed_codes) for _c in range(cols)] for _r in range(rows)]
            for i in range(len(path) - 1):
                r1, c1 = path[i]
                r2, c2 = path[i + 1]
                code = _dir_code_from_step(r2 - r1, c2 - c1)
                dir_grid[r1][c1] = code

            # Randomize rule mode and counts
            mode = random.choice(['paired', 'all_keys_before_any_lock'])
            # Bias toward 2 keys/locks: 70% -> 2, else 1
            key_count = 2 if random.random() < 0.7 else 1

            # Ensure at least one Gk gate
            g_count = randint_incl(1, 2)
            upper_k = max(1, min(4, max_turns))
            ks_pool = list(range(1, upper_k+1))
            random.shuffle(ks_pool)
            gate_ks = sorted(ks_pool[:g_count])

            # Parity gates: randomly choose 0..2 distinct among ['P','O']
            parity_count = randint_incl(0, 2)
            parity_flags = random.sample(['P','O'], parity_count) if parity_count > 0 else []

            # Place marks
            special_grid = [['' for _ in range(cols)] for __ in range(rows)]
            try:
                marks = _place_marks_on_path(path, mode, key_count, gate_ks, parity_flags)
            except Exception:
                continue
            for m, locs in marks.items():
                for (mr, mc) in locs:
                    special_grid[mr][mc] = m

            # Validate solvability and bounds
            try:
                res = solve_path_raw(dir_grid, special_grid)
            except Exception:
                continue

            turn_count = res['turn_count']
            if bounded and not (min_turns <= turn_count <= max_turns):
                continue

            # Uniqueness verification within time and step limits
            try:
                sol_num = count_solutions(dir_grid, special_grid, time_limit_sec=180.0, step_cap=rows*cols*32)
            except Exception:
                continue
            if sol_num != 1:
                continue

            lines = pretty_grid(dir_grid, special_grid)
            rules = {
                'mode': mode,
                'key_count': key_count,
                'lock_marks': sorted([m for m in marks.keys() if m.startswith('L') or m.startswith('AL')]),
                'key_marks': sorted([m for m in marks.keys() if m.startswith('K')]),
                'gate_marks': sorted([m for m in marks.keys() if m.startswith('G')]),
                'parity_marks': sorted([m for m in marks.keys() if m in ('P','O')]),
            }
            return {
                'dir_grid': dir_grid,
                'special_grid': special_grid,
                'grid_lines': lines,
                'turn_count': turn_count,
                'rules': rules,
            }
        raise RuntimeError("Failed to generate with current adjacency")

    # Try bounded attempts first
    for _ in range(100):
        try:
            return attempt(bounded=True)
        except Exception:
            continue
    # Relax bounds
    for _ in range(160):
        try:
            return attempt(bounded=False)
        except Exception:
            continue
    raise RuntimeError("Failed to generate a solvable and unique maze after relaxation")

def count_solutions(dir_grid: List[List[str]],
                    special_grid: List[List[str]],
                    time_limit_sec: float = 180.0,
                    step_cap: int = 100000) -> int:
    """
    Count the number of accepting paths under deterministic arrow-following with gates.
    Due to determinism, this will be 0 or 1. The function includes time and step caps to be safe.
    """
    start_time = time.time()
    rows = len(dir_grid)
    cols = len(dir_grid[0]) if rows > 0 else 0

    s_pos = _find_unique(special_grid, 'S')
    e_pos = _find_unique(special_grid, 'E')

    # Parse keys/locks for state vector lengths
    marks = _collect_marks(special_grid)
    mode, key_ids, lock_ids, gate_ks, has_P, has_O = _parse_rule_mode_and_ids(marks)
    key_ids_sorted = sorted(key_ids)
    lock_ids_sorted = sorted(lock_ids)

    # Deterministic transition function wrapped from solve_path_raw core
    def valid_transition(r: int, c: int, keys_state: Dict[int,bool], locks_state: Dict[int,bool],
                         prev_dir: Optional[Tuple[int,int]], turn_count_so_far: int) -> Optional[Tuple[int,int,Dict[int,bool],Dict[int,bool],Tuple[int,int],int]]:
        # next step
        code = dir_grid[r][c]
        dr, dc = ARROW_DELTAS[code]
        nr, nc = r + dr, c + dc
        if not (0 <= nr < rows and 0 <= nc < cols):
            return None
        next_mark = special_grid[nr][nc]
        # gates before entering
        if next_mark.startswith('AL'):
            if not all(keys_state.values()):
                return None
        elif next_mark.startswith('L'):
            try:
                lid = int(next_mark[1:])
            except Exception:
                return None
            if not keys_state.get(lid, False):
                return None
        if next_mark.startswith('G'):
            try:
                k_gate = int(next_mark[1:])
            except Exception:
                return None
            if turn_count_so_far < k_gate:
                return None
        if next_mark == 'P':
            if (turn_count_so_far % 2) != 0:
                return None
        if next_mark == 'O':
            if (turn_count_so_far % 2) != 1:
                return None
        # enter
        cur_dir = (dr, dc)
        new_turns = turn_count_so_far
        if prev_dir is not None and cur_dir != prev_dir:
            new_turns += 1
        new_keys = dict(keys_state)
        new_locks = dict(locks_state)
        if next_mark.startswith('K'):
            try:
                kid = int(next_mark[1:])
                new_keys[kid] = True
            except Exception:
                pass
        elif next_mark.startswith('L'):
            try:
                lid = int(next_mark[1:])
                new_locks[lid] = True
            except Exception:
                pass
        elif next_mark.startswith('AL'):
            try:
                lid = int(next_mark[2:])
                new_locks[lid] = True
            except Exception:
                pass
        return (nr, nc, new_keys, new_locks, cur_dir, new_turns)

    # BFS with seen-state pruning; due to determinism, path count is <=1
    q: Deque[Tuple[int,int,Dict[int,bool],Dict[int,bool],Optional[Tuple[int,int]],int]] = deque()
    init_keys = {kid: False for kid in key_ids_sorted}
    init_locks = {lid: False for lid in lock_ids_sorted}
    q.append((s_pos[0], s_pos[1], init_keys, init_locks, None, 0))
    seen: Set[Tuple[int,int,Tuple[bool,...],Tuple[bool,...],int,Optional[Tuple[int,int]]]] = set()
    solutions = 0
    steps = 0

    while q:
        if time.time() - start_time > time_limit_sec:
            raise TimeoutError("Uniqueness check timed out")
        steps += 1
        if steps > step_cap:
            raise RuntimeError("Uniqueness check exceeded step cap")

        r, c, keys_state, locks_state, prev_dir, turns = q.popleft()
        keys_tuple = tuple(keys_state[k] for k in key_ids_sorted)
        locks_tuple = tuple(locks_state[l] for l in lock_ids_sorted)
        state_key = (r, c, keys_tuple, locks_tuple, turns, prev_dir)
        if state_key in seen:
            continue
        seen.add(state_key)

        if (r, c) == e_pos and all(locks_state.values()):
            solutions += 1
            if solutions > 1:
                break
            continue

        nxt = valid_transition(r, c, keys_state, locks_state, prev_dir, turns)
        if nxt is not None:
            q.append(nxt)

    return solutions

def compose_rule_text(rules: Dict[str, Any]) -> str:
    """
    Compose natural language rule text in Chinese based on randomized mode, counts and gates.
    """
    mode = rules.get('mode', 'paired')
    key_marks = rules.get('key_marks', [])
    lock_marks = rules.get('lock_marks', [])
    gate_marks = rules.get('gate_marks', [])
    parity_marks = rules.get('parity_marks', [])

    # Base lock/key text
    if mode == 'all_keys_before_any_lock':
        keys_str = '、'.join(key_marks) if key_marks else 'K1'
        locks_str = '、'.join(lock_marks) if lock_marks else 'AL1'
        base_txt = f"你必须先拿到所有钥匙（{keys_str}），之后才能穿过任意锁（{locks_str}）。在到达终点E之前，所有锁都至少要经过一次。"
    else:
        pairs = []
        for km in key_marks:
            try:
                idx = int(km[1:])
                lm = f"L{idx}"
                if lm in lock_marks:
                    pairs.append(f"{km}→{lm}")
            except Exception:
                continue
        if not pairs and key_marks and lock_marks:
            pairs = [f"{key_marks[0]}→{lock_marks[0]}"]
        pairs_str = '，'.join(pairs) if pairs else "K1→L1"
        base_txt = f"每把钥匙只能打开同编号的锁（如{pairs_str}）。在到达终点E之前，所有锁都至少要经过一次。"

    # Gates text
    gate_txts: List[str] = []
    if gate_marks:
        gate_txts.append("进入标记为Gk的格子时，只有当进入该格之前已经发生的拐点次数不少于k，才可进入该格（本次是否构成拐点不计入该判断）")
    if parity_marks:
        has_P = ('P' in parity_marks)
        has_O = ('O' in parity_marks)
        if has_P and has_O:
            gate_txts.append("进入P的前提是已发生拐点数为偶数，进入O的前提是已发生拐点数为奇数")
        elif has_P:
            gate_txts.append("进入P的前提是已发生拐点数为偶数")
        elif has_O:
            gate_txts.append("进入O的前提是已发生拐点数为奇数")

    if gate_txts:
        return base_txt + "；" + "；".join(gate_txts)
    else:
        return base_txt

def present_marks_text(rules: Dict[str, Any]) -> str:
    """
    Build a summary string of marks that appear in this puzzle instance:
    '本题出现的标记汇总：钥匙：...；锁：...；门：...；奇偶门：...'
    """
    key_marks = rules.get('key_marks', [])
    lock_marks = rules.get('lock_marks', [])
    gate_marks = rules.get('gate_marks', [])
    parity_marks = rules.get('parity_marks', [])
    ks_str = '、'.join(key_marks) if key_marks else '无'
    ls_str = '、'.join(lock_marks) if lock_marks else '无'
    gs_str = '、'.join(gate_marks) if gate_marks else '无'
    ps_str = '、'.join(parity_marks) if parity_marks else '无'
    return f"本题出现的标记汇总：钥匙：{ks_str}；锁：{ls_str}；门：{gs_str}；奇偶门：{ps_str}"

def extract_path_marks_str(dir_grid: List[List[str]], special_grid: List[List[str]]) -> str:
    """
    Extract the sequence of non-empty marks encountered along the valid path from S to E,
    including S and E, joined by commas without spaces, e.g., 'S,K1,G2,AL1,E'.
    """
    res = solve_path_raw(dir_grid, special_grid)
    path: List[Tuple[int,int]] = res['path']
    seq: List[str] = []
    for (r, c) in path:
        m = special_grid[r][c]
        if m != '':
            seq.append(m)
    return ",".join(seq)

def gate_entry_turns_str(dir_grid: List[List[str]], special_grid: List[List[str]]) -> str:
    """
    Return a string listing gate entries in order, formatted as 'Gk@t' joined by commas.
    If no Gk exists, return 'NONE'.
    """
    res = solve_path_raw(dir_grid, special_grid)
    entries = res.get('gate_entries', [])
    if not entries:
        return "NONE"
    return ",".join([f"G{kg}@{t}" for (kg, t, _pos, _step) in entries])

def parity_entry_turns_str(dir_grid: List[List[str]], special_grid: List[List[str]]) -> str:
    """
    Return a string for parity gate entry, formatted as 'P@t' or 'O@t'.
    If no P/O exists, return 'NONE'. If both appear, list in encounter order joined by commas.
    """
    res = solve_path_raw(dir_grid, special_grid)
    entries = res.get('parity_entries', [])
    if not entries:
        return "NONE"
    return ",".join([f"{flag}@{t}" for (flag, t, _pos, _step) in entries])