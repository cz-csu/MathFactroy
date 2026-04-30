# puzzle_23_5.py
# 随机生成7x7区域布局（多模板+旋转/翻转+重标），以及与布局协调的禁止格和重点格集合
# 并提供区域边界、行方向配额、区域方向配额与若干可行性筛选函数，供yaml通过custom_operator调用
from typing import List, Tuple, Dict, Any
import random

def _parse_template(lines: List[str]) -> List[List[str]]:
    grid = []
    for ln in lines:
        row = [tok for tok in ln.strip().split(' ') if tok != '']
        grid.append(row)
    return grid

def _rotate_grid(grid: List[List[str]], k: int) -> List[List[str]]:
    g = [row[:] for row in grid]
    for _ in range(k % 4):
        g = [list(reversed(col)) for col in zip(*g)]
    return [list(r) for r in g]

def _flip_grid(grid: List[List[str]], flip_h: bool, flip_v: bool) -> List[List[str]]:
    g = [row[:] for row in grid]
    if flip_h:
        g = [list(reversed(row)) for row in g]
    if flip_v:
        g = list(reversed(g))
    return g

def _relabel_letters(grid: List[List[str]]) -> List[List[str]]:
    mapping: Dict[str, str] = {}
    nxt_ord = ord('A')
    out = []
    for r in grid:
        nr = []
        for ch in r:
            if ch not in mapping:
                mapping[ch] = chr(nxt_ord)
                nxt_ord += 1
            nr.append(mapping[ch])
        out.append(nr)
    return out

def gen_region_grid(rows: int, cols: int, seed: int) -> List[List[str]]:
    rng = random.Random(seed)
    if rows != 7 or cols != 7:
        rows = 7
        cols = 7
    base_templates = []
    base_templates.append([
        'A A A B B C C',
        'A D D B E E C',
        'F D G B E H C',
        'F G G G E H H',
        'F I J J K K L',
        'M I J N N K L',
        'M I O N P P L'
    ])
    base_templates.append([
        'A A B B C C C',
        'A D D B E E C',
        'F D G G E H C',
        'F G G G E H H',
        'F I I J K K L',
        'M I N J K L L',
        'M N N J P P L'
    ])
    base_templates.append([
        'A A B B B C C',
        'A D D D E E C',
        'F F D G E H C',
        'F G G G E H H',
        'I I J J K K L',
        'M I J N N K L',
        'M O O N P P L'
    ])
    base_templates.append([
        'A A A B C C C',
        'D A E B E F C',
        'D E E B F F C',
        'D G G G F H H',
        'I I J J K L L',
        'M I J N N K L',
        'M O J N P P L'
    ])
    t = _parse_template(rng.choice(base_templates))
    rot_k = rng.randint(0, 3)
    fh = rng.choice([False, True])
    fv = rng.choice([False, True])
    g = _rotate_grid(t, rot_k)
    g = _flip_grid(g, fh, fv)
    g = _relabel_letters(g)
    return g

def _neighbors_same_region(r: int, c: int, grid: List[List[str]]) -> List[Tuple[int, int]]:
    R, C = len(grid), len(grid[0])
    base = grid[r][c]
    res = []
    for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
        nr, nc = r+dr, c+dc
        if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == base:
            res.append((nr, nc))
    return res

def _is_valid_forbidden(grid: List[List[str]], forb: set) -> bool:
    R, C = len(grid), len(grid[0])
    for r in range(R):
        for c in range(C):
            if (r+1, c+1) in forb:
                continue
            neigh = _neighbors_same_region(r, c, grid)
            ok = False
            for nr, nc in neigh:
                if (nr+1, nc+1) not in forb:
                    ok = True
                    break
            if not ok:
                return False
    return True

