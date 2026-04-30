# puzzle_16_0.py
from typing import List, Tuple, Dict
import random
from z3 import And, Or, Sum, Distinct, IntVal, ModelRef

# -------------------------
# KenKen cage operator helpers (Z3)
# -------------------------
def kenken_sum(vals, target: int):
    return Sum(vals) == target

def kenken_mul(vals, target: int):
    prod = IntVal(1)
    for v in vals:
        prod = prod * v
    return prod == target

def kenken_sub(vals, target: int):
    # 两格绝对差；生成端不会给多格差
    if len(vals) >= 2:
        a, b = vals[0], vals[1]
        return Or(a - b == target, b - a == target)
    return vals[0] == target

def kenken_div(vals, target: int):
    # 两格整除；生成端不会给多格除
    if len(vals) >= 2:
        a, b = vals[0], vals[1]
        return Or(a == b * target, b == a * target)
    return vals[0] == target

def distinct_list(vals):
    return Distinct(vals)

# -------------------------
# Grid and coordinate generation
# -------------------------
def make_cells(N: int) -> List[str]:
    return [f'{r}_{c}' for r in range(1, N + 1) for c in range(1, N + 1)]

def make_rows(N: int) -> List[List[str]]:
    return [[f'{r}_{c}' for c in range(1, N + 1)] for r in range(1, N + 1)]

def make_cols(N: int) -> List[List[str]]:
    return [[f'{r}_{c}' for r in range(1, N + 1)] for c in range(1, N + 1)]

# -------------------------
# Latin square generation (randomized) + normalization to reduced form
# -------------------------
def _normalize_to_reduced(grid: List[List[int]]) -> List[List[int]]:
    # 步骤1：符号置换，使首行为 1..N
    N = len(grid)
    first_row = grid[0]
    mapping = {first_row[j]: j + 1 for j in range(N)}
    grid1 = [[mapping[v] for v in row] for row in grid]
    # 步骤2：按首列值对行重排，使首列为 1..N（保持首行不动）
    first_col_vals = [grid1[r][0] for r in range(N)]
    pos = {first_col_vals[r]: r for r in range(N)}
    assert pos[1] == 0
    new_order = [0] + [pos[i] for i in range(2, N + 1)]
    grid2 = [grid1[r] for r in new_order]
    return grid2

def gen_latin_grid(N: int) -> List[List[int]]:
    # 先随机生成一个拉丁方阵
    base = [[((r + c) % N) + 1 for c in range(N)] for r in range(N)]
    rows_perm = list(range(N))
    cols_perm = list(range(N))
    syms_perm = list(range(1, N + 1))
    random.shuffle(rows_perm)
    random.shuffle(cols_perm)
    random.shuffle(syms_perm)
    permuted = []
    for r_idx in rows_perm:
        row = []
        for c_idx in cols_perm:
            val = base[r_idx][c_idx]
            row.append(syms_perm[val - 1])
        permuted.append(row)
    # 归一化为首行/首列均为1..N的约简拉丁方阵
    reduced = _normalize_to_reduced(permuted)
    return reduced

# -------------------------
# Cage generation (contiguous partition) with limited singletons
# -------------------------
def _neighbors(r: int, c: int, N: int) -> List[Tuple[int, int]]:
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

