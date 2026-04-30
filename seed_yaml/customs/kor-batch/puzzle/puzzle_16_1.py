# puzzle_16_5.py
import random
from z3 import And, Or, Sum

def gen_x_latin(n, max_tries=20000):
    """
    Backtracking generator for an n x n Latin square where both main and anti-diagonals
    are permutations of 1..n. Returns a 2D list of ints in [1..n].
    """
    grid = [[0]*n for _ in range(n)]
    rows_used = [set() for _ in range(n)]
    cols_used = [set() for _ in range(n)]
    main_diag_used = set()
    anti_diag_used = set()

    cells = [(r, c) for r in range(n) for c in range(n)]
    cells.sort(key=lambda rc: (rc[0] == rc[1]) + (rc[0] + rc[1] == n - 1), reverse=True)

    def ok(r, c, v):
        if v in rows_used[r] or v in cols_used[c]:
            return False
        if r == c and v in main_diag_used:
            return False
        if r + c == n - 1 and v in anti_diag_used:
            return False
        return True

    def place(r, c, v):
        grid[r][c] = v
        rows_used[r].add(v)
        cols_used[c].add(v)
        if r == c:
            main_diag_used.add(v)
        if r + c == n - 1:
            anti_diag_used.add(v)

    def unplace(r, c, v):
        grid[r][c] = 0
        rows_used[r].remove(v)
        cols_used[c].remove(v)
        if r == c:
            main_diag_used.remove(v)
        if r + c == n - 1:
            anti_diag_used.remove(v)

    def backtrack(idx):
        if idx == n * n:
            return True
        r, c = cells[idx]
        vals = list(range(1, n + 1))
        random.shuffle(vals)
        for v in vals:
            if ok(r, c, v):
                place(r, c, v)
                if backtrack(idx + 1):
                    return True
                unplace(r, c, v)
        return False

    for _ in range(max_tries):
        for i in range(n):
            for j in range(n):
                grid[i][j] = 0
            rows_used[i].clear()
            cols_used[i].clear()
        main_diag_used.clear()
        anti_diag_used.clear()
        if backtrack(0):
            return grid

    if n == 4:
        return [
            [1, 2, 3, 4],
            [3, 4, 1, 2],
            [4, 3, 2, 1],
            [2, 1, 4, 3],
        ]
    raise RuntimeError("gen_x_latin failed to generate a grid")

def _neighbors(r, c, n):
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n:
            yield (nr, nc)

