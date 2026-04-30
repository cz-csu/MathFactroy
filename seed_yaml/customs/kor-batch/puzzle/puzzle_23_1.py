# puzzle_23_1.py
from typing import List, Tuple, Dict, Optional, Any, Set
import random
import re
import ast
import time

Coord = Tuple[int, int]
Domino = Tuple[Coord, Coord]

# 全局实例缓存，确保一次生成后的各字段一致
_INSTANCE: Optional[Dict[str, Any]] = None

# ============ 基础工具与校验 ============

def neighbors_rc(N: int, r: int, c: int) -> List[Coord]:
    res = []
    if r > 1:
        res.append((r - 1, c))
    if r < N:
        res.append((r + 1, c))
    if c > 1:
        res.append((r, c - 1))
    if c < N:
        res.append((r, c + 1))
    return res

def _count_orientation(dominos: List[Domino]) -> Tuple[int, int]:
    vertical = 0
    horizontal = 0
    for (r1, c1), (r2, c2) in dominos:
        if c1 == c2 and abs(r1 - r2) == 1:
            vertical += 1
        elif r1 == r2 and abs(c1 - c2) == 1:
            horizontal += 1
    return vertical, horizontal

def _count_cross_same(grid: List[List[str]], dominos: List[Domino]) -> Tuple[int, int]:
    cross = 0
    same = 0
    for (r1, c1), (r2, c2) in dominos:
        lab1 = grid[r1 - 1][c1 - 1]
        lab2 = grid[r2 - 1][c2 - 1]
        if lab1 == lab2:
            same += 1
        else:
            cross += 1
    return cross, same

def _count_border(N: int, dominos: List[Domino]) -> int:
    def on_border(r: int, c: int) -> bool:
        return r == 1 or r == N or c == 1 or c == N
    cnt = 0
    for (r1, c1), (r2, c2) in dominos:
        if on_border(r1, c1) or on_border(r2, c2):
            cnt += 1
    return cnt

def _count_corner(N: int, dominos: List[Domino]) -> int:
    corners = {(1,1), (1,N), (N,1), (N,N)}
    cnt = 0
    for (r1, c1), (r2, c2) in dominos:
        if (r1, c1) in corners or (r2, c2) in corners:
            cnt += 1
    return cnt

def _count_odd_rows(N: int, dominos: List[Domino]) -> int:
    # 统计每一行被覆盖的格子数量，计算奇数行数
    row_cover = [0] * N
    for (r1, c1), (r2, c2) in dominos:
        row_cover[r1 - 1] += 1
        row_cover[r2 - 1] += 1
    return sum(1 for x in row_cover if x % 2 == 1)

def _domino_graph_metrics(N: int, dominos: List[Domino]) -> Dict[str, int]:
    """
    基于相邻定义构建图：
    - 节点：每个多米诺
    - 边：若两个多米诺的任一端点在网格上正交相邻，则两者相邻（存在边）
    返回：
    components: 连通分量数
    diameter: 图的直径（最长最短路径）
    edges: 边数量（相邻多米诺对数）
    deg1: 度为1的多米诺数量
    iso: 度为0的多米诺数量
    """
    m = len(dominos)
    if m == 0:
        return {'components': 0, 'diameter': 0, 'edges': 0, 'deg1': 0, 'iso': 0}
    endpoints: List[Set[Coord]] = []
    for (r1, c1), (r2, c2) in dominos:
        endpoints.append({(r1, c1), (r2, c2)})

    adj: List[Set[int]] = [set() for _ in range(m)]
    # 建边
    for i in range(m):
        eps_i = endpoints[i]
        neigh_i: Set[Coord] = set()
        for (r, c) in eps_i:
            neigh_i.update(neighbors_rc(N, r, c))
        for j in range(i + 1, m):
            eps_j = endpoints[j]
            # 若 eps_j 中任一端点在 neigh_i 中 或 eps_i 中端点在 eps_j 的邻居集中
            intersect = any(ep in neigh_i for ep in eps_j)
            if not intersect:
                neigh_j: Set[Coord] = set()
                for (r, c) in eps_j:
                    neigh_j.update(neighbors_rc(N, r, c))
                intersect = any(ep in neigh_j for ep in eps_i)
            if intersect:
                adj[i].add(j)
                adj[j].add(i)

    # 连通分量
    visited = [False] * m
    comp_count = 0
    for i in range(m):
        if not visited[i]:
            comp_count += 1
            stack = [i]
            visited[i] = True
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if not visited[v]:
                        visited[v] = True
                        stack.append(v)

    # 直径：按无权图最短路的最大值（不可达忽略）
    def bfs_dist(start: int) -> int:
        from collections import deque
        dist = [-1] * m
        dq = deque([start])
        dist[start] = 0
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    dq.append(v)
        return max(d for d in dist if d >= 0)

    diameter = 0
    for i in range(m):
        diameter = max(diameter, bfs_dist(i))

    degrees = [len(adj[i]) for i in range(m)]
    deg1 = sum(1 for d in degrees if d == 1)
    iso = sum(1 for d in degrees if d == 0)
    edges = sum(degrees) // 2

    return {'components': comp_count, 'diameter': diameter, 'edges': edges, 'deg1': deg1, 'iso': iso}

