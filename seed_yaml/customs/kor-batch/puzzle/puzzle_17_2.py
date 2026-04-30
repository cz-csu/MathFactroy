# puzzle_17_7.py
import random

def gen_solution_grid(n):
    """
    Generate a random Latin square solution grid of size n x n.
    Start from a cyclic Latin square and randomly permute rows, columns, and digits.
    Returns a list of lists (1-based values), index by [r-1][c-1].
    """
    base = [[((r + c) % n) + 1 for c in range(n)] for r in range(n)]
    digits = list(range(1, n + 1))
    random.shuffle(digits)
    grid = [[digits[val - 1] for val in row] for row in base]
    row_perm = list(range(n))
    random.shuffle(row_perm)
    grid = [grid[i] for i in row_perm]
    col_perm = list(range(n))
    random.shuffle(col_perm)
    grid = [[row[j] for j in col_perm] for row in grid]
    return grid

def sample_givens(sol_grid, n):
    """
    Sample a set of given cells (r, c, v) from the solution grid.
    Reduce the count to avoid trivial straight fills while keeping solvability.
    """
    low = max(1, n - 2)        # e.g., n=4 -> 2; n=6 -> 4
    high = max(low, n - 1)     # e.g., n=4 -> 3; n=6 -> 5
    k = random.randint(low, high)
    cells = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)]
    random.shuffle(cells)
    picks = cells[:k]
    givens = [(r, c, sol_grid[r - 1][c - 1]) for (r, c) in picks]
    return givens

def rand_density(n):
    """
    Random adjacency density for inequalities.
    Slightly lower to avoid overspecifying.
    """
    return random.uniform(0.2, 0.45)

def gen_inequalities(sol_grid, density):
    """
    Generate inequalities from adjacent cell pairs consistent with the solution grid.
    density: fraction of adjacency edges to include.
    Returns {'lt': [(r1,c1,r2,c2), ...], 'gt': [...]} with 1-based indices.
    """
    n = len(sol_grid)
    edges = []
    for r in range(1, n + 1):
        for c in range(1, n):
            edges.append(((r, c), (r, c + 1)))
    for r in range(1, n):
        for c in range(1, n + 1):
            edges.append(((r, c), (r + 1, c)))
    random.shuffle(edges)
    total = len(edges)
    take = max(0, min(total, int(round(total * density))))
    chosen = edges[:take]

    lt = []
    gt = []
    for (a, b) in chosen:
        r1, c1 = a
        r2, c2 = b
        v1 = sol_grid[r1 - 1][c1 - 1]
        v2 = sol_grid[r2 - 1][c2 - 1]
        if v1 < v2:
            lt.append((r1, c1, r2, c2))
        else:
            gt.append((r1, c1, r2, c2))
    return {'lt': lt, 'gt': gt}

def rand_cage_params(n):
    """
    Randomly choose cage parameters: number of cages and maximum size per cage.
    """
    cage_num_low = max(2, n - 1)
    cage_num_high = n + 1
    cage_num = random.randint(cage_num_low, cage_num_high)
    max_size = random.randint(2, min(3, n))
    return (cage_num, max_size)

def gen_cages(sol_grid, cage_num, max_size):
    """
    Generate non-overlapping cages from the solution grid.
    Each cage size between 2 and max_size. Returns [ ([(r,c), ...], sum), ... ].
    """
    n = len(sol_grid)
    pool = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)]
    random.shuffle(pool)
    cages = []
    attempts = 0
    while len(cages) < cage_num and len(pool) >= 2 and attempts < cage_num * 3:
        attempts += 1
        size = random.randint(2, max_size)
        if len(pool) < size:
            size = len(pool)
        if size < 2:
            break
        cells = pool[:size]
        pool = pool[size:]
        s = sum(sol_grid[r - 1][c - 1] for (r, c) in cells)
        cages.append((cells, s))
    return cages

def choose_target_cell(n, givens):
    """
    Choose a target cell (r, c) not covered by givens.
    """
    given_positions = {(r, c) for (r, c, _v) in givens}
    candidates = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1) if (r, c) not in given_positions]
    if not candidates:
        return (1, 1)
    return random.choice(candidates)

