# filename: puzzle_14_5.py
import random
import time
from typing import List, Tuple, Set, Dict, Optional

Coord = Tuple[int, int]


def matrix_to_str(clues: List[List[Optional[int]]]) -> str:
    """
    将线索矩阵渲染为单行字符串，用 'X' 表示 None，用 '\\n' 作为换行转义。
    """
    rows = []
    for r in clues:
        rows.append(' '.join([('X' if v is None else str(v)) for v in r]))
    return ' \\n '.join(rows)


def count_clues(clues: List[List[Optional[int]]]) -> int:
    """统计矩阵中数字线索的数量。"""
    cnt = 0
    for r in clues:
        for v in r:
            if isinstance(v, int):
                cnt += 1
    return cnt


def _in_bounds(n: int, r: int, c: int) -> bool:
    return 0 <= r < n and 0 <= c < n


def _neighbors4(r: int, c: int) -> List[Coord]:
    return [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]


def _enumerate_connected_shapes(n: int, anchor: Coord, size: int, blocked: Set[Coord]) -> List[Set[Coord]]:
    """
    枚举包含 anchor 的4连通形状（大小为 size），不得包含 blocked 中的格子且在棋盘范围内。
    """
    anchor_r, anchor_c = anchor
    if size == 1:
        if anchor in blocked:
            return []
        return [set([anchor])]

    shapes_seen: Set[Tuple[Coord, ...]] = set()
    results: List[Set[Coord]] = []

    def dfs(current: Set[Coord], frontier: Set[Coord]):
        if len(current) == size:
            key = tuple(sorted(current))
            if key not in shapes_seen:
                shapes_seen.add(key)
                results.append(set(current))
            return
        for (rr, cc) in sorted(list(frontier)):
            if (rr, cc) in current:
                continue
            if (rr, cc) in blocked:
                continue
            new_current = set(current)
            new_current.add((rr, cc))
            new_frontier = set(frontier)
            new_frontier.discard((rr, cc))
            for (r2, c2) in _neighbors4(rr, cc):
                if _in_bounds(n, r2, c2) and (r2, c2) not in new_current:
                    new_frontier.add((r2, c2))
            for (cr, cc2) in current:
                for (r2, c2) in _neighbors4(cr, cc2):
                    if _in_bounds(n, r2, c2) and (r2, c2) not in new_current:
                        new_frontier.add((r2, c2))
            dfs(new_current, new_frontier)

    if anchor in blocked:
        return []
    start_set = {anchor}
    start_frontier: Set[Coord] = set()
    for (rr, cc) in _neighbors4(anchor_r, anchor_c):
        if _in_bounds(n, rr, cc):
            start_frontier.add((rr, cc))
    dfs(start_set, start_frontier)
    return results


def _are_islands_non_adjacent(islands: List[Set[Coord]]) -> bool:
    """
    检查不同岛屿之间不在四方向相邻。
    """
    for i in range(len(islands)):
        for j in range(i + 1, len(islands)):
            A = islands[i]
            B = islands[j]
            for (r, c) in A:
                for (rr, cc) in _neighbors4(r, c):
                    if (rr, cc) in B:
                        return False
    return True


def _walls_connected(n: int, walls: Set[Coord]) -> bool:
    """
    检查墙格整体4连通。
    """
    if not walls:
        return False
    start = next(iter(walls))
    stack = [start]
    visited = {start}
    while stack:
        (r, c) = stack.pop()
        for (rr, cc) in _neighbors4(r, c):
            if (rr, cc) in walls and (rr, cc) not in visited:
                visited.add((rr, cc))
                stack.append((rr, cc))
    return len(visited) == len(walls)


def _no_2x2_walls(n: int, walls: Set[Coord]) -> bool:
    """
    禁止出现2x2全为墙的块。
    """
    for r in range(n - 1):
        for c in range(n - 1):
            block = {(r, c), (r + 1, c), (r, c + 1), (r + 1, c + 1)}
            if block.issubset(walls):
                return False
    return True


