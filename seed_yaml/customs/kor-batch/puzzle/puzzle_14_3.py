# puzzle_14_9.py
from typing import List, Tuple, Dict, Any, Optional
import random
import time

# -------------------------------
# Utility operators exposed to YAML
# -------------------------------

def rand_float(a: float, b: float) -> float:
    """Return a random float in [a, b]."""
    return random.uniform(a, b)

def choose_clue_budget(rows: int, cols: int, density_hint: float, seed: Optional[int] = None) -> int:
    """
    Choose an integer clue budget based on area and a density hint.
    Keeps bounds reasonable and avoids triviality.
    Deterministic w.r.t. seed if provided.
    """
    rng = random.Random(seed) if seed is not None else random
    area = rows * cols
    dh = max(density_hint, 0.26)
    base = max(4, int(round(area * dh)))
    jitter = rng.randint(-2, 2)
    val = base + jitter
    # Upper bound slightly relaxed to aid uniqueness
    val = max(6, min(val, max(12, area - 3)))
    return val

def choose_clue_mode(rows: int, cols: int, density_hint: float, seed: Optional[int] = None) -> str:
    """
    Randomly choose a clue mode among:
      - 'eq'       : only equality clues
      - 'parity'   : only parity clues
      - 'mix'      : equality + parity + ineq mixed
      - 'ineq_mix' : only inequality types mixed (ge/le)
    Deterministic w.r.t. seed if provided.
    """
    rng = random.Random(seed) if seed is not None else random
    area = rows * cols
    cand = ['eq', 'parity', 'mix', 'ineq_mix']
    if area <= 36:
        w = [3, 2, 3, 2]
    elif area <= 56:
        w = [2, 2, 3, 3]
    else:
        w = [2, 2, 4, 3]
    if density_hint < 0.28:
        w = [w[0]+1, w[1], w[2], w[3]+1]
    return rng.choices(cand, weights=w, k=1)[0]

def render_matrix_text(given_matrix: List[List[str]]) -> str:
    """Format the given clue matrix as lines with spaces."""
    return '\n'.join([' '.join(row) for row in given_matrix])

def estimate_difficulty(rows: int, cols: int, clues: List[Tuple]) -> int:
    """
    Estimate a difficulty rank from 1 to 10 using simple heuristics:
    - Larger grids, fewer clues -> higher difficulty
    """
    area = rows * cols
    c = max(1, len(clues))
    ratio = c / float(area)
    raw = (area / 10.0) * (0.6 + 0.4 * (0.3 / max(0.1, ratio)))
    rank = int(round(max(1.0, min(10.0, raw))))
    return rank

# -------------------------------
# Core solver for corridor loop
# -------------------------------

def _neighbors_rc(r: int, c: int, R: int, C: int):
    for dr, dc in ((-1,0), (1,0), (0,-1), (0,1)):
        rr, cc = r + dr, c + dc
        if 0 <= rr < R and 0 <= cc < C:
            yield rr, cc

