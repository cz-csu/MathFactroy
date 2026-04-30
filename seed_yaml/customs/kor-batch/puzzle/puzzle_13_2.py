# filename: puzzle_13_7.py
import random

# ============================================================
# 对称与坐标工具
# ============================================================

def _transform_point(r, c, n, tid):
    """
    对 1-based 坐标 (r, c) 进行八种对称变换。
    tid:
      0: identity
      1: rotate 90: (r,c)->(c, n+1-r)
      2: rotate 180: (r,c)->(n+1-r, n+1-c)
      3: rotate 270: (r,c)->(n+1-c, r)
      4: flip horizontal: (r,c)->(r, n+1-c)
      5: flip vertical: (r,c)->(n+1-r, c)
      6: transpose main diag: (r,c)->(c, r)
      7: transpose anti diag: (r,c)->(n+1-c, n+1-r)
    """
    if tid == 0:
        return r, c
    elif tid == 1:
        return c, n + 1 - r
    elif tid == 2:
        return n + 1 - r, n + 1 - c
    elif tid == 3:
        return n + 1 - c, r
    elif tid == 4:
        return r, n + 1 - c
    elif tid == 5:
        return n + 1 - r, c
    elif tid == 6:
        return c, r
    elif tid == 7:
        return n + 1 - c, n + 1 - r
    else:
        raise ValueError("tid must be in 0..7")

def apply_transform_coords(coords, n, tid):
    """
    对坐标列表进行对称变换。
    coords: [(r,c), ...]  1-based
    返回同样结构的列表
    """
    return [_transform_point(r, c, n, tid) for (r, c) in (coords or [])]

def apply_transform_fixed_cells(fixed_cells, n, tid):
    """
    对已知数字三元组列表 (r,c,v) 进行对称变换，数值 v 不变。
    返回 [(r',c',v), ...]
    """
    res = []
    for (r, c, v) in (fixed_cells or []):
        r2, c2 = _transform_point(r, c, n, tid)
        res.append((r2, c2, v))
    return res

# ============================================================
# 路径模板与线索构造
# ============================================================

def generate_path(n, pattern_id):
    """
    生成一个覆盖 n*n 的哈密顿路径 (r,c,v) 列表，v 从 1..n*n。
    pattern_id:
      0: 行蛇形（每行左右交替，四邻）
      1: 列蛇形（每列上下交替，四邻）
      2: 螺旋（由外向内顺时针，四邻）
      3: 对角蛇形（沿斜对角分层遍历，相邻可能为对角，需八邻）
    """
    res = []
    v = 1
    if pattern_id == 0:
        # 行蛇形
        for r in range(1, n + 1):
            if r % 2 == 1:
                for c in range(1, n + 1):
                    res.append((r, c, v)); v += 1
            else:
                for c in range(n, 0, -1):
                    res.append((r, c, v)); v += 1
    elif pattern_id == 1:
        # 列蛇形
        for c in range(1, n + 1):
            if c % 2 == 1:
                for r in range(1, n + 1):
                    res.append((r, c, v)); v += 1
            else:
                for r in range(n, 0, -1):
                    res.append((r, c, v)); v += 1
    elif pattern_id == 2:
        # 螺旋（外圈到内圈，顺时针）
        top, left = 1, 1
        bottom, right = n, n
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                res.append((top, c, v)); v += 1
            top += 1
            for r in range(top, bottom + 1):
                res.append((r, right, v)); v += 1
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    res.append((bottom, c, v)); v += 1
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    res.append((r, left, v)); v += 1
                left += 1
    elif pattern_id == 3:
        # 对角蛇形：按斜对角线分层遍历，奇偶层方向交替（相邻可能为对角）
        layers = []
        for s in range(2, 2 * n + 1):  # r + c = s
            coords = []
            for r in range(1, n + 1):
                c = s - r
                if 1 <= c <= n:
                    coords.append((r, c))
            if s % 2 == 0:
                coords = coords[::-1]
            layers.extend(coords)
        for (r, c) in layers:
            res.append((r, c, v)); v += 1
    else:
        # 兜底：行蛇形
        for r in range(1, n + 1):
            if r % 2 == 1:
                for c in range(1, n + 1):
                    res.append((r, c, v)); v += 1
            else:
                for c in range(n, 0, -1):
                    res.append((r, c, v)); v += 1
    return res

def _would_create_run_of_three(chosen_vals, v):
    """
    如果加入v会形成(v-1, v, v+1)三连，则返回True。
    """
    return (v - 1 in chosen_vals) and (v + 1 in chosen_vals)