def _check_diag_rules(n: int, walls: Set[Coord], diag_rules: List[Dict[str, object]]) -> bool:
    """
    检查主对角线与副对角线的规则集合。
    diag_rules: [{'type': 'main'/'anti', 'op': 'eq'/'ge'/'le', 'count': int}, ...]
    """
    main = 0
    anti = 0
    for r in range(n):
        if (r, r) in walls:
            main += 1
        if (r, n - 1 - r) in walls:
            anti += 1
    for rule in diag_rules:
        t = str(rule.get('type'))
        op = str(rule.get('op'))
        target = int(rule.get('count'))
        val = main if t == 'main' else anti
        if op == 'eq' and not (val == target):
            return False
        if op == 'ge' and not (val >= target):
            return False
        if op == 'le' and not (val <= target):
            return False
    return True


def _check_row_rules(n: int, walls: Set[Coord], row_rules: List[Dict[str, object]]) -> bool:
    """
    检查行墙格数量规则集合。
    row_rules: [{'row': int, 'op': 'eq'/'ge'/'le', 'count': int}, ...]
    """
    counts = [0] * n
    for (r, c) in walls:
        counts[r] += 1
    for rule in row_rules:
        r = int(rule.get('row'))
        if r < 0 or r >= n:
            return False
        op = str(rule.get('op'))
        target = int(rule.get('count'))
        val = counts[r]
        if op == 'eq' and not (val == target):
            return False
        if op == 'ge' and not (val >= target):
            return False
        if op == 'le' and not (val <= target):
            return False
    return True


def _check_col_rules(n: int, walls: Set[Coord], col_rules: List[Dict[str, object]]) -> bool:
    """
    检查列墙格数量规则集合。
    col_rules: [{'col': int, 'op': 'eq'/'ge'/'le', 'count': int}, ...]
    """
    counts = [0] * n
    for (r, c) in walls:
        counts[c] += 1
    for rule in col_rules:
        col = int(rule.get('col'))
        if col < 0 or col >= n:
            return False
        op = str(rule.get('op'))
        target = int(rule.get('count'))
        val = counts[col]
        if op == 'eq' and not (val == target):
            return False
        if op == 'ge' and not (val >= target):
            return False
        if op == 'le' and not (val <= target):
            return False
    return True


def _check_outline_rules(n: int, walls: Set[Coord], outline_rules: List[Dict[str, object]]) -> bool:
    """
    检查边框墙格数量规则集合。
    outline_rules: [{'op': 'eq'/'ge'/'le', 'count': int}, ...]
    """
    border_cells = set()
    for r in range(n):
        border_cells.add((r, 0))
        border_cells.add((r, n - 1))
    for c in range(n):
        border_cells.add((0, c))
        border_cells.add((n - 1, c))
    count = sum(1 for cell in border_cells if cell in walls)
    for rule in outline_rules:
        op = str(rule.get('op'))
        target = int(rule.get('count'))
        if op == 'eq' and not (count == target):
            return False
        if op == 'ge' and not (count >= target):
            return False
        if op == 'le' and not (count <= target):
            return False
    return True


def _check_total_rules(n: int, walls: Set[Coord], total_rules: List[Dict[str, object]]) -> bool:
    """
    检查总墙格数量规则集合。
    total_rules: [{'op': 'eq'/'ge'/'le', 'count': int}, ...]
    """
    if not total_rules:
        return True
    count = len(walls)
    for rule in total_rules:
        op = str(rule.get('op'))
        target = int(rule.get('count'))
        if op == 'eq' and not (count == target):
            return False
        if op == 'ge' and not (count >= target):
            return False
        if op == 'le' and not (count <= target):
            return False
    return True


