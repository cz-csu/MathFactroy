# puzzle_17_5.py
# Helper functions for generating clues and randomized rule packs from a solved Latin grid.
import random

def pick_givens_and_inequalities(grid, n, g_min, g_max, ineq_min, ineq_max):
    """
    From a completed grid (already standardized in our new flow),
    pick a set of givens and inequalities (arbitrary pairs).
    Returns a dict with 'givens' and 'ineqs'.
    """
    g_count = max(1, min(n * n - 1, int(random.randint(int(g_min), int(g_max)))))
    i_count = max(1, int(random.randint(int(ineq_min), int(ineq_max))))

    positions = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)]
    random.shuffle(positions)

    given_set = set()
    # Prefer covering diagonals when possible to increase informativeness
    main_diag = [(i, i) for i in range(1, n + 1)]
    anti_diag = [(i, n + 1 - i) for i in range(1, n + 1)]
    random.shuffle(main_diag)
    random.shuffle(anti_diag)
    if g_count >= 2:
        given_set.add(main_diag[0])
        given_set.add(anti_diag[0])

    idx = 0
    while len(given_set) < g_count and idx < len(positions):
        given_set.add(positions[idx])
        idx += 1

    givens = [(r, c, grid[r - 1][c - 1]) for (r, c) in sorted(given_set)]

    # Inequalities: arbitrary pairs based on grid values (ensure v1 != v2)
    ineqs = []
    used_pairs = set()
    trials = 0
    max_trials = i_count * 20
    while len(ineqs) < i_count and trials < max_trials:
        trials += 1
        r1 = random.randint(1, n)
        c1 = random.randint(1, n)
        r2 = random.randint(1, n)
        c2 = random.randint(1, n)
        if (r1, c1) == (r2, c2):
            continue
        v1 = grid[r1 - 1][c1 - 1]
        v2 = grid[r2 - 1][c2 - 1]
        if v1 == v2:
            continue
        key = tuple(sorted([(r1, c1), (r2, c2)]))
        if key in used_pairs:
            continue
        used_pairs.add(key)
        op = '<' if v1 < v2 else '>'
        ineqs.append((r1, c1, r2, c2, op))

    return {'givens': givens, 'ineqs': ineqs}

def choose_question_cell(n, givens):
    """
    Choose a cell to ask about. Avoid any given cells and avoid the standardized row 1 or column 1.
    Returns (r, c), 1-based.
    """
    given_positions = {(r, c) for (r, c, _) in givens}
    candidates = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)
                  if (r, c) not in given_positions and r != 1 and c != 1]
    if not candidates:
        # Fallback: avoid givens first, if still none, allow any non-given
        candidates = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)
                      if (r, c) not in given_positions]
        if not candidates:
            candidates = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)]
    return random.choice(candidates)

def format_givens(giv_r, giv_c, giv_v):
    """
    Format givens as a concise string like:
    r1 c2 equals 3; r3 c4 equals 1; ...
    """
    parts = []
    for r, c, v in zip(giv_r, giv_c, giv_v):
        parts.append(f"r{r} c{c} equals {v}")
    return "; ".join(parts) if parts else "No fixed cells"

def format_inequalities(ineqs):
    """
    Format inequalities list like:
    (r1,c2)<(r3,c1); (r4,c4)>(r2,c5); ...
    """
    parts = []
    for item in ineqs:
        r1, c1, r2, c2, op = item
        parts.append(f"(r{r1},c{c1}){op}(r{r2},c{c2})")
    return "; ".join(parts) if parts else "No inequalities"

def format_sum_constraints(row_sums, col_sums):
    """
    Format row and column sum constraints:
    Row sums r1 equals 10; r3 equals 12. Column sums c2 equals 9; c5 equals 11.
    If none, return an informative placeholder.
    """
    rtxt = ""
    ctxt = ""
    if row_sums:
        rparts = [f"r{r} equals {tot}" for (r, tot) in row_sums]
        rtxt = "Row sums " + "; ".join(rparts)
    if col_sums:
        cparts = [f"c{c} equals {tot}" for (c, tot) in col_sums]
        ctxt = "Column sums " + "; ".join(cparts)
    if rtxt and ctxt:
        return rtxt + ". " + ctxt
    elif rtxt:
        return rtxt
    elif ctxt:
        return ctxt
    else:
        return "No fixed row or column sums"

def format_blocks(blocks):
    """
    Format 2x2 block totals like:
    2x2 block top left r1 c2 total equals 10; ...
    """
    if not blocks:
        return "No fixed 2x2 block totals"
    parts = []
    for (r, c, total) in blocks:
        parts.append(f"2x2 block top left r{r} c{c} total equals {total}")
    return "; ".join(parts)

