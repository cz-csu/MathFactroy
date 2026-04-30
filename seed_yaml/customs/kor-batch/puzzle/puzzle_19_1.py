# puzzle_19_5.py
from typing import List, Tuple, Any
import random
from z3 import is_true

# 基础几何变换
def _rotate_grid_90(grid: List[List[str]]) -> List[List[str]]:
    n = len(grid)
    return [[grid[n - 1 - c][r] for c in range(n)] for r in range(n)]

def _reflect_grid_h(grid: List[List[str]]) -> List[List[str]]:
    return [list(reversed(row)) for row in grid]

def _reflect_grid_v(grid: List[List[str]]) -> List[List[str]]:
    return list(reversed(grid))

# 备选9x9基础布局
BASE_GRIDS: List[List[List[str]]] = [
    [['A','A','A','B','B','B','C','C','C'],
     ['A','A','A','B','#','B','C','C','C'],
     ['D','D','A','B','#','B','C','E','E'],
     ['D','F','F','F','B','B','C','E','E'],
     ['D','F','G','G','G','H','C','E','E'],
     ['D','F','G','I','G','H','H','H','E'],
     ['D','F','G','I','I','H','C','H','E'],
     ['D','D','G','I','I','H','C','H','E'],
     ['D','D','I','I','I','H','C','H','E']],
    [['A','A','B','B','C','C','D','D','E'],
     ['A','#','B','B','C','C','D','E','E'],
     ['F','A','A','G','C','#','D','E','H'],
     ['F','F','G','G','G','H','D','E','H'],
     ['F','I','I','G','H','H','D','E','H'],
     ['F','I','I','G','H','H','D','#','H'],
     ['F','I','I','G','H','H','D','E','E'],
     ['F','I','I','G','H','H','D','E','E'],
     ['F','I','I','G','H','H','D','E','E']],
    [['A','A','A','B','B','B','C','C','C'],
     ['A','A','#','B','B','#','C','C','C'],
     ['D','D','A','B','B','B','C','E','E'],
     ['D','F','F','F','G','G','C','E','E'],
     ['D','F','G','G','G','H','C','E','E'],
     ['D','F','G','I','G','H','H','H','E'],
     ['D','F','G','I','I','H','C','H','E'],
     ['D','D','G','I','I','H','C','#','E'],
     ['D','D','I','I','I','H','C','H','E']],
    [['A','A','B','B','C','C','D','D','E'],
     ['A','A','B','#','C','C','D','E','E'],
     ['F','A','B','G','C','C','#','E','H'],
     ['F','F','G','G','G','H','D','E','H'],
     ['F','I','I','G','H','H','D','E','H'],
     ['F','I','I','G','H','H','D','E','H'],
     ['F','I','#','G','H','H','D','E','E'],
     ['F','I','I','G','H','H','D','E','E'],
     ['F','I','I','G','H','H','D','E','E']],
    [['A','A','A','B','B','B','C','C','C'],
     ['A','#','A','B','B','#','C','C','C'],
     ['D','D','A','B','B','B','C','E','E'],
     ['D','F','F','F','G','G','C','E','E'],
     ['D','F','G','G','#','H','C','E','E'],
     ['D','F','G','I','G','H','H','H','E'],
     ['D','F','G','I','I','H','C','H','E'],
     ['D','D','G','I','I','H','#','H','E'],
     ['D','D','I','I','I','H','C','H','E']],
    [['A','A','B','B','C','C','D','D','E'],
     ['A','A','#','B','C','C','D','E','E'],
     ['F','A','A','G','C','C','D','E','#'],
     ['F','F','G','G','G','H','D','E','H'],
     ['F','I','I','G','H','H','D','E','H'],
     ['F','I','I','G','H','H','D','E','H'],
     ['F','I','I','G','H','#','D','E','E'],
     ['F','I','I','G','H','H','D','E','E'],
     ['F','I','I','G','H','H','D','E','E']],
]

def _random_transform(grid: List[List[str]]) -> List[List[str]]:
    k = random.randint(0, 3)
    g = [row[:] for row in grid]
    for _ in range(k):
        g = _rotate_grid_90(g)
    r = random.choice(['none', 'h', 'v'])
    if r == 'h':
        g = _reflect_grid_h(g)
    elif r == 'v':
        g = _reflect_grid_v(g)
    return g