def gen_forbidden_and_shaded(rows: int, cols: int, grid_regions: List[List[str]],
                             forb_min: int, forb_max: int,
                             shaded_min: int, shaded_max: int,
                             seed: int) -> Dict[str, List[Tuple[int, int]]]:
    rng = random.Random(seed)
    grid = grid_regions
    R, C = rows, cols
    region_cells: Dict[str, List[Tuple[int,int]]] = {}
    for r in range(R):
        for c in range(C):
            ch = grid[r][c]
            region_cells.setdefault(ch, []).append((r+1, c+1))
    regions = list(region_cells.keys())
    parity_sum = sum(len(region_cells[ch]) % 2 for ch in regions) % 2
    candidates = [x for x in range(forb_min, forb_max + 1) if (x % 2) == parity_sum]
    if not candidates:
        start = max(0, forb_min)
        candidates = [x for x in range(start, forb_max + 1) if (x % 2) == parity_sum]
        if not candidates:
            candidates = [parity_sum]
    forb_total = rng.choice(candidates)
    base_forb = {ch: (len(region_cells[ch]) % 2) for ch in regions}
    allocated = sum(base_forb.values())
    remain = max(0, forb_total - allocated)
    max_remove = {ch: max(0, len(region_cells[ch]) - 2) for ch in regions}
    extra = {ch: 0 for ch in regions}
    while remain >= 2:
        ch = rng.choice(regions)
        if base_forb[ch] + extra[ch] + 2 <= max_remove[ch]:
            extra[ch] += 2
            remain -= 2
        else:
            tries = 0
            moved = False
            while tries < 10:
                ch2 = rng.choice(regions)
                if base_forb[ch2] + extra[ch2] + 2 <= max_remove[ch2]:
                    extra[ch2] += 2
                    remain -= 2
                    moved = True
                    break
                tries += 1
            if not moved:
                break
    best_forb = set()
    for _ in range(120):
        forb = set()
        ok_global = True
        for ch in regions:
            need = base_forb[ch] + extra[ch]
            if need <= 0:
                continue
            cand = region_cells[ch][:]
            rng.shuffle(cand)
            pick = []
            for pos in cand:
                if len(pick) >= need:
                    break
                tmp_forb = forb | set(pick) | {pos}
                if _is_valid_forbidden(grid, tmp_forb):
                    pick.append(pos)
            if len(pick) < need:
                ok_global = False
                break
            forb.update(pick)
        if not ok_global:
            continue
        if _is_valid_forbidden(grid, forb):
            best_forb = forb
            break
    if not best_forb:
        for _ in range(200):
            forb = set()
            for ch in regions:
                need = base_forb[ch]
                if need <= 0:
                    continue
                cand = region_cells[ch][:]
                rng.shuffle(cand)
                forb.update(cand[:need])
            if _is_valid_forbidden(grid, forb):
                best_forb = forb
                break
        if not best_forb:
            best_forb = set()
    non_forb = [(r, c) for r in range(1, R+1) for c in range(1, C+1) if (r, c) not in best_forb]
    if not non_forb:
        non_forb = [(1,1)]
    sh_min = max(1, int(shaded_min))
    sh_max = max(sh_min, int(shaded_max))
    sh_cnt = rng.randint(sh_min, sh_max)
    by_region: Dict[str, List[Tuple[int,int]]] = {}
    for (r, c) in non_forb:
        ch = grid[r-1][c-1]
        by_region.setdefault(ch, []).append((r, c))
    regions_shuffle = list(by_region.keys())
    rng.shuffle(regions_shuffle)
    shaded = []
    for ch in regions_shuffle:
        if len(shaded) >= sh_cnt:
            break
        rng.shuffle(by_region[ch])
        shaded.append(by_region[ch][0])
    pool = non_forb[:]
    rng.shuffle(pool)
    i = 0
    while len(shaded) < sh_cnt and i < len(pool):
        if pool[i] not in shaded:
            shaded.append(pool[i])
        i += 1
    shaded = shaded[:sh_cnt]
    return {
        'forb': sorted(list(best_forb)),
        'shaded': sorted(shaded)
    }