def format_parity(parity_on, parity_kind):
    """
    Human-readable parity rule summary.
    """
    if not parity_on:
        return "No parity mask rule"
    if parity_kind == "checker":
        return "Parity mask checkerboard the parity of each cell value equals the parity of row plus column"
    elif parity_kind == "row":
        return "Parity mask row stripes the parity of each cell value equals the parity of its row index"
    else:
        return "Parity mask column stripes the parity of each cell value equals the parity of its column index"

def _knight_pairs(n):
    """
    List all unique knight move pairs within an n by n grid as tuples (r1,c1,r2,c2),
    with r1,c1 < r2,c2 lexicographically to avoid duplicates.
    """
    deltas = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
    pairs = set()
    for r in range(1, n + 1):
        for c in range(1, n + 1):
            for dr, dc in deltas:
                r2 = r + dr
                c2 = c + dc
                if 1 <= r2 <= n and 1 <= c2 <= n:
                    a = (r, c)
                    b = (r2, c2)
                    key = tuple(sorted([a, b]))
                    pairs.add((key[0][0], key[0][1], key[1][0], key[1][1]))
    return sorted(list(pairs))

def format_knight(kn_pairs):
    """
    Format knight pairs like:
    Knight pairs differ by at least 2 r1 c1 with r3 c2; r2 c4 with r4 c5; ...
    """
    if not kn_pairs:
        return "No knight move difference constraints"
    parts = []
    for (r1, c1, r2, c2) in kn_pairs:
        parts.append(f"r{r1} c{c1} with r{r2} c{c2}")
    return "Knight pairs differ by at least 2 " + "; ".join(parts)

def _sample_without_replacement(seq, k):
    if k <= 0:
        return []
    pool = list(seq)
    random.shuffle(pool)
    return pool[:min(k, len(pool))]

def _distinct(vals):
    return len(vals) == len(set(vals))

def _grid_satisfies_parity(grid, n, kind):
    for r in range(1, n + 1):
        for c in range(1, n + 1):
            v = grid[r - 1][c - 1]
            if kind == 'checker':
                if (v % 2) != ((r + c) % 2):
                    return False
            elif kind == 'row':
                if (v % 2) != (r % 2):
                    return False
            elif kind == 'col':
                if (v % 2) != (c % 2):
                    return False
            else:
                return False
    return True

