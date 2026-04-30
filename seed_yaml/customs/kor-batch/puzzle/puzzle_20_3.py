# puzzle_20_7.py
import random

def _neighbors8(r, c, n):
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            rr, cc = r + dr, c + dc
            if dr == 0 and dc == 0:
                continue
            if 0 <= rr < n and 0 <= cc < n:
                yield rr, cc

def _neighbors4(r, c, n):
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        rr, cc = r + dr, c + dc
        if 0 <= rr < n and 0 <= cc < n:
            yield rr, cc

def _place_tents(n, target):
    all_cells = [(r, c) for r in range(n) for c in range(n)]
    random.shuffle(all_cells)
    tents = set()
    tries = 0
    idx = 0
    while len(tents) < target and tries < n * n * 10:
        if idx >= len(all_cells):
            break
        r, c = all_cells[idx]
        idx += 1
        ok = True
        for rr, cc in _neighbors8(r, c, n):
            if (rr, cc) in tents:
                ok = False
                break
        if (r, c) in tents:
            ok = False
        if ok:
            tents.add((r, c))
        tries += 1
    if len(tents) < target:
        return None
    return tents

def _pair_trees(n, tents):
    trees = set()
    for r, c in random.sample(list(tents), len(tents)):
        candidates = []
        for rr, cc in _neighbors4(r, c, n):
            if (rr, cc) in trees:
                continue
            tent_neighbors = 0
            for tr, tc in _neighbors4(rr, cc, n):
                if (tr, tc) in tents:
                    tent_neighbors += 1
                    if tent_neighbors > 1:
                        break
            if tent_neighbors == 1:
                candidates.append((rr, cc))
        if not candidates:
            return None
        trees.add(random.choice(candidates))
    return trees

def _regions(n, pattern=None):
    if pattern is None:
        pattern = random.choice(['checker', 'vertical', 'horizontal'])
    reg = {}
    if pattern == 'checker':
        for r in range(n):
            for c in range(n):
                reg[(r, c)] = 'A' if ((r + c) % 2 == 0) else 'B'
    elif pattern == 'vertical':
        split = random.randint(1, n - 2)
        for r in range(n):
            for c in range(n):
                reg[(r, c)] = 'A' if c <= split else 'B'
    else:  # horizontal
        split = random.randint(1, n - 2)
        for r in range(n):
            for c in range(n):
                reg[(r, c)] = 'A' if r <= split else 'B'
    return reg