def gen_cages(N: int, max_size: int = None) -> List[List[str]]:
    # 降低单格概率与配额，优先生成2至3格区域，减少显见线索
    if max_size is None:
        max_size = 3 if N <= 5 else 4
    single_quota = max(1, N // 4)  # 比原先更紧
    singles_used = 0

    unused = {(r, c) for r in range(1, N + 1) for c in range(1, N + 1)}
    cages: List[List[str]] = []
    while unused:
        r, c = random.choice(list(unused))
        cage = [(r, c)]
        unused.remove((r, c))

        # 目标大小（进一步降低单格概率）
        if singles_used < single_quota and random.random() < 0.05:
            desired = 1
        else:
            desired = random.choice([2, 3] if max_size >= 3 else [2])

        while len(cage) < desired:
            frontier = []
            for (cr, cc) in cage:
                for nr, nc in _neighbors(cr, cc, N):
                    if (nr, nc) in unused and (nr, nc) not in cage:
                        frontier.append((nr, nc))
            if not frontier:
                break
            pick = random.choice(frontier)
            cage.append(pick)
            unused.remove(pick)

        if len(cage) == 1:
            singles_used += 1

        cage_keys = [f'{cr}_{cc}' for (cr, cc) in cage]
        cages.append(cage_keys)
    return cages

# -------------------------
# Operation assignment and target computation from solution
# ops code: 0=sum, 1=mul, 2=sub, 3=div, 4=eq(singleton)
# -------------------------
def _cell_to_rc(cell_key: str) -> Tuple[int, int]:
    r_str, c_str = cell_key.split('_')
    return int(r_str), int(c_str)

def compute_ops_targets(cages: List[List[str]], latin_grid: List[List[int]]) -> Dict[str, List[int]]:
    return compute_ops_targets2(cages, latin_grid, [0, 1, 2, 3, 4])

def choose_allowed_ops(N: int) -> List[int]:
    # 始终允许单格定值 + 加法 + 差；并允许乘法与除法
    base = [0, 2, 4]  # sum, sub, eq(always)
    return base + [1, 3]

def compute_ops_targets2(cages: List[List[str]], latin_grid: List[List[int]], allowed_ops: List[int]) -> Dict[str, List[int]]:
    ops: List[int] = []
    targets: List[int] = []
    for cage in cages:
        k = len(cage)
        vals = []
        for key in cage:
            r, c = _cell_to_rc(key)
            vals.append(latin_grid[r - 1][c - 1])
        if k == 1:
            # 单格统一使用eq
            ops.append(4 if 4 in allowed_ops else 0)
            targets.append(vals[0])
        elif k == 2:
            a, b = vals[0], vals[1]
            order = []
            for op in [3, 2, 1, 0]:
                if op in allowed_ops:
                    order.append(op)
            if not order:
                order = [0]
            chosen = None
            tgt = None
            for op in order:
                if op == 3:
                    if a % b == 0:
                        chosen = 3
                        tgt = a // b
                        break
                    if b % a == 0:
                        chosen = 3
                        tgt = b // a
                        break
                elif op == 2:
                    chosen = 2
                    tgt = abs(a - b)
                    break
                elif op == 1:
                    chosen = 1
                    tgt = a * b
                    break
                elif op == 0:
                    chosen = 0
                    tgt = a + b
                    break
            if chosen is None:
                chosen = 0
                tgt = a + b
            ops.append(chosen)
            targets.append(tgt)
        else:
            # 多格优先使用乘积或和
            if 1 in allowed_ops and random.random() < 0.5:
                prod = 1
                for v in vals:
                    prod *= v
                ops.append(1)
                targets.append(prod)
            else:
                ops.append(0)
                targets.append(sum(vals))
    return {'ops': ops, 'targets': targets}

# -------------------------
# Extra rule generation and constraints
# -------------------------
def gen_variant_rules(N: int) -> Dict[str, bool]:
    # 下调整行/整列锚定概率，提升无锚定比例
    picks = ['none', 'none', 'none', 'row', 'col']  # 无锚定约60%
    fix_choice = random.choice(picks)
    fix_first_row = (fix_choice == 'row')
    fix_first_col = (fix_choice == 'col')
    if fix_first_row and fix_first_col:
        fix_first_col = False

    # 主对角线规则二选一（和 或 不重复）
    choice = random.choice(['sum', 'distinct'])
    use_main_diag_sum = (choice == 'sum')
    use_main_diag_distinct = (choice == 'distinct')

    return {
        'fix_first_row': fix_first_row,
        'fix_first_col': fix_first_col,
        'use_main_diag_sum': use_main_diag_sum,
        'use_main_diag_distinct': use_main_diag_distinct,
    }

def gen_inequalities(N: int, latin_grid: List[List[int]]) -> List[Tuple[str, str, str]]:
    pairs = set()
    res: List[Tuple[str, str, str]] = []
    # 至少2条，相邻不等数量不超过 N//2
    min_k = 2
    max_k = max(2, N // 2)
    k = random.randint(min_k, max_k)
    trials = k * 4 + 2
    for _ in range(trials):
        r = random.randint(1, N)
        c = random.randint(1, N)
        neigh = []
        if r > 1: neigh.append((r - 1, c))
        if r < N: neigh.append((r + 1, c))
        if c > 1: neigh.append((r, c - 1))
        if c < N: neigh.append((r, c + 1))
        if not neigh:
            continue
        nr, nc = random.choice(neigh)
        a_key = f'{r}_{c}'
        b_key = f'{nr}_{nc}'
        if (a_key, b_key) in pairs or (b_key, a_key) in pairs:
            continue
        va = latin_grid[r - 1][c - 1]
        vb = latin_grid[nr - 1][nc - 1]
        rel = '>' if va > vb else '<' if va < vb else None
        if rel is None:
            continue
        pairs.add((a_key, b_key))
        res.append((a_key, b_key, rel))
        if len(res) >= k:
            break
    return res

def compute_diag_sum(latin_grid: List[List[int]]) -> int:
    N = len(latin_grid)
    s = 0
    for i in range(N):
        s += latin_grid[i][i]
    return s

# -------------------------
# Line-sum hints (contiguous horizontal/vertical segments)
# -------------------------
def gen_line_sums(N: int, latin_grid: List[List[int]], rows: List[List[str]], cols: List[List[str]]) -> List[Tuple[List[str], int]]:
    segments: List[Tuple[List[str], int]] = []
    # 至少1段，最长不超过3，避免整行/整列的显见线索
    seg_count = random.randint(1, max(1, N // 2))
    used = set()
    trials = seg_count * 4 + 2
    for _ in range(trials):
        is_row = random.choice([True, False])
        idx = random.randint(0, N - 1)
        length = random.randint(2, min(3, N))
        start = random.randint(0, N - length)
        if is_row:
            keys = rows[idx][start:start+length]
            idt = ('R', idx, start, length)
            vals = latin_grid[idx][start:start+length]
        else:
            keys = cols[idx][start:start+length]
            idt = ('C', idx, start, length)
            vals = [latin_grid[r_idx][idx] for r_idx in range(start, start+length)]
        if idt in used:
            continue
        used.add(idt)
        segments.append((keys, sum(vals)))
        if len(segments) >= seg_count:
            break
    return segments

def build_line_sums_constraints(grid_dict, line_sums: List[Tuple[List[str], int]]):
    clauses = []
    for keys, tgt in line_sums:
        vals = [grid_dict[k] for k in keys]
        clauses.append(Sum(vals) == tgt)
    if not clauses:
        first_key = list(grid_dict.keys())[0]
        return And([grid_dict[first_key] == grid_dict[first_key]])
    return And(clauses)

def format_line_sums_desc(line_sums: List[Tuple[List[str], int]]) -> str:
    if not line_sums:
        return ''
    parts = []
    for keys, tgt in line_sums:
        cells_str = ''.join([f'({k.replace("_", ",")})' for k in keys])
        parts.append(f'线段{cells_str}的数值和为{tgt}')
    return '\n'.join(parts)

# -------------------------
# Parity hints (odd/even)
# -------------------------
def gen_parity_hints(N: int, latin_grid: List[List[int]]) -> List[Tuple[str, str]]:
    # 至少1条奇偶提示
    k = random.randint(1, max(1, N // 2))
    res: List[Tuple[str, str]] = []
    used = set()
    trials = k * 3 + 2
    for _ in range(trials):
        r = random.randint(1, N)
        c = random.randint(1, N)
        idt = (r, c)
        if idt in used:
            continue
        used.add(idt)
        v = latin_grid[r - 1][c - 1]
        parity = 'even' if v % 2 == 0 else 'odd'
        res.append((f'{r}_{c}', parity))
        if len(res) >= k:
            break
    return res

def build_parity_constraints(grid_dict, hints: List[Tuple[str, str]]):
    clauses = []
    for key, parity in hints:
        if parity == 'even':
            clauses.append((grid_dict[key] % 2) == 0)
        else:
            clauses.append((grid_dict[key] % 2) == 1)
    if not clauses:
        first_key = list(grid_dict.keys())[0]
        return And([grid_dict[first_key] == grid_dict[first_key]])
    return And(clauses)

def format_parity_desc(hints: List[Tuple[str, str]]) -> str:
    if not hints:
        return ''
    parts = []
    for key, parity in hints:
        k = key.replace('_', ',')
        parts.append(f'格({k})为{"偶数" if parity == "even" else "奇数"}')
    return '\n'.join(parts)

# -------------------------
# Cage constraints aggregation
# -------------------------
def build_cage_constraints(grid_dict,
                           cages: List[List[str]],
                           ops: List[int],
                           targets: List[int],
                           use_cage_distinct: bool):
    clauses = []
    for i, cage in enumerate(cages):
        vals = [grid_dict[k] for k in cage]
        op = ops[i] if i < len(ops) else 0
        tgt = targets[i] if i < len(targets) else 0

        if op == 4:
            if len(vals) == 1:
                clauses.append(vals[0] == tgt)
            else:
                clauses.append(Sum(vals) == tgt)
        elif op == 0:
            clauses.append(Sum(vals) == tgt)
        elif op == 1:
            prod = IntVal(1)
            for v in vals:
                prod = prod * v
            clauses.append(prod == tgt)
        elif op == 2:
            if len(vals) >= 2:
                a, b = vals[0], vals[1]
                clauses.append(Or(a - b == tgt, b - a == tgt))
            else:
                clauses.append(vals[0] == tgt)
        elif op == 3:
            if len(vals) >= 2:
                a, b = vals[0], vals[1]
                clauses.append(Or(a == b * tgt, b == a * tgt))
            else:
                clauses.append(vals[0] == tgt)
        else:
            clauses.append(Sum(vals) == tgt)

        if use_cage_distinct and len(vals) > 1:
            clauses.append(Distinct(vals))

    if not clauses:
        first_key = list(grid_dict.keys())[0]
        return And([grid_dict[first_key] == grid_dict[first_key]])
    return And(clauses)

# -------------------------
# Structural constraints aggregation
# -------------------------
def build_extra_constraints(grid_dict, rows: List[List[str]], cols: List[List[str]], N: int,
                            variants: Dict[str, bool], diag_sum: int, inequalities: List[Tuple[str, str, str]],
                            line_sums: List[Tuple[List[str], int]], parity_hints: List[Tuple[str, str]]):
    clauses = []
    # 固定第一行/列（根据变体规则）
    if variants.get('fix_first_row', False):
        clauses.append(And([grid_dict[rows[0][i]] == i + 1 for i in range(N)]))
    if variants.get('fix_first_col', False):
        clauses.append(And([grid_dict[cols[0][i]] == i + 1 for i in range(N)]))
    # 主对角线规则
    if variants.get('use_main_diag_sum', False):
        diag_cells = [grid_dict[f'{i + 1}_{i + 1}'] for i in range(N)]
        clauses.append(Sum(diag_cells) == diag_sum)
    if variants.get('use_main_diag_distinct', False):
        diag_cells = [grid_dict[f'{i + 1}_{i + 1}'] for i in range(N)]
        clauses.append(Distinct(diag_cells))
    # 相邻不等
    for a_key, b_key, rel in inequalities:
        if rel == '>':
            clauses.append(grid_dict[a_key] > grid_dict[b_key])
        else:
            clauses.append(grid_dict[a_key] < grid_dict[b_key])
    # 线段和
    if line_sums and len(line_sums) > 0:
        clauses.append(build_line_sums_constraints(grid_dict, line_sums))
    # 奇偶提示
    if parity_hints and len(parity_hints) > 0:
        clauses.append(build_parity_constraints(grid_dict, parity_hints))
    if not clauses:
        first_key = rows[0][0]
        return And([grid_dict[first_key] == grid_dict[first_key]])
    return And(clauses)

# -------------------------
# Text description helpers
# -------------------------
def format_cages_desc(cages: List[List[str]], ops: List[int], targets: List[int]) -> str:
    parts = []
    for i, cage in enumerate(cages):
        cells_str = ''.join([f'({k.replace("_", ",")})' for k in cage])
        op = ops[i]
        tgt = targets[i]
        if op == 4:
            text = f'区域{cells_str}数值为{tgt}'
        elif op == 0:
            text = f'区域{cells_str}加法和为{tgt}'
        elif op == 1:
            text = f'区域{cells_str}乘积为{tgt}'
        elif op == 2:
            text = f'区域{cells_str}差为{tgt}'
        elif op == 3:
            text = f'区域{cells_str}除法结果为{tgt}'
        else:
            text = f'区域{cells_str}加法和为{tgt}'
        parts.append(text)
    return '\n'.join(parts)

def format_extras_desc(variants: Dict[str, bool], inequalities: List[Tuple[str, str, str]], N: int, diag_sum: int) -> str:
    lines = []
    # 固定第一行/列在题面描述中呈现（根据随机变体）
    if variants.get('fix_first_row', False):
        lines.append(f'第一行从左到右依次为1到{N}')
    if variants.get('fix_first_col', False):
        lines.append(f'第一列从上到下依次为1到{N}')
    if variants.get('use_main_diag_sum', False):
        lines.append(f'主对角线各格数值之和为{diag_sum}')
    if variants.get('use_main_diag_distinct', False):
        lines.append('主对角线各格数字不重复')
    for a_key, b_key, rel in inequalities:
        a = a_key.replace('_', ',')
        b = b_key.replace('_', ',')
        if rel == '>':
            lines.append(f'相邻格({a})大于相邻格({b})')
        else:
            lines.append(f'相邻格({a})小于相邻格({b})')
    return '\n'.join(lines)

def format_all_extras_desc(variants: Dict[str, bool],
                           inequalities: List[Tuple[str, str, str]],
                           N: int,
                           diag_sum: int,
                           line_sums: List[Tuple[List[str], int]],
                           parity_hints: List[Tuple[str, str]]) -> str:
    base = format_extras_desc(variants, inequalities, N, diag_sum)
    lines = []
    if base:
        lines.append(base)
    ls = format_line_sums_desc(line_sums)
    if ls:
        lines.append(ls)
    ph = format_parity_desc(parity_hints)
    if ph:
        lines.append(ph)
    return '\n'.join(lines)

# -------------------------
# Answer formatter and helpers
# -------------------------
def format_grid_answer(model: ModelRef, grid_dict, rows: List[List[str]]) -> str:
    row_strs = []
    for r in rows:
        elems = []
        for key in r:
            val = model.eval(grid_dict[key], model_completion=True).as_long()
            elems.append(str(val))
        row_strs.append(' '.join(elems))
    return '[[' + ','.join(row_strs) + ']]'

def make_answer_format_example(N: int) -> str:
    # 生成与N一致的格式示例，每行用1..N演示
    row = ' '.join(str(i) for i in range(1, N + 1))
    rows = ','.join([row for _ in range(N)])
    return '[[' + rows + ']]'

def prefix_if_nonempty(text: str, prefix: str) -> str:
    if text is None:
        return ''
    t = str(text).strip()
    if t == '':
        return ''
    return prefix + t