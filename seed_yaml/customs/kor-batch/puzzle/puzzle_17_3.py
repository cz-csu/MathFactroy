# puzzle_17_8.py
# 自定义操作符：用于根据n与完整解sol生成多类线索（已知数、不等式、行最大/列最小、相邻和、行/列相邻趋势、骑士跳不等式、2×2对角差常量、加权行和）
# 注意：custom_operator在yaml中引用的函数名必须在此文件中真实定义

import random

def gen_givens_pos(n, target=None, fixed_pos=None, avoid_diag=None, avoid_first_rc=False):
    """
    依据n生成target个分布较均匀的已知数位置。
    - fixed_pos: (r,c) 固定为1的格子，不再重复加入已知数列表
    - avoid_diag: True时尽量避免把已知数放在主/副对角线上
    - avoid_first_rc: True时避免选择首行或首列（与首行/首列公开避免重复）
    返回列表[(r, c), ...]，1-based索引，且不包含fixed_pos。
    当仅以单参数测试调用时，返回空列表，避免报错。
    """
    if target is None or fixed_pos is None or avoid_diag is None:
        return []
    r_fix, c_fix = fixed_pos
    target = max(1, min(target, n * n - 1))
    pos = []
    seen = set()
    # 先做一次粗分布
    for r in range(1, n + 1):
        c_candidates = [((2 * r - 1) % n) + 1, ((3 * r - 2) % n) + 1]
        for c in c_candidates:
            if avoid_first_rc and (r == 1 or c == 1):
                continue
            t = (r, c)
            if t == fixed_pos:
                continue
            if avoid_diag and (r == c or r + c == n + 1):
                continue
            if t not in seen:
                pos.append(t)
                seen.add(t)
            if len(pos) >= target:
                break
        if len(pos) >= target:
            break
    # 再随机补齐
    all_positions = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)]
    random.shuffle(all_positions)
    for t in all_positions:
        if len(pos) >= target:
            break
        if t == fixed_pos:
            continue
        r, c = t
        if avoid_first_rc and (r == 1 or c == 1):
            continue
        if avoid_diag and (r == c or r + c == n + 1):
            continue
        if t not in seen:
            pos.append(t)
            seen.add(t)
    return pos[:target]

def gen_ineq_pairs(n, sol=None, target=None, prefer_spread=None):
    """
    依据n与完整解sol，生成若干相邻格的不等式成对位置。
    候选为水平与垂直相邻边（只取单向一次），过滤数值相等的边。
    - prefer_spread: True时偏向选择覆盖更分散的边
    返回列表[((r1,c1), (r2,c2)), ...]，1-based索引。
    当仅以单参数测试调用或缺sol/target时，返回空列表。
    """
    if sol is None or target is None or prefer_spread is None:
        return []
    candidates = set()
    for r in range(1, n + 1):
        for c in range(1, n):
            a = (r, c)
            b = (r, c + 1)
            e = (a, b) if a < b else (b, a)
            candidates.add(e)
    for r in range(1, n):
        for c in range(1, n + 1):
            a = (r, c)
            b = (r + 1, c)
            e = (a, b) if a < b else (b, a)
            candidates.add(e)
    filtered = []
    for (a, b) in candidates:
        if sol[a[0] - 1][a[1] - 1] != sol[b[0] - 1][b[1] - 1]:
            filtered.append((a, b))
    random.shuffle(filtered)
    target = max(1, min(target, len(filtered)))
    if not prefer_spread:
        return filtered[:target]
    deg = {}
    chosen = []
    for e in filtered:
        if len(chosen) >= target:
            break
        a, b = e
        da = deg.get(a, 0)
        db = deg.get(b, 0)
        if da <= 1 and db <= 1:
            chosen.append(e)
            deg[a] = da + 1
            deg[b] = db + 1
    if len(chosen) < target:
        used = set(chosen)
        for e in filtered:
            if len(chosen) >= target:
                break
            if e in used:
                continue
            chosen.append(e)
            used.add(e)
    return chosen[:target]

def gen_row_max_pos(n, sol=None, target=None):
    """
    从n行中随机选择若干行，返回该行最大值所在列的位置。
    返回列表[(r, c_max), ...] 1-based索引。
    当仅以单参数测试调用或缺sol/target时，返回空列表。
    """
    if sol is None or target is None:
        return []
    if target <= 0:
        return []
    rows = list(range(1, n + 1))
    random.shuffle(rows)
    rows = rows[:min(target, n)]
    res = []
    for r in rows:
        row_vals = sol[r - 1]
        c_max = max(range(1, n + 1), key=lambda c: row_vals[c - 1])
        res.append((r, c_max))
    return res