def pick_base_grid(n: int) -> List[List[str]]:
    base = random.choice(BASE_GRIDS)
    if n != 9:
        g = [row[:] for row in BASE_GRIDS[0]]
    else:
        g = [row[:] for row in base]
    return _random_transform(g)

def permute_labels(labels: List[str]) -> List[str]:
    perm = labels[:]
    random.shuffle(perm)
    return perm

def apply_label_permutation(base_grid: List[List[str]], permuted_labels: List[str]) -> List[List[str]]:
    base_labels = ['A','B','C','D','E','F','G','H','I']
    mapping = {base_labels[i]: permuted_labels[i] for i in range(len(base_labels))}
    out = []
    for row in base_grid:
        out_row = []
        for x in row:
            if x == '#':
                out_row.append('#')
            else:
                out_row.append(mapping.get(x, x))
        out.append(out_row)
    return out

# 邻域类型：固定为king八邻域（为稳健唯一性，保持固定）
def random_adj_type() -> str:
    return 'king'

def get_neighbor_deltas(adj_type: str) -> List[Tuple[int, int]]:
    if adj_type == 'rook':
        return [(-1,0),(1,0),(0,-1),(0,1)]
    return [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]

# 星数固定为1
def random_star_quota() -> int:
    return 1

def build_rules_text(k: int, adj_type: str) -> str:
    if adj_type == 'rook':
        adj_text = '任意两颗星不能在上下左右相邻对角方向可以相邻'
    else:
        adj_text = '任意两颗星不能在八邻域内相邻包括对角方向'
    quota_text = f'每行恰有{k}颗星，每列恰有{k}颗星，每个字母分区恰有{k}颗星'
    blocked_text = '所有井号禁放格不得放星'
    return quota_text + '。' + adj_text + '。' + blocked_text + '。'

def make_example_text(k: int) -> str:
    if k == 1:
        return '[[A(1,1)\nB(2,3)]]'
    else:
        return '[[A(1,1)(2,4)\nB(3,5)(4,7)]]'

# 计算分区边界格（四邻域）
def compute_boundary_cells(letters: List[List[str]]) -> List[Tuple[int, int]]:
    n = len(letters)
    res: List[Tuple[int,int]] = []
    for r in range(1, n+1):
        for c in range(1, n+1):
            if letters[r-1][c-1] == '#':
                continue
            cur = letters[r-1][c-1]
            for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                rr, cc = r+dr, c+dc
                if 1 <= rr <= n and 1 <= cc <= n:
                    nb = letters[rr-1][cc-1]
                    if nb != '#' and nb != cur:
                        res.append((r,c))
                        break
    return res

# 外框边界格
def compute_outer_ring_cells(letters: List[List[str]]) -> List[Tuple[int, int]]:
    n = len(letters)
    res: List[Tuple[int,int]] = []
    for r in range(1, n+1):
        for c in range(1, n+1):
            if letters[r-1][c-1] == '#':
                continue
            if r == 1 or r == n or c == 1 or c == n:
                res.append((r, c))
    return res

# 中心区格（非井号且不在外框边界）
def compute_center_cells(letters: List[List[str]]) -> List[Tuple[int, int]]:
    n = len(letters)
    res: List[Tuple[int,int]] = []
    for r in range(2, n):
        for c in range(2, n):
            if letters[r-1][c-1] == '#':
                continue
            res.append((r, c))
    return res

# 四角格（非井号）
def compute_corner_cells(letters: List[List[str]]) -> List[Tuple[int, int]]:
    n = len(letters)
    corners = [(1,1),(1,n),(n,1),(n,n)]
    return [(r,c) for (r,c) in corners if letters[r-1][c-1] != '#']

# 解的规范化与格式化
def _coords_by_region_for_model(model: Any,
                                rows: List[int],
                                cols: List[int],
                                letters: List[List[str]],
                                regions: List[str],
                                star: Any) -> List[List[Tuple[int, int]]]:
    region_to_coords = {reg: [] for reg in regions}
    for r in rows:
        for c in cols:
            if letters[r - 1][c - 1] == '#':
                continue
            reg = letters[r - 1][c - 1]
            val = model.eval(star[(str(r), str(c))], model_completion=True)
            if is_true(val):
                region_to_coords[reg].append((r, c))
    return [region_to_coords[reg] for reg in regions]