def choose_base_fixed_cells(path, fixed_target_count, include_vals):
    """
    从路径 (r,c,v) 列表中选取 fixed_target_count 个数字作为基础固定线索，
    强制包含 include_vals 中的值，剩余部分在一组分散的候选集中随机挑选。
    额外限制：禁止形成长度≥3的连续值簇，避免显见线索。
    返回 [(r,c,v), ...]
    """
    pos_by_val = {v: (r, c) for (r, c, v) in path}
    chosen = []
    seen_vals = set()

    # 强制包含
    for v in include_vals:
        if v in pos_by_val and v not in seen_vals:
            r, c = pos_by_val[v]
            chosen.append((r, c, v))
            seen_vals.add(v)

    # 候选：尽量覆盖早中晚及转折位置
    t = len(path)
    candidates = set()
    buckets = [
        list(range(1, min(6, t + 1))),
        list(range(max(1, t // 3 - 2), min(t, t // 3 + 3))),
        list(range(max(1, t // 2 - 2), min(t, t // 2 + 3))),
        list(range(max(1, 2 * t // 3 - 2), min(t, 2 * t // 3 + 3))),
        list(range(max(1, t - 6), t + 1))
    ]
    for bucket in buckets:
        random.shuffle(bucket)
        for idx in bucket[:3]:
            idx = max(1, min(idx, t))
            v = idx
            candidates.add(v)

    # 随机补充候选
    more = random.sample(range(1, t + 1), min(10, t))
    for v in more:
        candidates.add(v)

    candidates = [v for v in candidates if v not in seen_vals]
    random.shuffle(candidates)

    for v in candidates:
        if len(chosen) >= fixed_target_count:
            break
        if _would_create_run_of_three(seen_vals, v):
            continue
        r, c = pos_by_val[v]
        chosen.append((r, c, v))
        seen_vals.add(v)

    return chosen

def pick_parity_cells(base_path, base_fixed_cells, count, parity_tag):
    """
    从 base_path 选出不与固定数字矛盾的奇偶标注坐标:
      parity_tag = 'E' 选择偶数位
      parity_tag = 'O' 选择奇数位
    避免将 E 标注给固定为奇数的格，或 O 标注给固定为偶数的格。
    返回 [(r,c), ...] 长度为 count（如不足则取能满足的最大数）
    """
    fixed_map = {(r, c): v for (r, c, v) in (base_fixed_cells or [])}
    coords_even = []
    coords_odd = []
    for (r, c, v) in (base_path or []):
        if v % 2 == 0:
            coords_even.append((r, c))
        else:
            coords_odd.append((r, c))

    def ok_even(rc):
        if rc in fixed_map:
            return fixed_map[rc] % 2 == 0
        return True

    def ok_odd(rc):
        if rc in fixed_map:
            return fixed_map[rc] % 2 == 1
        return True

    if parity_tag == 'E':
        pool = [rc for rc in coords_even if ok_even(rc)]
    else:
        pool = [rc for rc in coords_odd if ok_odd(rc)]

    random.shuffle(pool)
    want = max(0, min(count, len(pool)))
    return pool[:want]

def pick_mod_cells(base_path, base_fixed_cells, count, m, r):
    """
    从 base_path 中选取满足 v % m == r 的坐标，且不与已有固定数字矛盾：
    若某格已固定为 v 且 v % m != r，则该格不可被标注为该模余条件。
    返回 [(r,c), ...] 最多 count 个，若不足返回最大可选。
    """
    fixed_map = {(rr, cc): vv for (rr, cc, vv) in (base_fixed_cells or [])}
    pool = []
    for (rr, cc, vv) in (base_path or []):
        if vv % m == r:
            if (rr, cc) in fixed_map:
                if fixed_map[(rr, cc)] % m != r:
                    continue
            pool.append((rr, cc))
    random.shuffle(pool)
    return pool[:min(count, len(pool))]

def pick_mod_cells_avoid(base_path, base_fixed_cells, avoid_coords, count, m, r):
    """
    与 pick_mod_cells 类似，但会避开 avoid_coords 集合（如E/O标注坐标、其他M标注坐标），
    以保证M标注与E/O及其它M不重叠且不与固定值矛盾。
    """
    avoid_set = set(avoid_coords or [])
    fixed_map = {(rr, cc): vv for (rr, cc, vv) in (base_fixed_cells or [])}
    pool = []
    for (rr, cc, vv) in (base_path or []):
        if (rr, cc) in avoid_set:
            continue
        if vv % m == r:
            if (rr, cc) in fixed_map and (fixed_map[(rr, cc)] % m != r):
                continue
            pool.append((rr, cc))
    random.shuffle(pool)
    return pool[:min(count, len(pool))]

# ============================================================
# 规范合规：在Python侧提供奇偶标注数量选择，避免YAML里使用min/max
# ============================================================

def choose_parity_count(total, min_floor):
    """
    在 [min_floor, total-1] 内选择一个接近 total//2 的数量，带少量抖动，避免 min/max 出现在 YAML。
    """
    # 合理边界
    if total <= 1:
        return 0
    base = total // 2 + random.randint(-2, 2)
    # 手动夹取范围
    if base < min_floor:
        base = min_floor
    if base > total - 1:
        base = total - 1
    if base < 0:
        base = 0
    return base

# ============================================================
# 行列和线索与锚定差线索
# ============================================================

def choose_sum_clues(sol_tuples, n, sum_row_count, sum_col_count):
    """
    从首次解 sol_tuples 中提取若干行与列的总和线索。
    返回 {'rows': [(r, row_sum), ...], 'cols': [(c, col_sum), ...]}。
    """
    # 构建值矩阵
    val = [[0] * (n + 1) for _ in range(n + 1)]
    for (r, c, v) in (sol_tuples or []):
        val[r][c] = v
    # 计算各行列和
    row_sums = [(r, sum(val[r][1:])) for r in range(1, n + 1)]
    col_sums = []
    for c in range(1, n + 1):
        s = 0
        for r in range(1, n + 1):
            s += val[r][c]
        col_sums.append((c, s))
    # 随机选取指定数量
    rows_idx = list(range(1, n + 1))
    cols_idx = list(range(1, n + 1))
    random.shuffle(rows_idx)
    random.shuffle(cols_idx)
    rows_pick = rows_idx[:max(1, min(sum_row_count, n))]
    cols_pick = cols_idx[:max(1, min(sum_col_count, n))]
    rdict = dict(row_sums)
    cdict = dict(col_sums)
    rows_out = [(r, rdict[r]) for r in rows_pick]
    cols_out = [(c, cdict[c]) for c in cols_pick]
    return {'rows': rows_out, 'cols': cols_out}

def sum_clues_text(row_sum_clues, col_sum_clues):
    """
    将行列和线索转为简明题面文本。
    例如：第2行数字之和等于65；第3列数字之和等于70
    """
    parts = []
    for (r, s) in (row_sum_clues or []):
        parts.append(f'第{r}行数字之和等于{s}')
    for (c, s) in (col_sum_clues or []):
        parts.append(f'第{c}列数字之和等于{s}')
    return '；'.join(parts)

def pick_anchor_pairs(sol_tuples, fixed_cells, n, anchor_pair_count):
    """
    选取若干锚定差线索对：
    返回 [((r1,c1),(r2,c2), d), ...] 其中 d = val(r1,c1) - val(r2,c2) 来自首次解。
    尽量避免已固定格重复使用，优先选择曼哈顿距离较大的格对，以提高信息量。
    额外限制：剔除 |d| ≤ 2 的格对，避免显见近邻提示。
    """
    fixed_set = {(r, c) for (r, c, _) in (fixed_cells or [])}
    val_by_pos = {}
    for (r, c, v) in (sol_tuples or []):
        val_by_pos[(r, c)] = v
    coords = [(r, c) for r in range(1, n + 1) for c in range(1, n + 1)]
    # 过滤部分固定格，优先选非固定，保留一定弹性
    pool = [rc for rc in coords if rc not in fixed_set]
    if len(pool) < 2:
        pool = coords[:]
    pairs = []
    tried = set()
    for _ in range(anchor_pair_count * 6):
        if len(pairs) >= anchor_pair_count:
            break
        rc1 = random.choice(pool)
        rc2 = random.choice(pool)
        if rc1 == rc2:
            continue
        key = tuple(sorted([rc1, rc2]))
        if key in tried:
            continue
        tried.add(key)
        (r1, c1) = rc1
        (r2, c2) = rc2
        dist = abs(r1 - r2) + abs(c1 - c2)
        if dist < 2:
            continue
        d = val_by_pos[rc1] - val_by_pos[rc2]
        if abs(d) <= 2:
            continue
        pairs.append((rc1, rc2, d))
        if len(pairs) >= anchor_pair_count:
            break
    # 若不足，补齐，但仍尽量避免 |d| ≤ 2
    guard = 0
    while len(pairs) < anchor_pair_count and guard < 200:
        guard += 1
        rc1 = random.choice(coords)
        rc2 = random.choice(coords)
        if rc1 == rc2:
            continue
        d = val_by_pos[rc1] - val_by_pos[rc2]
        if abs(d) <= 2:
            continue
        pairs.append((rc1, rc2, d))
    if len(pairs) < anchor_pair_count:
        # 不得已兜底（极端情况下），允许 |d| > 0 的任意差
        while len(pairs) < anchor_pair_count:
            rc1 = random.choice(coords)
            rc2 = random.choice(coords)
            if rc1 == rc2:
                continue
            d = val_by_pos[rc1] - val_by_pos[rc2]
            if d != 0:
                pairs.append((rc1, rc2, d))
    return pairs

def anchor_clues_text(anchor_pairs):
    """
    将锚定差线索对转为题面文本：
    例如：第1行第3列与第4行第5列的数字差等于-7
    """
    parts = []
    for ((r1, c1), (r2, c2), d) in (anchor_pairs or []):
        parts.append(f'第{r1}行第{c1}列与第{r2}行第{c2}列的数字差等于{d}')
    return '；'.join(parts)

# ============================================================
# 矩阵渲染与附加线索选择
# ============================================================

def render_matrix_desc_v2(n, fixed_cells, parity_E_cells, parity_O_cells,
                          modA_cells, modA_m, modA_r,
                          modB_cells, modB_m, modB_r):
    """
    根据 n、固定数字、奇偶标注、两组模余标注渲染矩阵简述：
    - 数字为预设数字
    - E 表示必须为偶数
    - O 表示必须为奇数
    - M{m}R{r} 表示必须满足除以 m 的余数为 r
    - X 为未知
    行之间使用换行符 \n 分隔，列用空格分隔
    """
    fixed_map = {(r, c): v for (r, c, v) in (fixed_cells or [])}
    E_set = set(parity_E_cells or [])
    O_set = set(parity_O_cells or [])
    A_set = set(modA_cells or [])
    B_set = set(modB_cells or [])
    lines = []
    for r in range(1, n + 1):
        row_tokens = []
        for c in range(1, n + 1):
            if (r, c) in fixed_map:
                row_tokens.append(str(fixed_map[(r, c)]))
            elif (r, c) in E_set:
                row_tokens.append('E')
            elif (r, c) in O_set:
                row_tokens.append('O')
            elif (r, c) in A_set:
                row_tokens.append(f'M{modA_m}R{modA_r}')
            elif (r, c) in B_set:
                row_tokens.append(f'M{modB_m}R{modB_r}')
            else:
                row_tokens.append('X')
        lines.append(' '.join(row_tokens))
    return '\n'.join(lines)

def choose_extra_fix_advanced(sol_tuples, fixed_cells, n, extra_fix_max, priority_vals, fallback_vals):
    """
    从第一次求解得到的完整解 sol_tuples ([(r,c,v), ...]) 中，选择少量关键数字作为附加固定线索：
    - 优先选择 priority_vals 集合中的值
    - 若不足再从 fallback_vals 中补足
    - 避免与已有固定值重复，最多选 extra_fix_max 个
    额外限制：避免与现有固定值形成长度≥3的连续值簇。
    返回 [(r,c,v), ...]
    """
    fixed_vals = set([v for (_, _, v) in (fixed_cells or [])])
    pos_by_val = {}
    for (r, c, v) in (sol_tuples or []):
        pos_by_val[v] = (r, c)

    chosen = []
    chosen_vals = set()
    priority_vals = [v for v in (priority_vals or []) if v in pos_by_val]
    fallback_vals = [v for v in (fallback_vals or []) if v in pos_by_val]

    def can_add(v):
        # 避免与 fixed_vals + chosen_vals 形成三连
        current = set(fixed_vals) | set(chosen_vals)
        return not _would_create_run_of_three(current, v)

    for v in priority_vals:
        if len(chosen) >= extra_fix_max:
            break
        if v not in fixed_vals and can_add(v):
            r, c = pos_by_val[v]
            chosen.append((r, c, v))
            chosen_vals.add(v)
    for v in fallback_vals:
        if len(chosen) >= extra_fix_max:
            break
        if v not in fixed_vals and can_add(v):
            r, c = pos_by_val[v]
            trip = (r, c, v)
            if trip not in chosen:
                chosen.append(trip)
                chosen_vals.add(v)
    return chosen

# ============================================================
# 新增：M标注规则描述去重与格式化
# ============================================================

def format_mod_rules(modA_cells, modA_m, modA_r, modB_cells, modB_m, modB_r):
    """
    根据两组M标注坐标与参数，输出去重后的M规则句子：
    - 若两组为空，返回空串
    - 若存在，返回 '；具体M标注规则：标注为M{m}R{r}表示该格数字除以{m}的余数为{r}；...'
    """
    pairs = set()
    if modA_cells:
        pairs.add((modA_m, modA_r))
    if modB_cells:
        pairs.add((modB_m, modB_r))
    if not pairs:
        return ''
    parts = []
    for (m, r) in sorted(list(pairs)):
        parts.append(f'标注为M{m}R{r}表示该格数字除以{m}的余数为{r}')
    return '；' + '具体M标注规则：' + '；'.join(parts)