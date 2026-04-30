# filename: operation_23_6.py
import random
from fractions import Fraction
from typing import List, Tuple, Union
import itertools

Number = Union[int, Fraction]

# -----------------------------
# 基础随机与工具函数
# -----------------------------
def randint_inclusive(a: int, b: int) -> int:
    """Return a random integer in [a, b]."""
    return random.randint(a, b)

def gen_base_matrix(rows: int, cols: int, max_abs: int, allow_zero: bool) -> List[List[int]]:
    """
    生成整型底数矩阵 A，元素来自 [-max_abs, max_abs]，可配置是否允许 0。
    至少保证存在一个非零元素。
    """
    vals = list(range(-max_abs, max_abs + 1))
    if not allow_zero:
        vals = [v for v in vals if v != 0]
    if all(v == 0 for v in vals):
        vals = [-1, 1]
    A: List[List[int]] = []
    for _ in range(rows):
        row = [random.choice(vals) for _ in range(cols)]
        A.append(row)
    if allow_zero and all(all(x == 0 for x in r) for r in A):
        i = randint_inclusive(0, rows - 1)
        j = randint_inclusive(0, cols - 1)
        A[i][j] = max_abs if max_abs > 0 else 1
    return A

def shape_match_func(A: List[List[int]], B: List[List[int]]) -> bool:
    """检查 A 与 B 的形状是否一致。"""
    if not A or not B:
        return False
    return len(A) == len(B) and len(A[0]) == len(B[0])

# -----------------------------
# 计数与分布工具
# -----------------------------
def count_negative_exponents(B: List[List[int]]) -> int:
    return sum(1 for row in B for x in row if x < 0)

def count_zero_exponents(B: List[List[int]]) -> int:
    return sum(1 for row in B for x in row if x == 0)

def count_positive_exponents(B: List[List[int]]) -> int:
    return sum(1 for row in B for x in row if x > 0)

def counts_triplet(B: List[List[int]]) -> List[int]:
    """返回 [neg_count, zero_count, pos_count]。"""
    return [count_negative_exponents(B), count_zero_exponents(B), count_positive_exponents(B)]

def exponent_distribution_ok(B: List[List[int]], neg_min: int, zero_min: int, pos_min: int) -> bool:
    """B 是否满足负零正的最小数量门槛。"""
    return (count_negative_exponents(B) >= max(1, neg_min) and
            count_zero_exponents(B) >= max(1, zero_min) and
            count_positive_exponents(B) >= max(1, pos_min))

def validate_nonzero_bases_for_negative(A: List[List[int]], B: List[List[int]]) -> bool:
    """负指数对应的底数不得为 0。"""
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    for i in range(rows):
        for j in range(cols):
            if B[i][j] < 0 and A[i][j] == 0:
                return False
    return True

# -----------------------------
# 规则选择与描述
# -----------------------------
def choose_pos_parity_rule() -> str:
    """
    正指数的奇偶性规则：
    - 'even' 仅偶数
    - 'odd' 仅奇数
    去掉 'any'，稳定约束强度，提升推理深度。
    """
    return random.choice(['even', 'odd'])

def choose_row_zero_req(rows: int) -> int:
    """
    要求必定选择某一行至少一个零指数，返回该行索引。
    强化线索稳定性，减少多解概率。
    """
    return randint_inclusive(0, rows - 1)

def choose_nontrivial_flag(total_cells: int) -> bool:
    """
    是否要求存在非平凡分数：
    至少一个负指数落在 |A| != 1 的位置，使分母大于 1。
    """
    return True  # 固定为 True，与题面公开线索及复杂度校验一致

def generate_count_order() -> List[str]:
    """返回 ['neg','zero','pos'] 的随机排列。"""
    arr = ['neg', 'zero', 'pos']
    random.shuffle(arr)
    return arr

def count_order_text(order: List[str]) -> str:
    """将顺序转换为中文说明。"""
    name_map = {'neg': '负', 'zero': '零', 'pos': '正'}
    return '计数输出顺序为 ' + ' '.join(name_map[o] for o in order)