def _choose_cliffs(n, tents, trees):
    free = [(r, c) for r in range(n) for c in range(n) if (r, c) not in tents and (r, c) not in trees]
    random.shuffle(free)
    max_cliffs = max(0, min(len(free) // 6, n // 2))
    cliff_num = random.randint(0, max_cliffs)
    return set(free[:cliff_num])

def _compose_grid(n, tents, trees, cliffs, regions):
    grid = [['X' for _ in range(n)] for __ in range(n)]
    for r, c in trees:
        grid[r][c] = 'T'
    for r, c in cliffs:
        grid[r][c] = 'M'
    for r in range(n):
        for c in range(n):
            if grid[r][c] == 'X':
                grid[r][c] = regions[(r, c)]
    return grid

def _row_col_clues(n, tents):
    row = [0] * n
    col = [0] * n
    for r, c in tents:
        row[r] += 1
        col[c] += 1
    return row, col

def _region_counts(tents, regions):
    a = sum(1 for (r, c) in tents if regions[(r, c)] == 'A')
    b = sum(1 for (r, c) in tents if regions[(r, c)] == 'B')
    return a, b

def _border_cells(n):
    return [(r, c) for r in range(n) for c in range(n) if r == 0 or c == 0 or r == n - 1 or c == n - 1]

def _checker_cells(n, color):
    if color == 'black':
        return [(r, c) for r in range(n) for c in range(n) if (r + c) % 2 == 0]
    else:
        return [(r, c) for r in range(n) for c in range(n) if (r + c) % 2 == 1]

def _diag_cells(n, typ):
    if typ == 'main':
        return [(i, i) for i in range(n)]
    else:
        return [(i, n - 1 - i) for i in range(n)]

def _center_cells(n):
    if n % 2 == 1:
        mid = n // 2
        cells = []
        for r in range(mid - 1, mid + 2):
            for c in range(mid - 1, mid + 2):
                cells.append((r, c))
        return cells
    else:
        mid1 = n // 2 - 1
        mid2 = n // 2
        return [(r, c) for r in (mid1, mid2) for c in (mid1, mid2)]

def _allowed_cells_from_trees(n, trees, cliffs):
    allowed = []
    for r in range(n):
        for c in range(n):
            if (r, c) in cliffs or (r, c) in trees:
                continue
            cnt = 0
            for rr, cc in _neighbors4(r, c, n):
                if (rr, cc) in trees:
                    cnt += 1
                    if cnt > 1:
                        break
            if cnt == 1:
                allowed.append((r, c))
    return allowed

def _make_rule_texts(
    n, regions, tents,
    a_quota_rows, b_quota_cols,
    use_a_total, a_total,
    use_b_total, b_total,
    use_border_eq, border_eq,
    use_checker_total, checker_color, checker_total,
    use_diag_total, diag_type, diag_total,
    use_center_total, center_total,
    use_forbidden_extra, forbidden_cells
):
    texts = []
    # 索引提示将由YAML基础规则统一提供，这里不重复
    if a_quota_rows:
        style = random.choice([
            '在以下行中至少有一个帐篷位于区域A 行索引从0开始 行索引 {rows}',
            '这些行中区域A至少出现一次 行索引从0开始 行索引 {rows}',
            '下列行的某处必须出现区域A的帐篷 行索引从0开始 行索引 {rows}'
        ])
        texts.append(style.format(rows=a_quota_rows))
    if b_quota_cols:
        style = random.choice([
            '在以下列中至少有一个帐篷位于区域B 列索引从0开始 列索引 {cols}',
            '这些列中区域B至少出现一次 列索引从0开始 列索引 {cols}',
            '下列列的某处必须出现区域B的帐篷 列索引从0开始 列索引 {cols}'
        ])
        texts.append(style.format(cols=b_quota_cols))
    if use_a_total:
        style = random.choice([
            '区域A中的帐篷总数为 {val}',
            '所有位于区域A的帐篷数量恰好是 {val}',
            '区域A的帐篷数量等于 {val}'
        ])
        texts.append(style.format(val=a_total))
    if use_b_total:
        style = random.choice([
            '区域B中的帐篷总数为 {val}',
            '所有位于区域B的帐篷数量恰好是 {val}',
            '区域B的帐篷数量等于 {val}'
        ])
        texts.append(style.format(val=b_total))
    if use_border_eq:
        style = random.choice([
            '网格边框上的帐篷数量等于 {val}',
            '位于四周边框的帐篷总数为 {val}',
            '边框位置的帐篷数恰好是 {val}'
        ])
        texts.append(style.format(val=border_eq))
    if use_checker_total:
        color_text = '黑格' if checker_color == 'black' else '白格'
        # 明确棋盘定义与0基索引
        texts.append(f'采用棋盘着色 以左上角格0逗0为黑格 行列索引从0开始 行列之和为偶数为黑格 奇数为白格 选定的{color_text}上的帐篷数量等于 {checker_total}')
    if use_diag_total:
        diag_text = '主对角线' if diag_type == 'main' else '副对角线'
        # 使用几何描述替代n减一
        tail = '主对角线指从左上到右下 副对角线指从右上到左下'
        texts.append(f'{diag_text}上的帐篷数量等于 {diag_total} {tail}')
    if use_center_total:
        if n % 2 == 1:
            texts.append(f'中心区域取以网格中心为3乘3的窗口 该区域内的帐篷数量等于 {center_total}')
        else:
            texts.append(f'中心区域取四个中心格构成的2乘2窗口 该区域内的帐篷数量等于 {center_total}')
    if use_forbidden_extra and forbidden_cells:
        texts.append(f'以下坐标不允许放置帐篷 {forbidden_cells}')
    return texts

def gen_tents_instance(grid_size):
    """
    生成随机帐篷谜题实例，返回字典：
      - 'grid': 2D 列表，元素为 {'T','M','A','B'}
      - 'row_clues': list[int]
      - 'col_clues': list[int]
      - 可选约束控制项与参数见代码
    """
    n = int(grid_size)
    for _ in range(200):
        tent_target = random.randint(max(3, n - 1), min(n * n // 3, int(1.4 * n)))
        tents = _place_tents(n, tent_target)
        if tents is None:
            continue
        trees = _pair_trees(n, tents)
        if trees is None:
            continue
        regions = _regions(n)
        cliffs = _choose_cliffs(n, tents, trees)
        grid = _compose_grid(n, tents, trees, cliffs, regions)
        row_clues, col_clues = _row_col_clues(n, tents)
        a_total, b_total = _region_counts(tents, regions)

        rows_with_A = [r for r in range(n) if any(((r, c) in tents and regions[(r, c)] == 'A') for c in range(n))]
        cols_with_B = [c for c in range(n) if any(((r, c) in tents and regions[(r, c)] == 'B') for r in range(n))]
        a_quota_rows = []
        b_quota_cols = []
        if rows_with_A and random.random() < 0.85:
            k = random.randint(1, min(3, len(rows_with_A)))
            a_quota_rows = sorted(random.sample(rows_with_A, k))
        if cols_with_B and random.random() < 0.7:
            k2 = random.randint(1, min(2, len(cols_with_B)))
            b_quota_cols = sorted(random.sample(cols_with_B, k2))

        choice_region_total = random.choice(['A', 'B', 'none'])
        use_a_total = (choice_region_total == 'A')
        use_b_total = (choice_region_total == 'B')

        border_cells = _border_cells(n)
        border_tent_eq = sum(1 for (r, c) in border_cells if (r, c) in tents)
        use_border_eq = random.random() < 0.5

        # 附加可选约束
        use_checker_total = random.random() < 0.55
        if use_checker_total:
            checker_color = random.choice(['black', 'white'])
            checker_cells = _checker_cells(n, checker_color)
            checker_total = sum(1 for (r, c) in tents if (r, c) in checker_cells)
        else:
            checker_color = 'black'
            checker_cells = []
            checker_total = 0

        use_diag_total = random.random() < 0.5
        if use_diag_total:
            diag_type = random.choice(['main', 'anti'])
            diag_cells = _diag_cells(n, diag_type)
            diag_total = sum(1 for (r, c) in tents if (r, c) in diag_cells)
        else:
            diag_type = 'main'
            diag_cells = []
            diag_total = 0

        use_center_total = random.random() < 0.5
        if use_center_total:
            center_cells = _center_cells(n)
            center_total = sum(1 for (r, c) in tents if (r, c) in center_cells)
        else:
            center_cells = []
            center_total = 0

        allowed_cells = _allowed_cells_from_trees(n, trees, cliffs)
        candidates = [p for p in allowed_cells if p not in tents]
        use_forbidden_extra = (len(candidates) > 0) and (random.random() < 0.4)
        forbidden_extra_cells = []
        if use_forbidden_extra:
            kf = random.randint(1, min(2, len(candidates)))
            forbidden_extra_cells = sorted(random.sample(candidates, kf))

        rules_texts = _make_rule_texts(
            n, regions, tents,
            a_quota_rows, b_quota_cols,
            use_a_total, a_total,
            use_b_total, b_total,
            use_border_eq, border_tent_eq,
            use_checker_total, checker_color, checker_total,
            use_diag_total, diag_type, diag_total,
            use_center_total, center_total,
            use_forbidden_extra, forbidden_extra_cells
        )

        return {
            'grid': grid,
            'row_clues': row_clues,
            'col_clues': col_clues,
            'a_quota_rows': a_quota_rows,
            'b_quota_cols': b_quota_cols,
            'use_a_total': use_a_total,
            'a_total': a_total,
            'use_b_total': use_b_total,
            'b_total': b_total,
            'use_border_eq': use_border_eq,
            'border_tent_eq': border_tent_eq,
            'use_checker_total': use_checker_total,
            'checker_color': checker_color,
            'checker_cells': checker_cells,
            'checker_total': checker_total,
            'use_diag_total': use_diag_total,
            'diag_type': diag_type,
            'diag_cells': diag_cells,
            'diag_total': diag_total,
            'use_center_total': use_center_total,
            'center_cells': center_cells,
            'center_total': center_total,
            'use_forbidden_extra': use_forbidden_extra,
            'forbidden_extra_cells': forbidden_extra_cells,
            'rules_texts': rules_texts
        }

    # Fallback construction (rare)
    tents = set()
    for r in range(0, n, 2):
        for c in range(0, n, 2):
            tents.add((r, c))
    trees = set()
    for r, c in tents:
        placed = False
        for rr, cc in _neighbors4(r, c, n):
            tent_neighbors = sum(1 for (tr, tc) in _neighbors4(rr, cc, n) if (tr, tc) in tents)
            if tent_neighbors == 1 and (rr, cc) not in trees:
                trees.add((rr, cc))
                placed = True
                break
        if not placed:
            for rr, cc in _neighbors4(r, c, n):
                if (rr, cc) not in trees:
                    trees.add((rr, cc))
                    break
    regions = _regions(n)
    cliffs = _choose_cliffs(n, tents, trees)
    grid = _compose_grid(n, tents, trees, cliffs, regions)
    row_clues, col_clues = _row_col_clues(n, tents)
    a_total, b_total = _region_counts(tents, regions)
    rows_with_A = [r for r in range(n) if any(((r, c) in tents and regions[(r, c)] == 'A') for c in range(n))]
    a_quota_rows = rows_with_A[:1] if rows_with_A else []
    border_cells = _border_cells(n)
    border_tent_eq = sum(1 for (r, c) in border_cells if (r, c) in tents)
    use_border_eq = False

    use_checker_total = False
    checker_color = 'black'
    checker_cells = []
    checker_total = 0
    use_diag_total = False
    diag_type = 'main'
    diag_cells = []
    diag_total = 0
    use_center_total = False
    center_cells = []
    center_total = 0
    use_forbidden_extra = False
    forbidden_extra_cells = []

    rules_texts = _make_rule_texts(
        n, regions, tents,
        a_quota_rows, [],
        True, a_total,
        False, 0,
        use_border_eq, border_tent_eq,
        use_checker_total, checker_color, checker_total,
        use_diag_total, diag_type, diag_total,
        use_center_total, center_total,
        use_forbidden_extra, forbidden_extra_cells
    )
    return {
        'grid': grid,
        'row_clues': row_clues,
        'col_clues': col_clues,
        'a_quota_rows': a_quota_rows,
        'b_quota_cols': [],
        'use_a_total': True,
        'a_total': a_total,
        'use_b_total': False,
        'b_total': 0,
        'use_border_eq': use_border_eq,
        'border_tent_eq': border_tent_eq,
        'use_checker_total': use_checker_total,
        'checker_color': checker_color,
        'checker_cells': checker_cells,
        'checker_total': checker_total,
        'use_diag_total': use_diag_total,
        'diag_type': diag_type,
        'diag_cells': diag_cells,
        'diag_total': diag_total,
        'use_center_total': use_center_total,
        'center_cells': center_cells,
        'center_total': center_total,
        'use_forbidden_extra': use_forbidden_extra,
        'forbidden_extra_cells': forbidden_extra_cells,
        'rules_texts': rules_texts
    }