def gen_col_min_pos(n, sol=None, target=None):
    """
    从n列中随机选择若干列，返回该列最小值所在行的位置。
    返回列表[(r_min, c), ...] 1-based索引。
    当仅以单参数测试调用或缺sol/target时，返回空列表。
    """
    if sol is None or target is None:
        return []
    if target <= 0:
        return []
    cols = list(range(1, n + 1))
    random.shuffle(cols)
    cols = cols[:min(target, n)]
    res = []
    for c in cols:
        col_vals = [sol[r - 1][c - 1] for r in range(1, n + 1)]
        r_min = min(range(1, n + 1), key=lambda r: col_vals[r - 1])
        res.append((r_min, c))
    return res

def gen_sum_pairs(n, sol=None, ineq_pairs=None, target=None):
    """
    从所有相邻边中挑选若干对，作为“相邻两格之和等于常数”的提示。
    - 避免与已有的不等式边重叠
    - 尽量选择端点不相交的边（简单贪心）
    返回列表[((r1,c1),(r2,c2)), ...] 1-based索引。
    当仅以单参数测试调用或缺关键参数时，返回空列表。
    """
    if sol is None or ineq_pairs is None or target is None:
        return []
    if target <= 0:
        return []
    neighbors = set()
    for r in range(1, n + 1):
        for c in range(1, n):
            a = (r, c)
            b = (r, c + 1)
            e = (a, b) if a < b else (b, a)
            neighbors.add(e)
    for r in range(1, n):
        for c in range(1, n + 1):
            a = (r, c)
            b = (r + 1, c)
            e = (a, b) if a < b else (b, a)
            neighbors.add(e)
    ineq_set = set()
    for e in ineq_pairs:
        a, b = e
        e_norm = (a, b) if a < b else (b, a)
        ineq_set.add(e_norm)
    candidates = [e for e in neighbors if e not in ineq_set]
    random.shuffle(candidates)
    chosen = []
    used_points = set()
    for e in candidates:
        if len(chosen) >= target:
            break
        a, b = e
        if a in used_points or b in used_points:
            continue
        chosen.append(e)
        used_points.add(a)
        used_points.add(b)
    if len(chosen) < target:
        used_edges = set(chosen)
        for e in candidates:
            if len(chosen) >= target:
                break
            if e in used_edges:
                continue
            chosen.append(e)
            used_edges.add(e)
    return chosen[:target]

def gen_ridge_arcs(n, sol=None, row_max_pos=None, target=None):
    """
    为若干行生成完整的左右相邻比较序列，输出为扁平化的弧列表。
    返回列表[(r, c_left, sign), ...]，其中sign=+1表示右-左>=1（右大于左），sign=-1表示右-左<=-1（右小于左）。
    当row_max_pos为空时，从所有行随机选取。
    当仅以单参数测试调用或缺关键参数时，返回空列表。
    """
    if sol is None or row_max_pos is None or target is None:
        return []
    if target <= 0:
        return []
    rows_pool = [rp[0] for rp in row_max_pos] if row_max_pos else list(range(1, n + 1))
    random.shuffle(rows_pool)
    chosen_rows = rows_pool[:min(target, len(rows_pool))]
    arcs = []
    for r in chosen_rows:
        for c_left in range(1, n):
            a = sol[r - 1][c_left - 1]
            b = sol[r - 1][c_left]
            sign = 1 if b > a else -1
            arcs.append((r, c_left, sign))
    return arcs

def gen_valley_arcs(n, sol=None, col_min_pos=None, target=None):
    """
    为若干列生成完整的上下相邻比较序列，输出为扁平化的弧列表。
    返回列表[(c, r_up, sign), ...]，其中sign=+1表示下-上>=1（下大于上），sign=-1表示下-上<=-1（下小于上）。
    当col_min_pos为空时，从所有列随机选取。
    当仅以单参数测试调用或缺关键参数时，返回空列表。
    """
    if sol is None or col_min_pos is None or target is None:
        return []
    if target <= 0:
        return []
    cols_pool = [cp[1] for cp in col_min_pos] if col_min_pos else list(range(1, n + 1))
    random.shuffle(cols_pool)
    chosen_cols = cols_pool[:min(target, len(cols_pool))]
    arcs = []
    for c in chosen_cols:
        for r_up in range(1, n):
            a = sol[r_up - 1][c - 1]
            b = sol[r_up][c - 1]
            sign = 1 if b > a else -1
            arcs.append((c, r_up, sign))
    return arcs