def _build_base_solver(rows: int, cols: int, seed: Optional[int] = None, timeout_ms: Optional[int] = None):
    """
    Core SMT model:
    - B[r][c]: wall or not
    - S[r][c]: unique start on the loop, must be a wall
    - D[r][c]: BFS-like distance along loop for connectivity
    Constraints:
      * Each wall cell has exactly 2 wall neighbors (4-neigh)
      * No 2x2 all walls
      * Single connected cycle via distance propagation from unique S
    """
    try:
        from z3 import Solver, Bool, Int, And, Or, Not, Implies, Sum, If
    except Exception as e:
        raise RuntimeError("z3 is required to solve this puzzle") from e

    s = Solver()
    if seed is not None:
        try:
            s.set('random_seed', seed)
        except Exception:
            pass
    if timeout_ms is not None:
        try:
            s.set('timeout', timeout_ms)
        except Exception:
            pass

    B = [[Bool(f"b_{r}_{c}") for c in range(cols)] for r in range(rows)]
    S = [[Bool(f"s_{r}_{c}") for c in range(cols)] for r in range(rows)]
    D = [[Int(f"d_{r}_{c}") for c in range(cols)] for r in range(rows)]

    # Degree 2 for walls
    for r in range(rows):
        for c in range(cols):
            neigh = [B[rr][cc] for rr, cc in _neighbors_rc(r, c, rows, cols)]
            s.add(Implies(B[r][c], Sum([If(nb, 1, 0) for nb in neigh]) == 2))

    # Forbid 2x2 all walls
    for r in range(rows - 1):
        for c in range(cols - 1):
            block = [B[r][c], B[r+1][c], B[r][c+1], B[r+1][c+1]]
            s.add(Not(And(block)))

    # Unique start on a wall
    from z3 import Sum as ZSum, If as ZIf
    s.add(ZSum([ZIf(S[r][c], 1, 0) for r in range(rows) for c in range(cols)]) == 1)
    for r in range(rows):
        for c in range(cols):
            s.add(Implies(S[r][c], B[r][c]))

    # Distances and connectivity
    maxN = rows * cols
    for r in range(rows):
        for c in range(cols):
            # Non-wall: D=-1 and cannot be start
            s.add(Implies(Not(B[r][c]), And(D[r][c] == -1, Not(S[r][c]))))
            # Start: D=0
            s.add(Implies(S[r][c], D[r][c] == 0))
            # Wall and not start: D in [1, maxN] and has a predecessor at D-1 among 4-neigh
            neigh = [(nr, nc) for (nr, nc) in _neighbors_rc(r, c, rows, cols)]
            if neigh:
                from z3 import And as ZAnd, Or as ZOr
                pred_exists = ZOr(*[
                    ZAnd(B[nr][nc], D[nr][nc] == D[r][c] - 1)
                    for (nr, nc) in neigh
                ])
            else:
                pred_exists = False
            from z3 import And as ZAnd2
            s.add(Implies(ZAnd2(B[r][c], Not(S[r][c])), pred_exists))
            s.add(Implies(ZAnd2(B[r][c], Not(S[r][c])), D[r][c] >= 1))
            s.add(Implies(ZAnd2(B[r][c], Not(S[r][c])), D[r][c] <= maxN))

    # At least one wall
    from z3 import Sum, If
    s.add(Sum([If(B[r][c], 1, 0) for r in range(rows) for c in range(cols)]) >= 1)

    return s, B

def _add_clue_constraints(s, B, rows: int, cols: int, clues: List[Tuple]):
    """
    Support clues as:
      (r, c, v)                    -> equality
      (r, c, 'eq', v)              -> equality
      (r, c, 'ge', v)              -> lower bound
      (r, c, 'le', v)              -> upper bound
      (r, c, 'parity', 0 or 1)     -> parity of consummate neighbor count
      (r, c, 'fixed', 0 or 1)      -> force cell be empty/wall
    """
    try:
        from z3 import Sum, If, Not, Or
    except Exception as e:
        raise RuntimeError("z3 is required to solve this puzzle") from e

    for cl in clues:
        if len(cl) == 3:
            rr, cc, v = cl
            kind = 'eq'
        else:
            rr, cc, kind, v = cl
        if kind == 'fixed':
            if int(v) == 1:
                s.add(B[rr][cc])
            else:
                s.add(Not(B[rr][cc]))
            continue

        neigh = [B[nr][nc] for nr, nc in _neighbors_rc(rr, cc, rows, cols)]
        cnt = Sum([If(nb, 1, 0) for nb in neigh])
        if kind == 'eq':
            s.add(cnt == int(v))
        elif kind == 'ge':
            s.add(cnt >= int(v))
        elif kind == 'le':
            s.add(cnt <= int(v))
        elif kind == 'parity':
            # Avoid Mod: enumerate parity conditions explicitly (cnt in [0..4])
            if int(v) % 2 == 0:
                s.add(Or(cnt == 0, cnt == 2, cnt == 4))
            else:
                s.add(Or(cnt == 1, cnt == 3))
        else:
            s.add(cnt == int(v))

