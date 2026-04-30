# puzzle_12_0.py
# 随机网格、权重方案、目标数据与规则文本生成，以及答案渲染（规则文本用中文分号连接，避免 \n 直出）

import random
from z3 import And as Z3And, BoolVal as Z3BoolVal  # 用于 opt_and

def _get_value(model, sym):
    """
    安全获取 Z3 模型中符号的布尔取值，兼容多种接口。
    """
    val = None
    try:
        val = model.evaluate(sym, model_completion=True)
    except Exception:
        try:
            val = model.eval(sym, model_completion=True)
        except Exception:
            try:
                val = model[sym]
            except Exception:
                val = None
    if val is None:
        return False
    s = str(val)
    if s == 'True':
        return True
    if s == 'False':
        return False
    try:
        return int(s) != 0
    except Exception:
        try:
            return bool(val)
        except Exception:
            return False

def gen_random_pattern(n):
    """
    逆向生成：随机产生一个 n x n 的可行解网格（0/1），避免全空/全满行列，增强多样性与唯一性潜力。
    返回：List[List[int]]，元素为 0 或 1。
    """
    total = n * n
    lo = max(1, int(0.30 * total))
    hi = max(lo + 1, int(0.60 * total))
    attempts = 200
    for _ in range(attempts):
        k = random.randint(lo, hi)
        grid = [[0 for _ in range(n)] for __ in range(n)]
        positions = [(i, j) for i in range(n) for j in range(n)]
        random.shuffle(positions)
        for (i, j) in positions[:k]:
            grid[i][j] = 1
        bad = False
        for i in range(n):
            rs = sum(grid[i])
            if rs == 0 or rs == n:
                bad = True
                break
        if bad:
            continue
        for j in range(n):
            cs = sum(grid[i][j] for i in range(n))
            if cs == 0 or cs == n:
                bad = True
                break
        if bad:
            continue
        row_counts = [sum(row) for row in grid]
        col_counts = [sum(grid[i][j] for i in range(n)) for j in range(n)]
        if len(set(row_counts)) <= max(1, n // 3):
            continue
        if len(set(col_counts)) <= max(1, n // 3):
            continue
        return grid
    grid = [[0 for _ in range(n)] for __ in range(n)]
    k = random.randint(lo, hi)
    positions = [(i, j) for i in range(n) for j in range(n)]
    random.shuffle(positions)
    for (i, j) in positions[:k]:
        grid[i][j] = 1
    return grid

def _tri(x):
    return x * (x + 1) // 2

def gen_weight_scheme(n):
    """
    生成权重方案：
    - 行内加权和使用列权重序列 col_weights
    - 列内加权和使用行权重序列 row_weights
    返回字典：
    {
        'row_w_type': <str>,
        'col_w_type': <str>,
        'row_weights': [w_row(1)..w_row(n)],
        'col_weights': [w_col(1)..w_col(n)]
    }
    """
    row_types = ['idx', 'squared', 'double', 'tri']   # 行权重（用于列加权和）
    col_types = ['idx', 'squared', 'double', 'tri']   # 列权重（用于行加权和）

    rtype = random.choice(row_types)
    ctype = random.choice(col_types)

    row_weights = []
    col_weights = []

    for r in range(1, n + 1):
        if rtype == 'idx':
            row_weights.append(r)
        elif rtype == 'squared':
            row_weights.append(r * r)
        elif rtype == 'double':
            row_weights.append(2 * r)
        elif rtype == 'tri':
            row_weights.append(_tri(r))
        else:
            row_weights.append(r)

    for c in range(1, n + 1):
        if ctype == 'idx':
            col_weights.append(c)
        elif ctype == 'squared':
            col_weights.append(c * c)
        elif ctype == 'double':
            col_weights.append(2 * c)
        elif ctype == 'tri':
            col_weights.append(_tri(c))
        else:
            col_weights.append(c)

    return {
        'row_w_type': rtype,
        'col_w_type': ctype,
        'row_weights': row_weights,
        'col_weights': col_weights
    }

def compute_row_sums(pattern, col_weights):
    """
    计算每行加权和：该行中每个为 1 的列 j 贡献权重 col_weights[j]。
    返回长度为 n 的列表。
    """
    n = len(pattern)
    res = []
    for i in range(n):
        s = 0
        for j in range(n):
            if pattern[i][j] == 1:
                s += col_weights[j]
        res.append(s)
    return res

def compute_col_sums(pattern, row_weights):
    """
    计算每列加权和：该列中每个为 1 的行 i 贡献权重 row_weights[i]。
    返回长度为 n 的列表。
    """
    n = len(pattern)
    res = []
    for j in range(n):
        s = 0
        for i in range(n):
            if pattern[i][j] == 1:
                s += row_weights[i]
        res.append(s)
    return res

def compute_counts(pattern):
    """
    计算行、列黑格数量、总黑格数量、主对角线与副对角线黑格数量。
    返回字典：
    {
        'row_counts': [...],
        'col_counts': [...],
        'total_ones': int,
        'diag_main': int,
        'diag_anti': int
    }
    """
    n = len(pattern)
    row_counts = [sum(pattern[i]) for i in range(n)]
    col_counts = [sum(pattern[i][j] for i in range(n)) for j in range(n)]
    total_ones = sum(row_counts)
    diag_main = sum(pattern[i][i] for i in range(n))
    diag_anti = sum(pattern[i][n - 1 - i] for i in range(n))
    return {
        'row_counts': row_counts,
        'col_counts': col_counts,
        'total_ones': total_ones,
        'diag_main': diag_main,
        'diag_anti': diag_anti
    }

def choose_extra_rules_profile(n):
    """
    随机选择基础额外约束组合：
    - take_total: 是否使用总黑格数量约束
    - rows_known: 已知黑格数量的行索引列表（1-based）
    - cols_known: 已知黑格数量的列索引列表（1-based）
    - use_diag_main: 是否使用主对角线数量约束
    - use_diag_anti: 是否使用副对角线数量约束
    """
    take_total = random.random() < 0.6
    use_diag_main = random.random() < 0.5
    use_diag_anti = random.random() < 0.5

    rows_all = list(range(1, n + 1))
    cols_all = list(range(1, n + 1))
    random.shuffle(rows_all)
    random.shuffle(cols_all)
    rk_num = random.choice([0, 1, 2]) if n >= 3 else random.choice([0, 1])
    ck_num = random.choice([0, 1, 2]) if n >= 3 else random.choice([0, 1])

    rows_known = rows_all[:rk_num]
    cols_known = cols_all[:ck_num]

    return {
        'take_total': take_total,
        'rows_known': rows_known,
        'cols_known': cols_known,
        'use_diag_main': use_diag_main,
        'use_diag_anti': use_diag_anti
    }

def weight_rule_text(row_weights, col_weights):
    """
    生成权重规则说明文本（中文、直接给出权重序列，且明确数学定义与索引顺序）。
    返回 (row_rule_text, col_rule_text) 两段字符串。
    """
    n = len(col_weights)
    row_rule = (
        '第 i 行加权和定义为该行内所有为黑的列 j 的列权重之和，'
        '列权重序列按列索引 1 到 ' + str(n) + ' 的顺序依次为 ' + str(col_weights)
    )
    col_rule = (
        '第 j 列加权和定义为该列内所有为黑的行 i 的行权重之和，'
        '行权重序列按行索引 1 到 ' + str(n) + ' 的顺序依次为 ' + str(row_weights)
    )
    return row_rule, col_rule

def gen_prime_weights(n):
    """
    生成长度为 n 的素数权重序列（按最小的前 n 个素数）。
    """
    primes = []
    candidate = 2
    while len(primes) < n:
        is_p = True
        for q in range(2, int(candidate ** 0.5) + 1):
            if candidate % q == 0:
                is_p = False
                break
        if is_p:
            primes.append(candidate)
        candidate += 1
    return primes

def choose_modulus(n):
    """
    随机选择一个模数，取 7, 11, 13, 17 中的一个，避免过小的模数带来弱约束。
    """
    return random.choice([7, 11, 13, 17])

def compute_row_mod_sums(pattern, prime_weights, modulus):
    """
    行素数权重取模：行内黑格对应列素数权重之和，再对模数取模。
    返回长度为 n 的列表。
    """
    n = len(pattern)
    res = []
    for i in range(n):
        s = 0
        for j in range(n):
            if pattern[i][j] == 1:
                s += prime_weights[j]
        res.append(s % modulus)
    return res

def compute_2x2_sums(pattern):
    """
    计算从 (i, j)（1-based）为左上角的 2x2 子块黑格总数。
    返回：
    - block_sums_map: dict[(i, j)] = count
    """
    n = len(pattern)
    block_sums_map = {}
    for i in range(1, n):
        for j in range(1, n):
            cnt = pattern[i-1][j-1] + pattern[i-1][j] + pattern[i][j-1] + pattern[i][j]
            block_sums_map[(i, j)] = cnt
    return block_sums_map

def compute_parities(row_counts, col_counts):
    """
    根据行列黑格数量计算奇偶性：
    返回：
    - row_parity: List[int]，0 表示偶，1 表示奇
    - col_parity: List[int]
    """
    row_parity = [rc % 2 for rc in row_counts]
    col_parity = [cc % 2 for cc in col_counts]
    return {
        'row_parity': row_parity,
        'col_parity': col_parity
    }

def compute_corner_sum(pattern):
    """
    计算四个角上的黑格总数。
    """
    n = len(pattern)
    return pattern[0][0] + pattern[0][n-1] + pattern[n-1][0] + pattern[n-1][n-1]

def choose_hidden_constraints(n):
    """
    随机选择隐式约束组合：
    - use_mod: 是否启用行素数权重取模约束
    - blocks_known: 若干 2x2 子块的左上坐标列表（1-based）
    - row_parity_known: 已知奇偶性的行索引（1-based）
    - col_parity_known: 已知奇偶性的列索引（1-based）
    - use_corner: 是否启用四角黑格总数约束
    """
    use_mod = random.random() < 0.7
    use_corner = random.random() < 0.5

    # 随机挑选若干 2x2 子块位置（最多 3）
    all_blocks = [(i, j) for i in range(1, n) for j in range(1, n)]
    random.shuffle(all_blocks)
    bk_num = random.choice([0, 1, 2, 3]) if n >= 4 else random.choice([0, 1, 2])
    blocks_known = all_blocks[:bk_num]

    # 随机挑选已知奇偶性的行列索引（最多 2）
    rows_all = list(range(1, n + 1))
    cols_all = list(range(1, n + 1))
    random.shuffle(rows_all)
    random.shuffle(cols_all)
    rpk_num = random.choice([0, 1, 2])
    cpk_num = random.choice([0, 1, 2])

    row_parity_known = rows_all[:rpk_num]
    col_parity_known = cols_all[:cpk_num]

    return {
        'use_mod': use_mod,
        'blocks_known': blocks_known,
        'row_parity_known': row_parity_known,
        'col_parity_known': col_parity_known,
        'use_corner': use_corner
    }

def build_rule_texts(n, row_sums, col_sums, row_rule_text, col_rule_text,
                     rows_known, cols_known, row_counts, col_counts, take_total, total_ones,
                     use_diag_main, diag_main_count, use_diag_anti, diag_anti_count,
                     use_mod, modulus, prime_weights, row_mod_sums,
                     blocks_known, block_sums_map,
                     row_parity_known, row_parity, col_parity_known, col_parity,
                     use_corner, corner_sum):
    """
    拼接公开给玩家的规则文本，使用中文分号连接，避免出现字面 \\n。
    """
    parts = []
    # 汇总定义与顺序声明
    parts.append('所有列表与序列均按索引 1 到 ' + str(n) + ' 的顺序给出')
    parts.append('行和列表中的第 k 个数对应第 k 行，列和列表中的第 k 个数对应第 k 列')
    # 基础形态约束（公开）
    parts.append('每一行至少有一个黑格且不全为黑')
    parts.append('每一列至少有一个黑格且不全为黑')
    # 权重定义
    parts.append(row_rule_text)
    parts.append(col_rule_text)
    # 行列和
    parts.append('行和为 ' + str(row_sums))
    parts.append('列和为 ' + str(col_sums))
    # 基础额外约束
    if take_total:
        parts.append('所有黑格总数为 ' + str(total_ones))
    for r in rows_known:
        parts.append('第 ' + str(r) + ' 行的黑格数量为 ' + str(row_counts[r - 1]))
    for c in cols_known:
        parts.append('第 ' + str(c) + ' 列的黑格数量为 ' + str(col_counts[c - 1]))
    if use_diag_main:
        parts.append('主对角线上的黑格数量为 ' + str(diag_main_count))
    if use_diag_anti:
        parts.append('副对角线上的黑格数量为 ' + str(diag_anti_count))
    # 取模
    if use_mod:
        parts.append('取模约束，模数为 ' + str(modulus))
        parts.append('列的素数权重序列为 ' + str(prime_weights))
        parts.append('各行对应的取模结果为 ' + str(row_mod_sums))
        parts.append('说明 将行内所有为黑的列的素数权重求和再对模数取模，与上述结果一致')
    # 2x2 子块
    if blocks_known and len(blocks_known) > 0:
        blk_counts = [block_sums_map[(i, j)] for (i, j) in blocks_known]
        parts.append('2x2 子块左上坐标列表为 ' + str(blocks_known) + '（坐标为 1 基）')
        parts.append('对应的每个 2x2 子块黑格数量为 ' + str(blk_counts))
    # 奇偶性
    if row_parity_known and len(row_parity_known) > 0:
        pairs = [(i, row_parity[i - 1]) for i in row_parity_known]
        parts.append('已知部分行的黑格数量奇偶性 列表为 ' + str(pairs))
        parts.append('说明 奇偶性 0 表示该行黑格数为偶数 1 表示为奇数')
    if col_parity_known and len(col_parity_known) > 0:
        pairs = [(j, col_parity[j - 1]) for j in col_parity_known]
        parts.append('已知部分列的黑格数量奇偶性 列表为 ' + str(pairs))
        parts.append('说明 奇偶性 0 表示该列黑格数为偶数 1 表示为奇数')
    # 四角
    if use_corner:
        parts.append('四角的黑格总数为 ' + str(corner_sum))
    # 用中文分号连接，末尾加句号
    text = '； '.join(parts)
    if not text.endswith('。'):
        text = text + '。'
    return text

def format_grid_answer(solutions, cell, n, row_keys, col_keys):
    """
    将唯一解渲染为题目要求的双中括号包裹格式：
    行内元素用空格分隔，行与行之间用逗号分隔。
    返回示例：[[X X X 1,1 X 1 1,1 1 X 1,1 1 1 X]]（示例仅为格式说明）
    """
    if not solutions or len(solutions) == 0:
        return '[[]]'
    model = solutions[0]
    lines = []
    for r in range(1, n + 1):
        row_vals = []
        for c in range(1, n + 1):
            sym = cell[(row_keys[r - 1], col_keys[c - 1])]
            val = _get_value(model, sym)
            row_vals.append('1' if val else 'X')
        lines.append(' '.join(row_vals))
    return '[[' + ','.join(lines) + ']]'

def render_grid(solutions, cell, n, row_keys, col_keys):
    """
    备用的网格渲染函数，返回行列表而非最终包裹字符串。
    """
    if not solutions or len(solutions) == 0:
        return []
    model = solutions[0]
    grid = []
    for r in range(1, n + 1):
        row_vals = []
        for c in range(1, n + 1):
            sym = cell[(row_keys[r - 1], col_keys[c - 1])]
            val = _get_value(model, sym)
            row_vals.append('1' if val else 'X')
        grid.append(row_vals)
    return grid

def make_format_example(n):
    """
    根据 n 动态生成一个格式示例字符串：
    - 每一行使用一个位置为 '1' 其余为 'X' 的简单模式
    - 行内元素用空格分隔，行与行之间用逗号，整体用双中括号包裹
    """
    lines = []
    for i in range(n):
        row = []
        one_pos = i % n
        for j in range(n):
            row.append('1' if j == one_pos else 'X')
        lines.append(' '.join(row))
    return '[[' + ','.join(lines) + ']]'

def opt_and(flag, exprs):
    """
    安全合取：
    - flag 为 False 时直接返回 True（Z3 布尔真）
    - exprs 为空时返回 True
    - 否则返回 And(exprs)
    """
    if not flag:
        return Z3BoolVal(True)
    if isinstance(exprs, list) and len(exprs) == 0:
        return Z3BoolVal(True)
    if isinstance(exprs, list):
        return Z3And(exprs)
    # 允许传入单个表达式
    return exprs