def solve_nurikabe(
    clues: List[List[Optional[int]]],
    n: int,
    rule_pack: Optional[Dict[str, object]] = None
) -> Dict[str, object]:
    """
    解带随机规则包的 Nurikabe。
    rule_pack:
      {
        'ban_2x2_walls': bool,
        'diag_rules': List[{'type': 'main'/'anti', 'op': 'eq'/'ge'/'le', 'count': int}],
        'row_rules': List[{'row': int, 'op': 'eq'/'ge'/'le', 'count': int}],
        'col_rules': List[{'col': int, 'op': 'eq'/'ge'/'le', 'count': int}],
        'outline_rules': List[{'op': 'eq'/'ge'/'le', 'count': int}],
        'total_rules': List[{'op': 'eq'/'ge'/'le', 'count': int}],
        'walls_parity': Optional['even'/'odd'],
        'preset_walls': List[Coord],
        'preset_whites': List[Coord]
      }
    返回：
      {
        'grid': List[List[bool]],  # True=墙 False=白
        'islands': List[Set[Coord]],
        'walls': Set[Coord],
        'total_walls': int,
        'main_diag_walls': int,
        'anti_diag_walls': int
      }
    """
    rp = rule_pack or {}
    ban_2x2 = bool(rp.get('ban_2x2_walls', True))
    diag_rules = list(rp.get('diag_rules', []))
    row_rules = list(rp.get('row_rules', []))
    col_rules = list(rp.get('col_rules', []))
    outline_rules = list(rp.get('outline_rules', []))
    total_rules = list(rp.get('total_rules', []))
    parity = rp.get('walls_parity', None)
    preset_walls = set(rp.get('preset_walls', []))
    preset_whites = set(rp.get('preset_whites', []))

    # 收集锚点（数字线索坐标与大小）
    anchors: List[Tuple[Coord, int]] = []
    other_clue_coords: Set[Coord] = set()
    for r in range(n):
        for c in range(n):
            v = clues[r][c]
            if isinstance(v, int):
                anchors.append(((r, c), v))
                other_clue_coords.add((r, c))

    # 为每个锚点预计算所有可能形状（不得穿过其他数字或预设墙）
    shape_options: List[List[Set[Coord]]] = []
    for (coord, size) in anchors:
        blocked = set(other_clue_coords)
        blocked.discard(coord)
        blocked |= preset_walls  # 预设墙不能被岛覆盖
        options = _enumerate_connected_shapes(n, coord, size, blocked)
        if not options:
            raise ValueError(f'No connected shapes for anchor {coord} with size {size}')
        shape_options.append(options)

    # 选择每个锚点的一种形状，进行回溯
    order = sorted(range(len(anchors)), key=lambda i: len(shape_options[i]))
    chosen: Dict[int, Set[Coord]] = {}
    used_cells: Set[Coord] = set()

    def backtrack(pos: int) -> Optional[List[Set[Coord]]]:
        if pos == len(order):
            islands = [chosen[i] for i in order]
            if not _are_islands_non_adjacent(islands):
                return None
            all_cells = {(r, c) for r in range(n) for c in range(n)}
            union_islands = set()
            for s in islands:
                union_islands |= s
            walls = all_cells - union_islands
            # 预设墙必须属于墙集合；预设白必须不在墙集合
            if not preset_walls.issubset(walls):
                return None
            if any(cell in walls for cell in preset_whites):
                return None
            # 连通与2x2
            if not _walls_connected(n, walls):
                return None
            if ban_2x2 and not _no_2x2_walls(n, walls):
                return None
            # 对角与行列与边框与总量规则
            if not _check_diag_rules(n, walls, diag_rules):
                return None
            if not _check_row_rules(n, walls, row_rules):
                return None
            if not _check_col_rules(n, walls, col_rules):
                return None
            if not _check_outline_rules(n, walls, outline_rules):
                return None
            if not _check_total_rules(n, walls, total_rules):
                return None
            # 奇偶性规则
            if parity in ('even', 'odd'):
                if (len(walls) % 2 == 0) != (parity == 'even'):
                    return None
            return islands

        i = order[pos]
        opts = shape_options[i]
        for s in opts:
            # 不覆盖已用格
            if any(cell in used_cells for cell in s):
                continue
            # 不与已选岛屿四邻接
            adjacent = False
            for (r, c) in s:
                for (rr, cc) in _neighbors4(r, c):
                    if (rr, cc) in used_cells:
                        adjacent = True
                        break
                if adjacent:
                    break
            if adjacent:
                continue
            # 不覆盖预设墙格
            if any(cell in preset_walls for cell in s):
                continue

            chosen[i] = s
            for cell in s:
                used_cells.add(cell)

            res = backtrack(pos + 1)
            if res is not None:
                return res

            for cell in s:
                used_cells.discard(cell)
            del chosen[i]

        return None

    islands = backtrack(0)
    if islands is None:
        raise ValueError('No solution found for the given clues and constraints.')

    # 构造输出
    all_cells = {(r, c) for r in range(n) for c in range(n)}
    union_islands = set()
    for s in islands:
        union_islands |= s
    walls = all_cells - union_islands

    grid: List[List[bool]] = [[True for _ in range(n)] for _ in range(n)]
    for r in range(n):
        for c in range(n):
            grid[r][c] = ((r, c) in walls)

    main = sum(1 for r in range(n) if (r, r) in walls)
    anti = sum(1 for r in range(n) if (r, n - 1 - r) in walls)

    return {
        'grid': grid,
        'islands': islands,
        'walls': walls,
        'total_walls': len(walls),
        'main_diag_walls': main,
        'anti_diag_walls': anti
    }