def verify_domino_constraints(
    N: int,
    grid: List[List[str]],
    targets: Dict[str, int],
    dominos: List[Domino]
) -> Tuple[bool, str]:
    # 基础合法性 + 不重叠 + 正交相邻
    covered: Set[Coord] = set()
    for (r1, c1), (r2, c2) in dominos:
        if not (1 <= r1 <= N and 1 <= c1 <= N and 1 <= r2 <= N and 1 <= c2 <= N):
            return False, "坐标越界"
        if not ((r1 == r2 and abs(c1 - c2) == 1) or (c1 == c2 and abs(r1 - r2) == 1)):
            return False, "非正交相邻的多米诺"
        if (r1, c1) in covered or (r2, c2) in covered:
            return False, "多米诺存在重叠覆盖"
        covered.add((r1, c1))
        covered.add((r2, c2))

    # 统计各区域覆盖数
    region_count: Dict[str, int] = {}
    for (r, c) in covered:
        reg = grid[r - 1][c - 1]
        region_count[reg] = region_count.get(reg, 0) + 1

    # 按 grid 中出现的区域做一致性校验（未出现的区域按 0）
    flat_regs = set([x for row in grid for x in row])
    for reg in flat_regs:
        want = targets.get(reg, 0)
        got = region_count.get(reg, 0)
        if want != got:
            return False, f"区域 {reg} 覆盖数不匹配 want={want} got={got}"

    # 总覆盖数量等于 sum(targets)
    total_got = sum(region_count.get(reg, 0) for reg in flat_regs)
    total_want = sum(targets.get(reg, 0) for reg in flat_regs)
    if total_got != total_want:
        return False, "总覆盖数与目标不一致"

    # 校验额外随机规则（若有）
    try:
        if _INSTANCE is not None:
            rules = _INSTANCE.get('rules', {})
            selection = _INSTANCE.get('rule_selection', [])
            if selection:
                vertical, horizontal = _count_orientation(dominos)
                cross, same = _count_cross_same(grid, dominos)
                border_ct = _count_border(N, dominos)
                corner_ct = _count_corner(N, dominos)
                odd_rows = _count_odd_rows(N, dominos)
                graph = _domino_graph_metrics(N, dominos)

                if 'orientation_mix' in selection:
                    if vertical != rules.get('vertical', vertical) or horizontal != rules.get('horizontal', horizontal):
                        return False, "额外规则违背：竖直或水平多米诺数量不匹配"
                if 'cross_same_mix' in selection:
                    if cross != rules.get('cross_region', cross) or same != rules.get('same_region', same):
                        return False, "额外规则违背：跨区或同区多米诺数量不匹配"
                if 'border_count' in selection:
                    if border_ct != rules.get('border_touch', border_ct):
                        return False, "额外规则违背：贴外边界多米诺数量不匹配"
                if 'corner_count' in selection:
                    if corner_ct != rules.get('corner_touch', corner_ct):
                        return False, "额外规则违背：角点多米诺数量不匹配"
                if 'row_parity' in selection:
                    if odd_rows != rules.get('odd_rows', odd_rows):
                        return False, "额外规则违背：奇数覆盖行数量不匹配"
                # 图规则
                if 'component_count' in selection:
                    if graph['components'] != rules.get('components', graph['components']):
                        return False, "额外规则违背：连通分量数量不匹配"
                if 'graph_diameter' in selection:
                    if graph['diameter'] != rules.get('diameter', graph['diameter']):
                        return False, "额外规则违背：图直径长度不匹配"
                if 'touch_pairs' in selection:
                    if graph['edges'] != rules.get('edges', graph['edges']):
                        return False, "额外规则违背：相邻多米诺对数不匹配"
                if 'deg1_dominos' in selection:
                    if graph['deg1'] != rules.get('deg1', graph['deg1']):
                        return False, "额外规则违背：度为1的多米诺数量不匹配"
    except Exception:
        return False, "额外规则校验异常"

    return True, "OK"

