# puzzle_20_5.py
# 生成可行的营地布局（树与沙丘）与规则模式与行列/区域提示类型与风向树等
# 返回字典：
# {
#   'trees': [[bool]*n]*n,
#   'dunes': [[bool]*n]*n,
#   'dune_block_is8': bool,
#   'tent_sep_is8': bool,
#   'knight_sep': bool,
#   'border_forbid': bool,
#   'wind_dirs': List[List[str]],
#   'row_hint_types': List[str],
#   'col_hint_types': List[str],
#   'zone_ids': List[List[int]],
#   'zone_num': int,
#   'zone_hint_types': List[str]
# }
import random
from typing import Dict, List, Tuple

def gen_campsite(n: int) -> Dict[str, object]:
    """
    随机生成一个 n x n 的营地布局，包含树与沙丘，并选择规则模式与行列/区域提示类型以及风向树约束。
    布局保证存在至少一套帐篷解满足：
    - 每棵树四邻域恰有一个帐篷
    - 每个帐篷四邻域恰有一棵树
    - 帐篷之间按照 tent_sep_is8 选择的邻域模式互斥
    - 帐篷之间若 knight_sep 为 True，则不能以骑士步相邻
    - 任意 2x2 子块中最多一个帐篷
    - 沙丘按照 dune_block_is8 选择的邻域模式的邻格不得出现帐篷
    - 若 border_forbid 为 True，则帐篷不得位于边界
    - 对部分树设置风向提示，其唯一邻接帐篷必须位于该树的指定方向（若方向越界则提示忽略）
    同时返回行、列与区域的提示类型（后续以第一轮解的计数派生为约束）。
    """
    if n < 6:
        n = 6

    rng = random.Random()

    # 随机选择规则模式
    tent_sep_is8 = rng.choice([True, False])          # 帐篷间八邻域/四邻域互斥
    dune_block_is8 = rng.choice([True, False])        # 沙丘八邻域/四邻域阻挡帐篷
    knight_sep = rng.choice([True, False])            # 骑士互斥开关
    border_forbid = rng.choice([True, False])         # 是否禁止边界放帐篷

    def inb(i, j):
        return 0 <= i < n and 0 <= j < n

    def neigh4(i, j):
        return [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]

    def neigh8(i, j):
        res = []
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                ni, nj = i + di, j + dj
                if inb(ni, nj):
                    res.append((ni, nj))
        return res

    def neigh_knight(i, j):
        res = []
        for di, dj in [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]:
            ni, nj = i + di, j + dj
            if inb(ni, nj):
                res.append((ni, nj))
        return res

    # 随机生成区域划分：2~4个区域，使用一到两个直线切分
    def gen_zones() -> Tuple[List[List[int]], int]:
        znum = rng.choice([2, 3, 4])
        grid = [[0] * n for _ in range(n)]
        if znum == 2:
            # 水平或垂直切分
            if rng.choice([True, False]):
                cut = rng.randrange(1, n - 1)
                for i in range(n):
                    for j in range(n):
                        grid[i][j] = 0 if i <= cut else 1
            else:
                cut = rng.randrange(1, n - 1)
                for i in range(n):
                    for j in range(n):
                        grid[i][j] = 0 if j <= cut else 1
        elif znum == 3:
            # 一个方向两刀（例如垂直三列区）
            c1 = rng.randrange(1, n - 2)
            c2 = rng.randrange(c1 + 1, n - 1)
            if rng.choice([True, False]):
                # 垂直三块
                for i in range(n):
                    for j in range(n):
                        grid[i][j] = 0 if j <= c1 else (1 if j <= c2 else 2)
            else:
                # 水平三块
                for i in range(n):
                    for j in range(n):
                        grid[i][j] = 0 if i <= c1 else (1 if i <= c2 else 2)
        else:
            # 四块：水平+垂直各一刀
            rcut = rng.randrange(1, n - 1)
            ccut = rng.randrange(1, n - 1)
            for i in range(n):
                for j in range(n):
                    grid[i][j] = (0 if i <= rcut else 2) + (0 if j <= ccut else 1)
        # 保证每个区域非空
        counts = [0] * znum
        for i in range(n):
            for j in range(n):
                counts[grid[i][j]] += 1
        if min(counts) == 0:
            return gen_zones()
        return grid, znum

    # 多次尝试构造，提升成功率与多样性
    for attempt in range(120):
        tents = set()
        trees = set()
        blocked_tent = set()

        # 随机目标帐篷数量 K，保持适中
        k_min = max(5, n - 1)
        k_max = min(n + 8, (n * n) // 4 + 10)
        K = rng.randint(k_min, k_max)

        tries = 0
        # 逐个放帐篷与其唯一相邻树
        while len(tents) < K and tries < 6000:
            tries += 1
            i = rng.randrange(n)
            j = rng.randrange(n)
            # 边界禁止
            if border_forbid and (i == 0 or j == 0 or i == n - 1 or j == n - 1):
                continue
            if (i, j) in tents or (i, j) in trees or (i, j) in blocked_tent:
                continue
            # 帐篷互斥：八邻域或四邻域
            if tent_sep_is8:
                if any((ni, nj) in tents for (ni, nj) in neigh8(i, j)):
                    continue
            else:
                if any((ni, nj) in tents for (ni, nj) in neigh4(i, j)):
                    continue
            # 骑士互斥
            if knight_sep and any((ni, nj) in tents for (ni, nj) in neigh_knight(i, j)):
                continue
            # 2x2限制：放置后检查所在2x2子块最多一个帐篷
            violated = False
            for bi in (i - 1, i):
                for bj in (j - 1, j):
                    if inb(bi, bj) and inb(bi + 1, bj + 1):
                        cnt = 1  # 包含当前候选
                        cnt += ((bi, bj) in tents) + ((bi + 1, bj) in tents) + ((bi, bj + 1) in tents)
                        if cnt > 1:
                            violated = True
                            break
                if violated:
                    break
            if violated:
                continue

            # 为该帐篷挑选一个树位：与帐篷正交相邻，且不与其他帐篷正交相邻
            cand_trees = []
            for (ti, tj) in neigh4(i, j):
                if not inb(ti, tj):
                    continue
                if (ti, tj) in tents or (ti, tj) in trees:
                    continue
                # 该树位与现有帐篷正交邻接个数必须为0（除了当前即将放置的帐篷）
                adj_tent_count = sum((ai, aj) in tents for (ai, aj) in neigh4(ti, tj))
                if adj_tent_count == 0:
                    cand_trees.append((ti, tj))
            if not cand_trees:
                continue
            ti, tj = rng.choice(cand_trees)
            # 放置帐篷与树
            tents.add((i, j))
            trees.add((ti, tj))
            # 保证“树恰有一个邻接帐篷”：封锁该树其他正交邻格不允许放帐篷
            for (oi, oj) in neigh4(ti, tj):
                if (oi, oj) != (i, j) and inb(oi, oj):
                    blocked_tent.add((oi, oj))

        # 检查帐篷数量达标
        if len(tents) < K:
            continue

        # 生成沙丘：只能放在非树非帐篷，且与帐篷的阻挡邻域不相邻
        empties = [(i, j) for i in range(n) for j in range(n)
                   if (i, j) not in tents and (i, j) not in trees]
        dune_cands = []
        for (i, j) in empties:
            neigh = neigh8(i, j) if dune_block_is8 else neigh4(i, j)
            if any((ni, nj) in tents for (ni, nj) in neigh):
                continue
            dune_cands.append((i, j))
        rng.shuffle(dune_cands)
        # 控制沙丘数量范围
        dune_min = max(2, n // 2)
        dune_max = min(len(dune_cands), n + 6)
        if dune_min > dune_max:
            dune_min = dune_max
        M = rng.randint(dune_min, dune_max) if dune_max > 0 else 0
        dunes = set(dune_cands[:M])

        # 区域划分
        zone_ids, zone_num = gen_zones()

        # 风向树提示：对部分树添加风向，指向其唯一邻接帐篷的方向
        wind_dirs = [[''] * n for _ in range(n)]
        # 计算每棵树对应的帐篷（依据当前构造的 tents 与 trees）
        tree_to_tent: Dict[Tuple[int, int], Tuple[int, int]] = {}
        for (ti, tj) in trees:
            # 找到唯一邻接帐篷
            adj_tents = [(ni, nj) for (ni, nj) in neigh4(ti, tj) if (ni, nj) in tents]
            if len(adj_tents) == 1:
                tree_to_tent[(ti, tj)] = adj_tents[0]
        # 随机选择部分树设置风向（30%~70%）
        trees_list = list(tree_to_tent.keys())
        rng.shuffle(trees_list)
        take_num = int(len(trees_list) * rng.uniform(0.3, 0.7))
        for (ti, tj) in trees_list[:take_num]:
            (pi, pj) = tree_to_tent[(ti, tj)]
            if pi == ti - 1 and pj == tj:
                wind_dirs[ti][tj] = 'N'
            elif pi == ti + 1 and pj == tj:
                wind_dirs[ti][tj] = 'S'
            elif pi == ti and pj == tj - 1:
                wind_dirs[ti][tj] = 'W'
            elif pi == ti and pj == tj + 1:
                wind_dirs[ti][tj] = 'E'

        # 自检与规则一致：
        # 1) 每棵树四邻域恰有一个帐篷
        ok_tree = True
        for (i, j) in trees:
            cnt = sum((ni, nj) in tents for (ni, nj) in neigh4(i, j))
            if cnt != 1:
                ok_tree = False
                break
        if not ok_tree:
            continue
        # 2) 每个帐篷四邻域恰有一棵树
        ok_tent = True
        for (i, j) in tents:
            cnt = sum((ni, nj) in trees for (ni, nj) in neigh4(i, j))
            if cnt != 1:
                ok_tent = False
                break
        if not ok_tent:
            continue
        # 3) 帐篷互斥（四/八邻域模式）
        ok_sep = True
        for (i, j) in tents:
            neigh = neigh8(i, j) if tent_sep_is8 else neigh4(i, j)
            if any((ni, nj) in tents for (ni, nj) in neigh):
                ok_sep = False
                break
        if not ok_sep:
            continue
        # 4) 骑士互斥
        if knight_sep:
            ok_knight = True
            for (i, j) in tents:
                if any((ni, nj) in tents for (ni, nj) in neigh_knight(i, j)):
                    ok_knight = False
                    break
            if not ok_knight:
                continue
        # 5) 2x2限制
        ok_square = True
        for i in range(n - 1):
            if not ok_square:
                break
            for j in range(n - 1):
                cnt = ((i, j) in tents) + ((i + 1, j) in tents) + ((i, j + 1) in tents) + ((i + 1, j + 1) in tents)
                if cnt > 1:
                    ok_square = False
                    break
        if not ok_square:
            continue
        # 6) 沙丘阻挡（四/八邻域模式）
        ok_dune = True
        for (i, j) in dunes:
            neigh = neigh8(i, j) if dune_block_is8 else neigh4(i, j)
            if any((ni, nj) in tents for (ni, nj) in neigh):
                ok_dune = False
                break
        if not ok_dune:
            continue
        # 7) 边界禁止帐篷（若启用）
        if border_forbid:
            if any(i == 0 or j == 0 or i == n - 1 or j == n - 1 for (i, j) in tents):
                continue
        # 8) 风向树一致性（已按解构造，故必满足）

        # 构造网格
        trees_grid = [[False] * n for _ in range(n)]
        dunes_grid = [[False] * n for _ in range(n)]
        for (i, j) in trees:
            trees_grid[i][j] = True
        for (i, j) in dunes:
            dunes_grid[i][j] = True

        # 行列提示类型：至少一半使用等于，其余随机分配（不含 parity）
        def gen_hint_types(size: int) -> List[str]:
            num_eq_min = size // 2
            num_eq_max = size
            num_eq = rng.randint(num_eq_min, num_eq_max)
            idxs = list(range(size))
            rng.shuffle(idxs)
            eq_idxs = set(idxs[:num_eq])
            types = []
            for i in range(size):
                if i in eq_idxs:
                    types.append('eq')
                else:
                    types.append(rng.choice(['le', 'ge']))
            return types

        row_hint_types = gen_hint_types(n)
        col_hint_types = gen_hint_types(n)
        zone_hint_types = gen_hint_types(zone_num)

        return {
            'trees': trees_grid,
            'dunes': dunes_grid,
            'dune_block_is8': dune_block_is8,
            'tent_sep_is8': tent_sep_is8,
            'knight_sep': knight_sep,
            'border_forbid': border_forbid,
            'wind_dirs': wind_dirs,
            'row_hint_types': row_hint_types,
            'col_hint_types': col_hint_types,
            'zone_ids': zone_ids,
            'zone_num': zone_num,
            'zone_hint_types': zone_hint_types
        }

    # 兜底方案：规则化安全布局，确保可行
    tent_sep_is8 = True
    dune_block_is8 = True
    knight_sep = True
    border_forbid = False
    tents = set()
    trees = set()
    for i in range(1, n, 3):
        for j in range(1, n, 3):
            tents.add((i, j))
            ti, tj = (i - 1, j) if i - 1 >= 0 else (i + 1, j)
            trees.add((ti, tj))
    dunes = set()
    def neigh4_(i, j):
        return [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]
    def neigh8_(i, j):
        res = []
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == 0 and dj == 0:
                    continue
                ni, nj = i + di, j + dj
                if 0 <= ni < n and 0 <= nj < n:
                    res.append((ni, nj))
        return res
    for i in range(n):
        for j in range(n):
            if (i, j) in tents or (i, j) in trees:
                continue
            if any((ni, nj) in tents for (ni, nj) in neigh8_(i, j)):
                continue
            dunes.add((i, j))
            if len(dunes) >= max(3, n // 2):
                break
        if len(dunes) >= max(3, n // 2):
            break
    trees_grid = [[False] * n for _ in range(n)]
    dunes_grid = [[False] * n for _ in range(n)]
    for (i, j) in trees:
        trees_grid[i][j] = True
    for (i, j) in dunes:
        dunes_grid[i][j] = True
    # 区域划分兜底：四块
    zone_ids = [[0] * n for _ in range(n)]
    rcut = n // 2
    ccut = n // 2
    for i in range(n):
        for j in range(n):
            zone_ids[i][j] = (0 if i <= rcut else 2) + (0 if j <= ccut else 1)
    zone_num = 4
    # 风向树兜底：对所有树设置与其邻接帐篷一致方向
    wind_dirs = [[''] * n for _ in range(n)]
    for (ti, tj) in trees:
        adj_tents = [(ni, nj) for (ni, nj) in neigh4_(ti, tj) if (ni, nj) in tents]
        if adj_tents:
            (pi, pj) = adj_tents[0]
            if pi == ti - 1 and pj == tj:
                wind_dirs[ti][tj] = 'N'
            elif pi == ti + 1 and pj == tj:
                wind_dirs[ti][tj] = 'S'
            elif pi == ti and pj == tj - 1:
                wind_dirs[ti][tj] = 'W'
            elif pi == ti and pj == tj + 1:
                wind_dirs[ti][tj] = 'E'

    # 提示类型兜底：半数等于，其余 le/ge
    def gen_hint_types(size: int) -> List[str]:
        num_eq = max(size // 2, 1)
        idxs = list(range(size))
        types = ['eq'] * num_eq + ['le', 'ge'] * max(size - num_eq, 1)
        res = []
        for i in range(size):
            res.append(types[i % len(types)])
        return res

    return {
        'trees': trees_grid,
        'dunes': dunes_grid,
        'dune_block_is8': dune_block_is8,
        'tent_sep_is8': tent_sep_is8,
        'knight_sep': knight_sep,
        'border_forbid': border_forbid,
        'wind_dirs': wind_dirs,
        'row_hint_types': gen_hint_types(n),
        'col_hint_types': gen_hint_types(n),
        'zone_ids': zone_ids,
        'zone_num': zone_num,
        'zone_hint_types': gen_hint_types(zone_num)
    }

# ----------------------------
# 渲染辅助函数：用于 YAML 的 post_generation
# ----------------------------

def build_row_texts(n: int,
                    is_tree: List[List[bool]],
                    is_dune: List[List[bool]],
                    wind_dirs: List[List[str]],
                    row_counts: List[int],
                    row_hint_types: List[str]) -> List[str]:
    lines: List[str] = []
    for i in range(n):
        cells: List[str] = []
        for j in range(n):
            if is_tree[i][j]:
                arrow = ''
                wd = wind_dirs[i][j]
                if wd == 'N':
                    arrow = '↑'
                elif wd == 'S':
                    arrow = '↓'
                elif wd == 'W':
                    arrow = '←'
                elif wd == 'E':
                    arrow = '→'
                cells.append('T' + arrow)
            elif is_dune[i][j]:
                cells.append('D')
            else:
                cells.append('X')
        t = row_hint_types[i]
        if t == 'eq':
            hint = '等于 ' + str(row_counts[i])
        elif t == 'le':
            hint = '不超过 ' + str(row_counts[i])
        else:
            hint = '不少于 ' + str(row_counts[i])
        line = '第 ' + str(i + 1) + ' 行 ' + ' '.join(cells) + ' 提示为 ' + hint
        lines.append(line)
    return lines

def build_cols_block(n: int,
                     col_counts: List[int],
                     col_hint_types: List[str]) -> str:
    lines: List[str] = []
    for j in range(n):
        t = col_hint_types[j]
        if t == 'eq':
            hint = '等于 ' + str(col_counts[j])
        elif t == 'le':
            hint = '不超过 ' + str(col_counts[j])
        else:
            hint = '不少于 ' + str(col_counts[j])
        lines.append('第 ' + str(j + 1) + ' 列 提示为 ' + hint)
    return '\n'.join(lines)

def build_zones_map_block(n: int,
                          zone_ids: List[List[int]],
                          zone_num: int,
                          zone_labels: List[str]) -> str:
    lines: List[str] = []
    for i in range(n):
        labels_row = [zone_labels[zone_ids[i][j]] for j in range(n)]
        lines.append('区域行 ' + str(i + 1) + ' ' + ' '.join(labels_row))
    return '\n'.join(lines)

def build_zones_block(zone_num: int,
                      zone_counts: List[int],
                      zone_hint_types: List[str],
                      zone_labels: List[str]) -> str:
    lines: List[str] = []
    for z in range(zone_num):
        t = zone_hint_types[z]
        if t == 'eq':
            hint = '等于 ' + str(zone_counts[z])
        elif t == 'le':
            hint = '不超过 ' + str(zone_counts[z])
        else:
            hint = '不少于 ' + str(zone_counts[z])
        lines.append('区域 ' + zone_labels[z] + ' 的提示为 ' + hint)
    return '\n'.join(lines)

def build_rule_texts(dune_block_is8: bool,
                     tent_sep_is8: bool,
                     knight_sep: bool,
                     border_forbid: bool) -> str:
    return (
        '规则如下 帐篷不能放在树或沙丘上 每棵树必须恰有一个与其正交相邻的帐篷 每个帐篷必须恰有一棵与其正交相邻的树 ' +
        ('沙丘的八邻域不得出现帐篷 ' if dune_block_is8 else '沙丘的四邻域不得出现帐篷 ') +
        ('帐篷之间在八邻域内不得相邻 ' if tent_sep_is8 else '帐篷之间在四邻域内不得相邻 ') +
        ('帐篷之间不能以骑士步相邻 ' if knight_sep else '') +
        ('边界单元格不得放置帐篷 ' if border_forbid else '') +
        '任意2x2子块内最多一个帐篷 有些树带有风向提示 其邻接帐篷必须位于提示方向的正交邻格 行与列以及区域的提示分别如下'
    )

# ----------------------------
# 计算辅助：用于 YAML 的答案计算
# ----------------------------

def count_tents(coords: List[Tuple[int, int]]) -> int:
    """返回坐标列表长度，用于在 YAML 的 ans_formula 中避免直接使用内置 sum 或 len。"""
    return len(coords)