def _collect_solutions(
    clues: List[List[Optional[int]]],
    n: int,
    rule_pack: Dict[str, object],
    limit: int = 2,
    time_limit_sec: float = 10.0
) -> List[Set[Coord]]:
    """
    收集满足约束的不同解的墙集合，最多返回 limit 个，带时间限制。
    """
    start_time = time.time()
    rp = rule_pack or {}
    ban_2x2 = bool(rp.get('ban_2x2_walls', True))
    diag_rules = list(rp.get('diag_rules', []))
    row_rules = list(rp.get('row_rules', []))
    col_rules = list(rp.get('col_rules', []))
    outline_rules = list(rp.get('outline_rules', []))
    total_rules = list(rp.get('total_rules', []))
    parity = rp.get('walls_parity', None)
    preset_walls = set(rp.get('preset_walls', []))
    preset_whites = set(rp.get('preset_whites', []))

    anchors: List[Tuple[Coord, int]] = []
    other_clue_coords: Set[Coord] = set()
    for r in range(n):
        for c in range(n):
            v = clues[r][c]
            if isinstance(v, int):
                anchors.append(((r, c), v))
                other_clue_coords.add((r, c))

    shape_options: List[List[Set[Coord]]] = []
    for (coord, size) in anchors:
        blocked = set(other_clue_coords)
        blocked.discard(coord)
        blocked |= preset_walls
        options = _enumerate_connected_shapes(n, coord, size, blocked)
        if not options:
            return []
        shape_options.append(options)

    order = sorted(range(len(anchors)), key=lambda i: len(shape_options[i]))
    used_cells: Set[Coord] = set()
    chosen: Dict[int, Set[Coord]] = {}

    results: List[Set[Coord]] = []

    def backtrack(pos: int):
        nonlocal results
        if time.time() - start_time > time_limit_sec:
            return
        if len(results) >= limit:
            return
        if pos == len(order):
            islands = [chosen[i] for i in order]
            if not _are_islands_non_adjacent(islands):
                return
            all_cells = {(r, c) for r in range(n) for c in range(n)}
            union_islands = set()
            for s in islands:
                union_islands |= s
            walls = all_cells - union_islands
            if not preset_walls.issubset(walls):
                return
            if any(cell in walls for cell in preset_whites):
                return
            if not _walls_connected(n, walls):
                return
            if ban_2x2 and not _no_2x2_walls(n, walls):
                return
            if not _check_diag_rules(n, walls, diag_rules):
                return
            if not _check_row_rules(n, walls, row_rules):
                return
            if not _check_col_rules(n, walls, col_rules):
                return
            if not _check_outline_rules(n, walls, outline_rules):
                return
            if not _check_total_rules(n, walls, total_rules):
                return
            if parity in ('even', 'odd'):
                if (len(walls) % 2 == 0) != (parity == 'even'):
                    return
            results.append(walls)
            return

        i = order[pos]
        for s in shape_options[i]:
            if time.time() - start_time > time_limit_sec:
                return
            if any(cell in used_cells for cell in s):
                continue
            # 非相邻剪枝
            adj = False
            for (r, c) in s:
                for (rr, cc) in _neighbors4(r, c):
                    if (rr, cc) in used_cells:
                        adj = True
                        break
                if adj:
                    break
            if adj:
                continue
            # 不覆盖预设墙格
            if any(cell in preset_walls for cell in s):
                continue

            chosen[i] = s
            for cell in s:
                used_cells.add(cell)

            backtrack(pos + 1)
            if len(results) >= limit:
                return

            for cell in s:
                used_cells.discard(cell)
            del chosen[i]

    backtrack(0)
    return results


def _white_components(n: int, walls: Set[Coord]) -> List[Set[Coord]]:
    """计算白格的连通分量列表。"""
    all_cells = {(r, c) for r in range(n) for c in range(n)}
    whites = all_cells - walls
    comps: List[Set[Coord]] = []
    visited: Set[Coord] = set()
    for cell in whites:
        if cell in visited:
            continue
        stack = [cell]
        comp = set([cell])
        visited.add(cell)
        while stack:
            (r, c) = stack.pop()
            for (rr, cc) in _neighbors4(r, c):
                if (rr, cc) in whites and (rr, cc) not in visited:
                    visited.add((rr, cc))
                    comp.add((rr, cc))
                    stack.append((rr, cc))
        comps.append(comp)
    return comps


