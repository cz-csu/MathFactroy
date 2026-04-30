# Filename: puzzle_15_5.py
# Rule-variant Sudoku generator and verifier with uniqueness proof and step narration.
# Supports n = g * g where g in {2, 3}, i.e., 4x4 or 9x9, with optional extra rules:
# Base extras: Diagonal mode (0 none, 1 main, 2 both), Anti-knight, Anti-king, Non-consecutive
# New extras: Parity checkerboard (only feasible for even n), Thermo lines, Killer cages, Center cross sum
# Symmetry-breaking (publicly stated): top-left cell fixed to 1

from typing import List, Tuple, Dict, Any, Optional
from random import shuffle, randint, seed, random
from z3 import Solver, Int, And, Distinct, Or, sat, unsat, Sum

# ------------------------------
# Utility formatters (q1 keeps spaces in grid rows; q2 enforces NO spaces)
# ------------------------------
def count_clues(grid: List[List[int]]) -> int:
    n = len(grid)
    return sum(1 for i in range(n) for j in range(n) if grid[i][j] != 0)

def format_grid_output(grid: List[List[int]]) -> str:
    """Format grid as [[row1, row2, ...]] with space-separated entries per row for any n."""
    n = len(grid)
    rows = []
    for i in range(n):
        rows.append(' '.join(str(x) for x in grid[i]))
    return '[[' + ', '.join(rows) + ']]'

def steps_to_text(steps: List[str]) -> str:
    return '\n'.join(steps)

def example_format(n: int) -> str:
    """Construct a generic example string in the required format [[row1, row2, ...]] for size n."""
    rows = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(((i + j) % n) + 1)
        rows.append(' '.join(str(x) for x in row))
    return '[[' + ', '.join(rows) + ']]'

def format_thermos_output(thermos: List[List[Tuple[int, int]]]) -> str:
    """No-space format: [(r1,c1)-(r2,c2)-...;...] using 1-based coords."""
    parts = []
    for path in thermos:
        segs = []
        for (i, j) in path:
            segs.append('({},{})'.format(i + 1, j + 1))
        parts.append('-'.join(segs))
    return '[' + ';'.join(parts) + ']'

def format_cages_output(cages: List[Dict[str, Any]]) -> str:
    """No-space format: {[(r,c)...]=S;...} using 1-based coords."""
    parts = []
    for cg in cages:
        cells = cg['cells']
        s = cg['sum']
        coords = []
        for (i, j) in cells:
            coords.append('({},{})'.format(i + 1, j + 1))
        parts.append('[' + ','.join(coords) + ']=' + str(s))
    return '{' + ';'.join(parts) + '}'

def format_cross_output(cross_cells: List[Tuple[int, int]], cross_sum: int) -> str:
    """No-space format: [(r,c),... ]的和为S with no spaces anywhere."""
    coords = []
    for (i, j) in cross_cells:
        coords.append('({},{})'.format(i + 1, j + 1))
    return '[' + ','.join(coords) + ']的和为' + str(cross_sum)

def structures_text(thermos: List[List[Tuple[int, int]]],
                    cages: List[Dict[str, Any]],
                    cross_cells: List[Tuple[int, int]],
                    cross_sum: Optional[int],
                    parity_on: bool) -> str:
    """Produce a standardized Chinese text of all extras with NO spaces at all."""
    thermo_str = format_thermos_output(thermos) if thermos else '[]'
    cages_str = format_cages_output(cages) if cages else '{}'
    if cross_cells and cross_sum is not None:
        cross_str = format_cross_output(cross_cells, cross_sum)
    else:
        cross_str = '[]的和为0'
    parity_str = 'True' if parity_on else 'False'
    return '温度计列表' + thermo_str + '；杀手笼列表' + cages_str + '；中心十字' + cross_str + '；棋盘奇偶' + parity_str