def rand_extra_k(n):
    """
    Randomly choose how many extra givens to extract after the first solve.
    Reduced to avoid overspecifying while still enabling uniqueness lock.
    """
    low = 1
    high = max(1, n // 2)  # e.g., n=4 -> 2; n=6 -> 3
    return random.randint(low, high)

def choose_extra_cells(n, givens, ask_cell, k):
    """
    Choose k extra positions (r, c) to be fixed later as additional givens.
    Exclude original givens and the ask_cell.
    """
    forbidden = {(r, c) for (r, c, _v) in givens}
    if ask_cell is not None:
        forbidden.add(tuple(ask_cell))
    pool = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1) if (r, c) not in forbidden]
    random.shuffle(pool)
    return pool[:min(k, len(pool))]

def format_triplets(trips):
    """
    Format a list of (r,c,v) as '(r,c)=v, ...'. If empty, return '无'.
    """
    if not trips:
        return '无'
    return ', '.join([f'({r},{c})={v}' for (r, c, v) in trips])

def format_ineq_text(ineq_list, op):
    """
    Format inequalities as '(r1,c1)op(r2,c2), ...'. If empty, return '无'.
    """
    if not ineq_list:
        return '无'
    return ', '.join([f'({r1},{c1}){op}({r2},{c2})' for (r1, c1, r2, c2) in ineq_list])

def format_cages_text(cages):
    """
    Format cages as '((r1,c1),(r2,c2),...) 和为 s, ...'. If empty, return '无'.
    """
    if not cages:
        return '无'
    parts = []
    for (cells, s) in cages:
        cell_str = ','.join([f'({r},{c})' for (r, c) in cells])
        parts.append(f'({cell_str}) 和为 {s}')
    return ', '.join(parts)

def rand_flag(p=0.5):
    """
    Return True with probability p.
    """
    return random.random() < p

def rand_ineq_mode():
    """
    Return an integer mode: 0 = both horizontal and vertical, 1 = horizontal-only, 2 = vertical-only.
    """
    return random.choice([0, 1, 2])

def filter_ineq_by_mode_cond(ineq_lt, ineq_gt, mode, use_flag):
    """
    Filter inequalities according to orientation mode and use_flag.
    mode: 0 both, 1 horizontal only, 2 vertical only
    use_flag: if False, return empty lists
    """
    if not use_flag:
        return ([], [])
    def is_horizontal(t):
        r1, c1, r2, c2 = t
        return r1 == r2 and c1 != c2
    def is_vertical(t):
        r1, c1, r2, c2 = t
        return c1 == c2 and r1 != r2
    if mode == 0:
        flt_lt = list(ineq_lt)
        flt_gt = list(ineq_gt)
    elif mode == 1:
        flt_lt = [t for t in ineq_lt if is_horizontal(t)]
        flt_gt = [t for t in ineq_gt if is_horizontal(t)]
    else:
        flt_lt = [t for t in ineq_lt if is_vertical(t)]
        flt_gt = [t for t in ineq_gt if is_vertical(t)]
    return (flt_lt, flt_gt)

def gen_thermo_chains(sol_grid, n):
    """
    Generate thermo chains that are strictly increasing in sol_grid.
    Returns a list of chains: [[(r,c), (r,c), ...], ...]
    If no increasing segment exists, returns [].
    """
    chains = []
    chain_num = random.choice([0, 1, 2])
    if chain_num == 0:
        return chains
    orientations = ['row', 'col']
    def strictly_increasing(vals):
        return all(vals[i] < vals[i+1] for i in range(len(vals)-1))
    tries = 0
    while len(chains) < chain_num and tries < chain_num * 10:
        tries += 1
        ori = random.choice(orientations)
        length = random.randint(3, min(5, n))
        if ori == 'row':
            r = random.randint(1, n)
            possible_starts = [c for c in range(1, n - length + 2)]
            random.shuffle(possible_starts)
            chosen = None
            for start_c in possible_starts:
                chain = [(r, c) for c in range(start_c, start_c + length)]
                vals = [sol_grid[r - 1][c - 1] for (_r, c) in chain]
                if strictly_increasing(vals):
                    chosen = chain
                    break
            if chosen:
                chains.append(chosen)
        else:
            c = random.randint(1, n)
            possible_starts = [r for r in range(1, n - length + 2)]
            random.shuffle(possible_starts)
            chosen = None
            for start_r in possible_starts:
                chain = [(r, c) for r in range(start_r, start_r + length)]
                vals = [sol_grid[r - 1][c - 1] for (r, _c) in chain]
                if strictly_increasing(vals):
                    chosen = chain
                    break
            if chosen:
                chains.append(chosen)
    return chains