def _split_white_sizes(total_white: int, island_size_max: int) -> List[int]:
    """
    将白格总数拆分为若干岛屿大小，偏向产生更大的岛，减少岛屿数量以降低枚举复杂度。
    """
    sizes: List[int] = []
    remain = max(1, int(total_white))
    while remain > 0:
        max_s = min(island_size_max, remain)
        if max_s == 1:
            s = 1
        else:
            # 70% 概率在 [max(2, max_s-2), max_s] 之间取值，偏大；否则在 [1, max_s] 随机
            if random.random() < 0.7:
                low = max(2, max_s - 2)
                s = random.randint(low, max_s)
            else:
                s = random.randint(1, max_s)
        sizes.append(s)
        remain -= s
    random.shuffle(sizes)
    return sizes


def _make_random_solution(n: int, white_min: int, white_max: int, island_size_max: int) -> Tuple[Set[Coord], List[Set[Coord]]]:
    """
    随机构造一个满足：
      - 墙连通
      - 禁止2x2墙
    的方案（返回墙集合与岛列表）。若生成失败抛出异常。
    参数：
      white_min, white_max: 目标白格总数范围（含端点）
      island_size_max: 单个岛屿最大大小（>=1）
    """
    if white_min > white_max:
        white_min, white_max = white_max, white_min
    white_min = max(1, white_min)
    island_size_max = max(1, island_size_max)

    target_white = random.randint(white_min, white_max)
    sizes = _split_white_sizes(target_white, island_size_max)

    islands: List[Set[Coord]] = []
    occupied: Set[Coord] = set()

    def can_place_cell(cell: Coord) -> bool:
        if cell in occupied:
            return False
        r, c = cell
        if not _in_bounds(n, r, c):
            return False
        # 不与已有岛屿四方向相邻
        for (rr, cc) in _neighbors4(r, c):
            if (rr, cc) in occupied:
                return False
        return True

    for size in sizes:
        # 随机尝试多次放置新岛
        success = False
        for _ in range(60):
            candidates = [(r, c) for r in range(n) for c in range(n) if can_place_cell((r, c))]
            if not candidates:
                break
            start = random.choice(candidates)
            current = {start}
            frontier = set()
            for (rr, cc) in _neighbors4(*start):
                if _in_bounds(n, rr, cc) and (rr, cc) not in current:
                    frontier.add((rr, cc))
            # 扩展到指定大小
            ok = True
            while len(current) < size:
                valid_frontier = []
                for (fr, fc) in list(frontier):
                    if (fr, fc) in occupied or (fr, fc) in current:
                        continue
                    # 与已有岛屿不相邻
                    touch_other_island = False
                    for (rr, cc) in _neighbors4(fr, fc):
                        if (rr, cc) in occupied:
                            touch_other_island = True
                            break
                    if touch_other_island:
                        continue
                    valid_frontier.append((fr, fc))
                if not valid_frontier:
                    ok = False
                    break
                nxt = random.choice(valid_frontier)
                current.add(nxt)
                frontier.discard(nxt)
                for (rr, cc) in _neighbors4(*nxt):
                    if _in_bounds(n, rr, cc) and (rr, cc) not in current:
                        frontier.add((rr, cc))
            if ok:
                islands.append(current)
                occupied |= current
                success = True
                break
        if not success:
            raise ValueError('Failed to place islands randomly')

    # 取补集为墙，并校验墙连通与无2x2
    all_cells = {(r, c) for r in range(n) for c in range(n)}
    union_islands = set()
    for s in islands:
        union_islands |= s
    walls = all_cells - union_islands

    if not _walls_connected(n, walls):
        raise ValueError('Walls not connected in random solution')
    if not _no_2x2_walls(n, walls):
        raise ValueError('2x2 wall block exists in random solution')

    return walls, islands


