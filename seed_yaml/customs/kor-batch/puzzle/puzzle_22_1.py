# puzzle_22_5.py
import random
from typing import List, Tuple, Optional

# 箭头到方向的映射
ARROW_MAP = {
    '→': (0, 1),
    '←': (0, -1),
    '↑': (-1, 0),
    '↓': (1, 0),
    '↗': (-1, 1),
    '↖': (-1, -1),
    '↘': (1, 1),
    '↙': (1, -1),
}

def _token_has(token: str, ch: str) -> bool:
    return ch in token

def _get_arrow_dir_any(token: str) -> Tuple[int, int]:
    # 从右向左找最后一个箭头字符
    for ch in reversed(token):
        if ch in ARROW_MAP:
            return ARROW_MAP[ch]
    raise ValueError(f"No arrow found in token {token}")

def _find_pos(grid: List[List[str]], ch: str) -> Tuple[int, int]:
    for i, row in enumerate(grid):
        for j, t in enumerate(row):
            if _token_has(t, ch):
                return (i, j)
    raise ValueError(f"Token {ch} not found")

def _count_token(grid: List[List[str]], ch: str) -> int:
    return sum(1 for row in grid for t in row if _token_has(t, ch))

def _in_bounds(r: int, c: int, R: int, C: int) -> bool:
    return 0 <= r < R and 0 <= c < C

def _make_dir_sets(dirs_mode: int):
    """返回允许的方向集合及相应字符集合与方向到字符映射"""
    if dirs_mode == 4:
        allowed_dirs = [(0,1),(0,-1),(-1,0),(1,0)]
        allowed_chars = ['→','←','↑','↓']
    else:
        allowed_dirs = [(0,1),(0,-1),(-1,0),(1,0),(-1,1),(-1,-1),(1,1),(1,-1)]
        allowed_chars = ['→','←','↑','↓','↗','↖','↘','↙']
    dir_to_arrow = {d: ch for ch, d in ARROW_MAP.items() if d in allowed_dirs}
    return allowed_dirs, allowed_chars, dir_to_arrow

def _get_any_arrow_char(token: str, allowed_chars: List[str]) -> str:
    # 若已有箭头，则保留；否则随机选一个允许的箭头字符
    for ch in reversed(token):
        if ch in allowed_chars:
            return ch
    return random.choice(allowed_chars)