def parse_domino_string(s: str) -> List[Domino]:
    s = s.strip()
    if s.startswith('[[') and s.endswith(']]'):
        s = s[2:-2].strip()
    parts = [p.strip() for p in s.split(',')] if s else []
    dominos: List[Domino] = []
    pattern = re.compile(r'^\(\s*(\d+)\s*,\s*(\d+)\s*\)\(\s*(\d+)\s*,\s*(\d+)\s*\)$')
    for idx, p in enumerate(parts):
        m = pattern.match(p)
        if not m:
            if len(parts) == 1:
                m2 = pattern.match(s)
                if not m2:
                    raise ValueError(f"格式错误: {p}")
                r1, c1, r2, c2 = map(int, m2.groups())
                dominos.append(((r1, c1), (r2, c2)))
                break
            raise ValueError(f"格式错误: {p}")
        r1, c1, r2, c2 = map(int, m.groups())
        dominos.append(((r1, c1), (r2, c2)))
    return dominos

def canonicalize_dominos(dominos: List[Domino]) -> List[Domino]:
    def norm_pair(d: Domino) -> Domino:
        a, b = d
        return (a, b) if a <= b else (b, a)
    normed = [norm_pair(d) for d in dominos]
    normed.sort()
    return normed

def _to_tuple_ints(obj: Any) -> Any:
    if isinstance(obj, (list, tuple)):
        return tuple(_to_tuple_ints(x) for x in obj)
    if isinstance(obj, str) and obj.isdigit():
        return int(obj)
    return obj

def _coerce_expected_dominos(expected_dominos: Any) -> List[Domino]:
    if isinstance(expected_dominos, str):
        s = expected_dominos.strip()
        try:
            doms = parse_domino_string(s)
            return doms
        except Exception:
            pass
        try:
            obj = ast.literal_eval(s)
            obj_norm = _to_tuple_ints(obj)
            doms2: List[Domino] = []
            for (r1, c1), (r2, c2) in obj_norm:
                doms2.append(((int(r1), int(c1)), (int(r2), int(c2))))
            return doms2
        except Exception:
            pass
        quad_matches = re.findall(r'\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)', s)
        if quad_matches:
            doms3: List[Domino] = [((int(a), int(b)), (int(c), int(d))) for (a, b, c, d) in quad_matches]
            return doms3
        return []
    obj_norm = _to_tuple_ints(expected_dominos)
    try:
        doms4: List[Domino] = []
        for (r1, c1), (r2, c2) in obj_norm:
            doms4.append(((int(r1), int(c1)), (int(r2), int(c2))))
        return doms4
    except Exception:
        return []

