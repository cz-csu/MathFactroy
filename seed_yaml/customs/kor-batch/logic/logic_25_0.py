# logic_25_0.py
import random
from fractions import Fraction

def _matrix_rank_int(mat):
    """
    计算整数矩阵的秩（以有理数域做高斯消元）。
    返回行秩（整型）。
    """
    if not mat:
        return 0
    # 转为 Fraction
    A = [[Fraction(x) for x in row] for row in mat]
    n_rows = len(A)
    n_cols = len(A[0]) if n_rows > 0 else 0
    rank = 0
    row = 0
    for col in range(n_cols):
        # 找到当前列的非零主元所在行
        pivot = None
        for r in range(row, n_rows):
            if A[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        # 交换到当前行
        A[row], A[pivot] = A[pivot], A[row]
        # 归一化主元行
        pivot_val = A[row][col]
        A[row] = [v / pivot_val for v in A[row]]
        # 消去其他行该列
        for r in range(n_rows):
            if r != row and A[r][col] != 0:
                factor = A[r][col]
                A[r] = [A[r][c] - factor * A[row][c] for c in range(n_cols)]
        rank += 1
        row += 1
        if row == n_rows:
            break
    return rank

def gen_full_rank_matrix(var_num, eq_num, coeff_min, coeff_max):
    """
    生成 eq_num x var_num 的整数矩阵，用于线性等式：
    - 每行至少包含 min(3, var_num) 个非零系数；
    - 若 eq_num == var_num，则主动避免满秩（降至秩=var_num-1），防止线性等式直接唯一解；
    - 若 eq_num < var_num：无需强制降秩，自然秩<=eq_num；
    系数区间 [coeff_min, coeff_max]，对角线尽量非零以增强信息度。
    """
    if eq_num < 1:
        eq_num = 1
    cmn = int(coeff_min)
    cmx = int(coeff_max)
    if cmx < 1:
        cmx = 1
    if cmn < 0:
        cmn = 0

    min_nz = max(1, min(3, var_num))

    def ensure_k_nonzeros(row, k):
        nz = sum(1 for v in row if v != 0)
        tries = 0
        while nz < k and tries < 100:
            j = random.randrange(len(row))
            if row[j] == 0:
                row[j] = random.randint(max(1, cmn), cmx)
                nz += 1
            tries += 1

    rows = []

    # 先生成 var_num 行带对角的行（若 eq_num < var_num，也尽量生成 eq_num 行）
    base_rows = min(eq_num, var_num)
    for i in range(base_rows):
        row = [0] * var_num
        row[i] = random.randint(1, cmx)  # 对角非零
        for j in range(var_num):
            if j == i:
                continue
            if random.random() < 0.5:
                # 允许 0 系数，但增加非零概率
                val = random.randint(cmn, cmx)
                row[j] = val
        ensure_k_nonzeros(row, min_nz)
        rows.append(row)

    # 若还需额外行（eq_num > base_rows），随机补齐
    while len(rows) < eq_num:
        row = [random.randint(cmn, cmx) if random.random() < 0.6 else 0 for _ in range(var_num)]
        if all(v == 0 for v in row):
            idx = random.randrange(var_num)
            row[idx] = random.randint(1, cmx)
        ensure_k_nonzeros(row, min_nz)
        rows.append(row)

    # 若 eq_num == var_num，控制秩为 var_num-1，避免线性等式直接唯一解
    if eq_num == var_num and var_num >= 2:
        target_rank = var_num - 1
        attempts = 0
        while _matrix_rank_int(rows) > target_rank and attempts < 50:
            # 将随机一行变为另一行（制造行依赖，确保降秩）
            i = random.randrange(eq_num)
            j = (i + random.randrange(1, eq_num)) % eq_num
            rows[i] = rows[j][:]  # 复制为相同行
            attempts += 1
        # 最后兜底，如仍未达标（极小概率），直接令最后一行为第一行
        if _matrix_rank_int(rows) > target_rank:
            rows[-1] = rows[0][:]

    return rows

def apply_matrix(A, vals):
    """
    按行做点乘计算 b = A * vals
    """
    res = []
    for row in A:
        s = 0
        for c, v in zip(row, vals):
            s += c * v
        res.append(s)
    return res

def format_linear_eqs(names, A, b):
    """
    线性等式中文格式化，多行文本。跳过系数0；系数1省略系数。
    行前缀使用“线索k：”编号。使用真实换行符。
    """
    lines = ["线性等式如下："]
    name_list = [str(x) for x in names]
    idx_display = 1
    for row, rhs in zip(A, b):
        terms = []
        for coef, nm in zip(row, name_list):
            if coef == 0:
                continue
            if coef == 1:
                terms.append(f"{nm}")
            else:
                terms.append(f"{coef}{nm}")
        lhs = " + ".join(terms) if terms else "0"
        line = f"线索{idx_display}：{lhs} = {rhs}"
        lines.append(line)
        idx_display += 1
    return "\n".join(lines)

# -----------------------------
# 额外线索：比较、奇偶、子集和
# -----------------------------
def _unique_pairs(n):
    """返回无向唯一对 (i, j)，满足 i < j。"""
    pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            pairs.append((i, j))
    random.shuffle(pairs)
    return pairs

def make_order_specs(val_list, order_num):
    """
    生成比较线索规格：[(i, j, s)]，s=1 表示 i>j，s=-1 表示 i<j。
    """
    n = len(val_list)
    pool = _unique_pairs(n)
    specs = []
    for (i, j) in pool:
        if val_list[i] == val_list[j]:
            continue
        s = 1 if val_list[i] > val_list[j] else -1
        specs.append((i, j, s))
        if len(specs) >= max(0, int(order_num)):
            break
    return specs

def format_orders(dnames, specs):
    """
    比较线索中文描述，多句式随机，使用真实换行符。
    """
    if not specs:
        return ""
    names = [str(x) for x in dnames]
    lines = ["补充线索（比较关系）："]
    templates = [
        "{a}大于{b}",
        "{a}严格大于{b}",
        "{a}小于{b}",
        "{a}严格小于{b}"
    ]
    for (i, j, s) in specs:
        a, b = names[i], names[j]
        if s == 1:
            t = random.choice([templates[0], templates[1]])
        else:
            t = random.choice([templates[2], templates[3]])
        lines.append(t.format(a=a, b=b))
    return "\n".join(lines)

def make_parity_specs(val_list, parity_num):
    """
    生成奇偶线索规格：[(i, p)]，p 为 0(偶)或1(奇)。
    """
    n = len(val_list)
    idxs = list(range(n))
    random.shuffle(idxs)
    k = min(max(0, int(parity_num)), n)
    picked = idxs[:k]
    specs = [(i, val_list[i] % 2) for i in picked]
    return specs

def format_parity(dnames, specs):
    """
    奇偶线索中文描述，使用真实换行符。
    """
    if not specs:
        return ""
    names = [str(x) for x in dnames]
    lines = ["补充线索（奇偶性）："]
    for (i, p) in specs:
        if p == 0:
            lines.append(f"{names[i]}为偶数")
        else:
            lines.append(f"{names[i]}为奇数")
    return "\n".join(lines)

def make_subset_sum_specs(val_list, var_num, subset_eq_num):
    """
    生成子集和等式规格：[(inds, target)]，其中 inds 为索引列表（长度2或3），target 为它们之和。
    约束：
    - 最多1条；
    - 禁止生成包含所有变量的子集；
    - 避免目标值等于任一单变量值。
    """
    n = len(val_list)
    results = []
    need = min(max(0, int(subset_eq_num)), 1)
    attempts = 0
    used = set()
    while len(results) < need and attempts < 100:
        if n >= 4:
            size = random.choice([2, 3])
        else:
            size = 2
        inds = sorted(random.sample(range(n), size))
        if len(inds) == n:
            attempts += 1
            continue
        key = tuple(inds)
        if key in used:
            attempts += 1
            continue
        target = sum(val_list[i] for i in inds)
        if any(target == v for v in val_list):
            attempts += 1
            continue
        used.add(key)
        results.append((inds, target))
        attempts += 1
    return results

def format_subset_sums(dnames, specs):
    """
    子集和等式中文描述，使用真实换行符。
    """
    if not specs:
        return ""
    names = [str(x) for x in dnames]
    lines = ["补充线索（若干变量之和）："]
    for (inds, t) in specs:
        lhs = " + ".join(names[i] for i in inds)
        lines.append(f"{lhs} = {t}")
    return "\n".join(lines)

# -----------------------------
# 新增：模同余、定差值、加权二元等式、奇偶异或组
# -----------------------------
def make_mod_specs(val_list, mod_num, avoid_idxs=None):
    """
    生成模同余线索规格：[(i, m, r)]，表示 x_i % m == r。
    避开已在 avoid_idxs 中的变量，减少重叠信息。
    """
    n = len(val_list)
    k = min(max(0, int(mod_num)), n)
    all_idxs = list(range(n))
    random.shuffle(all_idxs)
    avoid = set(avoid_idxs or [])
    candidates = [i for i in all_idxs if i not in avoid]
    k = min(k, len(candidates))
    picked = candidates[:k]
    specs = []
    for i in picked:
        m = random.choice([3, 4, 5, 6])
        r = val_list[i] % m
        specs.append((i, m, r))
    return specs

def format_mods(dnames, specs):
    """
    模同余中文描述，使用真实换行符。
    """
    if not specs:
        return ""
    names = [str(x) for x in dnames]
    lines = ["补充线索（模同余）："]
    for (i, m, r) in specs:
        lines.append(f"{names[i]}除以{m}的余数是{r}")
    return "\n".join(lines)

def make_offset_specs(val_list, offset_num):
    """
    生成定差值线索规格：[(i, j, off)]，表示 x_i - x_j == off。
    约束：最多1条。
    """
    n = len(val_list)
    pairs = _unique_pairs(n)
    specs = []
    need = min(max(0, int(offset_num)), 1)
    for (i, j) in pairs:
        off = val_list[i] - val_list[j]
        if off == 0:
            continue
        specs.append((i, j, off))
        if len(specs) >= need:
            break
    return specs

def format_offsets(dnames, specs):
    """
    定差值中文描述，使用真实换行符。
    """
    if not specs:
        return ""
    names = [str(x) for x in dnames]
    lines = ["补充线索（定差值）："]
    for (i, j, off) in specs:
        lines.append(f"{names[i]}减去{names[j]}等于{off}")
    return "\n".join(lines)

def make_weighted_eq_specs(val_list, wlin_num):
    """
    生成加权二元等式规格：[(i, j, a, b, t)]，表示 a*x_i + b*x_j = t。
    约束：最多1条，a,b ∈ {1,2,3}，从解向量计算 t。
    """
    n = len(val_list)
    pairs = _unique_pairs(n)
    random.shuffle(pairs)
    specs = []
    need = min(max(0, int(wlin_num)), 1)
    used = set()
    for (i, j) in pairs:
        if (i, j) in used:
            continue
        a = random.choice([1, 2, 3])
        b = random.choice([1, 2, 3])
        t = a * val_list[i] + b * val_list[j]
        specs.append((i, j, a, b, t))
        used.add((i, j))
        if len(specs) >= need:
            break
    return specs

def format_weighted_eqs(dnames, specs):
    """
    加权二元等式中文描述，使用真实换行符。
    """
    if not specs:
        return ""
    names = [str(x) for x in dnames]
    def term(a, nm):
        if a == 1:
            return f"{nm}"
        else:
            return f"{a}{nm}"
    lines = ["补充线索（加权二元等式）："]
    for (i, j, a, b, t) in specs:
        lhs = f"{term(a, names[i])} + {term(b, names[j])}"
        lines.append(f"{lhs} = {t}")
    return "\n".join(lines)

def make_xor_specs(val_list, xor_num):
    """
    生成奇偶异或组规格：[(inds, t)]。
    约束：最多1条。t = (奇数个为奇数 ? 1 : 0)，inds 为索引集合，长度从2到min(4,n)。
    """
    n = len(val_list)
    results = []
    need = min(max(0, int(xor_num)), 1)
    attempts = 0
    used = set()
    while len(results) < need and attempts < 100:
        if n < 3:
            size = 2
        else:
            size = random.choice([2, 3, min(4, n)])
        inds = sorted(random.sample(range(n), size))
        key = tuple(inds)
        if key in used:
            attempts += 1
            continue
        used.add(key)
        parity_bits = [(val_list[i] % 2) for i in inds]
        t = sum(parity_bits) % 2
        results.append((inds, t))
        attempts += 1
    return results

def format_xor_text(dnames, specs):
    """
    奇偶异或组中文描述，使用真实换行符。
    """
    if not specs:
        return ""
    names = [str(x) for x in dnames]
    lines = ["补充线索（奇偶异或组）："]
    for (inds, t) in specs:
        group = "，".join(names[i] for i in inds)
        if t == 1:
            lines.append(f"{group}中奇数个为奇数")
        else:
            lines.append(f"{group}中偶数个为奇数")
    return "\n".join(lines)