def structures_example_format() -> str:
    """Example standardized text for extras, NO spaces."""
    return '温度计列表[]；杀手笼列表{}；中心十字[]的和为0；棋盘奇偶False'

# ------------------------------
# Core Z3 builder with variant rules
# ------------------------------
def _build_general_solver(n: int, g: int, diag_mode: int,
                          anti_knight: bool, anti_king: bool, non_consecutive: bool,
                          givens: Optional[List[List[int]]] = None,
                          timeout_ms: Optional[int] = None,
                          anchor_topleft: bool = True,
                          canonical: bool = False,
                          use_parity: bool = False,
                          use_thermo: bool = False,
                          use_killer: bool = False,
                          use_cross: bool = False,
                          thermos: Optional[List[List[Tuple[int, int]]]] = None,
                          cages: Optional[List[Dict[str, Any]]] = None,
                          cross_cells: Optional[List[Tuple[int, int]]] = None,
                          cross_sum: Optional[int] = None) -> Tuple[Solver, List[List[Any]]]:
    assert n == g * g, "n must equal g*g (e.g., 4 or 9)."
    s = Solver()
    if timeout_ms is not None and timeout_ms > 0:
        s.set(timeout=timeout_ms)
    X = [[Int(f"x_{i}_{j}") for j in range(n)] for i in range(n)]

    # Domain: 1..n
    s.add(And([And(1 <= X[i][j], X[i][j] <= n) for i in range(n) for j in range(n)]))

    # Row, Column distinct
    for i in range(n):
        s.add(Distinct([X[i][j] for j in range(n)]))
    for j in range(n):
        s.add(Distinct([X[i][j] for i in range(n)]))

    # g x g subgrid distinct
    for bi in range(0, n, g):
        for bj in range(0, n, g):
            block = [X[bi + di][bj + dj] for di in range(g) for dj in range(g)]
            s.add(Distinct(block))

    # Diagonal constraints
    if diag_mode >= 1:
        main_diag = [X[i][i] for i in range(n)]
        s.add(Distinct(main_diag))
    if diag_mode >= 2:
        anti_diag = [X[i][n - 1 - i] for i in range(n)]
        s.add(Distinct(anti_diag))

    # Anti-knight: knight-move positions not equal
    if anti_knight:
        knight_moves = [(1, 2), (2, 1), (-1, 2), (2, -1), (1, -2), (-2, 1), (-1, -2), (-2, -1)]
        for i in range(n):
            for j in range(n):
                for di, dj in knight_moves:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < n and 0 <= nj < n:
                        s.add(X[i][j] != X[ni][nj])

    # Anti-king: all 8 neighbors not equal
    if anti_king:
        for i in range(n):
            for j in range(n):
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        if di == 0 and dj == 0:
                            continue
                        ni, nj = i + di, j + dj
                        if 0 <= ni < n and 0 <= nj < n:
                            s.add(X[i][j] != X[ni][nj])

    # Non-consecutive: orthogonal neighbors differ not by 1
    if non_consecutive:
        dirs4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        for i in range(n):
            for j in range(n):
                for di, dj in dirs4:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < n and 0 <= nj < n:
                        s.add(And(X[i][j] - X[ni][nj] != 1, X[i][j] - X[ni][nj] != -1))

    # Parity checkerboard: only feasible when n is even (e.g., 4)
    if use_parity and (n % 2 == 0):
        even_vals = [k for k in range(1, n + 1) if k % 2 == 0]
        odd_vals = [k for k in range(1, n + 1) if k % 2 == 1]
        for i in range(n):
            for j in range(n):
                if (i + j) % 2 == 0:
                    s.add(Or([X[i][j] == k for k in even_vals]))
                else:
                    s.add(Or([X[i][j] == k for k in odd_vals]))

    # Thermo lines: strictly increasing along each path
    if use_thermo and thermos:
        for path in thermos:
            for t in range(len(path) - 1):
                i1, j1 = path[t]
                i2, j2 = path[t + 1]
                s.add(X[i1][j1] < X[i2][j2])

    # Killer cages: sum equals target
    if use_killer and cages:
        for cg in cages:
            cells = cg['cells']
            target = cg['sum']
            s.add(Sum([X[i][j] for (i, j) in cells]) == target)

    # Center cross sum: sum equals target
    if use_cross and cross_cells and cross_sum is not None:
        s.add(Sum([X[i][j] for (i, j) in cross_cells]) == cross_sum)

    # Public symmetry-breaking: top-left cell fixed to 1
    if anchor_topleft:
        s.add(X[0][0] == 1)

    # Canonical anchor (internal) to reduce symmetry if no givens (used only when generating full grid)
    if givens is None and canonical:
        for j in range(n):
            s.add(X[0][j] == j + 1)

    # Givens
    if givens is not None:
        for i in range(n):
            for j in range(n):
                if givens[i][j] != 0:
                    s.add(X[i][j] == givens[i][j])

    return s, X