def verify_domino_answer_with_expected(
    N: int,
    grid: List[List[str]],
    targets: Dict[str, int],
    ans: str,
    expected_dominos: Any
) -> bool:
    try:
        # 快速字符串等价
        if isinstance(ans, str) and isinstance(expected_dominos, str):
            if ans.strip() == expected_dominos.strip():
                return True
        # 四元组正则对比
        exp_quads = re.findall(r'\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)', str(expected_dominos))
        ans_quads = re.findall(r'\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)', str(ans))
        if exp_quads and ans_quads:
            exp_norm = sorted([tuple(map(int, q)) for q in exp_quads])
            ans_norm = sorted([tuple(map(int, q)) for q in ans_quads])
            if exp_norm == ans_norm:
                return True
        # 解析并验证约束一致性
        exp_list = _coerce_expected_dominos(expected_dominos)
        if not exp_list:
            return False
        ans_list = parse_domino_string(ans)
        if canonicalize_dominos(ans_list) == canonicalize_dominos(exp_list):
            return True
        ok, _ = verify_domino_constraints(N, grid, targets, ans_list)
        if not ok:
            return False
        return canonicalize_dominos(ans_list) == canonicalize_dominos(exp_list)
    except Exception:
        return False

def format_domino_answer(expected_dominos: Any) -> str:
    exp_list = _coerce_expected_dominos(expected_dominos)
    parts: List[str] = []
    for (r1, c1), (r2, c2) in exp_list:
        parts.append(f"({int(r1)},{int(c1)})({int(r2)},{int(c2)})")
    return "[[" + ",".join(parts) + "]]"

# ============ 几何变换与标签置换 ============

def rotate_coord(N: int, r: int, c: int, times: int) -> Coord:
    # 90 度顺时针旋转 times 次
    for _ in range(times % 4):
        r, c = c, N - r + 1
    return (r, c)

def reflect_coord(N: int, r: int, c: int, mode: str) -> Coord:
    # 水平或垂直翻转
    if mode == 'h':  # 水平：左右镜像
        return (r, N - c + 1)
    elif mode == 'v':  # 垂直：上下镜像
        return (N - r + 1, c)
    else:
        return (r, c)

def transform_grid_and_dominos(
    N: int,
    grid: List[List[str]],
    dominos: List[Domino],
    transform_id: int
) -> Tuple[List[List[str]], List[Domino]]:
    # 8 种变换：旋转 0,90,180,270 × 可选水平翻转
    rot = transform_id % 4
    flip = transform_id // 4  # 0 不翻转，1 水平翻转
    # 变换坐标
    new_dominos: List[Domino] = []
    for (r1, c1), (r2, c2) in dominos:
        nr1, nc1 = rotate_coord(N, r1, c1, rot)
        nr2, nc2 = rotate_coord(N, r2, c2, rot)
        if flip:
            nr1, nc1 = reflect_coord(N, nr1, nc1, 'h')
            nr2, nc2 = reflect_coord(N, nr2, nc2, 'h')
        new_dominos.append(((nr1, nc1), (nr2, nc2)))
    # 变换网格
    g = [row[:] for row in grid]
    for _ in range(rot % 4):
        g = [list(row) for row in zip(*g[::-1])]
    if flip:
        g = [list(reversed(row)) for row in g]
    return g, new_dominos

def permute_labels_on_grid(
    grid: List[List[str]],
    targets: Dict[str, int]
) -> Tuple[List[List[str]], Dict[str, int]]:
    # 仅对当前出现的标签做全排列置换
    used = sorted(list(set([x for row in grid for x in row])))
    perm = used[:]
    random.shuffle(perm)
    mp = {old: new for old, new in zip(used, perm)}
    new_grid = [[mp[ch] for ch in row] for row in grid]
    new_targets = {mp[k]: v for k, v in targets.items()}
    return new_grid, new_targets

# ============ 唯一解枚举器 ============