def _build_self_avoiding_path(start: Tuple[int,int], R: int, C: int, turns: int, allowed_dirs: List[Tuple[int,int]], max_attempts: int = 500) -> Optional[List[Tuple[int,int]]]:
    """
    在允许的方向集合内构建自不交路径，包含确切的 turns 次方向改变。
    返回包含起点到终点的坐标列表；失败则返回 None。
    """
    for _ in range(max_attempts):
        r, c = start
        path = [(r, c)]
        prev_dir = random.choice(allowed_dirs)
        segs = turns + 1
        ok = True
        visited = {start}
        for seg in range(segs):
            seg_len = random.randint(1, max(1, (R + C)//2))
            for _step in range(seg_len):
                nr, nc = r + prev_dir[0], c + prev_dir[1]
                if not _in_bounds(nr, nc, R, C):
                    ok = False
                    break
                if (nr, nc) in visited:
                    ok = False
                    break
                r, c = nr, nc
                visited.add((r, c))
                path.append((r, c))
            if not ok:
                break
            if seg < segs - 1:
                choices = [d for d in allowed_dirs if d != prev_dir]
                if not choices:
                    ok = False
                    break
                prev_dir = random.choice(choices)
        if ok and len(path) >= turns + 2:
            return path
    return None

def _compose_grid(R: int, C: int, path: List[Tuple[int,int]], portal_usage: str, obs_num: int, allowed_dirs: List[Tuple[int,int]], allowed_chars: List[str], dir_to_arrow: dict) -> List[List[str]]:
    """
    按给定路径、传送使用策略与障碍数生成网格。
    portal_usage: 'on_path_once' 或 'off_path'
    规则对齐说明：
      - 进入 A 或 B 的当下不读取该格箭头，立即传送至另一传送门
      - 到达后再读取到达格箭头，作为后续移动方向
      - 若 portal_counts_turn 为真，则以到达格箭头与传送前方向比较计拐点
    """
    grid = [['' for _ in range(C)] for _ in range(R)]

    S = path[0]
    E = path[-1]

    A = None
    B = None
    if portal_usage == 'on_path_once' and len(path) >= 4:
        # 将 A 放在某个中间格，将 B 放在其后相邻一格，确保真实行走仅触发一次传送
        split_idx = random.randint(1, len(path) - 2)
        A = path[split_idx]
        B = path[split_idx + 1]

    def dir_to(next_cell, curr_cell):
        dr = next_cell[0] - curr_cell[0]
        dc = next_cell[1] - curr_cell[1]
        return (dr, dc)

    # 放置路径箭头（每格指向下一格）
    for idx in range(len(path) - 1):
        curr = path[idx]
        nxt = path[idx + 1]
        d = dir_to(nxt, curr)
        arrow = dir_to_arrow.get(d, random.choice(allowed_chars))
        cr, cc = curr
        if curr == S:
            grid[cr][cc] = 'S' + arrow
        elif grid[cr][cc] == '':
            grid[cr][cc] = arrow

    # 设置终点 E
    er, ec = E
    if grid[er][ec] == '':
        grid[er][ec] = 'E' + random.choice(allowed_chars)
    else:
        if 'E' not in grid[er][ec]:
            ar = _get_any_arrow_char(grid[er][ec], allowed_chars)
            grid[er][ec] = 'E' + ar

    # 中间路径格校正；A 与 B 特殊处理
    for idx in range(1, len(path) - 1):
        curr = path[idx]
        cr, cc = curr
        if curr == E or curr == S:
            continue
        if portal_usage == 'on_path_once' and A is not None and curr == A:
            grid[cr][cc] = 'A' + random.choice(allowed_chars)
            continue
        if portal_usage == 'on_path_once' and B is not None and curr == B:
            try:
                bpos = path.index(B)
                if bpos < len(path) - 1:
                    nxt = path[bpos + 1]
                    d = dir_to(nxt, B)
                    arrow = dir_to_arrow.get(d, random.choice(allowed_chars))
                else:
                    arrow = random.choice(allowed_chars)
            except ValueError:
                arrow = random.choice(allowed_chars)
            grid[cr][cc] = 'B' + arrow
            continue
        try:
            pos = path.index(curr)
            nxt = path[pos + 1]
            d = dir_to(nxt, curr)
            arrow = dir_to_arrow.get(d, random.choice(allowed_chars))
        except Exception:
            arrow = random.choice(allowed_chars)
        grid[cr][cc] = arrow

    # 若传送不位于路径，则将 A、B 放在非路径处
    if portal_usage != 'on_path_once':
        free_cells = [(r, c) for r in range(R) for c in range(C) if (r, c) not in set(path)]
        random.shuffle(free_cells)
        if len(free_cells) >= 2:
            A = free_cells[0]
            B = free_cells[1]
        else:
            candidate = [(r, c) for r in range(R) for c in range(C) if (r, c) not in {S, E}]
            A, B = candidate[0], candidate[1]
        ar, ac = A
        br, bc = B
        grid[ar][ac] = 'A' + random.choice(allowed_chars)
        grid[br][bc] = 'B' + random.choice(allowed_chars)
    else:
        if A is not None:
            ar, ac = A
            if grid[ar][ac] == '' or 'A' not in grid[ar][ac]:
                grid[ar][ac] = 'A' + random.choice(allowed_chars)
        if B is not None:
            br, bc = B
            archar = _get_any_arrow_char(grid[br][bc], allowed_chars) if grid[br][bc] else random.choice(allowed_chars)
            grid[br][bc] = 'B' + archar

    # 起点 S 保证箭头正确
    sr, sc = S
    if grid[sr][sc] == '' or 'S' not in grid[sr][sc]:
        if len(path) >= 2:
            d = (path[1][0] - sr, path[1][1] - sc)
            arrow = dir_to_arrow.get(d, random.choice(allowed_chars))
        else:
            arrow = random.choice(allowed_chars)
        grid[sr][sc] = 'S' + arrow

    # 未标记格填充随机箭头
    for r in range(R):
        for c in range(C):
            if grid[r][c] == '':
                grid[r][c] = random.choice(allowed_chars)

    # 放置障碍 '#' 于非路径非特殊格
    specials_cells = {S, E}
    if A is not None: specials_cells.add(A)
    if B is not None: specials_cells.add(B)
    candidates = [(r, c) for r in range(R) for c in range(C) if (r, c) not in set(path) and (r, c) not in specials_cells]
    random.shuffle(candidates)
    k = min(obs_num, len(candidates))
    for i in range(k):
        r, c = candidates[i]
        grid[r][c] = '#'

    return grid

def _simulate_turn_labels(grid: List[List[str]], portal_counts_turn: bool) -> Tuple[List[List[int]], int, bool]:
    """
    模拟路径与拐点标注：
      - 初始方向由 S 格箭头确定，S 格箭头仅用于第一步
      - 每次进入新格后（包括通过传送到达的格），若该格箭头与进入前方向不同，则在当前格标注新的拐点序号
      - 若进入 A 或 B 则不在该格读取箭头与计拐点，而是瞬间传送至另一传送门，到达后读取到达格箭头；若 portal_counts_turn 为真，则在到达格判定拐点
      - 到达终点 E 立即停止，不在 E 格进行拐点判断与标注
    返回：标注矩阵、拐点总数、是否到达终点 E
    """
    R = len(grid)
    C = len(grid[0]) if R > 0 else 0
    labels = [[0 for _ in range(C)] for _ in range(R)]

    try:
        sr, sc = _find_pos(grid, 'S')
        _ = _find_pos(grid, 'E')
        ar, ac = _find_pos(grid, 'A')
        br, bc = _find_pos(grid, 'B')
    except Exception:
        return labels, 0, False

    prev_dir = _get_arrow_dir_any(grid[sr][sc])
    r, c = sr, sc
    turn_idx = 0
    steps = 0
    max_steps = R * C * 20
    reached_E = False

    while steps < max_steps:
        nr, nc = r + prev_dir[0], c + prev_dir[1]
        if not (0 <= nr < R and 0 <= nc < C):
            return labels, turn_idx, False
        tok = grid[nr][nc]
        if tok == '#':
            return labels, turn_idx, False

        teleported = False
        if _token_has(tok, 'A') or _token_has(tok, 'B'):
            if _token_has(tok, 'A'):
                r, c = br, bc
            else:
                r, c = ar, ac
            teleported = True
            curr_dir = _get_arrow_dir_any(grid[r][c])
        else:
            r, c = nr, nc
            curr_dir = _get_arrow_dir_any(grid[r][c])

        if _token_has(grid[r][c], 'E'):
            reached_E = True
            break

        if teleported:
            if portal_counts_turn and (curr_dir != prev_dir):
                turn_idx += 1
                labels[r][c] = turn_idx
        else:
            if curr_dir != prev_dir:
                turn_idx += 1
                labels[r][c] = turn_idx

        prev_dir = curr_dir
        steps += 1

    return labels, turn_idx, reached_E

def solve_portal_turns(grid: List[List[str]], portal_counts_turn: bool = True) -> str:
    """
    计算拐点标号矩阵的字符串表示。
    返回格式：[[第1行用空格分隔, 第2行用空格分隔, ..., 第N行]]
    E 格不进行拐点判断与标注。
    """
    labels, _, reached = _simulate_turn_labels(grid, portal_counts_turn)
    if not reached:
        raise ValueError("Invalid grid: path does not reach E")
    rows_str = []
    for row in labels:
        rows_str.append(' '.join(str(x) for x in row))
    return '[[' + ', '.join(rows_str) + ']]'

def get_turn_count(grid: List[List[str]], portal_counts_turn: bool = True) -> int:
    """
    返回拐点总数（整数）。若未达终点则抛出异常。
    E 格不进行拐点判断与标注。
    """
    _, turn_count, reached = _simulate_turn_labels(grid, portal_counts_turn)
    if not reached:
        raise ValueError("Invalid grid: path does not reach E")
    return turn_count

def assert_unique_labels(grid: List[List[str]], portal_counts_turn: bool = True, min_turns: Optional[int] = None, max_turns: Optional[int] = None) -> bool:
    """
    唯一性验证：
    - S、E、A、B各恰好出现一次
    - 路径必须到达终点 E
    - 可选地检查拐点总数是否在 [min_turns, max_turns] 区间内（按题面口径）
    - 箭头与传送驱动下移动是确定性的，路径唯一，矩阵唯一
    """
    if _count_token(grid, 'S') != 1:
        return False
    if _count_token(grid, 'E') != 1:
        return False
    if _count_token(grid, 'A') != 1:
        return False
    if _count_token(grid, 'B') != 1:
        return False

    labels, turn_count, reached = _simulate_turn_labels(grid, portal_counts_turn)
    if not reached:
        return False
    if (min_turns is not None) and (max_turns is not None):
        if not (min_turns <= turn_count <= max_turns):
            return False
    return True

def count_teleports_on_path(grid: List[List[str]]) -> int:
    """
    统计真实行走过程中触发传送的次数（踏入A或B时发生）。
    若未能到达E，返回-1。
    """
    R = len(grid)
    if R == 0:
        return -1
    try:
        sr, sc = _find_pos(grid, 'S')
        ar, ac = _find_pos(grid, 'A')
        br, bc = _find_pos(grid, 'B')
        _ = _find_pos(grid, 'E')
    except Exception:
        return -1

    prev_dir = _get_arrow_dir_any(grid[sr][sc])
    r, c = sr, sc
    steps = 0
    max_steps = R * len(grid[0]) * 20
    teleports = 0

    while steps < max_steps:
        nr, nc = r + prev_dir[0], c + prev_dir[1]
        if not _in_bounds(nr, nc, R, len(grid[0])):
            return -1
        tok = grid[nr][nc]
        if tok == '#':
            return -1

        if _token_has(tok, 'A') or _token_has(tok, 'B'):
            teleports += 1
            if _token_has(tok, 'A'):
                r, c = br, bc
            else:
                r, c = ar, ac
            curr_dir = _get_arrow_dir_any(grid[r][c])
        else:
            r, c = nr, nc
            curr_dir = _get_arrow_dir_any(grid[r][c])

        if _token_has(grid[r][c], 'E'):
            return teleports

        prev_dir = curr_dir
        steps += 1

    return -1

def assert_portal_usage_consistency(grid: List[List[str]], expect_keyword: str) -> bool:
    """
    当 expect_keyword == 'on_path_once' 时，要求真实传送次数 == 1；
    当 expect_keyword == 'off_path' 时，要求真实传送次数 == 0。
    """
    t = count_teleports_on_path(grid)
    if t < 0:
        return False
    if expect_keyword == 'on_path_once':
        return t == 1
    return t == 0

def gen_portal_grid(n_rows: int, n_cols: int, obs_num: int, min_turns: int, max_turns: int, portal_counts_turn: bool, portal_usage: str, dirs_mode: int) -> List[List[str]]:
    """
    生成包含 S、E、A、B、箭头与障碍的网格。
    参数：
      - n_rows, n_cols：网格大小
      - obs_num：障碍数量上限
      - min_turns, max_turns：要求的拐点范围（按 portal_counts_turn 口径）
      - portal_counts_turn：传送是否计为拐点
      - portal_usage：'on_path_once' 表示路径中会经过传送一次；'off_path' 表示传送门位于路径外
      - dirs_mode：4 或 8，控制允许的箭头方向集合
    """
    if n_rows < 3 or n_cols < 3:
        raise ValueError("Grid too small")
    if min_turns < 0:
        min_turns = 0
    if max_turns < min_turns:
        max_turns = min_turns

    allowed_dirs, allowed_chars, dir_to_arrow = _make_dir_sets(dirs_mode)

    R, C = n_rows, n_cols
    attempts = 800
    for _ in range(attempts):
        t = random.randint(min_turns, max_turns)
        sr, sc = random.randrange(R), random.randrange(C)
        if portal_usage == 'on_path_once':
            path1 = _build_self_avoiding_path((sr, sc), R, C, max(0, t - 1), allowed_dirs)
            if path1 is None or len(path1) < 2:
                continue
            occupied = set(path1)
            free = [(r, c) for r in range(R) for c in range(C) if (r, c) not in occupied]
            if not free:
                continue
            bstart = random.choice(free)
            t2 = max(0, t - max(0, len(path1) // 5) - 1)
            path2 = None
            for _try in range(100):
                cand = _build_self_avoiding_path(bstart, R, C, t2, allowed_dirs)
                if cand is None:
                    continue
                if set(cand).isdisjoint(occupied):
                    path2 = cand
                    break
            if path2 is None or len(path2) < 2:
                continue
            final_path = path1 + path2
            grid = _compose_grid(R, C, final_path, portal_usage='on_path_once', obs_num=obs_num, allowed_dirs=allowed_dirs, allowed_chars=allowed_chars, dir_to_arrow=dir_to_arrow)
        else:
            path = _build_self_avoiding_path((sr, sc), R, C, t, allowed_dirs)
            if path is None or len(path) < 2:
                continue
            grid = _compose_grid(R, C, path, portal_usage='off_path', obs_num=obs_num, allowed_dirs=allowed_dirs, allowed_chars=allowed_chars, dir_to_arrow=dir_to_arrow)

        # 按题面口径进行模拟验证与一致性校验
        _, turn_count, reached = _simulate_turn_labels(grid, portal_counts_turn=portal_counts_turn)
        if not reached:
            continue
        if not (min_turns <= turn_count <= max_turns):
            continue
        if not assert_portal_usage_consistency(grid, portal_usage):
            continue
        if not assert_unique_labels(grid, portal_counts_turn, min_turns, max_turns):
            continue
        return grid

    # 兜底：按 portal_usage 生成简化路径，仍保证到达E、拐点区间、一致性与唯一性
    for _ in range(400):
        sr, sc = random.randrange(R), random.randrange(C)
        if portal_usage == 'on_path_once':
            # 两段不相交路径拼接，触发一次传送
            t1 = random.randint(0, max(1, (R + C)//3))
            path1 = _build_self_avoiding_path((sr, sc), R, C, t1, allowed_dirs)
            if path1 is None or len(path1) < 2:
                continue
            occupied = set(path1)
            free = [(r, c) for r in range(R) for c in range(C) if (r, c) not in occupied]
            if not free:
                continue
            bstart = random.choice(free)
            t2 = random.randint(0, max(1, (R + C)//3))
            path2 = None
            for _try in range(120):
                cand = _build_self_avoiding_path(bstart, R, C, t2, allowed_dirs)
                if cand and set(cand).isdisjoint(occupied):
                    path2 = cand
                    break
            if path2 is None or len(path2) < 2:
                continue
            full_path = path1 + path2
            grid = _compose_grid(R, C, full_path, portal_usage='on_path_once', obs_num=max(0, obs_num//2), allowed_dirs=allowed_dirs, allowed_chars=allowed_chars, dir_to_arrow=dir_to_arrow)
        else:
            t = random.randint(0, max(1, (R + C)//2))
            path = _build_self_avoiding_path((sr, sc), R, C, t, allowed_dirs)
            if path is None or len(path) < 2:
                continue
            grid = _compose_grid(R, C, path, portal_usage='off_path', obs_num=max(0, obs_num//2), allowed_dirs=allowed_dirs, allowed_chars=allowed_chars, dir_to_arrow=dir_to_arrow)

        labels, turn_count, reached = _simulate_turn_labels(grid, portal_counts_turn=portal_counts_turn)
        if not reached:
            continue
        if not (min_turns <= turn_count <= max_turns):
            continue
        if not assert_portal_usage_consistency(grid, portal_usage):
            continue
        if not assert_unique_labels(grid, portal_counts_turn, min_turns, max_turns):
            continue
        return grid

    raise RuntimeError("Failed to generate a valid grid within attempts")

# --------------------
# 供YAML调用的辅助custom_operator（避免在YAML中使用内置函数）
# --------------------
def choose_dirs_mode() -> int:
    return random.choice([4, 8])

def choose_portal_usage() -> bool:
    # 适度提高出现“路径经过一次传送”的概率
    return random.random() < 0.7

def compute_max_turns(min_turns: int) -> int:
    return min_turns + random.randint(2, 4)

def compute_obs_num(n_rows: int, n_cols: int, obs_density_percent: int) -> int:
    return ((n_rows * n_cols) * obs_density_percent) // 100

def format_rows_text(grid: List[List[str]], n_rows: int) -> str:
    # 行之间以中文分号；连接
    lines = []
    for i in range(n_rows):
        lines.append('第' + str(i + 1) + '行 ' + ' '.join(grid[i]))
    return '； '.join(lines)

def make_dirs_text(dirs_mode: int) -> str:
    return str(dirs_mode) + '方向移动'

def make_legend_text(dirs_mode: int) -> str:
    return '→ ← ↑ ↓' if dirs_mode == 4 else '→ ← ↑ ↓ ↗ ↖ ↘ ↙'

def get_portal_rule_text(portal_counts_turn: bool) -> str:
    return '传送也算拐点' if portal_counts_turn else '传送不算拐点'

def make_portal_usage_text(use_portal_on_path: bool) -> str:
    return '路径会经过一次传送' if use_portal_on_path else '路径不会经过传送但网格中仍可能出现传送门'

def make_size_text(n_rows: int, n_cols: int) -> str:
    return str(n_rows) + '行' + str(n_cols) + '列'

def to_usage_keyword(use_portal_on_path: bool) -> str:
    return 'on_path_once' if use_portal_on_path else 'off_path'

def make_matrix_example_text() -> str:
    # 与solve_portal_turns返回格式一致的简例（示例基于2行2列）
    return '[[0 0, 0 0]]'

def make_matrix_format_text() -> str:
    return '每行用空格分隔 行与行之间用英文逗号和一个空格分隔 整体用双方括号包裹 数字之间使用单个空格'

def make_grid_safety_text() -> str:
    return '本题保证路径不会越界且不会进入障碍'

def make_portal_turn_rule_text() -> str:
    return '若本步踏入A或B则立即传送至另一端 在到达格读取该格箭头 并将拐点判断与标注发生在到达格进入时'

def make_row_prefix_note_text() -> str:
    return '题面中每行的第i行前缀仅为阅读辅助 不属于网格数据的一部分'

def make_cell_example_text(dirs_mode: int) -> str:
    if dirs_mode == 4:
        return '如S→ A↓ B↑ E←'
    else:
        return '如S→ A↘ B↗ E↓'

def assert_matrix_shape_str(ans_str: str, n_rows: int, n_cols: int) -> bool:
    """
    校验solve_portal_turns生成的矩阵字符串是否与尺寸一致：
    - 必须以[[开头、]]结尾
    - 行之间用', '分隔
    - 每行数字使用单个空格分隔
    """
    if not (isinstance(ans_str, str) and ans_str.startswith('[[') and ans_str.endswith(']]')):
        return False
    core = ans_str[2:-2]
    if core == '':
        return n_rows == 0 and n_cols == 0
    rows = core.split(', ')
    if len(rows) != n_rows:
        return False
    for r in rows:
        if r == '':
            return False
        items = r.split(' ')
        if len(items) != n_cols:
            return False
        for x in items:
            if not (x.lstrip('-').isdigit()):
                return False
    return True

def assert_labels_count(ans_str: str, n_rows: int, n_cols: int, grid: List[List[str]], portal_counts_turn: bool) -> bool:
    """
    校验：矩阵非零标注数量应等于根据网格计算的总拐点数。
    """
    if not assert_matrix_shape_str(ans_str, n_rows, n_cols):
        return False
    # 解析矩阵字符串
    core = ans_str[2:-2]
    rows = core.split(', ')
    cnt = 0
    for r in rows:
        items = r.split(' ')
        for x in items:
            try:
                v = int(x)
            except Exception:
                return False
            if v != 0:
                cnt += 1
    try:
        true_cnt = get_turn_count(grid, portal_counts_turn)
    except Exception:
        return False
    return cnt == true_cnt