def _model_to_grid(m, X: List[List[Any]], n: int) -> List[List[int]]:
    return [[m.eval(X[i][j]).as_long() for j in range(n)] for i in range(n)]

def _solve_one_general(n: int, g: int, diag_mode: int,
                       anti_knight: bool, anti_king: bool, non_consecutive: bool,
                       givens: Optional[List[List[int]]] = None,
                       timeout_ms: Optional[int] = None,
                       anchor_topleft: bool = True,
                       canonical: bool = False,
                       use_parity: bool = False,
                       use_thermo: bool = False,
                       use_killer: bool = False,
                       use_cross: bool = False,
                       thermos: Optional[List[List[Tuple[int, int]]]] = None,
                       cages: Optional[List[Dict[str, Any]]] = None,
                       cross_cells: Optional[List[Tuple[int, int]]] = None,
                       cross_sum: Optional[int] = None) -> Optional[List[List[int]]]:
    s, X = _build_general_solver(n, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                 givens, timeout_ms=timeout_ms, anchor_topleft=anchor_topleft, canonical=canonical,
                                 use_parity=use_parity, use_thermo=use_thermo, use_killer=use_killer, use_cross=use_cross,
                                 thermos=thermos, cages=cages, cross_cells=cross_cells, cross_sum=cross_sum)
    res = s.check()
    if res != sat:
        return None
    m = s.model()
    return _model_to_grid(m, X, n)

def check_uniqueness_var(puzzle_grid: List[List[int]], g: int, diag_mode: int,
                         anti_knight: bool, anti_king: bool, non_consecutive: bool,
                         use_parity: bool, use_thermo: bool, use_killer: bool, use_cross: bool,
                         thermos: Optional[List[List[Tuple[int, int]]]], cages: Optional[List[Dict[str, Any]]],
                         cross_cells: Optional[List[Tuple[int, int]]], cross_sum: Optional[int],
                         timeout_ms: int = 30000) -> bool:
    """
    Return True if unique, False otherwise.
    Public symmetry-breaking included: top-left cell fixed to 1.
    Treat unknown (timeout) as non-unique to avoid false positives and extra loops.
    """
    n = len(puzzle_grid)
    first = _solve_one_general(n, g, diag_mode, anti_knight, anti_king, non_consecutive,
                               givens=puzzle_grid, timeout_ms=timeout_ms, anchor_topleft=True, canonical=False,
                               use_parity=use_parity and (n % 2 == 0),
                               use_thermo=use_thermo, use_killer=use_killer, use_cross=use_cross,
                               thermos=thermos, cages=cages, cross_cells=cross_cells, cross_sum=cross_sum)
    if first is None:
        return False
    s, X = _build_general_solver(n, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                 givens=puzzle_grid, timeout_ms=timeout_ms, anchor_topleft=True, canonical=False,
                                 use_parity=use_parity and (n % 2 == 0),
                                 use_thermo=use_thermo, use_killer=use_killer, use_cross=use_cross,
                                 thermos=thermos, cages=cages, cross_cells=cross_cells, cross_sum=cross_sum)
    # Require any cell differs from first solution to seek a second solution
    diff = Or([X[i][j] != first[i][j] for i in range(n) for j in range(n)])
    s.add(diff)
    res = s.check()
    if res == unsat:
        return True
    elif res == sat:
        return False
    else:
        # unknown due to timeout or other reason: treat as not proven unique
        return False