def build_rule_pack(grid, n, g_min, g_max, ineq_min, ineq_max):
    """
    Unified generator of randomized rule packs compatible with the given standardized solution:
    - Chooses givens
    - Chooses inequality mode (adjacent-only or arbitrary pairs)
    - Chooses diagonal uniqueness flags only if the current grid's diagonals are distinct
    - Chooses 0-2 row sums and 0-2 column sums
    - Chooses optional parity mask rule only if the current grid satisfies it
    - Chooses 0-4 knight-move difference constraints filtering pairs with |diff| >= 2
    - Chooses 0-2 fixed 2x2 block totals
    - Chooses a question cell not among givens and not in standardized first row/col
    Returns dict with all data and formatted texts.
    """
    # Givens and baseline arbitrary inequalities
    g_block = pick_givens_and_inequalities(grid, n, g_min, g_max, ineq_min, ineq_max)
    givens = g_block['givens']
    ineqs = g_block['ineqs']

    # Optional adjacent inequalities to replace arbitrary mode if available
    i_count = max(1, random.randint(int(ineq_min), int(ineq_max)))
    mode = random.choice(['adjacent', 'any'])
    if mode == 'adjacent':
        edges = []
        for r in range(1, n + 1):
            for c in range(1, n + 1):
                if c + 1 <= n:
                    v1 = grid[r - 1][c - 1]
                    v2 = grid[r - 1][c]
                    if v1 != v2:
                        op = '<' if v1 < v2 else '>'
                        edges.append((r, c, r, c + 1, op))
                if r + 1 <= n:
                    v1 = grid[r - 1][c - 1]
                    v2 = grid[r][c - 1]
                    if v1 != v2:
                        op = '<' if v1 < v2 else '>'
                        edges.append((r, c, r + 1, c, op))
        adj_ineqs = _sample_without_replacement(edges, i_count)
        if adj_ineqs:
            ineqs = adj_ineqs

    # Diagonal flags only if diagonals are distinct in this grid
    main_vals = [grid[i - 1][i - 1] for i in range(1, n + 1)]
    anti_vals = [grid[i - 1][n - i] for i in range(1, n + 1)]
    main_ok = _distinct(main_vals)
    anti_ok = _distinct(anti_vals)
    diag_main = random.choice([True, False]) and main_ok
    diag_anti = random.choice([True, False]) and anti_ok

    # Row and col sums (always consistent)
    max_rows = min(2, n - 1) if n >= 2 else 0
    max_cols = min(2, n - 1) if n >= 2 else 0
    row_count = random.randint(0, max_rows)
    col_count = random.randint(0, max_cols)
    all_rows = list(range(1, n + 1))
    all_cols = list(range(1, n + 1))
    random.shuffle(all_rows)
    random.shuffle(all_cols)
    row_sums = [(r, sum(grid[r - 1])) for r in all_rows[:row_count]]
    col_sums = [(c, sum(grid[r][c - 1] for r in range(n))) for c in all_cols[:col_count]]

    # Parity mask: choose kind, enable only if grid satisfies
    parity_kind = random.choice(['checker', 'row', 'col'])
    parity_on = random.choice([True, False]) and _grid_satisfies_parity(grid, n, parity_kind)
    if not parity_on:
        parity_kind = None

    # Knight pairs: filter by |diff| >= 2
    all_kn = _knight_pairs(n)
    viable_kn = []
    for (r1, c1, r2, c2) in all_kn:
        v1 = grid[r1 - 1][c1 - 1]
        v2 = grid[r2 - 1][c2 - 1]
        if abs(v1 - v2) >= 2:
            viable_kn.append((r1, c1, r2, c2))
    kn_count = random.randint(0, min(4, len(viable_kn)))
    knight_pairs = _sample_without_replacement(viable_kn, kn_count)

    # 2x2 blocks totals (always consistent as derived from grid)
    blocks = []
    if n >= 2:
        max_blocks = min(2, (n - 1) * (n - 1))
        blk_count = random.randint(0, max_blocks)
        candidates = [(r, c) for r in range(1, n) for c in range(1, n)]
        random.shuffle(candidates)
        selected = []
        for r, c in candidates:
            conflict = False
            for (sr, sc) in selected:
                if abs(sr - r) < 2 and abs(sc - c) < 2:
                    conflict = True
                    break
            if not conflict:
                selected.append((r, c))
            if len(selected) >= blk_count:
                break
        for (r, c) in selected:
            total = grid[r - 1][c - 1] + grid[r - 1][c] + grid[r][c - 1] + grid[r][c]
            blocks.append((r, c, total))

    # Question cell avoid givens and avoid standardized first row/col
    ask_rc = choose_question_cell(n, givens)

    # Texts
    giv_r = [x[0] for x in givens]
    giv_c = [x[1] for x in givens]
    giv_v = [x[2] for x in givens]
    giv_text = format_givens(giv_r, giv_c, giv_v)
    ineq_text = format_inequalities(ineqs)
    sum_text = format_sum_constraints(row_sums, col_sums)
    block_text = format_blocks(blocks)
    parity_text = format_parity(parity_on, parity_kind)
    knight_text = format_knight(knight_pairs)

    # Only extra rules here; the base Latin constraints and standardized first row/col are part of the environment
    overview_parts = []
    if diag_main:
        overview_parts.append("the main diagonal has no repeats")
    if diag_anti:
        overview_parts.append("the anti diagonal has no repeats")
    if ineqs:
        overview_parts.append("inequalities between some cell pairs must hold")
    if row_sums or col_sums:
        overview_parts.append("some rows or columns have fixed totals")
    if parity_on:
        overview_parts.append("a parity mask rule applies to all cells")
    if knight_pairs:
        overview_parts.append("selected knight pairs have large differences")
    if blocks:
        overview_parts.append("some 2x2 block totals are fixed")
    rule_overview = "; ".join(overview_parts) if overview_parts else "no extra rules beyond the Latin square constraints"

    return {
        'givens': givens,
        'ineqs': ineqs,
        'diag_main': diag_main,
        'diag_anti': diag_anti,
        'row_sums': row_sums,
        'col_sums': col_sums,
        'parity_on': parity_on,
        'parity_kind': parity_kind,
        'knight_pairs': knight_pairs,
        'blocks': blocks,
        'ask_rc': ask_rc,
        'giv_text': giv_text,
        'ineq_text': ineq_text,
        'sum_text': sum_text,
        'block_text': block_text,
        'parity_text': parity_text,
        'knight_text': knight_text,
        'rule_overview': rule_overview
    }