def generate_puzzle(
    n: int,
    preset_limit: int = 12,
    max_tries: int = 200,
    island_size_max: int = 5,
    time_limit_sec: float = 170.0
) -> Dict[str, object]:
    """
    生成带唯一解的 Nurikabe 题目：
      - 随机构造一个满足规则的解（墙与岛）
      - 从解中提取每个岛的一枚数字线索（为该岛大小）
      - 生成规则包：加入更强的等式约束（两条对角、更多行列、边框、总量、奇偶性）
      - 若仍非唯一，先追加若干行/列等式约束，再逐步加入预设墙格与预设白格进行唯一化
    返回字典：{
      'clues': List[List[Optional[int]]],
      'rules': Dict,
      'preset': List[Coord]
    }
    """
    preset_limit = max(0, int(preset_limit))
    island_size_max = max(1, int(island_size_max))
    max_tries = max(1, int(max_tries))
    start_all = time.time()

    for _ in range(max_tries):
        if time.time() - start_all > time_limit_sec:
            break
        try:
            white_min = max(8, n * n // 4)
            # 缩窄白格范围，减少锚点数量
            white_max = min(18, n * n // 2)
            walls, islands = _make_random_solution(n, white_min, white_max, island_size_max)
        except ValueError:
            continue

        # 由解构造线索矩阵（每个岛恰一枚数字）
        clues: List[List[Optional[int]]] = [[None for _ in range(n)] for _ in range(n)]
        for comp in islands:
            size = len(comp)
            anchor = random.choice(list(comp))
            ar, ac = anchor
            clues[ar][ac] = size

        # 统计
        main = sum(1 for r in range(n) if (r, r) in walls)
        anti = sum(1 for r in range(n) if (r, n - 1 - r) in walls)

        row_counts = [0] * n
        col_counts = [0] * n
        border_cells = set()
        for r in range(n):
            border_cells.add((r, 0))
            border_cells.add((r, n - 1))
        for c in range(n):
            border_cells.add((0, c))
            border_cells.add((n - 1, c))

        for (r, c) in walls:
            row_counts[r] += 1
            col_counts[c] += 1
        border_count = sum(1 for cell in border_cells if cell in walls)
        total_walls = len(walls)

        # 对角规则：固定两条，均为eq
        diag_rules: List[Dict[str, object]] = [
            {'type': 'main', 'op': 'eq', 'count': int(main)},
            {'type': 'anti', 'op': 'eq', 'count': int(anti)}
        ]

        # 行规则：2~4条（不超过n），均为eq，优先过滤显见线索（0或n）
        rows_perm = list(range(n))
        random.shuffle(rows_perm)
        non_trivial_rows = [r for r in rows_perm if 0 < row_counts[r] < n]
        row_pool = non_trivial_rows if non_trivial_rows else rows_perm
        row_num = min(random.choice([2, 3, 4]), n, len(row_pool))
        row_rules: List[Dict[str, object]] = []
        for i in range(row_num):
            r = row_pool[i]
            val = row_counts[r]
            row_rules.append({'row': int(r), 'op': 'eq', 'count': int(val)})

        # 列规则：2~4条（不超过n），均为eq，优先过滤显见线索（0或n）
        cols_perm = list(range(n))
        random.shuffle(cols_perm)
        non_trivial_cols = [c for c in cols_perm if 0 < col_counts[c] < n]
        col_pool = non_trivial_cols if non_trivial_cols else cols_perm
        col_num = min(random.choice([2, 3, 4]), n, len(col_pool))
        col_rules: List[Dict[str, object]] = []
        for i in range(col_num):
            c = col_pool[i]
            val = col_counts[c]
            col_rules.append({'col': int(c), 'op': 'eq', 'count': int(val)})

        # 边框规则：固定加入一条eq
        outline_rules: List[Dict[str, object]] = [{'op': 'eq', 'count': int(border_count)}]

        # 总墙格数量规则：固定为eq总量（强力剪枝）
        total_rules: List[Dict[str, object]] = [{'op': 'eq', 'count': int(total_walls)}]

        # 奇偶性：与总量一致（作为冗余提示）
        parity_rule = 'even' if total_walls % 2 == 0 else 'odd'

        rule_pack: Dict[str, object] = {
            'ban_2x2_walls': True,
            'diag_rules': diag_rules,
            'row_rules': row_rules,
            'col_rules': col_rules,
            'outline_rules': outline_rules,
            'total_rules': total_rules,
            'walls_parity': parity_rule,
            'preset_walls': [],
            'preset_whites': []
        }

        # 第一阶段：追加行/列等式约束以收缩空间（不超过2轮，每轮各最多补2条），且保留至少一行与一列未覆盖
        def add_more_line_eqs():
            nonlocal rule_pack
            added = 0
            used_rows = set([int(r['row']) for r in rule_pack.get('row_rules', [])])
            used_cols = set([int(c['col']) for c in rule_pack.get('col_rules', [])])
            extra_rows = [r for r in range(n) if r not in used_rows and 0 < row_counts[r] < n]
            extra_cols = [c for c in range(n) if c not in used_cols and 0 < col_counts[c] < n]
            random.shuffle(extra_rows)
            random.shuffle(extra_cols)
            # 保证至少留一行未覆盖
            for r in extra_rows:
                if len(used_rows) <= n - 2:
                    rule_pack['row_rules'].append({'row': int(r), 'op': 'eq', 'count': int(row_counts[r])})
                    used_rows.add(r)
                    added += 1
                    if added >= 2:
                        break
            # 保证至少留一列未覆盖
            cnt_col_added = 0
            for c in extra_cols:
                if len(used_cols) <= n - 2:
                    rule_pack['col_rules'].append({'col': int(c), 'op': 'eq', 'count': int(col_counts[c])})
                    used_cols.add(c)
                    cnt_col_added += 1
                    added += 1
                    if cnt_col_added >= 2:
                        break
            return added

        success = False
        for _tighten in range(2):
            sols_now = _collect_solutions(clues, n, rule_pack, limit=2, time_limit_sec=10.0)
            if len(sols_now) == 1:
                success = True
                break
            if len(sols_now) == 0:
                # 当前线索集无解，放弃本次尝试
                break
            added_num = add_more_line_eqs()
            if added_num == 0:
                break
        if success:
            return {'clues': clues, 'rules': rule_pack, 'preset': sorted(list(rule_pack.get('preset_walls', [])))}

        # 第二阶段：逐步添加预设墙格与预设白格进行唯一化（带全局时间限制）
        preset_walls: Set[Coord] = set()
        preset_whites: Set[Coord] = set()
        target_walls = set(walls)
        success2 = False
        for _augment in range(preset_limit):
            if time.time() - start_all > time_limit_sec:
                break
            sols = _collect_solutions(clues, n, rule_pack, limit=2, time_limit_sec=10.0)
            if len(sols) == 1:
                success2 = True
                break
            if len(sols) == 0:
                # 当前线索集无解，放弃本次尝试
                break
            # 选取与目标解差异
            other = sols[0] if target_walls != sols[0] else (sols[1] if len(sols) > 1 else sols[0])
            diff_walls = list(target_walls - other)  # target 为墙，other 为白 -> 强制为墙
            diff_white = list(other - target_walls)  # target 为白，other 为墙 -> 强制为白
            pick: Optional[Coord] = None
            pick_type = None
            if diff_walls:
                pick = random.choice(diff_walls)
                pick_type = 'wall'
            elif diff_white:
                pick = random.choice(diff_white)
                pick_type = 'white'
            else:
                # 若完全相同（极少），跳出
                break
            if pick_type == 'wall':
                preset_walls.add(pick)
            else:
                preset_whites.add(pick)
            rule_pack['preset_walls'] = sorted(list(preset_walls))
            rule_pack['preset_whites'] = sorted(list(preset_whites))
        if success2:
            return {
                'clues': clues,
                'rules': rule_pack,
                'preset': sorted(list(preset_walls))
            }
    raise ValueError('Failed to generate a unique puzzle within time or try limit')


def get_total_walls(
    clues: List[List[Optional[int]]],
    n: int,
    rule_pack: Dict[str, object]
) -> int:
    """
    返回满足约束的墙格总数。
    """
    sol = solve_nurikabe(
        clues,
        n,
        rule_pack=rule_pack
    )
    return int(sol['total_walls'])


def get_row_wall_count(
    clues: List[List[Optional[int]]],
    n: int,
    rule_pack: Dict[str, object],
    row: int
) -> int:
    """
    返回满足约束的解中，第 row 行的墙格数量（0-based）。
    """
    sol = solve_nurikabe(clues, n, rule_pack=rule_pack)
    walls: Set[Coord] = sol['walls']
    return sum(1 for (r, c) in walls if r == row)


def choose_query_row(rule_pack: Dict[str, object], n: int) -> int:
    """
    从未出现在行规则中的行里，随机挑选一个行索引作为题问对象。
    若行规则覆盖异常（理论上不会发生），则回退到任意行。
    """
    used = set()
    for r in list(rule_pack.get('row_rules', [])):
        try:
            used.add(int(r.get('row')))
        except Exception:
            continue
    candidates = [i for i in range(n) if i not in used]
    if not candidates:
        candidates = list(range(n))
    return random.choice(candidates)


def rules_to_text(n: int, rule_pack: Dict[str, object]) -> str:
    """
    将规则包渲染为自然语言文本，避免英文引号。
    内容包含对角线规则 行规则 列规则 边框规则 总量规则 奇偶性 与预设墙格与预设白格列表 坐标从1开始。
    """
    parts: List[str] = []
    # 对角线
    diag_rules = list(rule_pack.get('diag_rules', []))
    for r in diag_rules:
        t = str(r.get('type'))
        op = str(r.get('op'))
        cnt = int(r.get('count'))
        if t == 'main':
            line = '主对角线上墙格数量'
        else:
            line = '副对角线上墙格数量'
        if op == 'eq':
            line += f'等于 {cnt}'
        elif op == 'ge':
            line += f'不少于 {cnt}'
        elif op == 'le':
            line += f'不多于 {cnt}'
        parts.append(line)
    # 行规则
    row_rules = list(rule_pack.get('row_rules', []))
    for r in row_rules:
        row_idx = int(r.get('row'))
        op = str(r.get('op'))
        cnt = int(r.get('count'))
        line = f'第 {row_idx + 1} 行墙格数量'
        if op == 'eq':
            line += f'等于 {cnt}'
        elif op == 'ge':
            line += f'不少于 {cnt}'
        elif op == 'le':
            line += f'不多于 {cnt}'
        parts.append(line)
    # 列规则
    col_rules = list(rule_pack.get('col_rules', []))
    for r in col_rules:
        col_idx = int(r.get('col'))
        op = str(r.get('op'))
        cnt = int(r.get('count'))
        line = f'第 {col_idx + 1} 列墙格数量'
        if op == 'eq':
            line += f'等于 {cnt}'
        elif op == 'ge':
            line += f'不少于 {cnt}'
        elif op == 'le':
            line += f'不多于 {cnt}'
        parts.append(line)
    # 边框规则
    outline_rules = list(rule_pack.get('outline_rules', []))
    for r in outline_rules:
        op = str(r.get('op'))
        cnt = int(r.get('count'))
        line = '边框上的墙格数量'
        if op == 'eq':
            line += f'等于 {cnt}'
        elif op == 'ge':
            line += f'不少于 {cnt}'
        elif op == 'le':
            line += f'不多于 {cnt}'
        parts.append(line)
    # 总量规则
    total_rules = list(rule_pack.get('total_rules', []))
    for r in total_rules:
        op = str(r.get('op'))
        cnt = int(r.get('count'))
        line = '总墙格数量'
        if op == 'eq':
            line += f'等于 {cnt}'
        elif op == 'ge':
            line += f'不少于 {cnt}'
        elif op == 'le':
            line += f'不多于 {cnt}'
        parts.append(line)
    # 奇偶性
    parity = rule_pack.get('walls_parity', None)
    if parity in ('even', 'odd'):
        if parity == 'even':
            parts.append('总墙格数量为偶数')
        else:
            parts.append('总墙格数量为奇数')
    # 预设墙格
    preset_walls = list(rule_pack.get('preset_walls', []))
    if len(preset_walls) == 0:
        parts.append('无预设墙格')
    else:
        preset_disp_walls = '[' + ', '.join(['(' + str(r + 1) + ', ' + str(c + 1) + ')' for (r, c) in preset_walls]) + ']'
        parts.append(f'以下坐标的格子必为墙 {preset_disp_walls}')
    # 预设白格
    preset_whites = list(rule_pack.get('preset_whites', []))
    if len(preset_whites) == 0:
        parts.append('无预设白格')
    else:
        preset_disp_whites = '[' + ', '.join(['(' + str(r + 1) + ', ' + str(c + 1) + ')' for (r, c) in preset_whites]) + ']'
        parts.append(f'以下坐标的格子必为白 {preset_disp_whites}')
    # 汇总
    return '；'.join(parts)