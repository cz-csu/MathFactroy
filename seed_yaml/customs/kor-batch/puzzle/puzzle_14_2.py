# filename: puzzle_14_6.py
import random
from typing import List, Tuple, Optional, Set, Dict

Coord = Tuple[int, int]


def _neighbors_4(r: int, c: int, rows: int, cols: int) -> List[Coord]:
    res = []
    if r > 0:
        res.append((r - 1, c))
    if r < rows - 1:
        res.append((r + 1, c))
    if c > 0:
        res.append((r, c - 1))
    if c < cols - 1:
        res.append((r, c + 1))
    return res


# 仍保留：若未来需要扩展其他题型
def pick_wire_len(rows: int, cols: int) -> int:
    total = rows * cols
    low = max(rows + cols, (total * 25 + 99) // 100)
    high = (total * 40 + 99) // 100
    if high <= low:
        high = low + 1
    return random.randint(low, high)


# 仍保留：兼容旧接口，不在当前题面使用
def gen_wall_tree(rows: int, cols: int, target_len: int) -> List[str]:
    corners = {(0, 0), (0, cols - 1), (rows - 1, 0), (rows - 1, cols - 1)}
    all_cells = [(r, c) for r in range(rows) for c in range(cols) if (r, c) not in corners]
    max_tries = 200
    for _ in range(max_tries):
        start = random.choice(all_cells)
        stack = [start]
        visited: Set[Coord] = {start}
        while len(visited) < target_len and stack:
            cr, cc = stack[-1]
            nbrs = [p for p in _neighbors_4(cr, cc, rows, cols) if p not in visited and p not in corners]
            random.shuffle(nbrs)
            moved = False
            for nr, nc in nbrs:
                visited.add((nr, nc))
                stack.append((nr, nc))
                moved = True
                break
            if not moved:
                stack.pop()
        if len(visited) == target_len:
            return [f"{r}_{c}" for r, c in visited]
    start = random.choice(all_cells)
    visited = {start}
    stack = [start]
    while len(visited) < max(3, target_len // 2) and stack:
        cr, cc = stack[-1]
        nbrs = [p for p in _neighbors_4(cr, cc, rows, cols) if p not in visited and p not in corners]
        random.shuffle(nbrs)
        if not nbrs:
            stack.pop()
            continue
        nr, nc = nbrs[0]
        visited.add((nr, nc))
        stack.append((nr, nc))
    return [f"{r}_{c}" for r, c in visited]


def _to_set(walls: List[str]) -> Set[Coord]:
    s: Set[Coord] = set()
    for key in walls:
        r, c = key.split("_")
        s.add((int(r), int(c)))
    return s


def validate_connected_acyclic(walls: List[str], rows: int, cols: int) -> bool:
    ws = _to_set(walls)
    if not ws:
        return False
    corners = {(0, 0), (0, cols - 1), (rows - 1, 0), (rows - 1, cols - 1)}
    if any(p in ws for p in corners):
        return False
    edges = 0
    for (r, c) in ws:
        for nr, nc in _neighbors_4(r, c, rows, cols):
            if (nr, nc) in ws:
                edges += 1
    edges //= 2
    start = next(iter(ws))
    seen = {start}
    queue = [start]
    while queue:
        cr, cc = queue.pop()
        for nr, nc in _neighbors_4(cr, cc, rows, cols):
            if (nr, nc) in ws and (nr, nc) not in seen:
                seen.add((nr, nc))
                queue.append((nr, nc))
    return len(seen) == len(ws) and edges == len(ws) - 1


def edge_wall_sums_exclude_corners(walls: List[str], rows: int, cols: int) -> Tuple[int, int, int, int]:
    ws = _to_set(walls)
    top = sum(1 for c in range(1, cols - 1) if (0, c) in ws)
    bottom = sum(1 for c in range(1, cols - 1) if (rows - 1, c) in ws)
    left = sum(1 for r in range(1, rows - 1) if (r, 0) in ws)
    right = sum(1 for r in range(1, rows - 1) if (r, cols - 1) in ws)
    return top, bottom, left, right


def boundary_wall_count_by_clues(matrix: List[List[Optional[int]]],
                                 top_inner: int, bottom_inner: int,
                                 left_inner: int, right_inner: int) -> int:
    if matrix[0][0] is None or matrix[0][-1] is None or matrix[-1][0] is None or matrix[-1][-1] is None:
        return -1
    return top_inner + bottom_inner + left_inner + right_inner


def check_diag_same_numbers(matrix: List[List[Optional[int]]]) -> bool:
    if not matrix:
        return True
    rows = len(matrix)
    cols = len(matrix[0])
    for r in range(rows):
        for c in range(cols):
            v = matrix[r][c]
            if v is None:
                continue
            rr, cc = r + 1, c + 1
            if rr < rows and cc < cols:
                if matrix[rr][cc] is not None and matrix[rr][cc] == v:
                    return False
            rr, cc = r - 1, c + 1
            if rr >= 0 and cc < cols:
                if matrix[rr][cc] is not None and matrix[rr][cc] == v:
                    return False
    return True


def build_number_matrix(rows: int, cols: int, walls: List[str], clue_ratio_percent: int) -> List[List[Optional[int]]]:
    ws = _to_set(walls)
    corners = [(0, 0), (0, cols - 1), (rows - 1, 0), (rows - 1, cols - 1)]
    for cr, cc in corners:
        if (cr, cc) in ws:
            return [[None for _ in range(cols)] for _ in range(rows)]
    counts: Dict[Coord, int] = {}
    for r in range(rows):
        for c in range(cols):
            if (r, c) in ws:
                continue
            cnt = 0
            for nr, nc in _neighbors_4(r, c, rows, cols):
                if (nr, nc) in ws:
                    cnt += 1
            counts[(r, c)] = cnt
    matrix: List[List[Optional[int]]] = [[None for _ in range(cols)] for _ in range(rows)]
    for cr, cc in corners:
        matrix[cr][cc] = counts[(cr, cc)]
    show_prob = max(10, min(90, clue_ratio_percent)) / 100.0
    for r in range(rows):
        for c in range(cols):
            if (r, c) in ws or (r, c) in corners:
                continue
            if random.random() < show_prob:
                matrix[r][c] = counts[(r, c)]
    def violates(mtx: List[List[Optional[int]]]) -> bool:
        return not check_diag_same_numbers(mtx)
    loops = 0
    while violates(matrix) and loops < 200:
        loops += 1
        changed = False
        for r in range(rows):
            for c in range(cols):
                v = matrix[r][c]
                if v is None:
                    continue
                for rr, cc in ((r + 1, c + 1), (r - 1, c + 1)):
                    if 0 <= rr < rows and 0 <= cc < cols:
                        if matrix[rr][cc] is not None and matrix[rr][cc] == v:
                            if random.random() < 0.5 and (r, c) not in corners:
                                matrix[r][c] = None
                                changed = True
                            elif (rr, cc) not in corners:
                                matrix[rr][cc] = None
                                changed = True
        if not changed:
            break
    return matrix


def matrix_to_block(matrix: List[List[Optional[int]]]) -> str:
    lines = []
    for row in matrix:
        line = " ".join([str(x) if x is not None else "X" for x in row])
        lines.append(line)
    return "\n".join(lines)


def _phrase_diff(a_name: str, b_name: str, diff: int, a_var: str, b_var: str) -> str:
    # 补充代数表达
    if diff == 0:
        return f"{b_name}与{a_name}相同（即 {b_var} - {a_var} = 0）"
    if diff > 0:
        return f"{b_name}比{a_name}多{diff}个（即 {b_var} - {a_var} = {diff}）"
    return f"{b_name}比{a_name}少{abs(diff)}个（即 {b_var} - {a_var} = {diff}）"


def _build_lin_text(a: int, b: int, total: int, side_a: str, side_b: str, var_a: str, var_b: str) -> str:
    return f"将{side_a}按{a}倍与{side_b}按{b}倍相加的结果为{total}个（即 {a}{var_a} + {b}{var_b} = {total}）"


def _rand_coprime_pair() -> Tuple[int, int]:
    # 去除(1,1)以避免与求和方程联立时行列式为0的退化情形
    candidates = [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)]
    return random.choice(candidates)


def gen_edge_relations_dict(top: int, bottom: int, left: int, right: int) -> Dict[str, object]:
    """
    构造关系字典：
    - 每一对（T,B）与（L,R）必含一个加权线性方程 (lin_tb / lin_lr)
    - 并在和(sum_*)与差(diff_*)中选其一进行补充
    - 至少出现一条奇偶性约束（若随机未出现则强制补一条）
    - 禁止出现四边总和约束
    """
    a_tb, b_tb = _rand_coprime_pair()
    S_tb = a_tb * top + b_tb * bottom
    a_lr, b_lr = _rand_coprime_pair()
    S_lr = a_lr * left + b_lr * right

    rel: Dict[str, object] = {}

    # 上下：必含 lin_tb，和/差二选一
    rel['lin_tb'] = {'a': a_tb, 'b': b_tb, 'sum': S_tb}
    if random.random() < 0.5:
        rel['sum_tb'] = top + bottom
    else:
        rel['diff_tb'] = bottom - top

    # 左右：必含 lin_lr，和/差二选一
    rel['lin_lr'] = {'a': a_lr, 'b': b_lr, 'sum': S_lr}
    if random.random() < 0.5:
        rel['sum_lr'] = left + right
    else:
        rel['diff_rl'] = right - left

    # 奇偶性：随机添加，若全部未添加则补一条
    def maybe_par(val: int) -> Optional[str]:
        if random.random() < 0.5:
            return 'even' if (val % 2 == 0) else 'odd'
        return None

    par_t = maybe_par(top)
    par_b = maybe_par(bottom)
    par_l = maybe_par(left)
    par_r = maybe_par(right)

    if not any([par_t, par_b, par_l, par_r]):
        # 强制补充至少一条奇偶
        choice = random.choice(['t', 'b', 'l', 'r'])
        if choice == 't':
            par_t = 'even' if (top % 2 == 0) else 'odd'
        elif choice == 'b':
            par_b = 'even' if (bottom % 2 == 0) else 'odd'
        elif choice == 'l':
            par_l = 'even' if (left % 2 == 0) else 'odd'
        else:
            par_r = 'even' if (right % 2 == 0) else 'odd'

    if par_t:
        rel['par_t'] = par_t
    if par_b:
        rel['par_b'] = par_b
    if par_l:
        rel['par_l'] = par_l
    if par_r:
        rel['par_r'] = par_r

    # 文本：补充代数式
    text_lines: List[str] = []
    if 'sum_tb' in rel:
        ssum = int(rel['sum_tb'])
        text_lines.append(f"上边与下边之和为{ssum}个（即 T + B = {ssum}）")
    if 'diff_tb' in rel:
        dd = int(rel['diff_tb'])
        text_lines.append(_phrase_diff("上边", "下边", dd, "T", "B"))
    if 'lin_tb' in rel:
        a = int(rel['lin_tb']['a'])
        b = int(rel['lin_tb']['b'])
        s = int(rel['lin_tb']['sum'])
        text_lines.append(_build_lin_text(a, b, s, "上边", "下边", "T", "B"))

    if 'sum_lr' in rel:
        ssum = int(rel['sum_lr'])
        text_lines.append(f"左边与右边之和为{ssum}个（即 L + R = {ssum}）")
    if 'diff_rl' in rel:
        dd = int(rel['diff_rl'])
        text_lines.append(_phrase_diff("左边", "右边", dd, "L", "R"))
    if 'lin_lr' in rel:
        a = int(rel['lin_lr']['a'])
        b = int(rel['lin_lr']['b'])
        s = int(rel['lin_lr']['sum'])
        text_lines.append(_build_lin_text(a, b, s, "左边", "右边", "L", "R"))

    if rel.get('par_t'):
        text_lines.append(f"上边为{ '偶数' if rel['par_t'] == 'even' else '奇数' }（即 T 为{ '偶数' if rel['par_t'] == 'even' else '奇数' }）")
    if rel.get('par_b'):
        text_lines.append(f"下边为{ '偶数' if rel['par_b'] == 'even' else '奇数' }（即 B 为{ '偶数' if rel['par_b'] == 'even' else '奇数' }）")
    if rel.get('par_l'):
        text_lines.append(f"左边为{ '偶数' if rel['par_l'] == 'even' else '奇数' }（即 L 为{ '偶数' if rel['par_l'] == 'even' else '奇数' }）")
    if rel.get('par_r'):
        text_lines.append(f"右边为{ '偶数' if rel['par_r'] == 'even' else '奇数' }（即 R 为{ '偶数' if rel['par_r'] == 'even' else '奇数' }）")

    rel['text'] = text_lines
    rel['__actual__'] = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
    return rel


def _linear_solve(a1: int, b1: int, s1: int, a2: int, b2: int, s2: int) -> Tuple[float, float]:
    det = a1 * b2 - a2 * b1
    if det == 0:
        raise ValueError("系数矩阵不可逆")
    x = (s1 * b2 - s2 * b1) / det
    y = (a1 * s2 - a2 * s1) / det
    return x, y


def _apply_parity(val: int, tag: Optional[str]) -> bool:
    if tag is None:
        return True
    if tag == 'even':
        return (val % 2) == 0
    if tag == 'odd':
        return (val % 2) == 1
    return True


def deduce_edges_from_rel(rel: Dict[str, object]) -> Tuple[int, int, int, int]:
    known: Dict[str, int] = rel.get('known', {})
    t: Optional[int] = known.get('top')
    b: Optional[int] = known.get('bottom')
    sum_tb = rel.get('sum_tb')
    diff_tb = rel.get('diff_tb')
    lin_tb = rel.get('lin_tb')

    if sum_tb is not None and diff_tb is not None:
        b_f = (int(sum_tb) + int(diff_tb)) / 2.0
        t_f = int(sum_tb) - b_f
        t, b = int(round(t_f)), int(round(b_f))

    if (t is None or b is None) and isinstance(lin_tb, dict):
        a = int(lin_tb['a']); bb = int(lin_tb['b']); s = int(lin_tb['sum'])
        if sum_tb is not None:
            t_f, b_f = _linear_solve(a, bb, s, 1, 1, int(sum_tb))
            t, b = int(round(t_f)), int(round(b_f))
        elif diff_tb is not None:
            t_f, b_f = _linear_solve(a, bb, s, -1, 1, int(diff_tb))
            t, b = int(round(t_f)), int(round(b_f))
        elif t is not None:
            rem = s - a * t
            if rem % bb != 0:
                raise ValueError("上下加权方程无整数解")
            b = rem // bb
        elif b is not None:
            rem = s - bb * b
            if rem % a != 0:
                raise ValueError("上下加权方程无整数解")
            t = rem // a

    if t is None or b is None:
        raise ValueError("上下边无法唯一确定")

    l: Optional[int] = known.get('left')
    r: Optional[int] = known.get('right')
    sum_lr = rel.get('sum_lr')
    diff_rl = rel.get('diff_rl')
    lin_lr = rel.get('lin_lr')

    if sum_lr is not None and diff_rl is not None:
        r_f = (int(sum_lr) + int(diff_rl)) / 2.0
        l_f = int(sum_lr) - r_f
        l, r = int(round(l_f)), int(round(r_f))

    if (l is None or r is None) and isinstance(lin_lr, dict):
        a = int(lin_lr['a']); bb = int(lin_lr['b']); s = int(lin_lr['sum'])
        if sum_lr is not None:
            l_f, r_f = _linear_solve(a, bb, s, 1, 1, int(sum_lr))
            l, r = int(round(l_f)), int(round(r_f))
        elif diff_rl is not None:
            l_f, r_f = _linear_solve(a, bb, s, -1, 1, int(diff_rl))
            l, r = int(round(l_f)), int(round(r_f))
        elif l is not None:
            rem = s - a * l
            if rem % bb != 0:
                raise ValueError("左右加权方程无整数解")
            r = rem // bb
        elif r is not None:
            rem = s - bb * r
            if rem % a != 0:
                raise ValueError("左右加权方程无整数解")
            l = rem // a

    if l is None or r is None:
        raise ValueError("左右边无法唯一确定")

    if not _apply_parity(t, rel.get('par_t')):
        raise ValueError("上边奇偶性不满足")
    if not _apply_parity(b, rel.get('par_b')):
        raise ValueError("下边奇偶性不满足")
    if not _apply_parity(l, rel.get('par_l')):
        raise ValueError("左边奇偶性不满足")
    if not _apply_parity(r, rel.get('par_r')):
        raise ValueError("右边奇偶性不满足")

    return int(t), int(b), int(l), int(r)


def _satisfy_rel(rel: Dict[str, object], t: int, b: int, l: int, r: int) -> bool:
    known: Dict[str, int] = rel.get('known', {})
    if 'top' in known and t != int(known['top']):
        return False
    if 'bottom' in known and b != int(known['bottom']):
        return False
    if 'left' in known and l != int(known['left']):
        return False
    if 'right' in known and r != int(known['right']):
        return False

    sum_tb = rel.get('sum_tb')
    if sum_tb is not None and (t + b) != int(sum_tb):
        return False
    diff_tb = rel.get('diff_tb')
    if diff_tb is not None and (b - t) != int(diff_tb):
        return False

    lin_tb = rel.get('lin_tb')
    if isinstance(lin_tb, dict):
        if (int(lin_tb['a']) * t + int(lin_tb['b']) * b) != int(lin_tb['sum']):
            return False

    sum_lr = rel.get('sum_lr')
    if sum_lr is not None and (l + r) != int(sum_lr):
        return False
    diff_rl = rel.get('diff_rl')
    if diff_rl is not None and (r - l) != int(diff_rl):
        return False

    lin_lr = rel.get('lin_lr')
    if isinstance(lin_lr, dict):
        if (int(lin_lr['a']) * l + int(lin_lr['b']) * r) != int(lin_lr['sum']):
            return False

    if not _apply_parity(t, rel.get('par_t')):
        return False
    if not _apply_parity(b, rel.get('par_b')):
        return False
    if not _apply_parity(l, rel.get('par_l')):
        return False
    if not _apply_parity(r, rel.get('par_r')):
        return False

    return True


def validate_relations_unique(rel: Dict[str, object]) -> bool:
    try:
        t, b, l, r = deduce_edges_from_rel(rel)
    except Exception:
        return False
    if any(v is None for v in (t, b, l, r)):
        return False
    if any((not isinstance(v, int)) for v in (t, b, l, r)):
        return False
    if any(v < 0 for v in (t, b, l, r)):
        return False
    actual = rel.get('__actual__')
    if isinstance(actual, dict):
        if not (t == actual['top'] and b == actual['bottom'] and l == actual['left'] and r == actual['right']):
            return False
    return True


def validate_relations_unique_scan(rel: Dict[str, object], rows: int, cols: int) -> bool:
    max_t = max(0, cols - 2)
    max_b = max(0, cols - 2)
    max_l = max(0, rows - 2)
    max_r = max(0, rows - 2)
    count = 0
    sol: Optional[Tuple[int, int, int, int]] = None
    for t in range(max_t + 1):
        for b in range(max_b + 1):
            for l in range(max_l + 1):
                for r in range(max_r + 1):
                    if _satisfy_rel(rel, t, b, l, r):
                        count += 1
                        sol = (t, b, l, r)
                        if count > 1:
                            return False
    if count != 1 or sol is None:
        return False
    try:
        dt, db, dl, dr = deduce_edges_from_rel(rel)
    except Exception:
        return False
    return sol == (dt, db, dl, dr)


def format_relations_text(rel: Dict[str, object]) -> str:
    lines = rel.get('text', [])
    # 编号输出，提升可读性
    return "\n".join([f"{i + 1}）{line}" for i, line in enumerate(lines)])


def sum_edges_count(edges: Tuple[int, int, int, int]) -> int:
    t, b, l, r = edges
    return t + b + l + r


def max_boundary_walls(rows: int, cols: int) -> int:
    return 2 * (rows - 2) + 2 * (cols - 2)


def edges_in_range(edges: Tuple[int, int, int, int], rows: int, cols: int) -> bool:
    if edges is None or len(edges) != 4:
        return False
    t, b, l, r = edges
    if not all(isinstance(x, int) for x in edges):
        return False
    return (0 <= t <= max(0, cols - 2)) and (0 <= b <= max(0, cols - 2)) and \
           (0 <= l <= max(0, rows - 2)) and (0 <= r <= max(0, rows - 2))


def sample_edge_counts(rows: int, cols: int) -> Dict[str, int]:
    """
    随机采样上下左右四段边界墙格数量：
    T,B ∈ [0, cols-2]；L,R ∈ [0, rows-2]
    返回字典：{'top': T, 'bottom': B, 'left': L, 'right': R}
    """
    mt = max(0, cols - 2)
    ml = max(0, rows - 2)
    t = random.randint(0, mt)
    b = random.randint(0, mt)
    l = random.randint(0, ml)
    r = random.randint(0, ml)
    return {'top': t, 'bottom': b, 'left': l, 'right': r}


def gen_edge_relations_unique(rows: int, cols: int) -> Dict[str, object]:
    """
    内聚唯一性生成器：
    - 随机采样T,B,L,R在合法范围内
    - 对同一组T,B,L,R反复尝试不同模板与奇偶附加（至少一条奇偶）
    - 通过validate_relations_unique与validate_relations_unique_scan双重校验
    - 如多次失败则换一组T,B,L,R
    - 最终若仍未成功，使用强约束兜底模板，确保唯一解（不过度显见）
    """
    mt = max(0, cols - 2)
    ml = max(0, rows - 2)

    # 多轮尝试寻找自然产生的唯一解模板
    for _ in range(120):  # 外层尝试不同T、B、L、R
        t = random.randint(0, mt)
        b = random.randint(0, mt)
        l = random.randint(0, ml)
        r = random.randint(0, ml)
        for _inner in range(24):  # 内层对同一组数尝试不同关系模板与奇偶附加
            rel = gen_edge_relations_dict(t, b, l, r)
            if validate_relations_unique(rel) and validate_relations_unique_scan(rel, rows, cols):
                return rel

    # 兜底：构造两个线性独立方程组并附加两条随机奇偶（而非四条），避免过度显见
    def build_strict_rel(tt: int, bb: int, ll: int, rr: int) -> Dict[str, object]:
        rel = {
            'sum_tb': tt + bb,
            'lin_tb': {'a': 1, 'b': 2, 'sum': tt + 2 * bb},
            'sum_lr': ll + rr,
            'lin_lr': {'a': 1, 'b': 3, 'sum': ll + 3 * rr},
            '__actual__': {'top': tt, 'bottom': bb, 'left': ll, 'right': rr},
        }
        # 随机添加两条奇偶
        sides = ['t', 'b', 'l', 'r']
        random.shuffle(sides)
        chosen = sides[:2]
        for ch in chosen:
            if ch == 't':
                rel['par_t'] = 'even' if tt % 2 == 0 else 'odd'
            elif ch == 'b':
                rel['par_b'] = 'even' if bb % 2 == 0 else 'odd'
            elif ch == 'l':
                rel['par_l'] = 'even' if ll % 2 == 0 else 'odd'
            else:
                rel['par_r'] = 'even' if rr % 2 == 0 else 'odd'

        lines: List[str] = []
        lines.append(f"上边与下边之和为{rel['sum_tb']}个（即 T + B = {rel['sum_tb']}）")
        lines.append(_build_lin_text(1, 2, int(rel['lin_tb']['sum']), "上边", "下边", "T", "B"))
        lines.append(f"左边与右边之和为{rel['sum_lr']}个（即 L + R = {rel['sum_lr']}）")
        lines.append(_build_lin_text(1, 3, int(rel['lin_lr']['sum']), "左边", "右边", "L", "R"))
        if rel.get('par_t'):
            lines.append(f"上边为{ '偶数' if rel['par_t'] == 'even' else '奇数' }（即 T 为{ '偶数' if rel['par_t'] == 'even' else '奇数' }）")
        if rel.get('par_b'):
            lines.append(f"下边为{ '偶数' if rel['par_b'] == 'even' else '奇数' }（即 B 为{ '偶数' if rel['par_b'] == 'even' else '奇数' }）")
        if rel.get('par_l'):
            lines.append(f"左边为{ '偶数' if rel['par_l'] == 'even' else '奇数' }（即 L 为{ '偶数' if rel['par_l'] == 'even' else '奇数' }）")
        if rel.get('par_r'):
            lines.append(f"右边为{ '偶数' if rel['par_r'] == 'even' else '奇数' }（即 R 为{ '偶数' if rel['par_r'] == 'even' else '奇数' }）")
        rel['text'] = lines
        return rel

    # 再次随机一组值以构造兜底模板
    tt = random.randint(0, mt)
    bb = random.randint(0, mt)
    ll = random.randint(0, ml)
    rr = random.randint(0, ml)
    fallback_rel = build_strict_rel(tt, bb, ll, rr)
    if validate_relations_unique_scan(fallback_rel, rows, cols):
        return fallback_rel
    # 若极端情况下失败，则不断微调直到成功
    for _ in range(200):
        tt = random.randint(0, mt)
        bb = random.randint(0, mt)
        ll = random.randint(0, ml)
        rr = random.randint(0, ml)
        fallback_rel = build_strict_rel(tt, bb, ll, rr)
        if validate_relations_unique_scan(fallback_rel, rows, cols):
            return fallback_rel
    return fallback_rel