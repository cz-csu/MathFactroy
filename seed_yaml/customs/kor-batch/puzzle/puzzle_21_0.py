# puzzle_21_0.py
# 扫雷题生成辅助函数：一致性种子生成、棋盘同构变换与隐藏、显示格式化（无英文引号）、索引选取
# 同时支持对角线类型选择、棋盘奇偶格选择、局部2x2区块选择、环形区域、马步集合、十字形区域等多样化提示

import random
from typing import List, Tuple, Any, Dict, Set

# ---------- 基础网格变换工具 ----------
def rotate_grid_90(g: List[List[Any]]) -> List[List[Any]]:
    n = len(g)
    return [[g[n - 1 - j][i] for j in range(n)] for i in range(n)]

def flip_grid(g: List[List[Any]], mode: str) -> List[List[Any]]:
    if mode == 'h':
        return [list(reversed(row)) for row in g]
    elif mode == 'v':
        return list(reversed(g))
    else:
        return g

def apply_transform(grid: List[List[Any]], rot_k: int, flip_mode: Any) -> List[List[Any]]:
    g = [row[:] for row in grid]
    for _ in range(rot_k % 4):
        g = rotate_grid_90(g)
    if flip_mode in ('h', 'v'):
        g = flip_grid(g, flip_mode)
    return g

# ---------- 邻域计算 ----------
def neighbors(i: int, j: int, n: int) -> List[Tuple[int, int]]:
    res: List[Tuple[int, int]] = []
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            if di == 0 and dj == 0:
                continue
            ni, nj = i + di, j + dj
            if 0 <= ni < n and 0 <= nj < n:
                res.append((ni, nj))
    return res

# ---------- 雷场与数字 ----------
def gen_minefield(n: int, mine_cnt: int) -> List[List[int]]:
    total = n * n
    all_cells = [(i, j) for i in range(n) for j in range(n) if not (i == 0 and j == 0)]
    mine_cnt = max(1, min(mine_cnt, total - 1))
    mines = set(random.sample(all_cells, mine_cnt))
    grid = [[0] * n for _ in range(n)]
    for (i, j) in mines:
        grid[i][j] = 1
    grid[0][0] = 0
    return grid

def minefield_to_numbers(mine: List[List[int]]) -> List[List[int]]:
    n = len(mine)
    nums = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            cnt = 0
            for ni, nj in neighbors(i, j, n):
                cnt += mine[ni][nj]
            nums[i][j] = cnt
    return nums

# ---------- 一致性种子生成 ----------
def build_consistent_seed(n: int, density_min_pct: int, density_max_pct: int, reveal_min: int, reveal_max: int) -> Dict[str, Any]:
    """
    构造一个可满足的“部分数字网格”与对应的地雷分布：
    - 地雷数量按密度区间随机选取，强制左上角安全
    - 计算完整数字
    - 在若干安全格上显示数字，其余为 'X'
    返回 dict: {'nums': partial_num_grid, 'mines': mine_grid}
    """
    total = n * n
    dm = max(5, min(80, density_min_pct))
    dM = max(dm + 1, min(90, density_max_pct))
    mine_cnt = int(total * random.randint(dm, dM) / 100)
    mine_grid = gen_minefield(n, mine_cnt)
    full_nums = minefield_to_numbers(mine_grid)

    # 选择揭示的安全格数量（不显示地雷格）
    safe_cells = [(i, j) for i in range(n) for j in range(n) if mine_grid[i][j] == 0]
    rv_min = max(1, min(len(safe_cells), reveal_min))
    rv_max = max(rv_min, min(len(safe_cells), reveal_max))
    base_reveal = random.randint(rv_min, rv_max)
    reveal_cells = set(random.sample(safe_cells, base_reveal)) if base_reveal > 0 else set()

    partial = [['X'] * n for _ in range(n)]
    for (i, j) in reveal_cells:
        partial[i][j] = full_nums[i][j]
    return {'nums': partial, 'mines': mine_grid}