def format_thermo_text(chains):
    """
    Format thermo chains as '(r1,c1)->(r2,c2)->...; ...'. If empty, return '无'.
    """
    if not chains:
        return '无'
    parts = []
    for ch in chains:
        seq = '->'.join([f'({r},{c})' for (r, c) in ch])
        parts.append(seq)
    return '; '.join(parts)

def gen_sandwiches(sol_grid, n):
    """
    Generate a small number of sandwich constraints on rows.
    Returns list of (r, c1, c2, S). If none selected, returns [].
    Enforce c2 >= c1 + 3 so that the inner segment length is at least 2.
    """
    cnt = random.choice([0, 1, 2])
    sandwiches = []
    if cnt == 0:
        return sandwiches
    tries = 0
    while len(sandwiches) < cnt and tries < cnt * 10:
        tries += 1
        r = random.randint(1, n)
        if n < 4:
            # No valid c1,c2 with c2 >= c1+3 for n < 4
            break
        c1 = random.randint(1, n - 3)
        c2 = random.randint(c1 + 3, n)
        S = sum(sol_grid[r - 1][c - 1] for c in range(c1 + 1, c2))
        sandwiches.append((r, c1, c2, S))
    return sandwiches

def format_sandwich_text(sandwiches):
    """
    Format sandwiches as '第 r 行 第 c1 到 c2 之间之和为 S; ...'. If empty, return '无'.
    """
    if not sandwiches:
        return '无'
    parts = []
    for (r, c1, c2, S) in sandwiches:
        parts.append(f'第 {r} 行 第 {c1} 到 {c2} 之间之和为 {S}')
    return '; '.join(parts)

def ineq_mode_text(mode):
    """
    Return Chinese text for inequality mode.
    0: 水平或竖直相邻
    1: 仅比较水平相邻
    2: 仅比较竖直相邻
    """
    if mode == 1:
        return '仅比较水平相邻'
    elif mode == 2:
        return '仅比较竖直相邻'
    else:
        return '比较水平或竖直相邻'

def gen_row_sum_clues(sol_grid, n):
    """
    Pick 0..2 rows and provide their total sums as clues.
    Returns list of (r, S).
    """
    cnt = random.choice([0, 1, 2])
    rows = list(range(1, n + 1))
    random.shuffle(rows)
    rows = rows[:cnt]
    res = []
    for r in rows:
        S = sum(sol_grid[r - 1])
        res.append((r, S))
    return res

def format_row_sum_text(clues):
    """
    Format as '第 r 行总和为 S; ...' or '无'.
    """
    if not clues:
        return '无'
    parts = [f'第 {r} 行总和为 {S}' for (r, S) in clues]
    return '; '.join(parts)

def gen_col_sum_clues(sol_grid, n):
    """
    Pick 0..2 columns and provide their total sums as clues.
    Returns list of (c, S).
    """
    cnt = random.choice([0, 1, 2])
    cols = list(range(1, n + 1))
    random.shuffle(cols)
    cols = cols[:cnt]
    res = []
    for c in cols:
        S = sum(sol_grid[r][c - 1] for r in range(n))
        res.append((c, S))
    return res

def format_col_sum_text(clues):
    """
    Format as '第 c 列总和为 S; ...' or '无'.
    """
    if not clues:
        return '无'
    parts = [f'第 {c} 列总和为 {S}' for (c, S) in clues]
    return '; '.join(parts)

def gen_xsum_pairs(sol_grid, n):
    """
    Generate 0..2 X-sum clues as pairs: [(cells, S), ...]
    cells is a list of (r,c) contiguous starting from a boundary.
    """
    cnt = random.choice([0, 1, 2])
    pairs = []
    if cnt == 0:
        return pairs
    for _ in range(cnt):
        kind = random.choice(['row', 'col'])
        k = random.randint(2, max(2, n - 1))
        if kind == 'row':
            r = random.randint(1, n)
            dirc = random.choice(['L', 'R'])
            if dirc == 'L':
                cells = [(r, c) for c in range(1, k + 1)]
            else:
                cells = [(r, c) for c in range(n - k + 1, n + 1)]
            S = sum(sol_grid[r - 1][c - 1] for (_rr, c) in cells)
        else:
            c = random.randint(1, n)
            dirc = random.choice(['T', 'B'])
            if dirc == 'T':
                cells = [(r, c) for r in range(1, k + 1)]
            else:
                cells = [(r, c) for r in range(n - k + 1, n + 1)]
            S = sum(sol_grid[r - 1][c - 1] for (r, _cc) in cells)
        pairs.append((cells, S))
    return pairs