def gen_cages(solution, ops_pool, n):
    """
    Generate a connected cage partition from a given solution grid.
    Each cage is a dict: {'cells': [(r,c), ...], 'op': str, 'target': int}
    r,c are 1-based for YAML side keys.
    """
    unassigned = {(r, c) for r in range(n) for c in range(n)}
    cages = []
    max_singletons = max(1, n // 2)
    singletons = 0

    while unassigned:
        start = random.choice(list(unassigned))
        pref_sizes = [2, 3, 2, 2, 3, 1] if n >= 4 else [2, 1]
        size = random.choice(pref_sizes)
        size = min(size, len(unassigned))
        if size == 1 and singletons >= max_singletons and len(unassigned) >= 2:
            size = 2

        region = {start}
        frontier = [start]
        while len(region) < size and frontier:
            fr = random.choice(frontier)
            cand = [p for p in _neighbors(fr[0], fr[1], n) if p in unassigned and p not in region]
            if not cand:
                frontier.remove(fr)
                continue
            pick = random.choice(cand)
            region.add(pick)
            frontier.append(pick)

        cells0 = sorted(list(region))
        for cell in cells0:
            unassigned.remove(cell)

        vals = [solution[r][c] for (r, c) in cells0]
        op = None
        target = None
        if len(vals) == 1:
            op = 'eq'
            target = vals[0]
            singletons += 1
        elif len(vals) == 2:
            feasible = []
            a, b = vals[0], vals[1]
            feasible.extend(['add', 'mul'])
            feasible.append('sub')
            if (a % b == 0) or (b % a == 0):
                feasible.append('div')
            choices = [x for x in feasible if x in ops_pool]
            if not choices:
                choices = ['add']
            op = random.choice(choices)
            if op == 'add':
                target = a + b
            elif op == 'mul':
                target = a * b
            elif op == 'sub':
                target = abs(a - b)
            elif op == 'div':
                if b != 0 and a % b == 0:
                    target = a // b
                else:
                    target = b // a
            else:
                op = 'add'
                target = a + b
        else:
            choices = [x for x in ['add', 'mul'] if x in ops_pool]
            if not choices:
                choices = ['add']
            op = random.choice(choices)
            if op == 'add':
                target = sum(vals)
            else:
                p = 1
                for v in vals:
                    p *= v
                target = p

        cage = {
            'cells': [(r + 1, c + 1) for (r, c) in cells0],
            'op': op,
            'target': int(target),
        }
        cages.append(cage)

    random.shuffle(cages)
    return cages

def format_cages(cages):
    """
    Human-readable Chinese text describing cages. One line per cage, no braces.
    """
    op_map = {
        'eq': '等于',
        'add': '加和',
        'mul': '乘积',
        'sub': '差值的绝对值',
        'div': '商',
    }
    lines = []
    for i, cage in enumerate(cages, 1):
        coords = ['r' + str(r) + 'c' + str(c) for (r, c) in cage['cells']]
        line = '区域' + str(i) + ' 包含 ' + ' '.join(coords) + ' 目标' + str(cage['target']) + ' 运算' + op_map.get(cage['op'], cage['op'])
        lines.append(line)
    return '\n'.join(lines)

def _mul_chain(lst):
    if not lst:
        return 1
    acc = lst[0]
    for v in lst[1:]:
        acc = acc * v
    return acc

def build_cage_constraint(cage, cells, rows, cols):
    """
    Convert a single cage to a Z3 BoolRef constraint using the DSL symbols.
    """
    zcells = []
    for (r, c) in cage['cells']:
        key = (rows[r - 1], cols[c - 1])
        zcells.append(cells[key])

    op = cage['op']
    t = int(cage['target'])
    if op == 'eq':
        return zcells[0] == t
    elif op == 'add':
        return Sum(zcells) == t
    elif op == 'mul':
        return _mul_chain(zcells) == t
    elif op == 'sub':
        if len(zcells) != 2:
            return Sum(zcells) == t
        a, b = zcells[0], zcells[1]
        return Or(a - b == t, b - a == t)
    elif op == 'div':
        if len(zcells) != 2:
            return Sum(zcells) == t
        a, b = zcells[0], zcells[1]
        return Or(And(a % b == 0, a / b == t), And(b % a == 0, b / a == t))
    else:
        return Sum(zcells) == t

def all_cage_constraints(cages, cells, rows, cols):
    return And([build_cage_constraint(c, cells, rows, cols) for c in cages])

# ---------------------------
# New operators for rule randomization and sum hints
# ---------------------------

def choose_diag_mode(n):
    """
    Randomly choose diagonal mode:
    0: none, 1: main, 2: anti, 3: both.
    Bias towards 'both' for stronger structure.
    """
    bag = [3, 3, 3, 1, 2, 0]
    return random.choice(bag)

def format_diag_text(diag_mode, n):
    """
    Render diagonal rule text according to the selected mode.
    """
    if diag_mode == 0:
        return '本题不包含对角线约束'
    elif diag_mode == 1:
        return '主对角线包含1到' + str(n) + '恰好一次'
    elif diag_mode == 2:
        return '副对角线包含1到' + str(n) + '恰好一次'
    else:
        return '主对角线与副对角线各自包含1到' + str(n) + '恰好一次'

def pick_row_hints(solution, n, diag_mode):
    """
    Pick a small random subset of rows and record their sums.
    More hints when diagonals are weaker; fewer when diagonals are stronger.
    Returns list of dicts: [{'r': r_index_1_based, 'sum': total}, ...]
    """
    if diag_mode == 3:
        k = random.randint(0, 2)
    else:
        k = random.randint(1, min(n, 3))
    rows = list(range(1, n + 1))
    random.shuffle(rows)
    rows = rows[:k]
    hints = []
    for r in rows:
        total = sum(solution[r - 1])
        hints.append({'r': r, 'sum': total})
    return hints

def pick_col_hints(solution, n, diag_mode):
    """
    Pick a small random subset of columns and record their sums.
    Returns list of dicts: [{'c': c_index_1_based, 'sum': total}, ...]
    """
    if diag_mode == 3:
        k = random.randint(0, 2)
    else:
        k = random.randint(1, min(n, 3))
    cols = list(range(1, n + 1))
    random.shuffle(cols)
    cols = cols[:k]
    hints = []
    for c in cols:
        total = sum(solution[r][c - 1] for r in range(n))
        hints.append({'c': c, 'sum': total})
    return hints

def format_hints(row_hints, col_hints):
    """
    Text block for row/column sum hints. No braces used.
    """
    lines = []
    if row_hints:
        for h in row_hints:
            lines.append('第' + str(h['r']) + '行加和等于' + str(h['sum']))
    if col_hints:
        for h in col_hints:
            lines.append('第' + str(h['c']) + '列加和等于' + str(h['sum']))
    if not lines:
        return '无行列加和提示'
    return '\n'.join(lines)

def rowcol_sum_constraints(row_hints, col_hints, cells, rows, cols):
    """
    Build Z3 constraints for the selected row/column sum hints.
    """
    cons = []
    for h in row_hints:
        r = h['r']
        t = h['sum']
        row_cells = [cells[(rows[r - 1], cols[j - 1])] for j in range(1, len(cols) + 1)]
        cons.append(Sum(row_cells) == t)
    for h in col_hints:
        c = h['c']
        t = h['sum']
        col_cells = [cells[(rows[i - 1], cols[c - 1])] for i in range(1, len(rows) + 1)]
        cons.append(Sum(col_cells) == t)
    if not cons:
        return And([])
    return And(cons)

# ---------------------------
# Inequality hints (adjacent cells)
# ---------------------------

def choose_ineq_hints(solution, n):
    """
    Choose a random subset of adjacent pairs with known 'greater than' relation.
    Returns list of dicts: [{'a': (r1, c1), 'b': (r2, c2)}] meaning a > b.
    Coordinates are 1-based.
    """
    pairs = []
    for r in range(n):
        for c in range(n):
            if r + 1 < n:
                if solution[r][c] != solution[r + 1][c]:
                    if solution[r][c] > solution[r + 1][c]:
                        pairs.append({'a': (r + 1, c + 1), 'b': (r + 2, c + 1)})
                    else:
                        pairs.append({'a': (r + 2, c + 1), 'b': (r + 1, c + 1)})
            if c + 1 < n:
                if solution[r][c] != solution[r][c + 1]:
                    if solution[r][c] > solution[r][c + 1]:
                        pairs.append({'a': (r + 1, c + 1), 'b': (r + 1, c + 2)})
                    else:
                        pairs.append({'a': (r + 1, c + 2), 'b': (r + 1, c + 1)})
    random.shuffle(pairs)
    k = random.randint(2, min(4, len(pairs))) if pairs else 0
    return pairs[:k]

def format_ineq_text(hints):
    if not hints:
        return '无比较提示'
    lines = []
    for h in hints:
        ra, ca = h['a']
        rb, cb = h['b']
        lines.append('r' + str(ra) + 'c' + str(ca) + '大于' + 'r' + str(rb) + 'c' + str(cb))
    return '\n'.join(lines)

def ineq_constraints(hints, cells, rows, cols):
    if not hints:
        return And([])
    cons = []
    for h in hints:
        ra, ca = h['a']
        rb, cb = h['b']
        cons.append(cells[(rows[ra - 1], cols[ca - 1])] > cells[(rows[rb - 1], cols[cb - 1])])
    return And(cons)

# ---------------------------
# Ring sum hints (outer/inner ring)
# ---------------------------

def _outer_ring_indices(n):
    ring = []
    for c in range(1, n + 1):
        ring.append((1, c))
    for r in range(2, n + 1):
        ring.append((r, n))
    for c in range(n - 1, 0, -1):
        ring.append((n, c))
    for r in range(n - 1, 1, -1):
        ring.append((r, 1))
    return ring

def _inner_ring_indices(n):
    if n < 5:
        return []
    ring = []
    for c in range(2, n):
        ring.append((2, c))
    for r in range(3, n):
        ring.append((r, n - 1))
    for c in range(n - 2, 1, -1):
        ring.append((n - 1, c))
    for r in range(n - 2, 2, -1):
        ring.append((r, 2))
    return ring

def ring_sum_hint(solution, n):
    """
    Returns dict: {'type': 'outer'/'inner', 'sum': total}
    For n=4: always outer; for n=5: random outer or inner.
    """
    if n == 4:
        R = _outer_ring_indices(n)
        total = sum(solution[r - 1][c - 1] for (r, c) in R)
        return {'type': 'outer', 'sum': int(total)}
    else:
        t = random.choice(['outer', 'inner'])
        if t == 'inner':
            R = _inner_ring_indices(n)
            if not R:
                R = _outer_ring_indices(n)
                t = 'outer'
        else:
            R = _outer_ring_indices(n)
        total = sum(solution[r - 1][c - 1] for (r, c) in R)
        return {'type': t, 'sum': int(total)}

def format_ring_text(hint):
    if not hint:
        return '未提供环加和提示'
    t = hint['type']
    s = hint['sum']
    if t == 'outer':
        return '外环加和等于' + str(s)
    else:
        return '内环加和等于' + str(s)

def ring_constraints(hint, cells, rows, cols):
    if not hint:
        return And([])
    n = len(rows)
    t = hint['type']
    target = hint['sum']
    if t == 'outer':
        R = _outer_ring_indices(n)
    else:
        R = _inner_ring_indices(n)
    zcells = [cells[(rows[r - 1], cols[c - 1])] for (r, c) in R]
    return Sum(zcells) == target

# ---------------------------
# Diagonal sum hint (if diagonal enabled)
# ---------------------------

def diag_sum_hint(solution, n, diag_mode):
    """
    If diag_mode == 0: return None
    Else choose one active diagonal ('main' or 'anti') and provide its sum
    """
    if diag_mode == 0:
        return None
    choices = []
    if diag_mode in (1, 3):
        choices.append('main')
    if diag_mode in (2, 3):
        choices.append('anti')
    pick = random.choice(choices)
    if pick == 'main':
        total = sum(solution[i][i] for i in range(n))
        return {'which': 'main', 'sum': int(total)}
    else:
        total = sum(solution[i][n - 1 - i] for i in range(n))
        return {'which': 'anti', 'sum': int(total)}

def format_diag_sum_text(hint, n):
    if not hint:
        return '未提供对角线加和提示'
    w = hint['which']
    s = hint['sum']
    if w == 'main':
        return '主对角线加和等于' + str(s)
    else:
        return '副对角线加和等于' + str(s)

def diag_sum_constraints(hint, cells, rows, cols):
    if not hint:
        return And([])
    n = len(rows)
    t = hint['sum']
    if hint['which'] == 'main':
        zcells = [cells[(rows[i], cols[i])] for i in range(n)]
    else:
        zcells = [cells[(rows[i], cols[n - 1 - i])] for i in range(n)]
    return Sum(zcells) == t

# ---------------------------
# 2x2 block parity hint
# ---------------------------

def choose_block_parity_hint(solution, n):
    """
    Randomly choose a 2x2 block top-left and compute parity of its sum.
    Returns dict: {'r': r, 'c': c, 'parity': 0 or 1}, 1-based r, c
    """
    if n < 2:
        return None
    r = random.randint(1, n - 1)
    c = random.randint(1, n - 1)
    total = solution[r - 1][c - 1] + solution[r - 1][c] + solution[r][c - 1] + solution[r][c]
    return {'r': r, 'c': c, 'parity': int(total % 2)}

def format_block_parity_text(hint):
    if not hint:
        return '未提供2×2区域奇偶性提示'
    r = hint['r']
    c = hint['c']
    parity = hint['parity']
    label = '偶数' if parity == 0 else '奇数'
    return 'r' + str(r) + 'c' + str(c) + '到r' + str(r + 1) + 'c' + str(c + 1) + '组成的2×2区域四格加和为' + label

def block_parity_constraints(hint, cells, rows, cols):
    if not hint:
        return And([])
    r = hint['r']
    c = hint['c']
    p = hint['parity']
    zcells = [
        cells[(rows[r - 1], cols[c - 1])],
        cells[(rows[r - 1], cols[c])],
        cells[(rows[r], cols[c - 1])],
        cells[(rows[r], cols[c])]
    ]
    # Sum(zcells) % 2 == p
    return (Sum(zcells) % 2) == p