# ------------------------------
# Generation helpers
# ------------------------------
def _iter_positions(n: int) -> List[Tuple[int, int]]:
    pos = [(i, j) for i in range(n) for j in range(n)]
    shuffle(pos)
    return pos

def _neighbors4(n: int, i: int, j: int) -> List[Tuple[int, int]]:
    res = []
    for di, dj in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        ni, nj = i + di, j + dj
        if 0 <= ni < n and 0 <= nj < n:
            res.append((ni, nj))
    return res

def _gen_thermos_from_solution(sol: List[List[int]], g: int) -> List[List[Tuple[int, int]]]:
    """Generate very few thermos paths with small length that are strictly increasing on the given solution."""
    seed()
    n = len(sol)
    max_cnt = 1  # cap to 1 for performance
    cnt = randint(1, max_cnt)
    thermos: List[List[Tuple[int, int]]] = []
    tries = 0
    while len(thermos) < cnt and tries < 150:
        i = randint(0, n - 1)
        j = randint(0, n - 1)
        length = randint(3, 4) if n == 9 else 3
        path = [(i, j)]
        for _ in range(length - 1):
            neighs = _neighbors4(n, path[-1][0], path[-1][1])
            shuffle(neighs)
            ok = False
            for ni, nj in neighs:
                if (ni, nj) not in path:
                    path.append((ni, nj))
                    ok = True
                    break
            if not ok:
                break
        if len(path) == length:
            # keep only strictly increasing on solution
            inc = True
            for t in range(len(path) - 1):
                i1, j1 = path[t]
                i2, j2 = path[t + 1]
                if not (sol[i1][j1] < sol[i2][j2]):
                    inc = False
                    break
            if inc:
                thermos.append(path)
        tries += 1
    return thermos

def _gen_killer_cages(sol: List[List[int]]) -> List[Dict[str, Any]]:
    """Generate few small connected cages (2-3 cells), non-overlapping, with sums from solution."""
    seed()
    n = len(sol)
    # Reduce burden: at most 2 cages for 9x9, 1-2 for 4x4
    max_cnt = 2 if n == 9 else 2
    cnt = randint(1, max_cnt)
    used = [[False] * n for _ in range(n)]
    cages: List[Dict[str, Any]] = []
    tries = 0
    while len(cages) < cnt and tries < 600:
        i = randint(0, n - 1)
        j = randint(0, n - 1)  # fixed unbiased selection
        if used[i][j]:
            tries += 1
            continue
        size = randint(2, 3)
        cells = [(i, j)]
        used[i][j] = True
        for _ in range(size - 1):
            neighs = _neighbors4(n, cells[-1][0], cells[-1][1])
            shuffle(neighs)
            added = False
            for ni, nj in neighs:
                if not used[ni][nj]:
                    used[ni][nj] = True
                    cells.append((ni, nj))
                    added = True
                    break
            if not added:
                break
        # If failed to reach desired size, undo and retry
        if len(cells) < size:
            for (ci, cj) in cells:
                used[ci][cj] = False
            tries += 1
            continue
        ssum = sum(sol[ci][cj] for (ci, cj) in cells)
        cages.append({'cells': cells, 'sum': ssum})
        tries += 1
    return cages