def choose_col_parity_mask(cols: int) -> List[str]:
    """
    列正指数个数的奇偶约束掩码：
    返回长度为 cols 的列表，元素取自 {'any','even','odd'}。
    当 cols >= 3 时，至少约束一半列（max(2, cols // 2) 个列），其余列保持 'any'；
    否则约束 1 列。增加覆盖面以提升唯一性。
    """
    mask = ['any'] * cols
    if cols == 0:
        return mask
    k = 1 if cols < 3 else max(2, cols // 2)
    idxs = list(range(cols))
    random.shuffle(idxs)
    for t in idxs[:k]:
        mask[t] = random.choice(['even', 'odd'])
    return mask

def col_parity_ok(B: List[List[int]], mask: List[str]) -> bool:
    """检查每一列正指数个数的奇偶性是否满足掩码要求。"""
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    if cols != len(mask):
        return False
    for j in range(cols):
        rule = mask[j]
        if rule == 'any':
            continue
        cnt_pos = 0
        for i in range(rows):
            if B[i][j] > 0:
                cnt_pos += 1
        if rule == 'even' and (cnt_pos % 2 != 0):
            return False
        if rule == 'odd' and (cnt_pos % 2 != 1):
            return False
    return True

def compute_exp_sum_mod(B: List[List[int]], m: int) -> int:
    """计算所有指数之和对 m 取模（返回非负余数）。"""
    s = 0
    for row in B:
        for x in row:
            s += x
    r = s % m
    if r < 0:
        r += m
    return r

def build_rules_text(neg_min: int, zero_min: int, pos_min: int,
                     pos_parity_rule: str, row_zero_req: int,
                     need_nontrivial_fraction: bool,
                     col_parity_mask: List[str],
                     mod_m: int, mod_target: int) -> str:
    """
    内部规则描述（保留）。
    """
    parts = []
    parts.append(f'指数矩阵 B 至少包含 {neg_min} 个负指数 1 个零指数 {pos_min} 个正指数')
    if pos_parity_rule == 'even':
        parts.append('所有正指数为偶数')
    elif pos_parity_rule == 'odd':
        parts.append('所有正指数为奇数')
    if row_zero_req >= 0:
        parts.append(f'第 {row_zero_req} 行至少含一个零指数')
    if need_nontrivial_fraction:
        parts.append('至少一个负指数作用在绝对值不为 1 的底数上从而产生分母大于 1 的分数')
    spec_cols = []
    for j, r in enumerate(col_parity_mask):
        if r == 'even':
            spec_cols.append(f'第 {j} 列正指数个数为偶数')
        elif r == 'odd':
            spec_cols.append(f'第 {j} 列正指数个数为奇数')
    if spec_cols:
        parts.append('且 ' + ' 且 '.join(spec_cols))
    parts.append(f'所有指数之和对 {mod_m} 取模等于 {mod_target}')
    parts.append('负指数不对应 A 中的零元素')
    return '；'.join(parts)

# -----------------------------
# 指数矩阵构造与规则校验
# -----------------------------
def _pick_pos_exp(exp_abs_max: int, parity_rule: str) -> int:
    """根据奇偶规则选择正指数。"""
    if parity_rule == 'any':
        return randint_inclusive(1, exp_abs_max)
    candidates = []
    for k in range(1, exp_abs_max + 1):
        if parity_rule == 'even' and k % 2 == 0:
            candidates.append(k)
        if parity_rule == 'odd' and k % 2 == 1:
            candidates.append(k)
    if not candidates:
        return 1
    return random.choice(candidates)

def gen_exponent_matrix_rules(rows: int, cols: int,
                              neg_min: int, zero_min: int, pos_min: int,
                              A: List[List[int]], exp_abs_max: int,
                              pos_parity_rule: str, row_zero_req: int,
                              need_nontrivial_fraction: bool,
                              col_parity_mask: List[str]) -> List[List[int]]:
    """
    生成满足扩展规则的指数矩阵 B。
    """
    total = rows * cols
    neg_min = max(1, neg_min)
    zero_min = max(1, zero_min)
    pos_min = max(1, pos_min)
    if neg_min + zero_min + pos_min > total:
        over = neg_min + zero_min + pos_min - total
        reduce_pos = min(over, max(0, pos_min - 1))
        pos_min -= reduce_pos
        over -= reduce_pos
        if over > 0:
            reduce_zero = min(over, max(0, zero_min - 1))
            zero_min -= reduce_zero

    all_positions = [(i, j) for i in range(rows) for j in range(cols)]
    random.shuffle(all_positions)
    B = [[0 for _ in range(cols)] for _ in range(rows)]

    reserved_zero_pos = None
    if row_zero_req >= 0:
        j = randint_inclusive(0, cols - 1)
        reserved_zero_pos = (row_zero_req, j)
        B[row_zero_req][j] = 0

    neg_positions = [(i, j) for (i, j) in all_positions if A[i][j] != 0 and (reserved_zero_pos is None or (i, j) != reserved_zero_pos)]
    random.shuffle(neg_positions)

    chosen_neg: List[Tuple[int, int]] = []
    if need_nontrivial_fraction:
        strong_neg_positions = [(i, j) for (i, j) in neg_positions if abs(A[i][j]) > 1]
        if strong_neg_positions:
            p = strong_neg_positions[0]
            chosen_neg.append(p)
            neg_positions.remove(p)

    need_more_neg = max(0, neg_min - len(chosen_neg))
    chosen_neg.extend(neg_positions[:need_more_neg])
    for (i, j) in chosen_neg:
        B[i][j] = -randint_inclusive(1, exp_abs_max)

    remaining = [(i, j) for (i, j) in all_positions if B[i][j] == 0]
    random.shuffle(remaining)
    zero_assigned = 0
    if reserved_zero_pos is not None:
        zero_assigned = 1

    for (i, j) in remaining:
        if zero_assigned >= zero_min:
            break
        if reserved_zero_pos is not None and (i, j) == reserved_zero_pos:
            continue
        B[i][j] = 0
        zero_assigned += 1

    remaining = [(i, j) for (i, j) in all_positions if B[i][j] == 0]
    random.shuffle(remaining)
    pos_assigned = 0
    for (i, j) in remaining:
        if pos_assigned >= pos_min:
            break
        B[i][j] = _pick_pos_exp(exp_abs_max, pos_parity_rule)
        pos_assigned += 1

    remaining = [(i, j) for (i, j) in all_positions if B[i][j] == 0]
    for (i, j) in remaining:
        choice = randint_inclusive(0, 2)  # 0 neg, 1 zero, 2 pos
        if choice == 0:
            if A[i][j] != 0:
                B[i][j] = -randint_inclusive(1, exp_abs_max)
            else:
                B[i][j] = 0 if randint_inclusive(0, 1) == 0 else _pick_pos_exp(exp_abs_max, pos_parity_rule)
        elif choice == 1:
            B[i][j] = 0
        else:
            B[i][j] = _pick_pos_exp(exp_abs_max, pos_parity_rule)

    if row_zero_req >= 0:
        if not any(B[row_zero_req][j] == 0 for j in range(cols)):
            j = randint_inclusive(0, cols - 1)
            B[row_zero_req][j] = 0

    for j in range(cols):
        rule = col_parity_mask[j]
        if rule == 'any':
            continue
        cnt_pos = sum(1 for i in range(rows) if B[i][j] > 0)
        need_even = (rule == 'even')
        if (cnt_pos % 2 == 0) == need_even:
            continue
        flipped = False
        for i in range(rows):
            if B[i][j] <= 0:
                B[i][j] = _pick_pos_exp(exp_abs_max, pos_parity_rule)
                flipped = True
                break
        if not flipped:
            for i in range(rows):
                if B[i][j] > 0:
                    B[i][j] = 0
                    flipped = True
                    break

    return B

def positive_parity_ok(B: List[List[int]], rule: str) -> bool:
    """正指数的奇偶性校验。"""
    if rule == 'any':
        return True
    for row in B:
        for x in row:
            if x > 0:
                if rule == 'even' and x % 2 != 0:
                    return False
                if rule == 'odd' and x % 2 == 0:
                    return False
    return True

def row_has_zero_ok(B: List[List[int]], row_idx: int) -> bool:
    """若 row_idx >= 0 则该行至少一个零指数。"""
    if row_idx < 0:
        return True
    if row_idx >= len(B):
        return False
    return any(x == 0 for x in B[row_idx])

def nontrivial_fraction_ok(A: List[List[int]], B: List[List[int]], need: bool) -> bool:
    """至少一个负指数落在 |A| != 1 的位置，以产生分母大于 1 的分数。"""
    if not need:
        return True
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    for i in range(rows):
        for j in range(cols):
            if B[i][j] < 0 and abs(A[i][j]) > 1:
                return True
    return False

# -----------------------------
# 遮蔽与线索
# -----------------------------
def _row_major_positions(positions: List[Tuple[int, int]]) -> List[List[int]]:
    """将位置按行优先排序并转为 [[i,j], ...]。"""
    positions_sorted = sorted(positions, key=lambda p: (p[0], p[1]))
    return [[i, j] for i, j in positions_sorted]

def pick_mask_positions(B: List[List[int]], *args) -> List[List[int]]:
    """
    选择被遮蔽的位置，返回 [[i,j], ...]，并按行优先顺序排序。
    - 默认优先选择 2 个位置；若无法保证唯一解，回退尝试 1 个；仍失败则尝试 3 个。
    - 若提供完整线索参数，则枚举所有组合并调用 verify_uniqueness_masked 校验唯一性，
      返回首个能保证唯一解的组合；优先尝试行列均不同或行列覆盖更广的组合。
    参数顺序（可选）:
      A, exp_abs_max, pos_parity_rule, row_zero_req, need_nontrivial_fraction,
      col_parity_mask, mod_m, exp_sum_mod_target, neg_count, zero_count, pos_count
    """
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    all_pos = [(i, j) for i in range(rows) for j in range(cols)]
    total = rows * cols

    # 未提供线索参数：退化为旧逻辑但仍尽量多样化选择
    if len(args) < 11:
        # 基于多样性的优先级：尽量选择行列不同的位置
        def _prefer_pair(pair):
            (i1, j1), (i2, j2) = pair
            return 0 if (i1 != i2 and j1 != j2) else 1
        if total >= 4:
            pairs = list(itertools.combinations(all_pos, 2))
            random.shuffle(pairs)
            pairs.sort(key=_prefer_pair)
            p1, p2 = pairs[0]
            return _row_major_positions([p1, p2])
        else:
            p = random.choice(all_pos)
            return _row_major_positions([p])

    # 解析线索参数
    (A, exp_abs_max, pos_parity_rule, row_zero_req, need_nontrivial_fraction,
     col_parity_mask, mod_m, exp_sum_mod_target, neg_count, zero_count, pos_count) = args[:11]

    # 定义尝试的遮蔽数量序列
    try_sizes: List[int] = []
    if total >= 4:
        try_sizes.append(2)
        try_sizes.append(1)
        if total >= 6:
            try_sizes.append(3)
    else:
        try_sizes.append(1)

    def _prefer_combo(combo: Tuple[Tuple[int, int], ...]) -> Tuple[int, int]:
        rows_set = {i for (i, _) in combo}
        cols_set = {j for (_, j) in combo}
        # 优先覆盖更多不同的行列，返回排序键（越小越优）
        # 使用负数以便 sort 默认升序达到更多覆盖优先
        return (-len(rows_set) - len(cols_set), 0)

    for k in try_sizes:
        if k == 1:
            combos = [((i, j),) for (i, j) in all_pos]
        else:
            combos = list(itertools.combinations(all_pos, k))
        random.shuffle(combos)
        # 排序提升命中率
        if k >= 2:
            combos.sort(key=_prefer_combo)
        else:
            # 对单点，优先选择位于被约束列/行的位置（稍微提升命中率）
            def _prefer_single(single):
                (i, j) = single[0]
                col_rule = col_parity_mask[j] if j < len(col_parity_mask) else 'any'
                prefer = 0 if col_rule in ('even', 'odd') else 1
                prefer2 = 0 if i == row_zero_req else 1
                return (prefer, prefer2)
            combos.sort(key=_prefer_single)

        for combo in combos:
            positions = _row_major_positions(list(combo))
            if verify_uniqueness_masked(A, B, exp_abs_max, pos_parity_rule, row_zero_req,
                                        need_nontrivial_fraction, col_parity_mask, mod_m, exp_sum_mod_target,
                                        neg_count, zero_count, pos_count, positions):
                return positions

    # 极端情况下仍未找到唯一解组合（极少出现），保守返回 1 个位置（按优先排序的第一个）
    combos = [((i, j),) for (i, j) in all_pos]
    random.shuffle(combos)
    def _prefer_single(single):
        (i, j) = single[0]
        col_rule = col_parity_mask[j] if j < len(col_parity_mask) else 'any'
        prefer = 0 if col_rule in ('even', 'odd') else 1
        prefer2 = 0 if i == row_zero_req else 1
        return (prefer, prefer2)
    combos.sort(key=_prefer_single)
    positions = _row_major_positions(list(combos[0]))
    return positions

def masked_matrix_str(B: List[List[int]], positions: List[List[int]], placeholder: str = '?') -> str:
    """将 B 按给定位置遮蔽为占位符，返回字符串表示。"""
    pos_set = {(i, j) for i, j in positions}
    rows_str = []
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    for i in range(rows):
        elems = []
        for j in range(cols):
            if (i, j) in pos_set:
                elems.append(placeholder)
            else:
                elems.append(str(B[i][j]))
        rows_str.append('[' + ', '.join(elems) + ']')
    return '[' + ', '.join(rows_str) + ']'

def get_values_at_positions(B: List[List[int]], positions: List[List[int]]) -> List[int]:
    """返回按给定位置顺序的 B 值列表。"""
    res: List[int] = []
    for i, j in positions:
        res.append(B[i][j])
    return res

def build_clues_text(exp_abs_max: int, pos_parity_rule: str, row_zero_req: int,
                     need_nontrivial_fraction: bool, col_parity_mask: List[str],
                     mod_m: int, mod_target: int,
                     neg_count: int, zero_count: int, pos_count: int) -> str:
    """
    构建条目化的公开线索文本，避免英文引号，使用换行增强可读性。
    """
    parts = []
    parts.append(f'- 每个指数属于区间 [-{exp_abs_max}, {exp_abs_max}]')
    if pos_parity_rule == 'even':
        parts.append('- 所有正指数为偶数')
    elif pos_parity_rule == 'odd':
        parts.append('- 所有正指数为奇数')
    else:
        parts.append('- 正指数不设奇偶限制')
    if row_zero_req >= 0:
        parts.append(f'- 第 {row_zero_req} 行至少有一个零指数')
    # 列奇偶（索引从 0 开始）
    col_descs = []
    for j, r in enumerate(col_parity_mask):
        if r == 'even':
            col_descs.append(f'第 {j} 列正指数个数为偶数')
        elif r == 'odd':
            col_descs.append(f'第 {j} 列正指数个数为奇数')
    if col_descs:
        parts.append('- ' + ' 且 '.join(col_descs))
    parts.append(f'- 所有指数之和模 {mod_m} 等于 {mod_target}')
    parts.append(f'- 负指数总数为 {neg_count} 零指数总数为 {zero_count} 正指数总数为 {pos_count}')
    parts.append('- 若 A_ij 等于 0 则 B_ij 不能为负数')
    if need_nontrivial_fraction:
        parts.append('- 至少一个负指数对应 |A_ij| 大于 1')
    return '\n'.join(parts)

# -----------------------------
# 计算与格式化
# -----------------------------
def compute_elementwise_power(A: List[List[int]], B: List[List[int]]) -> List[List[Number]]:
    """
    逐元素幂 A^B，返回有理数：
    - 负指数返回 Fraction(sign, |base|**abs(exp))，base 不得为 0，sign 由底数与指数奇偶决定
    - 零指数返回 1
    - 正指数返回整数
    """
    if not shape_match_func(A, B):
        raise ValueError('Shape mismatch between A and B.')
    out: List[List[Number]] = []
    rows = len(A)
    cols = len(A[0]) if rows > 0 else 0
    for i in range(rows):
        row_res: List[Number] = []
        for j in range(cols):
            base = A[i][j]
            exp = B[i][j]
            if exp == 0:
                row_res.append(1)
            elif exp > 0:
                row_res.append(base ** exp)
            else:
                if base == 0:
                    raise ZeroDivisionError('Base 0 with negative exponent is invalid.')
                k = -exp
                denom = abs(base) ** k
                sign = -1 if (base < 0 and (k % 2 == 1)) else 1
                row_res.append(Fraction(sign, denom))
        out.append(row_res)
    return out

def format_matrix(M: List[List[Number]]) -> str:
    """
    将矩阵转为标准字符串，分数以 num/den 表示；若值等于 1 则输出 1；若分母为 1 则输出分子（可为负）。
    例如 [[-1/2, 1, 9], [4, 1/25, 216]]
    """
    rows_str = []
    for row in M:
        elems = []
        for v in row:
            if isinstance(v, Fraction):
                if v.denominator == 1:
                    elems.append(str(v.numerator))
                else:
                    elems.append(f'{v.numerator}/{v.denominator}')
            else:
                elems.append(str(v))
        rows_str.append('[' + ', '.join(elems) + ']')
    return '[' + ', '.join(rows_str) + ']'

def denominators_product(M: List[List[Number]]) -> int:
    """返回所有分数分母的乘积，若无分数则返回 1。"""
    prod = 1
    for row in M:
        for v in row:
            if isinstance(v, Fraction) and v.denominator != 1:
                prod *= v.denominator
    return prod

def zero_exponent_positions(B: List[List[int]]) -> List[List[int]]:
    """返回零指数位置 [i, j] 列表（索引从 0 开始）。"""
    res: List[List[int]] = []
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    for i in range(rows):
        for j in range(cols):
            if B[i][j] == 0:
                res.append([i, j])
    return res

def negative_exponent_positions(B: List[List[int]]) -> List[List[int]]:
    """返回负指数位置 [i, j] 列表（索引从 0 开始）。"""
    res: List[List[int]] = []
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    for i in range(rows):
        for j in range(cols):
            if B[i][j] < 0:
                res.append([i, j])
    return res

def positive_exponent_positions(B: List[List[int]]) -> List[List[int]]:
    """返回正指数位置 [i, j] 列表（索引从 0 开始）。"""
    res: List[List[int]] = []
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    for i in range(rows):
        for j in range(cols):
            if B[i][j] > 0:
                res.append([i, j])
    return res

def positions_by_type(B: List[List[int]], t: str) -> List[List[int]]:
    """根据类型返回对应位置列表。t in {'zero','neg','pos'}，索引从 0 开始。"""
    if t == 'zero':
        return zero_exponent_positions(B)
    if t == 'neg':
        return negative_exponent_positions(B)
    if t == 'pos':
        return positive_exponent_positions(B)
    return zero_exponent_positions(B)

def counts_list_reordered(B: List[List[int]], order: List[str]) -> List[int]:
    """按给定顺序返回计数列表。元素取自 {'neg','zero','pos'}。"""
    base = {
        'neg': count_negative_exponents(B),
        'zero': count_zero_exponents(B),
        'pos': count_positive_exponents(B),
    }
    return [base[k] for k in order]

# -----------------------------
# 新增：可见线索一致性校验
# -----------------------------
def in_range_ok(B: List[List[int]], exp_abs_max: int) -> bool:
    """所有指数均满足 |x| ≤ exp_abs_max。"""
    for row in B:
        for x in row:
            if abs(x) > exp_abs_max:
                return False
    return True

def counts_match(B: List[List[int]], neg_count: int, zero_count: int, pos_count: int) -> bool:
    """负/零/正指数数量与题面披露计数完全一致。"""
    return (count_negative_exponents(B) == neg_count and
            count_zero_exponents(B) == zero_count and
            count_positive_exponents(B) == pos_count)

def visible_clues_ok(A: List[List[int]], B: List[List[int]],
                     exp_abs_max: int, pos_parity_rule: str, row_zero_req: int,
                     need_nontrivial_fraction: bool, col_parity_mask: List[str],
                     mod_m: int, mod_target: int,
                     neg_count: int, zero_count: int, pos_count: int) -> bool:
    """统一校验题面可见线索与公开约束。"""
    return (in_range_ok(B, exp_abs_max) and
            positive_parity_ok(B, pos_parity_rule) and
            row_has_zero_ok(B, row_zero_req) and
            nontrivial_fraction_ok(A, B, need_nontrivial_fraction) and
            col_parity_ok(B, col_parity_mask) and
            compute_exp_sum_mod(B, mod_m) == mod_target and
            counts_match(B, neg_count, zero_count, pos_count) and
            validate_nonzero_bases_for_negative(A, B))

# -----------------------------
# 复杂度与唯一性校验
# -----------------------------
def complexity_ok_check(A: List[List[int]], B: List[List[int]]) -> bool:
    """
    防平凡：至少两种不同指数类型出现；至少一个非平凡分数产生。
    """
    neg_c, zero_c, pos_c = counts_triplet(B)
    types_used = sum(c > 0 for c in [neg_c, zero_c, pos_c])
    if types_used < 2:
        return False
    if not nontrivial_fraction_ok(A, B, True):
        return False
    return True

def _precompute_known(A: List[List[int]], B: List[List[int]], mask_positions: List[List[int]]):
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    mask_set = {(i, j) for i, j in mask_positions}
    s_known = 0
    base_neg = base_zero = base_pos = 0
    base_pos_per_col = [0] * cols
    base_row_has_zero = [False] * rows
    has_nontrivial_neg_known = False
    for i in range(rows):
        for j in range(cols):
            if (i, j) in mask_set:
                continue
            x = B[i][j]
            s_known += x
            if x < 0:
                base_neg += 1
                if abs(A[i][j]) > 1:
                    has_nontrivial_neg_known = True
            elif x == 0:
                base_zero += 1
                base_row_has_zero[i] = True
            else:
                base_pos += 1
                base_pos_per_col[j] += 1
    return {
        's_known': s_known,
        'base_neg': base_neg,
        'base_zero': base_zero,
        'base_pos': base_pos,
        'base_pos_per_col': base_pos_per_col,
        'base_row_has_zero': base_row_has_zero,
        'has_nontrivial_neg_known': has_nontrivial_neg_known,
    }

def verify_uniqueness_masked(A: List[List[int]], B: List[List[int]],
                             exp_abs_max: int, pos_parity_rule: str, row_zero_req: int,
                             need_nontrivial_fraction: bool,
                             col_parity_mask: List[str], mod_m: int, mod_target: int,
                             neg_count: int, zero_count: int, pos_count: int,
                             mask_positions: List[List[int]]) -> bool:
    """
    穷举遮蔽位置的候选值，验证题面线索下解的唯一性：
    满足所有可见线索的候选赋值数量必须为 1。
    """
    rows = len(B)
    cols = len(B[0]) if rows > 0 else 0
    pre = _precompute_known(A, B, mask_positions)
    s_known = pre['s_known']
    base_neg = pre['base_neg']
    base_zero = pre['base_zero']
    base_pos = pre['base_pos']
    base_pos_per_col = pre['base_pos_per_col']
    base_row_has_zero = pre['base_row_has_zero']
    has_nontrivial_neg_known = pre['has_nontrivial_neg_known']

    # 为每个遮蔽位置生成候选集合
    candidates_per_pos: List[List[int]] = []
    for i, j in mask_positions:
        cands = []
        for v in range(-exp_abs_max, exp_abs_max + 1):
            # 负指数不能作用在 A=0 上
            if v < 0 and A[i][j] == 0:
                continue
            # 正指数奇偶规则
            if v > 0:
                if pos_parity_rule == 'even' and v % 2 != 0:
                    continue
                if pos_parity_rule == 'odd' and v % 2 == 0:
                    continue
            cands.append(v)
        candidates_per_pos.append(cands)

    # 穷举组合
    def _dfs(idx: int, s_sum: int,
             neg_add: int, zero_add: int, pos_add: int,
             pos_col_add: List[int], row_zero_add: List[bool], has_nontrivial_neg_add: bool) -> int:
        # 返回满足线索的组合计数
        if idx == len(mask_positions):
            # 计数与模约束
            if base_neg + neg_add != neg_count:
                return 0
            if base_zero + zero_add != zero_count:
                return 0
            if base_pos + pos_add != pos_count:
                return 0
            # 列奇偶
            for j in range(cols):
                rule = col_parity_mask[j]
                if rule == 'any':
                    continue
                cnt_pos_total = base_pos_per_col[j] + pos_col_add[j]
                if rule == 'even' and cnt_pos_total % 2 != 0:
                    return 0
                if rule == 'odd' and cnt_pos_total % 2 != 1:
                    return 0
            # 行零要求
            if row_zero_req >= 0:
                if not (base_row_has_zero[row_zero_req] or row_zero_add[row_zero_req]):
                    return 0
            # 非平凡分数要求
            if need_nontrivial_fraction and not (has_nontrivial_neg_known or has_nontrivial_neg_add):
                return 0
            # 模约束
            r = s_sum % mod_m
            if r < 0:
                r += mod_m
            if r != mod_target:
                return 0
            return 1

        i, j = mask_positions[idx]
        count = 0
        for v in candidates_per_pos[idx]:
            # 累加各项
            n_neg_add = neg_add + (1 if v < 0 else 0)
            n_zero_add = zero_add + (1 if v == 0 else 0)
            n_pos_add = pos_add + (1 if v > 0 else 0)
            n_pos_col_add = pos_col_add[:]
            if v > 0:
                n_pos_col_add[j] += 1
            n_row_zero_add = row_zero_add[:]
            if v == 0:
                n_row_zero_add[i] = True
            n_has_ntr = has_nontrivial_neg_add or (v < 0 and abs(A[i][j]) > 1)
            count += _dfs(idx + 1, s_sum + v,
                          n_neg_add, n_zero_add, n_pos_add,
                          n_pos_col_add, n_row_zero_add, n_has_ntr)
        return count

    init_pos_col_add = [0] * cols
    init_row_zero_add = [False] * rows
    total_solutions = _dfs(0, s_known, 0, 0, 0, init_pos_col_add, init_row_zero_add, False)
    return total_solutions == 1

# -----------------------------
# q4 类型选择与标签
# -----------------------------
def pick_q4_type(B: List[List[int]] = None) -> str:
    """
    随机返回 {'zero','neg','pos'} 中的一种。
    若传入 B，则优先选择在 B 中实际出现的类型，避免无元素类型题。
    """
    candidates = ['zero', 'neg', 'pos']
    if B is None:
        return random.choice(candidates)
    has = {
        'zero': any(x == 0 for row in B for x in row),
        'neg': any(x < 0 for row in B for x in row),
        'pos': any(x > 0 for row in B for x in row),
    }
    present = [k for k in candidates if has[k]]
    if present:
        return random.choice(present)
    return random.choice(candidates)

def q4_type_label(t: str) -> str:
    """将类型代码转为中文标签。"""
    mapping = {
        'zero': '零指数',
        'neg': '负指数',
        'pos': '正指数',
    }
    return mapping.get(t, '零指数')

# -----------------------------
# 新增：指数最小数量门槛选择（修复 ImportError）
# -----------------------------
def pick_min_neg(total_cells: int) -> int:
    """
    选择负指数的最小数量门槛，至少 1。
    取值范围为 [1, min(3, max(1, total_cells - 2))]，为后续零/正指数留出空间。
    """
    upper = min(3, max(1, total_cells - 2))
    return randint_inclusive(1, upper)

def pick_min_zero(total_cells: int, neg_min: int) -> int:
    """
    选择零指数的最小数量门槛，至少 1。
    保证 neg_min + zero_min + 1 <= total_cells，为正指数至少留出 1。
    """
    remain_for_zero = max(1, total_cells - neg_min - 1)
    upper = min(3, remain_for_zero)
    return randint_inclusive(1, upper)

def pick_min_pos(total_cells: int, neg_min: int, zero_min: int) -> int:
    """
    选择正指数的最小数量门槛，至少 1。
    保证 neg_min + zero_min + pos_min <= total_cells。
    """
    remain_for_pos = max(1, total_cells - neg_min - zero_min)
    upper = min(3, remain_for_pos)
    return randint_inclusive(1, upper)