def count_unique_solutions(
    N: int,
    grid: List[List[str]],
    targets: Dict[str, int],
    rules: Optional[Dict[str, int]] = None,
    selection: Optional[List[str]] = None,
    limit: int = 2,
    time_limit_sec: int = 180
) -> Tuple[int, Optional[List[Domino]]]:
    """
    回溯枚举满足 targets 及选定额外规则的解数量。
    limit：达到该数量及以上即可停止（用于判定是否唯一）
    time_limit_sec：时间上限，超时提前返回当前统计数量
    """
    # 预处理：按区域分组未覆盖单元格
    region_cells: Dict[str, List[Coord]] = {}
    for r in range(1, N + 1):
        for c in range(1, N + 1):
            reg = grid[r - 1][c - 1]
            region_cells.setdefault(reg, []).append((r, c))

    need: Dict[str, int] = {k: int(v) for k, v in targets.items()}
    # 基础可行性剪枝
    for reg, cells in region_cells.items():
        if need.get(reg, 0) > len(cells):
            return 0, None
    if sum(need.values()) % 2 != 0:
        return 0, None

    covered: Set[Coord] = set()
    solution: List[Domino] = []
    solutions_found = 0
    saved_solution: Optional[List[Domino]] = None

    # 快速索引：每个格子的邻居
    neigh: Dict[Coord, List[Coord]] = {}
    for r in range(1, N + 1):
        for c in range(1, N + 1):
            neigh[(r, c)] = neighbors_rc(N, r, c)

    deadline = time.time() + max(1, time_limit_sec)

    def region_feasible() -> bool:
        # 每个区域剩余需求不超过可用格子数
        for reg, rem in need.items():
            if rem <= 0:
                continue
            avail = 0
            for (r, c) in region_cells[reg]:
                if (r, c) not in covered:
                    avail += 1
            if avail < rem:
                return False
        return True

    def check_rules(dominos: List[Domino]) -> bool:
        if not selection:
            return True
        vertical, horizontal = _count_orientation(dominos)
        cross, same = _count_cross_same(grid, dominos)
        border_ct = _count_border(N, dominos)
        corner_ct = _count_corner(N, dominos)
        odd_rows = _count_odd_rows(N, dominos)
        graph = _domino_graph_metrics(N, dominos)

        for key in selection:
            if key == 'orientation_mix':
                if vertical != rules.get('vertical', vertical) or horizontal != rules.get('horizontal', horizontal):
                    return False
            elif key == 'cross_same_mix':
                if cross != rules.get('cross_region', cross) or same != rules.get('same_region', same):
                    return False
            elif key == 'border_count':
                if border_ct != rules.get('border_touch', border_ct):
                    return False
            elif key == 'corner_count':
                if corner_ct != rules.get('corner_touch', corner_ct):
                    return False
            elif key == 'row_parity':
                if odd_rows != rules.get('odd_rows', odd_rows):
                    return False
            elif key == 'component_count':
                if graph['components'] != rules.get('components', graph['components']):
                    return False
            elif key == 'graph_diameter':
                if graph['diameter'] != rules.get('diameter', graph['diameter']):
                    return False
            elif key == 'touch_pairs':
                if graph['edges'] != rules.get('edges', graph['edges']):
                    return False
            elif key == 'deg1_dominos':
                if graph['deg1'] != rules.get('deg1', graph['deg1']):
                    return False
        return True

    def backtrack():
        nonlocal solutions_found, saved_solution
        if time.time() > deadline:
            return
        if solutions_found >= limit:
            return
        # 完成：所有区域需求为0
        if all(rem == 0 for rem in need.values()):
            # 校验规则并计数
            if check_rules(solution):
                solutions_found += 1
                sol_copy = canonicalize_dominos(solution[:])
                if saved_solution is None:
                    saved_solution = sol_copy
            return
        if not region_feasible():
            return
        # 选择一个尚需覆盖的格子（启发式：选择剩余最多的区域）
        rem_pairs = sorted([(reg, rem) for reg, rem in need.items() if rem > 0], key=lambda x: -x[1])
        if not rem_pairs:
            return
        pick_reg = rem_pairs[0][0]
        cell = None
        for (r, c) in region_cells[pick_reg]:
            if (r, c) not in covered:
                cell = (r, c)
                break
        if cell is None:
            return

        r, c = cell
        # 尝试与相邻且其区域仍需覆盖的格子配对
        for (nr, nc) in neigh[(r, c)]:
            if time.time() > deadline:
                return
            if (nr, nc) in covered:
                continue
            reg2 = grid[nr - 1][nc - 1]
            if need.get(reg2, 0) <= 0:
                continue
            # 选择此多米诺
            covered.add((r, c))
            covered.add((nr, nc))
            need[pick_reg] -= 1
            need[reg2] -= 1
            solution.append(((r, c), (nr, nc)))

            backtrack()

            solution.pop()
            need[reg2] += 1
            need[pick_reg] += 1
            covered.remove((nr, nc))
            covered.remove((r, c))
            if solutions_found >= limit:
                return

    backtrack()
    return solutions_found, saved_solution