# ---------- 同构变换与隐藏 ----------
def random_transform_and_hide(seed: Any, hide_count: int) -> List[List[Any]]:
    """
    对基础种子进行同构变换与额外隐藏：
    - seed: dict，含 {'nums': partial_grid, 'mines': mine_grid}
    - 随机选择旋转/翻转，要求变换后的 mine_grid 左上角为安全格；若尝试失败则回退为不变换
    - 将若干（额外）数字隐藏为 'X'
    返回最终给定的数字网格（二维列表）
    """
    partial_grid = seed.get('nums')
    mine_grid = seed.get('mines')
    n = len(partial_grid)

    # 选择一组满足左上角安全的变换
    transformed_partial = [row[:] for row in partial_grid]
    trials = 16
    used = False
    for _ in range(trials):
        rot = random.randint(0, 3)
        flip_choice = random.choice([None, 'h', 'v'])
        cand_mine = apply_transform(mine_grid, rot, flip_choice)
        if cand_mine[0][0] == 0:
            transformed_partial = apply_transform(partial_grid, rot, flip_choice)
            used = True
            break
    if not used:
        transformed_partial = [row[:] for row in partial_grid]

    # 额外隐藏 hide_count 个数字（仅隐藏 int）
    coords = [(i, j) for i in range(n) for j in range(n) if isinstance(transformed_partial[i][j], int)]
    k = max(0, min(hide_count, len(coords)))
    if k > 0:
        to_hide = random.sample(coords, k)
        for (i, j) in to_hide:
            transformed_partial[i][j] = 'X'
    return transformed_partial

# ---------- 显示转换（无英文引号） ----------
def to_display(grid: List[List[Any]]) -> List[List[str]]:
    return [[str(x) if isinstance(x, int) else x for x in row] for row in grid]

def format_grid_no_quotes(grid: List[List[Any]]) -> str:
    """
    将棋盘转为字符串，不含任何英文引号，例如 [[X,2,X],[X,X,3],[1,X,2]]
    """
    parts: List[str] = []
    for row in grid:
        row_str_elems: List[str] = []
        for x in row:
            if isinstance(x, int):
                row_str_elems.append(str(x))
            else:
                row_str_elems.append(x)  # 'X'
        parts.append('[' + ','.join(row_str_elems) + ']')
    return '[' + ','.join(parts) + ']'

# ---------- 索引选取（不含0） ----------
def pick_indices(n: int, k: int, avoid_zero: bool = True) -> List[int]:
    """
    从行或列索引中随机选取k个，默认不包含0
    """
    pool = list(range(n))
    if avoid_zero and 0 in pool:
        pool.remove(0)
    if k <= 0:
        return []
    k = min(k, len(pool))
    return sorted(random.sample(pool, k))

# ---------- 对角线类型选择与索引 ----------
def choose_diag_type() -> str:
    """
    随机选择對角線類型：'main' 主對角線 或 'anti' 副對角線
    """
    return random.choice(['main', 'anti'])

def diag_indices(n: int, diag_type: str) -> List[Tuple[int, int]]:
    """
    返回指定對角線的坐標列表
    """
    coords: List[Tuple[int, int]] = []
    if diag_type == 'main':
        coords = [(i, i) for i in range(n)]
    else:
        coords = [(i, n - 1 - i) for i in range(n)]
    return coords

# ---------- 棋盘奇偶选择 ----------
def choose_parity() -> str:
    """
    随机选择棋盘奇偶類型：'black' 表示 (i + j) % 2 == 0；'white' 表示 (i + j) % 2 == 1
    """
    return random.choice(['black', 'white'])

