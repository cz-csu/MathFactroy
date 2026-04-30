# coding: utf-8
# puzzle_15_9.py
# 高阶箭头数独生成（改进版）：随机已解数独 + 多箭头（直线/拐弯/任意） + 锚点/支撑已知数 + 细化规则 + 唯一性验证 + 控制已知数规模与至少一条递增（若可行）
import random
from z3 import And, Or, Distinct, Sum, If, Int, Solver, sat

# ------------------------------
# 基础数独构造与洗牌
# ------------------------------
def _in_bounds(r, c, n=9):
    return 0 <= r < n and 0 <= c < n

def _base_sudoku():
    grid = []
    for i in range(9):
        row = [((i * 3 + i // 3 + j) % 9) + 1 for j in range(9)]
        grid.append(row)
    return grid

def _permute_digits(grid):
    digits = list(range(1, 10))
    perm = digits[:]
    random.shuffle(perm)
    mp = {d: perm[d - 1] for d in digits}
    return [[mp[v] for v in row] for row in grid]

def _shuffle_rows(grid):
    bands = [grid[0:3], grid[3:6], grid[6:9]]
    bands = [random.sample(band, 3) for band in bands]
    random.shuffle(bands)
    new_grid = []
    for band in bands:
        new_grid.extend(band)
    return new_grid

def _shuffle_cols(grid):
    transposed = list(map(list, zip(*grid)))
    stacks = [transposed[0:3], transposed[3:6], transposed[6:9]]
    stacks = [random.sample(stack, 3) for stack in stacks]
    random.shuffle(stacks)
    new_transposed = []
    for stack in stacks:
        new_transposed.extend(stack)
    new_grid = list(map(list, zip(*new_transposed)))
    return new_grid

def _normalize_first_row(grid):
    # 内部规范化以便多样性与稳定性，不对外暴露
    row0 = grid[0]
    mp = {row0[j]: j + 1 for j in range(9)}
    return [[mp[v] for v in row] for row in grid]

def make_random_sudoku():
    g = _base_sudoku()
    g = _shuffle_rows(g)
    g = _shuffle_cols(g)
    g = _permute_digits(g)
    g = _normalize_first_row(g)
    return g

# ------------------------------
# 箭头形态构造（直线/拐弯/任意）
# ------------------------------
def _try_straight_arrows(grid, path_len=3):
    n = 9
    directions = [(0,1), (1,0), (0,-1), (-1,0)]
    candidates = []
    for r in range(n):
        for c in range(n):
            circle_val = grid[r][c]
            for dr, dc in directions:
                path = []
                ok = True
                rr, cc = r, c
                ssum = 0
                for _ in range(path_len):
                    rr += dr
                    cc += dc
                    if not _in_bounds(rr, cc, n):
                        ok = False
                        break
                    path.append((rr, cc))
                    ssum += grid[rr][cc]
                if ok and ssum == circle_val:
                    candidates.append({
                        'shape': 'straight',
                        'circle': (r + 1, c + 1),
                        'path': [(pr + 1, pc + 1) for (pr, pc) in path]
                    })
    return candidates

def _try_bend_arrows(grid, path_len=3):
    if path_len != 3:
        return []
    n = 9
    candidates = []
    dirs_primary = [(0,1), (1,0), (0,-1), (-1,0)]
    dirs_turn = {(0,1): [(1,0), (-1,0)],
                 (1,0): [(0,1), (0,-1)],
                 (0,-1): [(1,0), (-1,0)],
                 (-1,0): [(0,1), (0,-1)]}
    for r in range(n):
        for c in range(n):
            circle_val = grid[r][c]
            for d in dirs_primary:
                rr, cc = r, c
                seg = []
                ok = True
                for _ in range(2):
                    rr += d[0]
                    cc += d[1]
                    if not _in_bounds(rr, cc, n):
                        ok = False
                        break
                    seg.append((rr, cc))
                if not ok:
                    continue
                for td in dirs_turn[d]:
                    r3 = rr + td[0]
                    c3 = cc + td[1]
                    if not _in_bounds(r3, c3, n):
                        continue
                    path = seg + [(r3, c3)]
                    ssum = sum(grid[pr][pc] for (pr, pc) in path)
                    if ssum == circle_val:
                        candidates.append({
                            'shape': 'bend',
                            'circle': (r + 1, c + 1),
                            'path': [(pr + 1, pc + 1) for (pr, pc) in path]
                        })
    return candidates

def _combinations(arr, k):
    n = len(arr)
    if k == 0:
        yield []
        return
    stack = [(0, [])]
    while stack:
        i, chosen = stack.pop()
        if len(chosen) == k:
            yield chosen
            continue
        if i >= n:
            continue
        stack.append((i + 1, chosen + [arr[i]]))
        stack.append((i + 1, chosen))

def _path_values(grid, path_1based):
    return [grid[r-1][c-1] for (r, c) in path_1based]

def _path_values_distinct(grid, path_1based):
    vals = _path_values(grid, path_1based)
    return len(set(vals)) == len(vals)

def _path_values_strictly_increasing(grid, path_1based):
    vals = _path_values(grid, path_1based)
    for i in range(len(vals) - 1):
        if not (vals[i] < vals[i+1]):
            return False
    return True

def _fallback_arrow_anywhere(grid, path_len=3, avoid_cells=None, avoid_circle_vals=None, require_distinct_values_path=True):
    if avoid_cells is None:
        avoid_cells = set()
    if avoid_circle_vals is None:
        avoid_circle_vals = set()
    n = 9
    cells = [(r, c, grid[r-1][c-1]) for r in range(1, n+1) for c in range(1, n+1)]
    trials = 3000
    for _ in range(trials):
        p = random.sample(cells, path_len)
        if any((r, c) in avoid_cells for (r, c, _) in p):
            continue
        if require_distinct_values_path:
            if len(set(v for (_, _, v) in p)) != len(p):
                continue
        s = sum(v for (_, _, v) in p)
        if 1 <= s <= 9 and s not in avoid_circle_vals:
            circles = [(r, c) for (r, c, v) in cells
                       if v == s and (r, c) not in {(x[0], x[1]) for x in p} and (r, c) not in avoid_cells]
            if circles:
                circ = random.choice(circles)
                return {
                    'shape': 'any',
                    'circle': circ,
                    'path': [(x[0], x[1]) for x in p]
                }
    # 系统性兜底：组合穷举（小规模尝试）
    L = len(cells)
    idxs = list(range(L))
    count_limit = 5000
    tried = 0
    for combo in _combinations(idxs, path_len):
        if tried >= count_limit:
            break
        tried += 1
        p = [cells[i] for i in combo]
        if any((r, c) in avoid_cells for (r, c, _) in p):
            continue
        if require_distinct_values_path:
            if len(set(v for (_, _, v) in p)) != len(p):
                continue
        s = sum(v for (_, _, v) in p)
        if 1 <= s <= 9 and s not in avoid_circle_vals:
            circles = [(r, c) for (r, c, v) in cells
                       if v == s and (r, c) not in {(x[0], x[1]) for x in p} and (r, c) not in avoid_cells]
            if circles:
                circ = circles[0]
                return {
                    'shape': 'any',
                    'circle': circ,
                    'path': [(x[0], x[1]) for x in p]
                }
    return None

def _collect_reserved(arrows):
    reserved = set()
    for a in arrows:
        reserved.add((a['circle'][0], a['circle'][1]))
        for p in a['path']:
            reserved.add((p[0], p[1]))
    return reserved

def find_arrows_general(grid, arrow_count=2, path_len_min=2, path_len_max=4, prefer_disjoint=True):
    """
    仅选择路径数值两两不同的箭头；全局尽量保持不同圆圈值（通过实际选择避免重复）。
    """
    arrows = []
    used_cells = set()
    used_circle_vals = set()
    tries = 0
    max_tries = 8000
    n = 9
    while len(arrows) < arrow_count and tries < max_tries:
        tries += 1
        L = random.randint(path_len_min, path_len_max)
        candidates = _try_straight_arrows(grid, path_len=L)
        if L == 3:
            candidates += _try_bend_arrows(grid, path_len=L)
        random.shuffle(candidates)

        def cand_ok(cand):
            cr, cc = cand['circle']
            circle_val = grid[cr-1][cc-1]
            if circle_val in used_circle_vals:
                return False
            if not _path_values_distinct(grid, cand['path']):
                return False
            if prefer_disjoint:
                cells = {cand['circle'], *cand['path']}
                if not cells.isdisjoint(used_cells):
                    return False
            return True

        picked = None
        for cand in candidates:
            if cand_ok(cand):
                picked = cand
                break

        if picked is None:
            avoid = used_cells if prefer_disjoint else None
            picked = _fallback_arrow_anywhere(
                grid,
                path_len=L,
                avoid_cells=avoid if avoid else None,
                avoid_circle_vals=used_circle_vals,
                require_distinct_values_path=True
            )

        if picked is not None:
            arrows.append(picked)
            if prefer_disjoint:
                used_cells |= {picked['circle'], *picked['path']}
            cr, cc = picked['circle']
            used_circle_vals.add(grid[cr-1][cc-1])

    if not arrows:
        a = _fallback_arrow_anywhere(grid, path_len=3, avoid_cells=None, avoid_circle_vals=set(), require_distinct_values_path=True)
        if a is None:
            raise ValueError('failed to construct any arrow')
        arrows.append(a)
    return arrows

# ------------------------------
# 锚点与支撑已知数
# ------------------------------
def choose_anchor_givens(grid, arrows, count=8):
    n = 9
    reserved = {(1, c) for c in range(1, n+1)}
    reserved |= _collect_reserved(arrows)

    block_cells = {}
    for br in range(3):
        for bc in range(3):
            cells = []
            for r in range(br*3+1, br*3+4):
                for c in range(bc*3+1, bc*3+4):
                    if (r, c) not in reserved:
                        cells.append((r, c))
            block_cells[(br, bc)] = cells

    anchors = []
    blocks = [(br, bc) for br in range(3) for bc in range(3)]
    random.shuffle(blocks)
    idx = 0
    tried = 0
    max_rounds = 3000
    while len(anchors) < count and tried < max_rounds:
        br, bc = blocks[idx % 9]
        idx += 1
        tried += 1
        if not block_cells[(br, bc)]:
            continue
        r, c = random.choice(block_cells[(br, bc)])
        block_cells[(br, bc)].remove((r, c))
        anchors.append({'r': r, 'c': c, 'v': grid[r-1][c-1]})

    if len(anchors) < count:
        all_candidates = [(r, c) for r in range(2, n+1) for c in range(1, n+1) if (r, c) not in reserved]
        random.shuffle(all_candidates)
        used = {(e['r'], e['c']) for e in anchors}
        for (r, c) in all_candidates:
            if (r, c) in used:
                continue
            anchors.append({'r': r, 'c': c, 'v': grid[r-1][c-1]})
            if len(anchors) >= count:
                break

    return anchors

def choose_support_givens(grid, arrows, count=16, anchors=None):
    n = 9
    reserved = {(1, c) for c in range(1, n+1)}
    reserved |= _collect_reserved(arrows)
    if anchors:
        for d in anchors:
            reserved.add((d['r'], d['c']))

    block_cells = {}
    for br in range(3):
        for bc in range(3):
            cells = []
            for r in range(br*3+1, br*3+4):
                for c in range(bc*3+1, bc*3+4):
                    if (r, c) not in reserved:
                        cells.append((r, c))
            block_cells[(br, bc)] = cells

    extras = []
    blocks = [(br, bc) for br in range(3) for bc in range(3)]
    random.shuffle(blocks)
    idx = 0
    tried_rounds = 0
    max_rounds = 4000
    while len(extras) < count and tried_rounds < max_rounds:
        br, bc = blocks[idx % 9]
        idx += 1
        tried_rounds += 1
        if not block_cells[(br, bc)]:
            continue
        r, c = random.choice(block_cells[(br, bc)])
        block_cells[(br, bc)].remove((r, c))
        extras.append({'r': r, 'c': c, 'v': grid[r-1][c-1]})

    if len(extras) < count:
        all_candidates = [(r, c) for r in range(2, n+1) for c in range(1, n+1) if (r, c) not in reserved]
        random.shuffle(all_candidates)
        used = {(e['r'], e['c']) for e in extras}
        for (r, c) in all_candidates:
            if (r, c) in used:
                continue
            extras.append({'r': r, 'c': c, 'v': grid[r-1][c-1]})
            if len(extras) >= count:
                break

    return extras

# ------------------------------
# 文本与约束生成辅助（基础）
# ------------------------------
def gen_arrow_cells(arrows, grid):
    res = []
    for a in arrows:
        cr, cc = a['circle']
        res.append({'r': cr, 'c': cc, 'v': grid[cr - 1][cc - 1]})
        for (pr, pc) in a['path']:
            res.append({'r': pr, 'c': pc, 'v': grid[pr - 1][pc - 1]})
    return res

def gen_arrow_text(arrows):
    lines = []
    for i, a in enumerate(arrows, 1):
        ptxt = ' '.join([f'r{pr}c{pc}' for (pr, pc) in a['path']])
        if a['shape'] == 'straight':
            shape_cn = '直线路径'
        elif a['shape'] == 'bend':
            shape_cn = '拐弯路径'
        else:
            shape_cn = '任意路径'
        lines.append(f'第{i}条箭头形态为{shape_cn} 圆r{a["circle"][0]}c{a["circle"][1]} 路径依次为 {ptxt}')
    return ' '.join(lines)

def gen_arrow_constraints(cell_s, rkeys, ckeys, arrows):
    clauses = []
    for a in arrows:
        cr, cc = a['circle']
        circle = cell_s[(rkeys[cr - 1], ckeys[cc - 1])]
        plist = [cell_s[(rkeys[pr - 1], ckeys[pc - 1])] for (pr, pc) in a['path']]
        clauses.append(circle == Sum(plist))
    return And(clauses) if clauses else And([])

def gen_given_equalities(cell_s, rkeys, ckeys, givens):
    eqs = []
    for d in givens:
        r, c, v = d['r'], d['c'], d['v']
        eqs.append(cell_s[(rkeys[r - 1], ckeys[c - 1])] == v)
    return And(eqs) if eqs else And([])

# ------------------------------
# 细化规则设计与约束生成
# ------------------------------
def _circle_value_from_grid(grid, rc):
    r, c = rc
    return grid[r-1][c-1]

def design_extra_rules(arrows, grid):
    """
    为每条箭头生成细化规则：
    - 路径内格互不相同（始终开启）
    - 若存在路径数值本就递增的箭头，至少指定1条严格递增；其余随机启用
    - 每个圆圈指明奇偶性（以解为准）
    - 全局圆圈两两不同（若事实成立则开启）
    """
    per = []
    candidates_inc = [i for i, a in enumerate(arrows) if len(a['path']) >= 2 and _path_values_strictly_increasing(grid, a['path'])]
    random.shuffle(candidates_inc)
    inc_indices = set()
    if candidates_inc:
        k = random.randint(1, len(candidates_inc))
        inc_indices = set(candidates_inc[:k])

    txts = []
    circle_vals = []
    for i, a in enumerate(arrows, 1):
        par = 'even' if (_circle_value_from_grid(grid, a['circle']) % 2 == 0) else 'odd'
        circle_vals.append(_circle_value_from_grid(grid, a['circle']))
        per.append({'distinct_path': True, 'increasing': (i-1) in inc_indices, 'parity': par})
    for i, rule in enumerate(per, 1):
        seg = f'第{i}条路径格互不相同'
        if rule['increasing']:
            seg += ' 且路径数字沿给定顺序严格递增'
        if rule['parity'] == 'even':
            seg += ' 圆圈为偶数'
        else:
            seg += ' 圆圈为奇数'
        txts.append(seg)
    global_distinct_circles = (len(set(circle_vals)) == len(circle_vals))
    if global_distinct_circles:
        txts.append('所有箭头的圆圈数字两两不同')
    desc = '；'.join(txts)
    inc_exists = any(x.get('increasing', False) for x in per)
    return {'per_arrow': per, 'global_circle_distinct': global_distinct_circles, 'desc': desc, 'inc_exists': inc_exists}

def gen_arrow_extra_constraints(cell_s, rkeys, ckeys, arrows, extra_rules):
    clauses = []
    for idx, a in enumerate(arrows):
        rules = extra_rules['per_arrow'][idx]
        cr, cc = a['circle']
        circle = cell_s[(rkeys[cr - 1], ckeys[cc - 1])]
        path_cells = [cell_s[(rkeys[pr - 1], ckeys[pc - 1])] for (pr, pc) in a['path']]
        if rules.get('distinct_path', False) and len(path_cells) >= 2:
            clauses.append(Distinct(path_cells))
        if rules.get('increasing', False) and len(path_cells) >= 2:
            for i in range(len(path_cells) - 1):
                clauses.append(path_cells[i] < path_cells[i+1])
        if rules.get('parity') == 'even':
            clauses.append(Or(circle == 2, circle == 4, circle == 6, circle == 8))
        elif rules.get('parity') == 'odd':
            clauses.append(Or(circle == 1, circle == 3, circle == 5, circle == 7, circle == 9))
    if extra_rules.get('global_circle_distinct', False) and len(arrows) >= 2:
        circles = [cell_s[(rkeys[a['circle'][0] - 1], ckeys[a['circle'][1] - 1])] for a in arrows]
        clauses.append(Distinct(circles))
    return And(clauses) if clauses else And([])

# ------------------------------
# 唯一性验证与构造（仅题面可见约束）
# ------------------------------
def _sudoku_core_constraints(X):
    cons = []
    for r in range(9):
        for c in range(9):
            cons.append(And(X[r][c] >= 1, X[r][c] <= 9))
    for r in range(9):
        cons.append(Distinct([X[r][c] for c in range(9)]))
    for c in range(9):
        cons.append(Distinct([X[r][c] for r in range(9)]))
    for rs in [0, 3, 6]:
        for cs in [0, 3, 6]:
            block = [X[rs + i][cs + j] for i in range(3) for j in range(3)]
            cons.append(Distinct(block))
    return cons

def _add_givens(cons, X, givens):
    for d in givens:
        r, c, v = d['r'], d['c'], d['v']
        cons.append(X[r-1][c-1] == v)

def _add_arrow_sum(cons, X, arrows):
    for a in arrows:
        cr, cc = a['circle']
        circle = X[cr-1][cc-1]
        plist = [X[pr-1][pc-1] for (pr, pc) in a['path']]
        cons.append(circle == Sum(plist))

def _add_arrow_extras(cons, X, arrows, extra_rules):
    for idx, a in enumerate(arrows):
        rules = extra_rules['per_arrow'][idx]
        cr, cc = a['circle']
        circle = X[cr-1][cc-1]
        path_cells = [X[pr-1][pc-1] for (pr, pc) in a['path']]
        if rules.get('distinct_path', False) and len(path_cells) >= 2:
            cons.append(Distinct(path_cells))
        if rules.get('increasing', False) and len(path_cells) >= 2:
            for i in range(len(path_cells) - 1):
                cons.append(path_cells[i] < path_cells[i+1])
        if rules.get('parity') == 'even':
            cons.append(Or(circle == 2, circle == 4, circle == 6, circle == 8))
        elif rules.get('parity') == 'odd':
            cons.append(Or(circle == 1, circle == 3, circle == 5, circle == 7, circle == 9))
    if extra_rules.get('global_circle_distinct', False) and len(arrows) >= 2:
        circles = [X[a['circle'][0]-1][a['circle'][1]-1] for a in arrows]
        cons.append(Distinct(circles))

def ensure_unique_with_timeout(n, arrows, anchors, extras, arrow_cells, extra_rules, timeout_ms=120000):
    """
    以Z3重建问题并在timeout_ms内验证唯一解，失败则抛出异常。
    仅使用题面可见的约束：数独基本约束 + 箭头和细化规则 + 已知数（锚点与支撑）。
    """
    X = [[Int(f'X_{r+1}_{c+1}') for c in range(n)] for r in range(n)]
    cons = []
    cons.extend(_sudoku_core_constraints(X))
    _add_givens(cons, X, anchors)
    _add_givens(cons, X, extras)
    _add_arrow_sum(cons, X, arrows)
    _add_arrow_extras(cons, X, arrows, extra_rules)

    s = Solver()
    s.set('timeout', timeout_ms)
    s.add(And(cons))
    if s.check() != sat:
        raise ValueError('no solution under given constraints')
    m1 = s.model()
    diff = []
    for r in range(n):
        for c in range(n):
            diff.append(X[r][c] != m1[X[r][c]])
    s.add(Or(diff))
    rc = s.check()
    if rc == sat:
        raise ValueError('multiple solutions found')
    return True

def refine_givens_to_unique(n, arrows, anchors, extras, arrow_cells, extra_rules, timeout_ms=120000, max_add=25):
    """
    若存在多解，基于第一个模型逐步补充支撑已知数，直到唯一解或达到上限。
    仅使用题面可见的约束（无对称破除、无隐藏条件）。
    返回更新后的支撑已知数列表（extras2）。
    """
    extras2 = list(extras)
    added = 0
    while True:
        X = [[Int(f'X_{r+1}_{c+1}') for c in range(n)] for r in range(n)]
        cons = []
        cons.extend(_sudoku_core_constraints(X))
        _add_givens(cons, X, anchors)
        _add_givens(cons, X, extras2)
        _add_arrow_sum(cons, X, arrows)
        _add_arrow_extras(cons, X, arrows, extra_rules)

        s = Solver()
        s.set('timeout', timeout_ms)
        s.add(And(cons))
        if s.check() != sat:
            raise ValueError('no solution under given constraints (during refine)')
        m1 = s.model()
        diff = []
        for r in range(n):
            for c in range(n):
                diff.append(X[r][c] != m1[X[r][c]])
        s.add(Or(diff))
        rc = s.check()
        if rc != sat:
            return extras2
        if added >= max_add:
            raise ValueError('multiple solutions found even after refine')
        # 不在箭头相关位置补充，避免直接给出箭头关键线索
        reserved = {(d['r'], d['c']) for d in arrow_cells}
        reserved |= {(d['r'], d['c']) for d in anchors}
        reserved |= {(d['r'], d['c']) for d in extras2}
        candidates = [(r, c) for r in range(1, n+1) for c in range(1, n+1) if (r, c) not in reserved]
        if not candidates:
            raise ValueError('no free cell to refine')
        r, c = random.choice(candidates)
        val = m1[X[r-1][c-1]].as_long()
        extras2.append({'r': r, 'c': c, 'v': val})
        added += 1