def compute_region_boundaries(rows: int, cols: int, grid_regions: List[List[str]]) -> List[Tuple[str, Tuple[int,int]]]:
    """
    返回区域边界起点池：[(letter, (r,c)), ...]，1-based。
    定义：若该格存在至少一个邻格属于不同区域，则该格为区域边界格。
    """
    R, C = rows, cols
    pairs: List[Tuple[str, Tuple[int,int]]] = []
    for r in range(R):
        for c in range(C):
            ch = grid_regions[r][c]
            diff_neighbor = False
            for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                nr, nc = r+dr, c+dc
                if 0 <= nr < R and 0 <= nc < C and grid_regions[nr][nc] != ch:
                    diff_neighbor = True
                    break
            if diff_neighbor:
                pairs.append((ch, (r+1, c+1)))
    return pairs

def compute_cells_2x2(rows: int, cols: int) -> List[Tuple[int, int]]:
    """
    返回所有合法二乘二方块的左上角坐标 (r, c)，1-based。
    """
    res: List[Tuple[int,int]] = []
    for r in range(1, rows):
        for c in range(1, cols):
            res.append((r, c))
    return res

def _has_feasible_R(r: int, c: int, rows: int, cols: int, grid: List[List[str]], forb: set) -> bool:
    if c + 1 > cols:
        return False
    if (r, c) in forb or (r, c+1) in forb:
        return False
    return grid[r-1][c-1] == grid[r-1][c]

def _has_feasible_D(r: int, c: int, rows: int, cols: int, grid: List[List[str]], forb: set) -> bool:
    if r + 1 > rows:
        return False
    if (r, c) in forb or (r+1, c) in forb:
        return False
    return grid[r-1][c-1] == grid[r][c-1]

def compute_legal_start_cells(rows: int, cols: int, grid_regions: List[List[str]], forbidden_cells: List[Tuple[int,int]]) -> List[Tuple[int,int]]:
    """
    返回至少存在一个合法方向起点（R 或 D）的起点坐标列表（1-based）。
    """
    forb = set(forbidden_cells)
    res: List[Tuple[int,int]] = []
    for r in range(1, rows+1):
        for c in range(1, cols+1):
            if _has_feasible_R(r, c, rows, cols, grid_regions, forb) or _has_feasible_D(r, c, rows, cols, grid_regions, forb):
                res.append((r, c))
    return res

def enumerate_feasible_shaded_dir(shaded_cells: List[Tuple[int,int]],
                                  grid_regions: List[List[str]],
                                  forbidden_cells: List[Tuple[int,int]],
                                  rows: int, cols: int) -> List[Tuple[int,int,str]]:
    """
    返回所有在重点格可行的 (r, c, d) 三元组，其中 d in {'R','D'}。
    """
    forb = set(forbidden_cells)
    res: List[Tuple[int,int,str]] = []
    for (r, c) in shaded_cells:
        if _has_feasible_R(r, c, rows, cols, grid_regions, forb):
            res.append((r, c, 'R'))
        if _has_feasible_D(r, c, rows, cols, grid_regions, forb):
            res.append((r, c, 'D'))
    return res

def compute_region_dir_pairs(rows: int, cols: int, grid_regions: List[List[str]],
                             forbidden_cells: List[Tuple[int,int]]) -> List[Tuple[str, str]]:
    """
    返回所有区域-方向可行二元组 (letter, d)，d in {'R','D'}，保证该区域在该方向至少存在一个合法起点。
    """
    forb = set(forbidden_cells)
    region_cells: Dict[str, List[Tuple[int,int]]] = {}
    for r in range(1, rows+1):
        for c in range(1, cols+1):
            ch = grid_regions[r-1][c-1]
            region_cells.setdefault(ch, []).append((r, c))
    res: List[Tuple[str, str]] = []
    for ch, cells in region_cells.items():
        has_R = False
        has_D = False
        for (r, c) in cells:
            if _has_feasible_R(r, c, rows, cols, grid_regions, forb):
                has_R = True
            if _has_feasible_D(r, c, rows, cols, grid_regions, forb):
                has_D = True
            if has_R and has_D:
                break
        if has_R:
            res.append((ch, 'R'))
        if has_D:
            res.append((ch, 'D'))
    return res