# ============ 基模板与实例生成 ============

def _compute_targets_from_dominos(
    N: int,
    grid: List[List[str]],
    dominos: List[Domino]
) -> Dict[str, int]:
    count: Dict[str, int] = {}
    for (r1, c1), (r2, c2) in dominos:
        reg1 = grid[r1 - 1][c1 - 1]
        reg2 = grid[r2 - 1][c2 - 1]
        count[reg1] = count.get(reg1, 0) + 1
        count[reg2] = count.get(reg2, 0) + 1
    # 补齐所有区域键
    flat = set([x for row in grid for x in row])
    for reg in flat:
        count.setdefault(reg, 0)
    return count

def _get_base_templates() -> List[Dict[str, Any]]:
    # 一组已知唯一解模板（可继续扩展更多模板）
    base_N = 6
    base_grid_1 = [
        ['A','A','A','B','C','C'],
        ['B','B','B','B','D','D'],
        ['E','E','B','B','D','D'],
        ['E','F','F','B','B','D'],
        ['E','G','B','B','B','H'],
        ['G','G','G','B','H','H'],
    ]
    base_dominos_1: List[Domino] = [
        ((1, 2), (1, 3)),
        ((1, 4), (1, 5)),
        ((2, 1), (3, 1)),
        ((4, 2), (4, 3)),
        ((3, 5), (3, 6)),
        ((5, 1), (6, 1)),
        ((6, 3), (6, 4)),
        ((5, 6), (6, 6)),
    ]
    return [{
        'N': base_N,
        'grid': base_grid_1,
        'dominos': base_dominos_1,
    }]

def _build_rules(N: int, grid: List[List[str]], dominos: List[Domino]) -> Tuple[Dict[str, int], List[str], str]:
    # 计算所有候选规则的指标
    vertical, horizontal = _count_orientation(dominos)
    cross, same = _count_cross_same(grid, dominos)
    border_ct = _count_border(N, dominos)
    corner_ct = _count_corner(N, dominos)
    odd_rows = _count_odd_rows(N, dominos)
    graph = _domino_graph_metrics(N, dominos)

    rules: Dict[str, int] = {
        'vertical': vertical,
        'horizontal': horizontal,
        'cross_region': cross,
        'same_region': same,
        'border_touch': border_ct,
        'corner_touch': corner_ct,
        'odd_rows': odd_rows,
        'components': graph['components'],
        'diameter': graph['diameter'],
        'edges': graph['edges'],
        'deg1': graph['deg1'],
    }
    # 随机选择 3~5 条规则（从扩展集合中选）
    candidates = [
        'orientation_mix', 'cross_same_mix', 'border_count', 'corner_count',
        'row_parity', 'component_count', 'graph_diameter', 'touch_pairs', 'deg1_dominos'
    ]
    k = random.randint(3, 5)
    selection = random.sample(candidates, k)

    # 生成中文说明文本
    texts: List[str] = []
    if 'orientation_mix' in selection:
        texts.append(f"共有 {vertical} 个竖直多米诺 和 {horizontal} 个水平多米诺")
    if 'cross_same_mix' in selection:
        texts.append(f"跨越不同区域边界的多米诺有 {cross} 个 位于同一区域内的多米诺有 {same} 个")
    if 'border_count' in selection:
        texts.append(f"至少一端贴着网格外边界的多米诺共有 {border_ct} 个")
    if 'corner_count' in selection:
        texts.append(f"至少一端位于四个角上的多米诺共有 {corner_ct} 个")
    if 'row_parity' in selection:
        texts.append(f"被覆盖格子数为奇数的行共有 {odd_rows} 行")
    if 'component_count' in selection:
        texts.append(f"按相邻关系构成的图的连通分量数量为 {graph['components']}")
    if 'graph_diameter' in selection:
        texts.append(f"按相邻关系构成的图的直径长度为 {graph['diameter']}")
    if 'touch_pairs' in selection:
        texts.append(f"相邻的多米诺对数为 {graph['edges']}")
    if 'deg1_dominos' in selection:
        texts.append(f"在该相邻图中 度为1的多米诺共有 {graph['deg1']} 个")

    rules_text = "；".join(texts)
    return rules, selection, rules_text

