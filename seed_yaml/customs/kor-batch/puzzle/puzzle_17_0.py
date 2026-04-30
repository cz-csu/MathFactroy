# puzzle_17_0.py
import random

def gen_futoshiki(n, given_num, ineq_target, adj_only,
                  diag_mode, anti_knight_on,
                  sum_pair_target, parity_target, diff1_target,
                  thermo_target, cage_target):
    """
    Generalized Futoshiki instance generator with optional randomized rule families.

    Inputs:
      n                 : grid size (4 or 5)
      given_num         : number of givens to keep
      ineq_target       : target number of inequalities
      adj_only          : if True, inequalities only use adjacent pairs; otherwise, any pair
      diag_mode         : 0 = none, 1 = main diagonal distinct, 2 = both diagonals distinct
      anti_knight_on    : if True, enable anti-knight separation
      sum_pair_target   : number of adjacent pairs with fixed sum
      parity_target     : number of single-cell parity constraints
      diff1_target      : number of adjacent pairs with |diff| == 1
      thermo_target     : number of thermometer triples (strictly increasing triples along a row or column)
      cage_target       : number of killer cages of size 3 with fixed sum and distinctness (not necessarily adjacent)

    Returns a dict with keys:
      'pre_r','pre_c','pre_v'                             # givens
      'ineq_r1','ineq_c1','ineq_r2','ineq_c2','ineq_dir'  # inequalities
      'sum_r1','sum_c1','sum_r2','sum_c2','sum_val'       # sum pairs (adjacent)
      'parity_r','parity_c','parity_even'                 # parity constraints (True=even, False=odd)
      'diff_r1','diff_c1','diff_r2','diff_c2'             # |diff| == 1 pairs (adjacent)
      'thermo_r1','thermo_c1','thermo_r2','thermo_c2','thermo_r3','thermo_c3'  # thermo triples (row/col contiguous)
      'cage_r1','cage_c1','cage_r2','cage_c2','cage_r3','cage_c3','cage_sum'   # killer cages of size 3
    """
    n = int(n)
    given_num = int(given_num)
    ineq_target = int(ineq_target)
    diag_mode = int(diag_mode)
    anti_knight_on = bool(anti_knight_on)
    sum_pair_target = int(sum_pair_target)
    parity_target = int(parity_target)
    diff1_target = int(diff1_target)
    thermo_target = int(thermo_target)
    cage_target = int(cage_target)

    # 1) Base Latin square
    base = [[((i + j) % n) + 1 for j in range(n)] for i in range(n)]

    # 2) Random permutations of rows, cols, and values
    rows_perm = list(range(n))
    cols_perm = list(range(n))
    random.shuffle(rows_perm)
    random.shuffle(cols_perm)

    vals = list(range(1, n + 1))
    random.shuffle(vals)
    val_map = {i + 1: vals[i] for i in range(n)}

    # Build solved grid G2 with permutations and value remap
    G2 = [[0] * n for _ in range(n)]
    for new_r in range(n):
        old_r = rows_perm[new_r]
        for new_c in range(n):
            old_c = cols_perm[new_c]
            v = base[old_r][old_c]
            G2[new_r][new_c] = val_map[v]

    # 3) Select givens
    all_cells = [(r + 1, c + 1) for r in range(n) for c in range(n)]
    random.shuffle(all_cells)
    given_num = max(1, min(given_num, len(all_cells)))
    givens = all_cells[:given_num]

    pre_r, pre_c, pre_v = [], [], []
    for (r, c) in givens:
        pre_r.append(str(r))
        pre_c.append(str(c))
        pre_v.append(int(G2[r - 1][c - 1]))

    # Build list of adjacent pairs (horizontal and vertical neighbors)
    adj_pairs = []
    for r in range(1, n + 1):
        for c in range(1, n):
            adj_pairs.append((r, c, r, c + 1))  # horizontal neighbors
    for r in range(1, n):
        for c in range(1, n + 1):
            adj_pairs.append((r, c, r + 1, c))  # vertical neighbors
    random.shuffle(adj_pairs)

    # Build list of all ordered pairs when allowed (not necessarily adjacent)
    all_pairs = []
    if not adj_only:
        for r1 in range(1, n + 1):
            for c1 in range(1, n + 1):
                for r2 in range(1, n + 1):
                    for c2 in range(1, n + 1):
                        if (r1, c1) != (r2, c2):
                            all_pairs.append((r1, c1, r2, c2))
        random.shuffle(all_pairs)

    # 4) Inequalities from solved grid
    ineq_source = adj_pairs if adj_only else all_pairs
    take_ineq = max(1, min(ineq_target, len(ineq_source)))
    ineq_chosen = ineq_source[:take_ineq]
    ineq_r1, ineq_c1, ineq_r2, ineq_c2, ineq_dir = [], [], [], [], []
    for (r1, c1, r2, c2) in ineq_chosen:
        v1 = G2[r1 - 1][c1 - 1]
        v2 = G2[r2 - 1][c2 - 1]
        d = '<' if v1 < v2 else '>'
        ineq_r1.append(str(r1))
        ineq_c1.append(str(c1))
        ineq_r2.append(str(r2))
        ineq_c2.append(str(c2))
        ineq_dir.append(d)

    # ---- ensure at least one optional rule family is active ----
    if (sum_pair_target == 0 and parity_target == 0 and
        diff1_target == 0 and thermo_target == 0 and
        cage_target == 0):
        parity_target = 1

    # 5) Sum pairs (adjacent)
    sum_candidates = adj_pairs[:]
    random.shuffle(sum_candidates)
    take_sum = max(0, min(sum_pair_target, len(sum_candidates)))
    sum_r1, sum_c1, sum_r2, sum_c2, sum_val = [], [], [], [], []
    for (r1, c1, r2, c2) in sum_candidates[:take_sum]:
        v = G2[r1 - 1][c1 - 1] + G2[r2 - 1][c2 - 1]
        sum_r1.append(str(r1)); sum_c1.append(str(c1))
        sum_r2.append(str(r2)); sum_c2.append(str(c2))
        sum_val.append(int(v))

    # 6) Parity constraints (single cells)
    parity_cells = all_cells[:]
    random.shuffle(parity_cells)
    take_par = max(0, min(parity_target, len(parity_cells)))
    parity_r, parity_c, parity_even = [], [], []
    for (r, c) in parity_cells[:take_par]:
        v = G2[r - 1][c - 1]
        parity_r.append(str(r))
        parity_c.append(str(c))
        parity_even.append(bool(v % 2 == 0))

    # 7) |diff| == 1 pairs (adjacent)
    diff_candidates = adj_pairs[:]
    random.shuffle(diff_candidates)
    diff_r1, diff_c1, diff_r2, diff_c2 = [], [], [], []
    taken = 0
    for (r1, c1, r2, c2) in diff_candidates:
        if taken >= diff1_target:
            break
        if abs(G2[r1 - 1][c1 - 1] - G2[r2 - 1][c2 - 1]) == 1:
            diff_r1.append(str(r1)); diff_c1.append(str(c1))
            diff_r2.append(str(r2)); diff_c2.append(str(c2))
            taken += 1

    # 8) Thermometer triples (row/col contiguous increasing)
    thermo_candidates = []
    # Rows: contiguous triples
    for r in range(1, n + 1):
        for c in range(1, n - 1):
            cells = [(r, c), (r, c + 1), (r, c + 2)]
            vals = [G2[r - 1][c - 1], G2[r - 1][c], G2[r - 1][c + 1]]
            if vals[0] < vals[1] < vals[2]:
                thermo_candidates.append(cells)
    # Cols: contiguous triples
    for r in range(1, n - 1):
        for c in range(1, n + 1):
            cells = [(r, c), (r + 1, c), (r + 2, c)]
            vals = [G2[r - 1][c - 1], G2[r][c - 1], G2[r + 1][c - 1]]
            if vals[0] < vals[1] < vals[2]:
                thermo_candidates.append(cells)
    random.shuffle(thermo_candidates)
    take_thermo = max(0, min(thermo_target, len(thermo_candidates)))
    thermo_r1, thermo_c1, thermo_r2, thermo_c2, thermo_r3, thermo_c3 = [], [], [], [], [], []
    for cells in thermo_candidates[:take_thermo]:
        (r1, c1), (r2, c2), (r3, c3) = cells
        thermo_r1.append(str(r1)); thermo_c1.append(str(c1))
        thermo_r2.append(str(r2)); thermo_c2.append(str(c2))
        thermo_r3.append(str(r3)); thermo_c3.append(str(c3))

    # 9) Killer cages (size 3, not necessarily adjacent)
    all_cells_copy = all_cells[:]
    random.shuffle(all_cells_copy)
    cage_triplets = []
    limit_triplets = n * n
    for i in range(0, min(limit_triplets, len(all_cells_copy) - 2)):
        cells = [all_cells_copy[i]]
        cells += random.sample(all_cells, 2)
        if len(set(cells)) == 3:
            cage_triplets.append(tuple(cells))
    random.shuffle(cage_triplets)
    take_cage = max(0, min(cage_target, len(cage_triplets)))
    cage_r1, cage_c1, cage_r2, cage_c2, cage_r3, cage_c3, cage_sum = [], [], [], [], [], [], []
    used = 0
    for trip in cage_triplets:
        if used >= take_cage:
            break
        (r1, c1), (r2, c2), (r3, c3) = trip
        s = G2[r1 - 1][c1 - 1] + G2[r2 - 1][c2 - 1] + G2[r3 - 1][c3 - 1]
        cage_r1.append(str(r1)); cage_c1.append(str(c1))
        cage_r2.append(str(r2)); cage_c2.append(str(c2))
        cage_r3.append(str(r3)); cage_c3.append(str(c3))
        cage_sum.append(int(s))
        used += 1

    return {
        'pre_r': pre_r,
        'pre_c': pre_c,
        'pre_v': pre_v,
        'ineq_r1': ineq_r1,
        'ineq_c1': ineq_c1,
        'ineq_r2': ineq_r2,
        'ineq_c2': ineq_c2,
        'ineq_dir': ineq_dir,
        'sum_r1': sum_r1,
        'sum_c1': sum_c1,
        'sum_r2': sum_r2,
        'sum_c2': sum_c2,
        'sum_val': sum_val,
        'parity_r': parity_r,
        'parity_c': parity_c,
        'parity_even': parity_even,
        'diff_r1': diff_r1,
        'diff_c1': diff_c1,
        'diff_r2': diff_r2,
        'diff_c2': diff_c2,
        'thermo_r1': thermo_r1,
        'thermo_c1': thermo_c1,
        'thermo_r2': thermo_r2,
        'thermo_c2': thermo_c2,
        'thermo_r3': thermo_r3,
        'thermo_c3': thermo_c3,
        'cage_r1': cage_r1,
        'cage_c1': cage_c1,
        'cage_r2': cage_r2,
        'cage_c2': cage_c2,
        'cage_r3': cage_r3,
        'cage_c3': cage_c3,
        'cage_sum': cage_sum,
    }