def gen_row_orientation_targets(rows: int, cols: int, grid_regions: List[List[str]],
                                forbidden_cells: List[Tuple[int,int]], seed: int) -> List[Tuple[int, str, int]]:
    """
    生成若干行方向配额目标：(row_index, dir_char, k)
    dir_char in {'R','D'}，k为至少数量，取1或2，但不超过该行该方向的可行起点数。
    """
    rng = random.Random(seed)
    forb = set(forbidden_cells)
    candidates: List[Tuple[int, str, int]] = []
    for r in range(1, rows+1):
        cnt_R = 0
        cnt_D = 0
        for c in range(1, cols+1):
            if _has_feasible_R(r, c, rows, cols, grid_regions, forb):
                cnt_R += 1
            if _has_feasible_D(r, c, rows, cols, grid_regions, forb):
                cnt_D += 1
        if cnt_R > 0:
            kmax = 2 if cnt_R >= 2 else 1
            k = rng.randint(1, kmax)
            candidates.append((r, 'R', k))
        if cnt_D > 0:
            kmax = 2 if cnt_D >= 2 else 1
            k = rng.randint(1, kmax)
            candidates.append((r, 'D', k))
    m = rng.randint(0, min(4, len(candidates)))
    rng.shuffle(candidates)
    return candidates[:m]

def gen_region_orientation_targets(rows: int, cols: int, grid_regions: List[List[str]],
                                   forbidden_cells: List[Tuple[int,int]], seed: int) -> List[Tuple[str, str, int]]:
    """
    生成若干区域方向配额目标：(letter, dir_char, k)
    dir_char in {'R','D'}，k取1或2，但不超过可行起点数，且保证该区域该方向至少存在一个可行起点。
    """
    rng = random.Random(seed)
    forb = set(forbidden_cells)
    region_cells: Dict[str, List[Tuple[int,int]]] = {}
    for r in range(1, rows+1):
        for c in range(1, cols+1):
            ch = grid_regions[r-1][c-1]
            region_cells.setdefault(ch, []).append((r, c))
    letters = list(region_cells.keys())
    rng.shuffle(letters)
    res: List[Tuple[str, str, int]] = []
    for ch in letters:
        cnt_R = 0
        cnt_D = 0
        for (r, c) in region_cells[ch]:
            if _has_feasible_R(r, c, rows, cols, grid_regions, forb):
                cnt_R += 1
            if _has_feasible_D(r, c, rows, cols, grid_regions, forb):
                cnt_D += 1
        dirs = []
        if cnt_R > 0:
            dirs.append(('R', cnt_R))
        if cnt_D > 0:
            dirs.append(('D', cnt_D))
        if not dirs:
            continue
        d, cnt = rng.choice(dirs)
        kmax = 2 if cnt >= 2 else 1
        k = rng.randint(1, kmax)
        res.append((ch, d, k))
        if len(res) >= 4:
            break
    return res

# ===== YAML 中避免直接使用内置 min 的辅助函数 =====
def safe_min(a: int, b: int) -> int:
    """返回 a 与 b 的较小值，避免在 YAML 中直接使用内置 min。"""
    return a if a <= b else b

# ===== 对最终多米诺列表进行规范排序，确保评测时可以直接比较相等 =====
def sort_dominoes(domino_list: List[Tuple[Tuple[int,int], Tuple[int,int]]]) -> List[Tuple[Tuple[int,int], Tuple[int,int]]]:
    """
    将多米诺按键 (r1, c1, r2, c2) 进行字典序升序排序。
    其中每个多米诺形如 ((r1,c1), (r2,c2))，并且在构造答案时应保证 (r1,c1) 是起点（右向或下向）。
    """
    return sorted(domino_list, key=lambda e: (e[0][0], e[0][1], e[1][0], e[1][1]))