def _gen_center_cross(n: int) -> Tuple[List[Tuple[int, int]], int]:
    """Generate a center cross with small set of cells; sum filled later from solution."""
    if n % 2 == 1:
        c = n // 2
        cells = [(c, j) for j in range(n) if j in (c - 1, c, c + 1) and 0 <= j < n] + \
                [(i, c) for i in range(n) if i in (c - 1, c, c + 1) and 0 <= i < n]
        uniq = []
        seen = set()
        for (i, j) in cells:
            if (i, j) not in seen:
                uniq.append((i, j))
                seen.add((i, j))
        return uniq, -1  # sum to be filled later
    else:
        r1, r2 = n // 2 - 1, n // 2
        c1, c2 = n // 2 - 1, n // 2
        cells = [(r1, c1), (r1, c2), (r2, c1), (r2, c2)]
        return cells, -1

def _carve_puzzle_from_solution(sol: List[List[int]], g: int, diag_mode: int,
                                anti_knight: bool, anti_king: bool, non_consecutive: bool,
                                max_clues: int, timeout_ms: int, max_rounds: int,
                                use_parity: bool, use_thermo: bool, use_killer: bool, use_cross: bool,
                                thermos: Optional[List[List[Tuple[int, int]]]],
                                cages: Optional[List[Dict[str, Any]]],
                                cross_cells: Optional[List[Tuple[int, int]]],
                                cross_sum: Optional[int]) -> List[List[int]]:
    """Greedy removal with uniqueness check; stop once clues <= max_clues. Unknown treated as non-unique to revert."""
    n = len(sol)
    puzzle = [row[:] for row in sol]
    # Ensure public anchor retained in puzzle
    puzzle[0][0] = sol[0][0]  # should be 1 due to anchor

    # Greedy passes
    for _ in range(max_rounds):
        positions = _iter_positions(n)
        removed_any = False
        for (i, j) in positions:
            if puzzle[i][j] == 0:
                continue
            # keep top-left given to respect public anchor and reduce symmetry
            if i == 0 and j == 0:
                continue
            temp = puzzle[i][j]
            puzzle[i][j] = 0
            if not check_uniqueness_var(puzzle, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                        use_parity, use_thermo, use_killer, use_cross,
                                        thermos, cages, cross_cells, cross_sum, timeout_ms):
                puzzle[i][j] = temp
            else:
                removed_any = True
                if count_clues(puzzle) <= max_clues:
                    return puzzle
        if not removed_any:
            break
    # Targeted removals with cap
    attempts = 0
    while count_clues(puzzle) > max_clues and attempts < 800:
        i, j = randint(0, n - 1), randint(0, n - 1)
        if puzzle[i][j] == 0 or (i == 0 and j == 0):
            attempts += 1
            continue
        temp = puzzle[i][j]
        puzzle[i][j] = 0
        if not check_uniqueness_var(puzzle, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                    use_parity, use_thermo, use_killer, use_cross,
                                    thermos, cages, cross_cells, cross_sum, timeout_ms):
            puzzle[i][j] = temp
        attempts += 1
    return puzzle