def gen_knight_pairs(n, sol=None, target=None, prefer_disjoint=None):
    """
    生成若干骑士跳不等式对：
    - 返回 (pairs, signs, thresholds)
      pairs: [((r1,c1),(r2,c2)), ...]
      signs: [+1 或 -1]，+1表示前者-后者>=t，-1表示后者-前者>=t
      thresholds: [t_i]，至少为1，且不超过该对在sol中的实际差值
    - prefer_disjoint: True时尽量选择端点不相交的对
    当仅以单参数测试调用或缺关键参数时，返回 ([], [], [])。
    """
    if sol is None or target is None or prefer_disjoint is None:
        return [], [], []
    if target <= 0:
        return [], [], []
    moves = [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]
    edges = set()
    for r in range(1, n + 1):
        for c in range(1, n + 1):
            for dr, dc in moves:
                r2, c2 = r + dr, c + dc
                if 1 <= r2 <= n and 1 <= c2 <= n:
                    a = (r, c)
                    b = (r2, c2)
                    e = (a, b) if a < b else (b, a)
                    edges.add(e)
    cand = list(edges)
    random.shuffle(cand)
    chosen = []
    used = set()
    for e in cand:
        if len(chosen) >= target:
            break
        if prefer_disjoint:
            if (e[0] in used) or (e[1] in used):
                continue
        chosen.append(e)
        if prefer_disjoint:
            used.add(e[0]); used.add(e[1])
    pairs = []
    signs = []
    thresholds = []
    for (a, b) in chosen:
        va = sol[a[0] - 1][a[1] - 1]
        vb = sol[b[0] - 1][b[1] - 1]
        if va == vb:
            sign = 1
            t = 1
        elif va > vb:
            sign = 1
            t = max(1, min(3, va - vb))
        else:
            sign = -1
            t = max(1, min(3, vb - va))
        pairs.append((a, b))
        signs.append(sign)
        thresholds.append(t)
    return pairs, signs, thresholds

def gen_block_balance(n, sol=None, target=None):
    """
    选择若干2×2子块的左上坐标，并给出对角差常量：
    返回 (pos_list, diff_list)
    diff = (r,c)+(r+1,c+1) - (r,c+1) - (r+1,c)
    当仅以单参数测试调用或缺关键参数时，返回 ([], [])。
    """
    if sol is None or target is None:
        return [], []
    if target <= 0 or n < 2:
        return [], []
    all_pos = [(r, c) for r in range(1, n) for c in range(1, n)]
    random.shuffle(all_pos)
    chosen = all_pos[:min(target, len(all_pos))]
    pos_list = []
    diff_list = []
    for (r, c) in chosen:
        v00 = sol[r - 1][c - 1]
        v01 = sol[r - 1][c]
        v10 = sol[r][c - 1]
        v11 = sol[r][c]
        diff = (v00 + v11) - (v01 + v10)
        pos_list.append((r, c))
        diff_list.append(diff)
    return pos_list, diff_list

def gen_weight_rows(n, sol=None, target=None):
    """
    选择若干行，生成权重向量（每列权重为1..3的小整数），并给出加权和常量：
    返回 (rows, vectors, constants)
    当仅以单参数测试调用或缺关键参数时，返回 ([], [], [])。
    """
    if sol is None or target is None:
        return [], [], []
    if target <= 0:
        return [], [], []
    rows = list(range(1, n + 1))
    random.shuffle(rows)
    rows = rows[:min(target, n)]
    vectors = []
    constants = []
    for r in rows:
        w = [random.randint(1, 3) for _ in range(n)]
        s = sum(w[i] * sol[r - 1][i] for i in range(n))
        vectors.append(w)
        constants.append(s)
    return rows, vectors, constants

