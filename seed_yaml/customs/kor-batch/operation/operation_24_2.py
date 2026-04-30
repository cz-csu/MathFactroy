# operation_24_7.py
# Helper functions for the puzzle specification.
# These functions are referenced in the YAML via `custom_operator`.

from typing import List, Dict, Any
import random


def mod2(x, y):
    """
    Safe modular operator for Z3 expressions in DSL formulas.
    Uses z3.Mod when available. This avoids NameError for 'Mod' in the host env.
    """
    try:
        from z3 import Mod as Z3Mod
        return Z3Mod(x, y)
    except Exception:
        # Fallback for non-Z3 contexts (should not happen in solving)
        return x % y


def gen_max_grid_instance(rows_base: int, cols_base: int) -> Dict[str, Any]:
    """
    Generate a consistent puzzle instance for elementwise max/min constraints
    with extra coupling conditions for uniqueness and clarity:

    - Choose a global rule: max or min (op_is_max).
    - Choose T as a numeric rows x cols matrix.
    - Construct A and B so that op(A, B) == T elementwise, where op is max or min.
    - Inject several unknowns into A or B (one per distinct cell).
    - For each unknown u at its cell (i, j), define the opposing constant c and T_ij.
      If max:
        * If c == T_ij, constraint allows u <= T_ij.
        * If c <  T_ij, constraint enforces u == T_ij.
      If min:
        * If c == T_ij, constraint allows u >= T_ij.
        * If c >  T_ij, constraint enforces u == T_ij.
    - Assign feasible bounds [lo, hi] for each parameter that include the necessary values.
    - Add cross-parameter constraints:
        * A small set of pairwise sum constraints: x + y == target.
        * A small set of pairwise difference constraints: x - y == target.
      These are chosen so that the trivial assignment u == T_ij always satisfies them,
      while deviations are highly constrained, helping ensure uniqueness.
    - Add a global parity constraint: Sum(params) % 2 == parity_target.

    Returns keys consumed by YAML.
    """
    rows = int(rows_base)
    cols = int(cols_base)
    total_cells = rows * cols

    # Global rule: True for max, False for min
    op_is_max = random.random() < 0.5
    rule_word = '最大值' if op_is_max else '最小值'

    # Number of unknowns (at least 3 for better depth)
    u_num = random.randint(3, min(5, total_cells))

    # Parameter names pool: clean, stable, readable
    name_pool = ['p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
    random.shuffle(name_pool)
    param_names = name_pool[:u_num]

    # Target matrix T
    T = [[random.randint(6, 15) for _ in range(cols)] for _ in range(rows)]

    # Choose distinct positions for unknowns
    all_positions = [(i, j) for i in range(rows) for j in range(cols)]
    random.shuffle(all_positions)
    unk_positions = all_positions[:u_num]  # one per unknown

    # Decide for each unknown whether it lives in A or B
    unk_side: Dict[str, str] = {}
    for name in param_names:
        unk_side[name] = 'A' if random.random() < 0.5 else 'B'

    # Prepare A and B containers
    A: List[List[Any]] = [[None for _ in range(cols)] for _ in range(rows)]
    B: List[List[Any]] = [[None for _ in range(cols)] for _ in range(rows)]

    # Maps and arrays for constraints
    lo_map: Dict[str, int] = {}
    hi_map: Dict[str, int] = {}
    other_const_map: Dict[str, int] = {}
    t_map: Dict[str, int] = {}
    pos_text_map: Dict[str, str] = {}
    row_idx_map: Dict[str, int] = {}
    col_idx_map: Dict[str, int] = {}

    def forced_equal(c: int, Tij: int, is_max: bool) -> bool:
        if is_max:
            return c < Tij
        else:
            return c > Tij

    forced_eq: Dict[str, bool] = {}

    # Fill unknown cells and set the opposing constant
    for name, (i, j) in zip(param_names, unk_positions):
        Tij = T[i][j]
        if op_is_max:
            # For max: choose c == T or c < T
            if random.random() < 0.5 and Tij > 6:
                c = random.randint(max(1, Tij - 5), Tij - 1)
            else:
                c = Tij
        else:
            # For min: choose c == T or c > T
            if random.random() < 0.5:
                c = random.randint(Tij + 1, Tij + 5)
            else:
                c = Tij

        # Place unknown in selected side; place opposing constant in the other side
        if unk_side[name] == 'A':
            A[i][j] = name
            B[i][j] = c
        else:
            B[i][j] = name
            A[i][j] = c

        # Build maps
        t_map[name] = Tij
        other_const_map[name] = c
        pos_text_map[name] = f"第{i+1}行第{j+1}列"
        row_idx_map[name] = i
        col_idx_map[name] = j

        f_eq = forced_equal(c, Tij, op_is_max)
        forced_eq[name] = f_eq

        # Bounds for the unknown
        lo_base = max(1, Tij - 4)
        if op_is_max:
            if c == Tij:
                # u <= T
                lo = random.randint(max(1, lo_base - 2), lo_base)
                hi = random.randint(Tij, Tij + 3)
            else:
                # c < T => u == T feasible; tighten around T
                lo = random.randint(max(1, lo_base - 1), Tij)
                hi = random.randint(Tij, Tij + 3)
                lo = min(lo, Tij)
                hi = max(hi, Tij)
        else:
            if c == Tij:
                # u >= T
                lo = random.randint(max(1, lo_base - 2), Tij)
                hi = random.randint(Tij, Tij + 3)
                lo = min(lo, Tij)
                hi = max(hi, Tij)
            else:
                # c > T => u == T feasible
                lo = random.randint(max(1, lo_base - 1), Tij)
                hi = random.randint(Tij, Tij + 3)
                lo = min(lo, Tij)
                hi = max(hi, Tij)
        if lo > hi:
            lo, hi = hi, lo

        lo_map[name] = lo
        hi_map[name] = hi

    # Fill fixed cells (no unknown) so that op(A, B) == T
    fix_a: List[int] = []
    fix_b: List[int] = []
    fix_t: List[int] = []

    for i in range(rows):
        for j in range(cols):
            if (i, j) in unk_positions:
                continue
            Tij = T[i][j]
            if op_is_max:
                # max(A, B) == T
                if random.random() < 0.5:
                    a_val = Tij
                    b_val = random.randint(1, Tij)
                else:
                    b_val = Tij
                    a_val = random.randint(1, Tij)
            else:
                # min(A, B) == T
                if random.random() < 0.5:
                    a_val = Tij
                    b_val = random.randint(Tij, Tij + 5)
                else:
                    b_val = Tij
                    a_val = random.randint(Tij, Tij + 5)

            A[i][j] = a_val
            B[i][j] = b_val

            fix_a.append(a_val)
            fix_b.append(b_val)
            fix_t.append(Tij)

    fix_count = len(fix_t)

    # Build display text for matrices: label rows and separate with '；'
    def matrix_text(M: List[List[Any]]) -> str:
        rows_txt = []
        for idx, r in enumerate(M):
            row_str = ' '.join(str(x) for x in r)
            rows_txt.append(f"第{idx+1}行 {row_str}")
        return '；'.join(rows_txt)

    A_text = matrix_text(A)
    B_text = matrix_text(B)
    T_text = matrix_text(T)

    # Bounds summary text
    bounds_items = [f"{nm} 在 {lo_map[nm]} 到 {hi_map[nm]}" for nm in param_names]
    bounds_text = '，'.join(bounds_items)

    # Unknown positions summary text (for clarity, does not reveal A/B side)
    pos_list_text = '，'.join([f"{nm} 位于 {pos_text_map[nm]}" for nm in sorted(param_names)])

    # Pair constraints construction
    names_pool = param_names[:]
    random.shuffle(names_pool)

    pair_sum_list: List[List[str]] = []
    pair_sum_targets: List[int] = []
    pair_diff_list: List[List[str]] = []
    pair_diff_targets: List[int] = []

    def pick_pairs(nlist: List[str], count: int) -> List[List[str]]:
        used = set()
        pairs = []
        for _ in range(count):
            candidates = [x for x in nlist if x not in used]
            if len(candidates) < 2:
                break
            a = candidates[0]
            b = candidates[1]
            used.add(a)
            used.add(b)
            pairs.append([a, b])
        return pairs

    sum_count_target = random.randint(1, min(2, u_num // 2 if u_num >= 2 else 1))
    diff_count_target = random.randint(1, min(2, u_num // 2 if u_num >= 2 else 1))

    sum_pairs = pick_pairs(names_pool, sum_count_target)
    random.shuffle(names_pool)
    diff_pairs = pick_pairs(names_pool, diff_count_target)

    for a, b in sum_pairs:
        S = t_map[a] + t_map[b]
        pair_sum_list.append([a, b])
        pair_sum_targets.append(S)

    for a, b in diff_pairs:
        D = t_map[a] - t_map[b]
        pair_diff_list.append([a, b])
        pair_diff_targets.append(D)

    pair_sum_count = len(pair_sum_list)
    pair_diff_count = len(pair_diff_list)

    if pair_sum_count > 0:
        sum_text_items = [f"{a} 与 {b} 的和为 {pair_sum_targets[i]}"
                          for i, (a, b) in enumerate(pair_sum_list)]
        pair_sum_text = '；'.join(sum_text_items)
    else:
        pair_sum_text = '无'

    if pair_diff_count > 0:
        diff_text_items = [f"{a} 减 {b} 等于 {pair_diff_targets[i]}"
                           for i, (a, b) in enumerate(pair_diff_list)]
        pair_diff_text = '；'.join(diff_text_items)
    else:
        pair_diff_text = '无'

    # Parity target set equal to parity of sum of T at unknowns
    sum_T_unknowns = sum(t_map[nm] for nm in param_names)
    parity_target = sum_T_unknowns % 2
    parity_word = '偶数' if parity_target == 0 else '奇数'

    return {
        'rows': rows,
        'cols': cols,
        'u_num': u_num,
        'param_names': param_names,
        'lo_map': lo_map,
        'hi_map': hi_map,
        'other_const_map': other_const_map,
        't_map': t_map,
        'pos_text_map': pos_text_map,
        'fix_a': fix_a,
        'fix_b': fix_b,
        'fix_t': fix_t,
        'fix_count': fix_count,
        'A_text': A_text,
        'B_text': B_text,
        'T_text': T_text,
        'bounds_text': bounds_text,
        'op_is_max': op_is_max,
        'rule_word': rule_word,
        'pair_sum_list': pair_sum_list,
        'pair_sum_targets': pair_sum_targets,
        'pair_sum_count': pair_sum_count,
        'pair_diff_list': pair_diff_list,
        'pair_diff_targets': pair_diff_targets,
        'pair_diff_count': pair_diff_count,
        'pair_sum_text': pair_sum_text,
        'pair_diff_text': pair_diff_text,
        'parity_target': parity_target,
        'parity_word': parity_word,
        'pos_list_text': pos_list_text,
    }


def format_ranges(solutions: List[Any],
                  params: Dict[str, Any],
                  param_names: List[str],
                  get_value) -> str:
    """
    Compute the intersection ranges (min to max over all solutions) for each parameter
    and return a single canonical string in the format:
    {p: [lo, hi], q: [lo, hi], ...}
    Keys are ordered alphabetically to ensure deterministic equality checking.
    """
    names = sorted(param_names)
    vals: Dict[str, List[int]] = {name: [] for name in names}
    for m in solutions:
        for name in names:
            raw_v = get_value(m, params[name])
            try:
                v_int = int(raw_v)
            except Exception:
                try:
                    v_int = int(str(raw_v))
                except Exception:
                    v_int = raw_v
            vals[name].append(v_int)

    parts = []
    for name in names:
        arr = vals[name]
        lo = min(arr)
        hi = max(arr)
        parts.append(f"{name}: [{lo}, {hi}]")
    return "{" + ", ".join(parts) + "}"