def choose_canonical_solution(models: List[Any],
                              rows: List[int],
                              cols: List[int],
                              letters: List[List[str]],
                              regions: List[str],
                              star: Any) -> List[List[Tuple[int, int]]]:
    best_key = None
    best_coords = None
    for m in models:
        coords_by_reg = _coords_by_region_for_model(m, rows, cols, letters, regions, star)
        flat = []
        for lst in coords_by_reg:
            if not lst:
                flat.append((10**9, 10**9))
            else:
                rc = min(lst)
                flat.append(rc)
        key = tuple(flat)
        if best_key is None or key < best_key:
            best_key = key
            best_coords = coords_by_reg
    return best_coords if best_coords is not None else [[] for _ in regions]

def format_solution(coords_by_region: List[List[Tuple[int, int]]], regions: List[str]) -> str:
    lines = []
    for region, coords in zip(regions, coords_by_region):
        coords_sorted = sorted(coords, key=lambda x: (x[0], x[1]))
        coord_text = ''.join([f'({r},{c})' for r, c in coords_sorted])
        lines.append(f'{region}{coord_text}')
    return '[[' + '\n'.join(lines) + ']]'

# 计数特征
def get_diag_main_count(model: Any,
                        rows: List[int],
                        letters: List[List[str]],
                        star: Any) -> int:
    cnt = 0
    for r in rows:
        c = r
        if letters[r-1][c-1] == '#':
            continue
        val = model.eval(star[(str(r), str(c))], model_completion=True)
        if is_true(val):
            cnt += 1
    return cnt

def get_diag_anti_count(model: Any,
                        rows: List[int],
                        letters: List[List[str]],
                        star: Any) -> int:
    n = len(letters)
    cnt = 0
    for r in rows:
        c = n + 1 - r
        if letters[r-1][c-1] == '#':
            continue
        val = model.eval(star[(str(r), str(c))], model_completion=True)
        if is_true(val):
            cnt += 1
    return cnt

def get_boundary_star_count(model: Any,
                            rows: List[int],
                            cols: List[int],
                            letters: List[List[str]],
                            star: Any) -> int:
    bcells = compute_boundary_cells(letters)
    cnt = 0
    for (r,c) in bcells:
        val = model.eval(star[(str(r), str(c))], model_completion=True)
        if is_true(val):
            cnt += 1
    return cnt

def get_outer_ring_star_count(model: Any,
                              letters: List[List[str]],
                              star: Any) -> int:
    cells = compute_outer_ring_cells(letters)
    cnt = 0
    for (r, c) in cells:
        val = model.eval(star[(str(r), str(c))], model_completion=True)
        if is_true(val):
            cnt += 1
    return cnt

def get_center_star_count(model: Any,
                          letters: List[List[str]],
                          star: Any) -> int:
    cells = compute_center_cells(letters)
    cnt = 0
    for (r, c) in cells:
        val = model.eval(star[(str(r), str(c))], model_completion=True)
        if is_true(val):
            cnt += 1
    return cnt

def get_corner_star_count(model: Any,
                          letters: List[List[str]],
                          star: Any) -> int:
    cells = compute_corner_cells(letters)
    cnt = 0
    for (r, c) in cells:
        val = model.eval(star[(str(r), str(c))], model_completion=True)
        if is_true(val):
            cnt += 1
    return cnt

# 选取三个锚点：仅给出所在行，避免显见坐标
def pick_anchor_rows(model: Any,
                     rows: List[int],
                     cols: List[int],
                     letters: List[List[str]],
                     regions: List[str],
                     star: Any) -> List[Tuple[str, int]]:
    coords_by_reg = _coords_by_region_for_model(model, rows, cols, letters, regions, star)
    m = len(regions)
    idxs = [0, m // 2, m - 1]
    triplet_rows: List[Tuple[str, int]] = []
    for idx in idxs:
        reg = regions[idx]
        coords = coords_by_reg[idx]
        if coords:
            r, _ = coords[0]
            triplet_rows.append((reg, r))
        else:
            found_row = None
            for r in rows:
                for c in cols:
                    if letters[r-1][c-1] == reg:
                        found_row = r
                        break
                if found_row is not None:
                    break
            if found_row is None:
                found_row = 1
            triplet_rows.append((reg, found_row))
    return triplet_rows