def format_ridge_text(n, ridge_arcs):
    """
    将ridge_arcs转换为中文描述：
    对每个行，列相邻关系逐项描述为 cX与cY前者小于后者 / 前者大于后者
    """
    if not ridge_arcs:
        return "无"
    by_row = {}
    for r, c_left, sign in ridge_arcs:
        by_row.setdefault(r, []).append((c_left, sign))
    parts = []
    for r in sorted(by_row.keys()):
        segs = []
        for c_left, sign in sorted(by_row[r], key=lambda t: t[0]):
            rel = "前者小于后者" if sign == 1 else "前者大于后者"
            segs.append(f"c{c_left}与c{c_left+1}{rel}")
        parts.append(f"第{r}行的相邻关系为" + "，".join(segs))
    return "；".join(parts)

def format_valley_text(n, valley_arcs):
    """
    将valley_arcs转换为中文描述：
    对每个列，行相邻关系逐项描述为 rX与rY前者小于后者 / 前者大于后者
    """
    if not valley_arcs:
        return "无"
    by_col = {}
    for c, r_up, sign in valley_arcs:
        by_col.setdefault(c, []).append((r_up, sign))
    parts = []
    for c in sorted(by_col.keys()):
        segs = []
        for r_up, sign in sorted(by_col[c], key=lambda t: t[0]):
            rel = "前者小于后者" if sign == 1 else "前者大于后者"
            segs.append(f"r{r_up}与r{r_up+1}{rel}")
        parts.append(f"第{c}列的相邻关系为" + "，".join(segs))
    return "；".join(parts)

def format_knight_text(pairs, signs, thresholds):
    """
    生成骑士跳不等式中文描述：
    r1c1与r2c2 前者大于后者至少t 或 后者大于前者至少t
    """
    if not pairs:
        return "无"
    items = []
    for i, ((a, b)) in enumerate(pairs):
        r1, c1 = a
        r2, c2 = b
        t = thresholds[i]
        if signs[i] == 1:
            items.append(f"r{r1}c{c1}与r{r2}c{c2}的大小关系为前者大于后者至少{t}")
        else:
            items.append(f"r{r1}c{c1}与r{r2}c{c2}的大小关系为后者大于前者至少{t}")
    return "；".join(items)

def format_block_text(block_pos, block_diff):
    """
    生成2×2对角差常量的中文描述：
    以r,c为左上角的2×2区域，左上与右下之和减去右上与左下之和等于d
    """
    if not block_pos:
        return "无"
    items = []
    for i, (r, c) in enumerate(block_pos):
        d = block_diff[i]
        items.append(f"以r{r}c{c}为左上角的2×2区域，左上加右下之和减去右上加左下之和等于{d}")
    return "；".join(items)

def format_weight_rows_text(weight_rows, weight_vectors, weight_constants):
    """
    生成加权行和中文描述：
    第r行的加权和等于S，权重从左到右依次为w1，w2，...，wn
    """
    if not weight_rows:
        return "无"
    items = []
    for i, r in enumerate(weight_rows):
        w = weight_vectors[i]
        s = weight_constants[i]
        wtxt = "，".join(str(x) for x in w)
        items.append(f"第{r}行的加权和等于{s}，权重从左到右依次为{wtxt}")
    return "；".join(items)

# 简单线索格式化（为空返回“无”）
def format_rowmax_text(row_max_pos):
    if not row_max_pos:
        return "无"
    return "，".join([f"第{r}行的最大数字在第{c}列" for r, c in row_max_pos])

def format_colmin_text(col_min_pos):
    if not col_min_pos:
        return "无"
    return "，".join([f"第{c}列的最小数字在第{r}行" for r, c in col_min_pos])

def format_sum_text(sum_pairs, sum_values):
    if not sum_pairs:
        return "无"
    items = []
    for i, (a, b) in enumerate(sum_pairs):
        items.append(f"r{a[0]}c{a[1]}与r{b[0]}c{b[1]}的和等于{sum_values[i]}")
    return "，".join(items)

def format_givens_text(givens_pos, sol):
    if not givens_pos:
        return "无"
    return "，".join([f"r{r}c{c}等于{sol[r-1][c-1]}" for (r, c) in givens_pos])

def format_ineq_text(ineq_pairs, ineq_signs):
    if not ineq_pairs:
        return "无"
    items = []
    for i, (a, b) in enumerate(ineq_pairs):
        rel = "大于" if ineq_signs[i] == 1 else "小于"
        items.append(f"r{a[0]}c{a[1]}{rel}r{b[0]}c{b[1]}")
    return "，".join(items)