def _model_to_grid(m, B, rows: int, cols: int):
    from z3 import is_true
    grid = [[1 if is_true(m.evaluate(B[r][c])) else 0 for c in range(cols)] for r in range(rows)]
    return grid

def _neighbor_wall_counts(grid: List[List[int]]) -> List[List[int]]:
    rows, cols = len(grid), len(grid[0])
    cnt = [[0]*cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            s = 0
            for nr, nc in _neighbors_rc(r, c, rows, cols):
                s += grid[nr][nc]
            cnt[r][c] = s
    return cnt

def solve_corridor_grid(rows: int, cols: int, clues: List[Tuple], seed: Optional[int] = None, timeout_ms: Optional[int] = 3000):
    """
    Solve the corridor loop with rules:
      * Wall cells have exactly 2 wall neighbors (4-neigh)
      * No 2x2 all walls
      * Single connected loop ensured by distance propagation
      * Clue constraints on neighbor wall counts (support eq, ge, le, parity, fixed)
    Returns (grid, length) where length is number of wall cells.
    """
    try:
        from z3 import sat
    except Exception as e:
        raise RuntimeError("z3 is required to solve this puzzle") from e

    s, B = _build_base_solver(rows, cols, seed=seed, timeout_ms=timeout_ms)
    _add_clue_constraints(s, B, rows, cols, clues)

    if s.check() != sat:
        raise ValueError("No solution under given clues")
    m = s.model()
    grid = _model_to_grid(m, B, rows, cols)
    length = sum(sum(row) for row in grid)
    return grid, length

def _has_unique_solution(rows: int, cols: int, clues: List[Tuple], seed: Optional[int] = None, timeout_ms: Optional[int] = 3000) -> Tuple[bool, Optional[List[List[int]]], Optional[int]]:
    """
    Check uniqueness by finding one solution, then blocking it and searching for another.
    """
    try:
        from z3 import sat, Or, Not
    except Exception as e:
        raise RuntimeError("z3 is required to solve this puzzle") from e

    # First solution
    s1, B1 = _build_base_solver(rows, cols, seed=seed, timeout_ms=timeout_ms)
    _add_clue_constraints(s1, B1, rows, cols, clues)
    if s1.check() != sat:
        return False, None, None
    m1 = s1.model()
    g1 = _model_to_grid(m1, B1, rows, cols)
    length = sum(sum(row) for row in g1)

    # Second distinct solution
    s2, B2 = _build_base_solver(rows, cols, seed=seed, timeout_ms=timeout_ms)
    _add_clue_constraints(s2, B2, rows, cols, clues)
    diff_literals = []
    for r in range(rows):
        for c in range(cols):
            if g1[r][c] == 1:
                diff_literals.append(Not(B2[r][c]))
            else:
                diff_literals.append(B2[r][c])
    if diff_literals:
        s2.add(Or(diff_literals))

    if s2.check() == sat:
        return False, g1, length
    return True, g1, length

def _format_clue_cell(kind: str, val: int) -> str:
    """
    Format a single cell's clue for presentation:
      eq     -> digits
      ge     -> ≥v
      le     -> ≤v
      parity -> 偶 / 奇
      fixed  -> ■ / □
    """
    if kind == 'eq':
        return str(val)
    if kind == 'ge':
        return f"≥{val}"
    if kind == 'le':
        return f"≤{val}"
    if kind == 'parity':
        return '偶' if (val % 2 == 0) else '奇'
    if kind == 'fixed':
        return '■' if int(val) == 1 else '□'
    return str(val)

def _legend_for_mode(mode: str, has_fixed: bool) -> str:
    """
    Return a human-readable legend in Chinese describing clue types.
    """
    if mode == 'eq':
        base = '数字n表示该格四向相邻的墙格数量等于n'
    elif mode == 'parity':
        base = '偶表示相邻墙格数量为偶数 奇表示相邻墙格数量为奇数'
    elif mode == 'ineq_mix':
        base = '≥n表示相邻墙格数量至少为n ≤n表示相邻墙格数量至多为n'
    else:
        base = '数字n表示等于n ≥n表示至少为n ≤n表示至多为n 偶与奇分别表示相邻墙格数为偶数或奇数'
    if has_fixed:
        base = base + ' ■表示该格必为墙 □表示该格必为空'
    return base

def _maybe_add_fixed_clues(clues: List[Tuple[int, int, str, int]],
                           grid: List[List[int]],
                           max_fixed: int = 2) -> List[Tuple[int, int, str, int]]:
    """
    Add a few 'fixed' clues to enhance structure.
    Prefer corners/borders to guide global shape.
    """
    rows, cols = len(grid), len(grid[0])
    border = [(0, c) for c in range(cols)] + [(rows-1, c) for c in range(cols)] + \
             [(r, 0) for r in range(rows)] + [(r, cols-1) for r in range(rows)]
    corners = [(0,0), (0, cols-1), (rows-1,0), (rows-1, cols-1)]
    border = [p for p in corners if 0 <= p[0] < rows and 0 <= p[1] < cols] + \
             [b for b in border if b not in corners]
    used = {(r, c) for (r, c, _, _) in clues}
    cnt = 0
    for (r, c) in border:
        if cnt >= max_fixed:
            break
        if (r, c) in used:
            continue
        v = grid[r][c]
        clues.append((r, c, 'fixed', int(v)))
        used.add((r, c))
        cnt += 1
    return clues

def _priority_positions(counts: List[List[int]]) -> List[Tuple[int, int]]:
    """
    Rank positions by information gain:
      - corners first, then borders, then interior
      - within each, by |cnt-2| descending
    """
    R, C = len(counts), len(counts[0])
    def is_corner(r, c): 
        return (r, c) in [(0,0), (0,C-1), (R-1,0), (R-1,C-1)]
    def is_border(r, c):
        return r == 0 or c == 0 or r == R-1 or c == C-1
    all_pos = [(r, c) for r in range(R) for c in range(C)]
    random.shuffle(all_pos)  # tie-breaker randomness
    all_pos.sort(key=lambda rc: (
        0 if is_corner(*rc) else (1 if is_border(*rc) else 2),
        -abs(counts[rc[0]][rc[1]] - 2)
    ))
    return all_pos

def _fallback_unique_by_layers(rows: int, cols: int, grid: List[List[int]], counts: List[List[int]],
                               timeout_ms: int, seed: Optional[int]) -> Tuple[List[Tuple[int,int,str,int]], bool, int, str]:
    """
    改进兜底（防显见线索）：
      1. 棋盘等式（(r+c)%2==0位置）；
      2. 其余位置给奇偶线索（parity）；
      3. 若仍不唯一：在高信息位加入少量不等式线索（ge/le，贴近真实值）；
      4. 再尝试少量fixed（角及边界、逐步增加）；
      5. 成功后做冗余剪枝。
    返回：(clues, unique, length, mode_for_legend)
    """
    def has_unique(cs: List[Tuple[int,int,str,int]]) -> Tuple[bool, Optional[int]]:
        u, g, L = _has_unique_solution(rows, cols, cs, seed=seed, timeout_ms=timeout_ms)
        return u, L

    # Step 1: 棋盘等式
    clues: List[Tuple[int,int,str,int]] = []
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                clues.append((r, c, 'eq', counts[r][c]))
    unique, L = has_unique(clues)
    mode = 'eq'
    if unique:
        # 冗余剪枝
        tmp = list(clues)
        random.shuffle(tmp)
        kept = list(tmp)
        for i in range(len(tmp)):
            trial = kept[:i] + kept[i+1:]
            u, _ = has_unique(trial)
            if u:
                kept = trial
        return kept, True, L if L is not None else 0, mode

    # Step 2: 补充其余格子的奇偶线索
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 1:
                clues.append((r, c, 'parity', counts[r][c] % 2))
    unique, L = has_unique(clues)
    mode = 'mix'
    if unique:
        # 冗余剪枝
        tmp = list(clues)
        random.shuffle(tmp)
        kept = list(tmp)
        for i in range(len(tmp)):
            trial = kept[:i] + kept[i+1:]
            u, _ = has_unique(trial)
            if u:
                kept = trial
        return kept, True, L if L is not None else 0, mode

    # Step 3: 高信息位加入少量不等式
    positions = _priority_positions(counts)
    add_ineq = min(6, max(3, (rows*cols)//10))
    added = 0
    used = {(r, c) for (r, c, _, _) in clues}
    for (r, c) in positions:
        if added >= add_ineq:
            break
        if (r, c) in used:
            continue
        v = counts[r][c]
        if random.random() < 0.5:
            val = random.randint(max(0, v-1), v)
            clues.append((r, c, 'ge', val))
        else:
            val = random.randint(v, min(4, v+1))
            clues.append((r, c, 'le', val))
        used.add((r, c))
        added += 1
    unique, L = has_unique(clues)
    if unique:
        # 冗余剪枝
        tmp = list(clues)
        random.shuffle(tmp)
        kept = list(tmp)
        for i in range(len(tmp)):
            trial = kept[:i] + kept[i+1:]
            u, _ = has_unique(trial)
            if u:
                kept = trial
        return kept, True, L if L is not None else 0, mode

    # Step 4: 少量fixed（角和边），逐步增加
    for mx in (2, 4, 6):
        clues = _maybe_add_fixed_clues(clues, grid, max_fixed=mx)
        unique, L = has_unique(clues)
        if unique:
            # 冗余剪枝
            tmp = list(clues)
            random.shuffle(tmp)
            kept = list(tmp)
            for i in range(len(tmp)):
                trial = kept[:i] + kept[i+1:]
                u, _ = has_unique(trial)
                if u:
                    kept = trial
            return kept, True, L if L is not None else 0, mode

    return clues, False, L if L is not None else 0, mode

def _rebalance_eq_mix(clues: List[Tuple[int,int,str,int]], target_eq_ratio: float = 0.7, seed: Optional[int] = None) -> List[Tuple[int,int,str,int]]:
    """
    If equality clues dominate, convert part of them to parity or near-tight inequalities.
    Done before uniqueness checks to avoid '显见线索'.
    """
    rng = random.Random(seed) if seed is not None else random
    if not clues:
        return clues
    eq_idx = [i for i, cl in enumerate(clues) if (len(cl) == 4 and cl[2] == 'eq')]
    eq_ratio = len(eq_idx) / float(len(clues))
    if eq_ratio <= target_eq_ratio:
        return clues
    # number to convert
    to_convert = max(1, int(round((eq_ratio - target_eq_ratio) * len(clues))))
    rng.shuffle(eq_idx)
    eq_idx = eq_idx[:to_convert]
    new_clues = list(clues)
    for i in eq_idx:
        r, c, _, v = new_clues[i]
        p = rng.random()
        if p < 0.5:
            # parity
            new_clues[i] = (r, c, 'parity', v % 2)
        else:
            # near-tight inequality
            if rng.random() < 0.5:
                val = max(0, v - 1)
                new_clues[i] = (r, c, 'ge', val)
            else:
                val = min(4, v + 1)
                new_clues[i] = (r, c, 'le', val)
    return new_clues

def generate_corridor_instance(rows: int,
                               cols: int,
                               target_clues: int,
                               seed_hint: Optional[int] = None,
                               allow_rect: bool = True,
                               density_hint: float = 0.3,
                               timeout_ms: int = 5000,
                               clue_mode: Optional[str] = None) -> Dict[str, Any]:
    """
    Generate a unique-solution instance with flexible clue types.
    改进点：
      - 修复2x2约束
      - 信息量优先的选位策略
      - 初始线索更多（约60%预算）
      - 分阶段增加fixed线索（最多8个）
      - 预算外最多+10扩展
      - 显见线索抑制：等式过多时做线索重平衡
      - 兜底策略为混合线索，且冗余剪枝
    """
    start_time = time.perf_counter()
    time_budget = 15.0  # seconds

    tries = 8
    for attempt in range(tries):
        if time.perf_counter() - start_time > time_budget:
            break

        if seed_hint is None:
            random_seed = random.randint(1, 10**9)
        else:
            random_seed = seed_hint + attempt * 131071

        # solve base grid (no clues)
        try:
            base_timeout = max(1500, int(timeout_ms * 0.7))
            grid, length = solve_corridor_grid(rows, cols, clues=[], seed=random_seed, timeout_ms=base_timeout)
        except Exception:
            continue

        counts = _neighbor_wall_counts(grid)

        # choose clue mode when not provided (seeded)
        if clue_mode is None:
            mode = choose_clue_mode(rows, cols, density_hint, seed=random_seed)
        else:
            mode = clue_mode

        # helper for building a clue at (r,c) according to mode
        def build_one_clue(r: int, c: int) -> Tuple[int, int, str, int]:
            v = counts[r][c]
            if mode == 'eq':
                return (r, c, 'eq', v)
            if mode == 'parity':
                return (r, c, 'parity', v % 2)
            if mode == 'ineq_mix':
                if random.random() < 0.5:
                    val = random.randint(0, v)
                    return (r, c, 'ge', val)
                else:
                    val = random.randint(v, 4)
                    return (r, c, 'le', val)
            # mix
            p = random.random()
            if p < 0.45:
                return (r, c, 'eq', v)
            elif p < 0.75:
                return (r, c, 'parity', v % 2)
            else:
                if random.random() < 0.5:
                    val = random.randint(0, v)
                    return (r, c, 'ge', val)
                else:
                    val = random.randint(v, 4)
                    return (r, c, 'le', val)

        # 信息量优先的选位序列
        positions = _priority_positions(counts)

        # 初始线索数：约60%预算（至少6，最多预算）
        init_k = max(6, min(len(positions), max(6, int(round(target_clues * 0.6)))))
        clues: List[Tuple[int, int, str, int]] = []
        used = set()
        for (r, c) in positions[:init_k]:
            clue = build_one_clue(r, c)
            clues.append(clue)
            used.add((r, c))

        # 显见线索抑制：等式过多时做线索重平衡
        clues = _rebalance_eq_mix(clues, target_eq_ratio=0.7, seed=random_seed)

        # 先验唯一性检查
        uniq_timeout = max(1500, int(timeout_ms * 0.6))
        unique, _, _ = _has_unique_solution(rows, cols, clues, seed=random_seed, timeout_ms=uniq_timeout)

        # 扩展线索直到唯一或到预算+10
        idx = init_k
        hard_cap = min(len(positions), max(target_clues + 10, init_k + 4))
        while not unique and idx < len(positions) and len(clues) < hard_cap:
            if time.perf_counter() - start_time > time_budget:
                break
            r, c = positions[idx]; idx += 1
            if (r, c) in used:
                continue
            clues.append(build_one_clue(r, c))
            used.add((r, c))
            # 每步扩展后再次做轻微重平衡（防线索结构退化）
            clues = _rebalance_eq_mix(clues, target_eq_ratio=0.75, seed=random_seed + idx)
            unique, _, _ = _has_unique_solution(rows, cols, clues, seed=random_seed, timeout_ms=uniq_timeout)

        # 分阶段增加fixed线索（2 -> 4 -> 8）
        if not unique:
            for mx in (2, 4, 8):
                clues = _maybe_add_fixed_clues(clues, grid, max_fixed=mx)
                unique, _, _ = _has_unique_solution(rows, cols, clues, seed=random_seed, timeout_ms=uniq_timeout)
                if unique:
                    break

        # 若仍未唯一且时间尚可，继续按高信息位补线索
        if not unique:
            while not unique and idx < len(positions) and len(clues) < min(len(positions), hard_cap + 8):
                if time.perf_counter() - start_time > time_budget:
                    break
                r, c = positions[idx]; idx += 1
                if (r, c) in used:
                    continue
                clues.append(build_one_clue(r, c))
                used.add((r, c))
                clues = _rebalance_eq_mix(clues, target_eq_ratio=0.75, seed=random_seed + idx)
                unique, _, _ = _has_unique_solution(rows, cols, clues, seed=random_seed, timeout_ms=uniq_timeout)

        # 冗余剪枝：随机顺序尝试去除不必要线索
        if unique:
            tmp = list(clues)
            random.shuffle(tmp)
            kept = list(tmp)
            for i in range(len(tmp)):
                if time.perf_counter() - start_time > time_budget:
                    break
                trial = kept[:i] + kept[i+1:]
                u, _, _ = _has_unique_solution(rows, cols, trial, seed=random_seed, timeout_ms=uniq_timeout)
                if u:
                    kept = trial
            clues = kept

        # 最终唯一性验证与渲染
        unique, g_final, length_final = _has_unique_solution(rows, cols, clues, seed=random_seed, timeout_ms=uniq_timeout)
        if unique:
            if g_final is not None:
                length = length_final
            given_matrix = [['X' for _ in range(cols)] for _ in range(rows)]
            has_fixed = False
            kinds_seen = set()
            for (r, c, kind, v) in clues:
                kinds_seen.add(kind)
                cell_txt = _format_clue_cell(kind, v)
                if kind == 'fixed':
                    has_fixed = True
                given_matrix[r][c] = cell_txt

            # legend 选择：根据实际线索类型给出综合说明
            if kinds_seen == {'eq'}:
                mode_for_legend = 'eq'
            elif kinds_seen.issubset({'ge', 'le'}):
                mode_for_legend = 'ineq_mix'
            elif kinds_seen == {'parity'}:
                mode_for_legend = 'parity'
            else:
                mode_for_legend = 'mix'

            legend = _legend_for_mode(mode_for_legend, has_fixed)

            return {
                'clues': clues,
                'given_matrix': given_matrix,
                'matrix_text': render_matrix_text(given_matrix),
                'length': length,
                'rule_text': '用墙格构成一条单一简单闭合环 每个墙格恰有2个墙邻居 仅计算四向上下左右 并禁止出现2x2全为墙的子块',
                'clue_legend': legend,
                'clue_mode': mode_for_legend
            }

        # 若本轮失败但仍有时间，进入改进兜底（混合线索）
        if time.perf_counter() - start_time <= time_budget:
            fallback_clues, u2, L2, mode2 = _fallback_unique_by_layers(rows, cols, grid, counts, uniq_timeout, random_seed)
            if u2:
                given_matrix = [['X' for _ in range(cols)] for _ in range(rows)]
                has_fixed = False
                kinds_seen = set()
                for (r, c, kind, v) in fallback_clues:
                    kinds_seen.add(kind)
                    cell_txt = _format_clue_cell(kind, v)
                    if kind == 'fixed':
                        has_fixed = True
                    given_matrix[r][c] = cell_txt
                if kinds_seen == {'eq'}:
                    mode_for_legend = 'eq'
                elif kinds_seen.issubset({'ge', 'le'}):
                    mode_for_legend = 'ineq_mix'
                elif kinds_seen == {'parity'}:
                    mode_for_legend = 'parity'
                else:
                    mode_for_legend = 'mix'
                legend = _legend_for_mode(mode_for_legend, has_fixed)
                return {
                    'clues': fallback_clues,
                    'given_matrix': given_matrix,
                    'matrix_text': render_matrix_text(given_matrix),
                    'length': L2,
                    'rule_text': '用墙格构成一条单一简单闭合环 每个墙格恰有2个墙邻居 仅计算四向上下左右 并禁止出现2x2全为墙的子块',
                    'clue_legend': legend,
                    'clue_mode': mode_for_legend
                }

    # 极限兜底：仍避免“全等式”
    base_timeout = max(1500, int(timeout_ms * 0.7))
    grid, length = solve_corridor_grid(rows, cols, clues=[], seed=seed_hint, timeout_ms=base_timeout)
    counts = _neighbor_wall_counts(grid)
    # 先棋盘等式 + 其余奇偶
    clues_all = []
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                clues_all.append((r, c, 'eq', counts[r][c]))
            else:
                clues_all.append((r, c, 'parity', counts[r][c] % 2))
    # 再少量不等式 + 少量fixed
    positions = _priority_positions(counts)
    used = {(r, c) for (r, c, _, _) in clues_all}
    add_ineq = min(6, max(3, (rows*cols)//10))
    added = 0
    for (r, c) in positions:
        if added >= add_ineq:
            break
        if (r, c) in used:
            continue
        v = counts[r][c]
        if random.random() < 0.5:
            val = random.randint(max(0, v-1), v)
            clues_all.append((r, c, 'ge', val))
        else:
            val = random.randint(v, min(4, v+1))
            clues_all.append((r, c, 'le', val))
        used.add((r, c))
        added += 1
    clues_all = _maybe_add_fixed_clues(clues_all, grid, max_fixed=4)

    # 冗余剪枝尝试
    u, g, L = _has_unique_solution(rows, cols, clues_all, seed=seed_hint, timeout_ms=base_timeout)
    if u:
        tmp = list(clues_all)
        random.shuffle(tmp)
        kept = list(tmp)
        for i in range(len(tmp)):
            trial = kept[:i] + kept[i+1:]
            uu, _, _ = _has_unique_solution(rows, cols, trial, seed=seed_hint, timeout_ms=base_timeout)
            if uu:
                kept = trial
        clues_all = kept

    given_matrix = [['X' for _ in range(cols)] for _ in range(rows)]
    has_fixed = False
    kinds_seen = set()
    for (r, c, kind, v) in clues_all:
        kinds_seen.add(kind)
        cell_txt = _format_clue_cell(kind, v)
        if kind == 'fixed':
            has_fixed = True
        given_matrix[r][c] = cell_txt
    if kinds_seen == {'eq'}:
        mode_for_legend = 'eq'
    elif kinds_seen.issubset({'ge', 'le'}):
        mode_for_legend = 'ineq_mix'
    elif kinds_seen == {'parity'}:
        mode_for_legend = 'parity'
    else:
        mode_for_legend = 'mix'
    legend = _legend_for_mode(mode_for_legend, has_fixed)
    return {
        'clues': clues_all,
        'given_matrix': given_matrix,
        'matrix_text': render_matrix_text(given_matrix),
        'length': L if u else length,
        'rule_text': '用墙格构成一条单一简单闭合环 每个墙格恰有2个墙邻居 仅计算四向上下左右 并禁止出现2x2全为墙的子块',
        'clue_legend': legend,
        'clue_mode': mode_for_legend
    }

def corridor_length(rows: int, cols: int, clues: List[Tuple]) -> int:
    """Compute the corridor loop length (number of wall cells) from clues."""
    _, L = solve_corridor_grid(rows, cols, clues, seed=None, timeout_ms=7000)
    return L

def border_wall_count(rows: int, cols: int, clues: List[Tuple]) -> int:
    """Compute the number of wall cells located on the outer border."""
    grid, _ = solve_corridor_grid(rows, cols, clues, seed=None, timeout_ms=7000)
    rows_n = len(grid)
    cols_n = len(grid[0]) if rows_n > 0 else 0
    cnt = 0
    for c in range(cols_n):
        cnt += grid[0][c]
        cnt += grid[rows_n-1][c]
    for r in range(1, rows_n-1):
        cnt += grid[r][0]
        cnt += grid[r][cols_n-1]
    return cnt