def _basic_reasoning_steps_variant(puzzle: List[List[int]], solution: List[List[int]], g: int,
                                   diag_mode: int, anti_knight: bool, anti_king: bool, non_consecutive: bool,
                                   use_parity: bool, use_thermo: bool, use_killer: bool, use_cross: bool) -> List[str]:
    steps: List[str] = []
    n = len(solution)
    # 基本规则
    steps.append("行列与{}乘{}九宫格约束 全域唯一性推进".format(g, g))
    # 对角线
    if diag_mode == 1:
        steps.append("主对角线各含一到{}且不重复 结合行列与九宫格收缩候选".format(n))
    elif diag_mode == 2:
        steps.append("双对角线各含一到{}且不重复 在两条对角线上同步进行候选排除".format(n))
    # 反马步
    if anti_knight:
        steps.append("反马步约束 国际象棋马步位置不能相同 与九宫格交叉形成强迫")
    # 反国王
    if anti_king:
        steps.append("反国王约束 八邻域相邻格子不能相同 限制局部重复")
    # 非连续
    if non_consecutive:
        steps.append("非连续相邻约束 上下左右相邻的两个数不能相差1")
    # 奇偶棋盘（仅在偶数阶可能启用）
    if use_parity and (n % 2 == 0):
        steps.append("棋盘奇偶约束 左上角为黑格 黑格取偶数 白格取奇数 用于初期强力排除")
    # 温度计
    if use_thermo:
        steps.append("温度计规则 从头到尾严格递增 各温度计沿路径单调提升 收紧候选")
    # 杀手笼
    if use_killer:
        steps.append("杀手笼规则 每个笼内数字和等于给定值 与行列唯一性联动构成强制")
    # 中心十字
    if use_cross:
        steps.append("中心十字和规则 指定十字位置之和固定 与对角线及棋盘约束协同")
    # 固定左上角值
    steps.append("左上角固定为 1 与其他规则协同降低同构解空间")
    # 中心或中部
    if n % 2 == 1:
        center_val = solution[n // 2][n // 2]
        steps.append("对角线交点 r{}c{} 与周边规则联动 最终唯一确定为 {}".format(n // 2 + 1, n // 2 + 1, center_val))
    else:
        steps.append("中部四格受多重规则共同约束 通过候选同步收缩形成强制填数")
    # 行列唯一位置
    steps.append("当某行或某列某数字只剩一个位置时立即填入 推进解空间")
    # 完成
    steps.append("重复候选消去与唯一位置原则 最终完成全盘求解 且解唯一")
    return steps

# ------------------------------
# Public operators for YAML
# ------------------------------
def choose_rule_flags(n: int, g: int) -> Dict[str, Any]:
    """Choose a rule set; enforce at least one depth-enhancing rule; include new extras with capped concurrency."""
    seed()
    # Diagonal mode: ensure >=1 on 4x4; weighted on 9x9
    r = random()
    if n == 4:
        diag_mode = 1 if r < 0.6 else 2
    else:
        if r < 0.55:
            diag_mode = 2
        elif r < 0.85:
            diag_mode = 1
        else:
            diag_mode = 0

    # Size-aware toggles (probabilities)
    p_knight = 0.40 if n == 9 else 0.28
    p_king = 0.35 if n == 9 else 0.30
    p_noncon = 0.38 if n == 9 else 0.35
    anti_knight = (random() < p_knight)
    anti_king = (random() < p_king)
    non_consecutive = (random() < p_noncon)

    # New extras probabilities
    p_parity = 0.25  # only applicable when n even
    p_thermo = 0.30 if n == 9 else 0.30
    p_killer = 0.32 if n == 9 else 0.32
    p_cross = 0.28 if n == 9 else 0.24
    use_parity = (n % 2 == 0) and (random() < p_parity)
    use_thermo = (random() < p_thermo)
    use_killer = (random() < p_killer)
    use_cross = (random() < p_cross)

    # Ensure at least one depth rule beyond diagonals remains
    if not (anti_knight or non_consecutive or use_cross or (use_parity and (n % 2 == 0)) or use_thermo or use_killer):
        non_consecutive = True

    # Avoid thermo + killer heavy combo; prefer at most one of them
    if use_thermo and use_killer:
        if random() < 0.5:
            use_killer = False
        else:
            use_thermo = False

    # Cap extras count to control solver burden
    extras = [anti_knight, anti_king, non_consecutive, use_parity, use_thermo, use_killer, use_cross]
    limit = 2 if n == 9 else 2
    # Prioritized turn-off order: parity -> killer -> thermo -> cross -> anti_king -> anti_knight -> non_consecutive
    order = [3, 5, 4, 6, 1, 0, 2]
    on_count = sum(1 for b in extras if b)
    if on_count > limit:
        for idx in order:
            if extras[idx] and on_count > limit:
                extras[idx] = False
                on_count -= 1
    # Safety: keep at least one depth enhencer on
    if not any(extras):
        extras[2] = True
    anti_knight, anti_king, non_consecutive, use_parity, use_thermo, use_killer, use_cross = extras[:7]

    return {
        "diag_mode": diag_mode,
        "anti_knight": anti_knight,
        "anti_king": anti_king,
        "non_consecutive": non_consecutive,
        "use_parity": use_parity,
        "use_thermo": use_thermo,
        "use_killer": use_killer,
        "use_cross": use_cross
    }

def choose_max_clues_variant(n: int, diag_mode: int, anti_knight: bool, anti_king: bool,
                             non_consecutive: bool, use_parity: bool, use_thermo: bool,
                             use_killer: bool, use_cross: bool) -> int:
    """Choose an upper bound for clues based on n and rule strength. Higher bound reduces verification time."""
    seed()
    base_lo, base_hi = (30, 40) if n == 9 else (6, 8)
    strength = 0
    if diag_mode == 1: strength += 1
    if diag_mode == 2: strength += 2
    if anti_knight: strength += 1
    if anti_king: strength += 1
    if non_consecutive: strength += 1
    if use_parity and (n % 2 == 0): strength += 1
    if use_thermo: strength += 2
    if use_killer: strength += 2
    if use_cross: strength += 1
    adjust = min(4, strength)
    lo = max(6, base_lo - adjust)
    hi = max(lo + 1, base_hi - max(0, adjust - 1))
    if n == 9:
        lo = max(lo, 28)
    return randint(lo, hi)

def rule_desc_text(n: int, diag_mode: int, anti_knight: bool, anti_king: bool, non_consecutive: bool,
                   use_parity: bool, use_thermo: bool, use_killer: bool, use_cross: bool,
                   thermos: Optional[List[List[Tuple[int, int]]]],
                   cages: Optional[List[Dict[str, Any]]],
                   cross_cells: Optional[List[Tuple[int, int]]],
                   cross_sum: Optional[int]) -> str:
    """Compose human-readable Chinese description for selected rules without English quotes.
       Always summarize four-part structures to ensure q2 is derivable from the text.
    """
    parts: List[str] = []
    gside = 2 if n == 4 else 3
    parts.append("每一行每一列以及每个{}乘{}九宫格均包含一到{}且不重复".format(gside, gside, n))
    if diag_mode == 1:
        parts.append("主对角线各包含一到{}且不重复".format(n))
    elif diag_mode == 2:
        parts.append("两条主对角线各包含一到{}且不重复".format(n))
    if anti_knight:
        parts.append("反马步约束 即相距一个马步的两个格子上的数字不能相同")
    if anti_king:
        parts.append("反国王约束 即任意相邻含斜对角的两格不能相同")
    if non_consecutive:
        parts.append("非连续相邻 即上下左右相邻两格上的数字不能相差1")
    parts.append("左上角格固定为1")
    if use_parity and (n % 2 == 0):
        parts.append("棋盘奇偶约束 左上角为黑格 黑格取偶数 白格取奇数")
    parts.append("结构坐标说明 坐标以行列从1开始编号 括号表示 例如1行1列记作(1,1)")
    thermo_str = format_thermos_output(thermos) if (thermos and use_thermo) else '[]'
    cages_str = format_cages_output(cages) if (cages and use_killer) else '{}'
    cross_str = format_cross_output(cross_cells, cross_sum) if (use_cross and cross_cells and cross_sum is not None) else '[]的和为0'
    parity_str = 'True' if use_parity and (n % 2 == 0) else 'False'
    parts.append("附加结构提示 温度计列表为 {}；杀手笼列表为 {}；中心十字为 {}；棋盘奇偶为 {}".format(
        thermo_str, cages_str, cross_str, parity_str
    ))
    return "；".join(parts)

def generate_rule_variant_sudoku(n: int, g: int, diag_mode: int,
                                 anti_knight: bool, anti_king: bool, non_consecutive: bool,
                                 use_parity: bool, use_thermo: bool, use_killer: bool, use_cross: bool,
                                 max_clues: int, timeout_ms: int, carve_rounds: int) -> Dict[str, Any]:
    """
    Generate a rule-variant Sudoku puzzle under selected rules.
    Returns dict with keys: 'puzzle', 'solution', 'steps', 'thermos', 'cages', 'parity', 'cross_cells', 'cross_sum'.
    Includes fallback to lighter rule sets when performance is poor.
    Public symmetry-breaking (top-left=1) applied in all solves.
    """
    assert n == g * g, "Only n=g*g supported."
    seed()
    # Solve a complete grid directly with base rules (include public anchor)
    tries = 0
    sol: Optional[List[List[int]]] = None
    while tries < 6 and sol is None:
        canonical = (tries % 2 == 0)
        sol = _solve_one_general(n, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                 givens=None, timeout_ms=timeout_ms, anchor_topleft=True, canonical=canonical)
        tries += 1
    if sol is None:
        sol = _solve_one_general(n, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                 givens=None, timeout_ms=2 * timeout_ms, anchor_topleft=True, canonical=True)
        if sol is None:
            sol = _solve_one_general(n, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                     givens=None, timeout_ms=2 * timeout_ms, anchor_topleft=True, canonical=False)
    if sol is None:
        raise RuntimeError("Failed to generate a complete Sudoku solution under selected rules.")

    # Generate structures
    thermos: List[List[Tuple[int, int]]] = _gen_thermos_from_solution(sol, g) if use_thermo else []
    cages: List[Dict[str, Any]] = _gen_killer_cages(sol) if use_killer else []
    cross_cells, cross_sum = ([], None)
    if use_cross:
        cells, _ = _gen_center_cross(n)
        cross_cells = cells
        cross_sum = sum(sol[i][j] for (i, j) in cells)

    # Carve puzzle with uniqueness check including full extras
    tries_p = 0
    current_use_parity = use_parity and (n % 2 == 0)
    current_use_thermo = use_thermo
    current_use_killer = use_killer
    current_use_cross = use_cross
    current_thermos = thermos
    current_cages = cages
    current_cross_cells = cross_cells
    current_cross_sum = cross_sum

    while True:
        puzzle = _carve_puzzle_from_solution(sol, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                             max_clues, timeout_ms, max_rounds=carve_rounds,
                                             use_parity=current_use_parity, use_thermo=current_use_thermo,
                                             use_killer=current_use_killer, use_cross=current_use_cross,
                                             thermos=current_thermos, cages=current_cages,
                                             cross_cells=current_cross_cells, cross_sum=current_cross_sum)
        if count_clues(puzzle) <= max_clues and check_uniqueness_var(puzzle, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                                                     current_use_parity, current_use_thermo, current_use_killer, current_use_cross,
                                                                     current_thermos, current_cages, current_cross_cells, current_cross_sum, timeout_ms):
            steps = _basic_reasoning_steps_variant(puzzle, sol, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                                   current_use_parity, current_use_thermo, current_use_killer, current_use_cross)
            return {
                "puzzle": puzzle,
                "solution": sol,
                "steps": steps,
                "thermos": current_thermos,
                "cages": current_cages,
                "parity": current_use_parity,
                "cross_cells": current_cross_cells,
                "cross_sum": current_cross_sum
            }
        tries_p += 1
        # Fallback: after several attempts, lighten rule set to ensure generation within time
        if tries_p == 8:
            current_use_parity = False
        elif tries_p == 12:
            current_use_thermo = False
            current_use_killer = False
            current_thermos = []
            current_cages = []
        elif tries_p == 16:
            current_use_cross = False
            current_cross_cells = []
            current_cross_sum = None
        elif tries_p >= 20:
            sol = _solve_one_general(n, g, diag_mode, anti_knight, anti_king, non_consecutive,
                                     givens=None, timeout_ms=timeout_ms, anchor_topleft=True, canonical=True)
            tries_p = 0