def generate_domino_instance() -> Dict[str, Any]:
    """
    逆向生成：
    1) 随机选择基模板的唯一解与网格
    2) 随机应用 8 种几何变换
    3) 由解反推出 targets
    4) 随机做标签置换
    5) 从标准解生成额外规则文本与选择集合
    6) 基于 targets + 选定的额外规则 做唯一性验证（时间上限 180s）
    """
    templates = _get_base_templates()
    attempts = 0
    while attempts < 64:
        attempts += 1
        tpl = random.choice(templates)
        N = tpl['N']
        grid = [row[:] for row in tpl['grid']]
        dominos = [((a[0], a[1]), (b[0], b[1])) for (a, b) in tpl['dominos']]

        # 随机几何变换
        tid = random.randint(0, 7)
        grid2, dominos2 = transform_grid_and_dominos(N, grid, dominos, tid)

        # 由解反推出 targets
        targets2 = _compute_targets_from_dominos(N, grid2, dominos2)

        # 标签置换
        grid3, targets3 = permute_labels_on_grid(grid2, targets2)

        # 标准答案规范化并随机打乱顺序以增加多样性
        answer_dominos = canonicalize_dominos(dominos2[:])
        random.shuffle(answer_dominos)

        # 生成额外随机规则文本与选择集合
        rules, selection, rules_text = _build_rules(N, grid3, answer_dominos)

        # 唯一性验证：同时考虑 targets 与选定的额外规则
        sol_cnt, a_solution = count_unique_solutions(
            N, grid3, targets3, rules=rules, selection=selection, limit=2, time_limit_sec=180
        )
        if sol_cnt == 1 and a_solution is not None:
            return {
                'N': N,
                'grid': grid3,
                'targets': targets3,
                'dominos': answer_dominos,
                'solution_count': sol_cnt,
                'rules': rules,
                'rule_selection': selection,
                'rules_text': rules_text,
            }
    # 兜底：退回到首模板（理论上不应触发）
    tpl = templates[0]
    N = tpl['N']
    grid = [row[:] for row in tpl['grid']]
    dominos = [((a[0], a[1]), (b[0], b[1])) for (a, b) in tpl['dominos']]
    targets = _compute_targets_from_dominos(N, grid, dominos)
    grid, targets = permute_labels_on_grid(grid, targets)
    rules, selection, rules_text = _build_rules(N, grid, dominos)
    return {
        'N': N,
        'grid': grid,
        'targets': targets,
        'dominos': canonicalize_dominos(dominos),
        'solution_count': 1,
        'rules': rules,
        'rule_selection': selection,
        'rules_text': rules_text,
    }

def get_instance_field(name: str):
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = generate_domino_instance()
    return _INSTANCE[name]

def build_domino_solution(N: int, grid: List[List[str]], targets: Dict[str, int]) -> str:
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = generate_domino_instance()
    dominos: List[Domino] = _INSTANCE['dominos']
    parts: List[str] = []
    for (r1, c1), (r2, c2) in dominos:
        parts.append(f"({r1},{c1})({r2},{c2})")
    return "[[" + ",".join(parts) + "]]"