def format_xsum_text(pairs):
    """
    Deduce a human-friendly description for each pair of (cells, S).
    """
    if not pairs:
        return '无'
    parts = []
    for (cells, S) in pairs:
        rs = [r for (r, _c) in cells]
        cs = [c for (_r, c) in cells]
        k = len(cells)
        if len(set(rs)) == 1:
            r = rs[0]
            if min(cs) == 1 and sorted(cs) == list(range(1, k + 1)):
                parts.append(f'第 {r} 行从左起前 {k} 个数之和为 {S}')
            elif sorted(cs) == list(range(max(cs) - k + 1, max(cs) + 1)):
                parts.append(f'第 {r} 行从右起前 {k} 个数之和为 {S}')
            else:
                parts.append(f'第 {r} 行中连续 {k} 格之和为 {S}')
        elif len(set(cs)) == 1:
            c = cs[0]
            if min(rs) == 1 and sorted(rs) == list(range(1, k + 1)):
                parts.append(f'第 {c} 列从上起前 {k} 个数之和为 {S}')
            elif sorted(rs) == list(range(max(rs) - k + 1, max(rs) + 1)):
                parts.append(f'第 {c} 列从下起前 {k} 个数之和为 {S}')
            else:
                parts.append(f'第 {c} 列中连续 {k} 格之和为 {S}')
        else:
            parts.append(f'某连续 {k} 格之和为 {S}')
    return '; '.join(parts)

def gen_diff_edges(sol_grid, n):
    """
    Generate 0..3 difference clues on adjacent cells.
    Returns list of (r1,c1,r2,c2,d) where d = |v1 - v2| in the solution.
    """
    cnt = random.choice([0, 1, 2, 3])
    if cnt == 0:
        return []
    edges = []
    for r in range(1, n + 1):
        for c in range(1, n):
            edges.append(((r, c), (r, c + 1)))
    for r in range(1, n):
        for c in range(1, n + 1):
            edges.append(((r, c), (r + 1, c)))
    random.shuffle(edges)
    edges = edges[:cnt]
    res = []
    for (a, b) in edges:
        r1, c1 = a
        r2, c2 = b
        v1 = sol_grid[r1 - 1][c1 - 1]
        v2 = sol_grid[r2 - 1][c2 - 1]
        d = abs(v1 - v2)
        if d == 0:
            d = 1
        res.append((r1, c1, r2, c2, d))
    return res

def format_diff_text(diff_edges):
    """
    Format difference edges as '(r1,c1)-(r2,c2) 的绝对差为 d; ...' or '无'.
    """
    if not diff_edges:
        return '无'
    parts = []
    for (r1, c1, r2, c2, d) in diff_edges:
        parts.append(f'({r1},{c1})-({r2},{c2}) 的绝对差为 {d}')
    return '; '.join(parts)

def diag_is_distinct(sol_grid, is_main=True):
    """
    Check whether the main or anti diagonal in sol_grid is already distinct.
    is_main=True checks main diagonal (i,i), is_main=False checks anti diagonal (i, n+1-i).
    """
    n = len(sol_grid)
    if is_main:
        vals = [sol_grid[i - 1][i - 1] for i in range(1, n + 1)]
    else:
        vals = [sol_grid[i - 1][n - i] for i in range(1, n + 1)]
    return len(set(vals)) == len(vals)

def cages_distinct_ok(sol_grid, cages):
    """
    Check whether every cage in cages has distinct values in sol_grid.
    """
    for (cells, _s) in cages:
        vals = [sol_grid[r - 1][c - 1] for (r, c) in cells]
        if len(set(vals)) != len(vals):
            return False
    return True

def format_ineq_full_text(lt_list, gt_list, mode, use_flag):
    """
    Build a unified inequality text:
    - If not enabled or both lists empty: '无'
    - Else: '<mode_text>；小于不等式为 <...>，大于不等式为 <...>'
    """
    if (not use_flag) or (not lt_list and not gt_list):
        return '无'
    mode_txt = ineq_mode_text(mode)
    lt_txt = format_ineq_text(lt_list, '<')
    gt_txt = format_ineq_text(gt_list, '>')
    return f'{mode_txt}；小于不等式为 {lt_txt}，大于不等式为 {gt_txt}'