# ---------- 2x2区块选择 ----------
def select_blocks(n: int, k: int) -> List[Tuple[int, int]]:
    """
    在棋盘上选择至多k个不重叠的2x2区块的左上角坐标，保证区块完全在棋盘内且互不重叠
    """
    if k <= 0:
        return []
    candidates = [(i, j) for i in range(n - 1) for j in range(n - 1)]
    random.shuffle(candidates)
    chosen: List[Tuple[int, int]] = []
    used_cells: Set[Tuple[int, int]] = set()
    for (r, c) in candidates:
        cells = {(r + di, c + dj) for di in range(2) for dj in range(2)}
        if used_cells.isdisjoint(cells):
            chosen.append((r, c))
            used_cells |= cells
            if len(chosen) >= k:
                break
    return chosen

# ---------- 环选择与坐标 ----------
def choose_ring(n: int) -> str:
    """
    选择環類型：若 n >= 4，隨機 'outer' 或 'inner'；否則固定 'outer'
    """
    if n >= 4:
        return random.choice(['outer', 'inner'])
    return 'outer'

def ring_indices(n: int, ring_type: str) -> List[Tuple[int, int]]:
    """
    返回外圈或內圈的坐标列表：
    - outer: i==0 或 j==0 或 i==n-1 或 j==n-1
    - inner: i==1 或 j==1 或 i==n-2 或 j==n-2（需 n >= 4）
    """
    coords: List[Tuple[int, int]] = []
    if ring_type == 'outer':
        coords = [(i, j) for i in range(n) for j in range(n) if i == 0 or j == 0 or i == n - 1 or j == n - 1]
    else:
        if n >= 4:
            coords = [(i, j) for i in range(n) for j in range(n) if (i == 1 or j == 1 or i == n - 2 or j == n - 2)]
        else:
            coords = []
    return coords

# ---------- 马步集合 ----------
_KN_OFFSETS: List[Tuple[int, int]] = [(2, 1), (2, -1), (1, 2), (1, -2), (-2, 1), (-2, -1), (-1, 2), (-1, -2)]

def choose_knight_bases(n: int, k: int) -> List[Tuple[int, int]]:
    """
    选择 k 個馬步基點，盡量位於棋盤內部（避免越界），互不重疊
    """
    if k <= 0:
        return []
    candidates = [(i, j) for i in range(1, n - 1) for j in range(1, n - 1)]
    random.shuffle(candidates)
    chosen: List[Tuple[int, int]] = []
    used: Set[Tuple[int, int]] = set()
    for (i, j) in candidates:
        if (i, j) not in used:
            chosen.append((i, j))
            used.add((i, j))
            if len(chosen) >= k:
                break
    return chosen

def knight_targets(n: int, bases: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """
    將所有基點的馬步可達位置合併成集合並返回
    """
    target: Set[Tuple[int, int]] = set()
    for (i, j) in bases:
        for (di, dj) in _KN_OFFSETS:
            ni, nj = i + di, j + dj
            if 0 <= ni < n and 0 <= nj < n:
                target.add((ni, nj))
    return sorted(list(target))

# ---------- 十字形区域 ----------
def cross_centers(n: int, k: int) -> List[Tuple[int, int]]:
    """
    选择 k 個十字形中心（需 1 <= i,j <= n-2），保證其 5 格不重疊
    """
    if k <= 0:
        return []
    candidates = [(i, j) for i in range(1, n - 1) for j in range(1, n - 1)]
    random.shuffle(candidates)
    chosen: List[Tuple[int, int]] = []
    used_cells: Set[Tuple[int, int]] = set()
    for (i, j) in candidates:
        cells = {(i, j), (i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)}
        if used_cells.isdisjoint(cells):
            chosen.append((i, j))
            used_cells |= cells
            if len(chosen) >= k:
                break
    return chosen

def cross_indices(n: int, centers: List[Tuple[int, int]]) -> List[List[Tuple[int, int]]]:
    """
    對每個中心返回十字形5格坐標列表
    """
    res: List[List[Tuple[int, int]]] = []
    for (i, j) in centers:
        group = [(i, j), (i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]
        res.append(group)
    return res