# puzzle_23_6.py
import random
from collections import defaultdict
import string

def safe_min(a, b):
    try:
        return a if a <= b else b
    except Exception:
        return a

def safe_max(a, b):
    try:
        return a if a >= b else b
    except Exception:
        return a

def base_pairs_greedy(cell_ids, rows, cols, cell_regions):
    """
    在每个区域内用简单贪心（行优先，先水平后垂直）构造不重叠的基准多米诺对。
    返回按字典序规范化后的无向对列表 [(a,b), ...]，保证 a < b 且 a,b 同一区域且相邻。
    """
    def to_rc(cid):
        # 'r0c1' -> (0,1)
        s = cid
        i_part = s.split('c')[0][1:]
        j_part = s.split('c')[1]
        return int(i_part), int(j_part)

    id_at = {}
    for cid in cell_ids:
        rc = to_rc(cid)
        id_at[rc] = cid

    used = set()
    result = []

    def try_pair(i, j):
        if (i, j) not in id_at or id_at[(i, j)] in used:
            return False
        a = id_at[(i, j)]
        r = cell_regions.get(a, None)

        # 尝试右邻
        if (i, j + 1) in id_at:
            b = id_at[(i, j + 1)]
            if b not in used and cell_regions.get(b, None) == r:
                aa, bb = sorted([a, b])
                used.add(a)
                used.add(b)
                result.append((aa, bb))
                return True
        # 尝试下邻
        if (i + 1, j) in id_at:
            b = id_at[(i + 1, j)]
            if b not in used and cell_regions.get(b, None) == r:
                aa, bb = sorted([a, b])
                used.add(a)
                used.add(b)
                result.append((aa, bb))
                return True
        return False

    for i in range(rows):
        for j in range(cols):
            try_pair(i, j)

    result = sorted(result)
    return result

def choose_clue_pairs(base_pairs, k, cell_regions, region_labels):
    """
    线索选取：优先为每个存在相邻对的区域选取至少一个锚定线索，其余从剩余对中随机补足至 k 个。
    - base_pairs: 基准不重叠多米诺对（规范化元组，a<b）
    - k: 线索数量上限
    - cell_regions: cell_id -> 区域标签
    - region_labels: 区域标签列表（排序）
    返回：[(cell_a, cell_b), ...]
    """
    if not isinstance(base_pairs, list) or k <= 0:
        return []

    by_region = defaultdict(list)
    for a, b in base_pairs:
        ra = cell_regions.get(a, None)
        rb = cell_regions.get(b, None)
        if ra is not None and ra == rb:
            by_region[ra].append((a, b))

    anchors = []
    regions_with_pairs = [r for r in region_labels if by_region.get(r)]
    selected_regions = regions_with_pairs[:]
    random.shuffle(selected_regions)
    selected_regions = selected_regions[:min(k, len(selected_regions))]

    for r in selected_regions:
        pair = random.choice(by_region[r])
        anchors.append(pair)

    remaining = [p for p in base_pairs if p not in anchors]
    random.shuffle(remaining)
    need = max(0, k - len(anchors))
    clues = anchors + remaining[:need]
    return clues

def choose_forbidden_pairs(base_pairs, adj_pairs_canon, must_pairs, k):
    """
    从未在基准解中使用的候选相邻对里，挑选 k 个作为禁止覆盖线索，且与必须覆盖线索互斥。
    返回 [(a,b), ...] 规范化无向对（a<b）。
    """
    if k <= 0:
        return []
    must_set = set(tuple(sorted(p)) for p in must_pairs)
    base_set = set(tuple(sorted(p)) for p in base_pairs)
    pool = [p for p in adj_pairs_canon if (p not in base_set) and (p not in must_set)]
    random.shuffle(pool)
    return pool[:k]

def pairs_sorted(lst):
    """
    对由元组组成的列表进行字典序排序。
    """
    try:
        return sorted(lst)
    except Exception:
        return lst

def parse_pair_keys(keys):
    """
    将形如 'r0c0|r0c1' 的字符串键列表还原为规范化无向对元组列表 [(a,b), ...]，并确保 a < b。
    """
    res = []
    for k in keys:
        try:
            a, b = k.split('|')
            aa, bb = sorted([a, b])
            res.append((aa, bb))
        except Exception:
            continue
    return res

def format_pairs_naked(pairs):
    """
    将 [('r0c0','r0c1'), ('r1c2','r1c3')] 格式化为题面要求的字符串：
    [(r0c0,r0c1),(r1c2,r1c3)] 不包含引号与空格。
    """
    try:
        items = []
        for a, b in pairs:
            items.append(f'({a},{b})')
        return '[' + ','.join(items) + ']'
    except Exception:
        return str(pairs)

def _rotate_grid(grid):
    # 90度顺时针旋转
    r = len(grid)
    c = len(grid[0])
    return [[grid[r - 1 - i][j] for i in range(r)] for j in range(c)]

def _flip_h(grid):
    # 水平翻转
    return [list(reversed(row)) for row in grid]

def _flip_v(grid):
    # 垂直翻转
    return list(reversed(grid))

def _random_relabel(grid):
    # 将当前网格中的区域标签集合随机映射到随机字母
    labels = sorted({grid[i][j] for i in range(len(grid)) for j in range(len(grid[0]))})
    pool = list(string.ascii_uppercase)
    random.shuffle(pool)
    mapping = {}
    for idx, lab in enumerate(labels):
        mapping[lab] = pool[idx % len(pool)]
    return [[mapping[grid[i][j]] for j in range(len(grid[0]))] for i in range(len(grid))]

def _apply_random_transform(grid):
    # 随机选择若干次变换（旋转0/90/180/270 + 可选翻转）
    g = [row[:] for row in grid]
    k = random.choice([0, 1, 2, 3])
    for _ in range(k):
        g = _rotate_grid(g)
    if random.choice([True, False]):
        g = _flip_h(g)
    if random.choice([True, False]):
        g = _flip_v(g)
    return g

def pick_layout(rows, cols):
    """
    从预制模板库中按尺寸随机选取布局，然后随机旋转/翻转，并随机重标号区域字母。
    返回 rows x cols 的字母网格。
    """
    assert rows == cols, "only square grids are supported in this generator"
    N = rows

    templates = {}

    # 5x5 模板
    templates[5] = [
        [
            ['A','A','B','B','C'],
            ['A','D','D','B','C'],
            ['E','D','F','F','C'],
            ['E','G','G','H','H'],
            ['E','I','J','J','K']
        ],
        [
            ['A','A','B','B','B'],
            ['A','C','C','D','B'],
            ['E','C','F','D','G'],
            ['E','H','F','D','G'],
            ['E','H','I','I','G']
        ],
        [
            ['A','A','A','B','B'],
            ['C','D','A','B','E'],
            ['C','D','F','F','E'],
            ['C','G','G','H','E'],
            ['I','I','G','H','H']
        ],
        [
            ['A','A','B','B','C'],
            ['D','A','E','B','C'],
            ['D','E','E','F','C'],
            ['D','G','F','F','H'],
            ['I','G','G','H','H']
        ],
        [
            ['A','A','B','B','C'],
            ['D','A','E','B','C'],
            ['D','E','E','F','F'],
            ['D','G','H','H','F'],
            ['I','G','G','J','J']
        ]
    ]

    # 6x6 模板
    templates[6] = [
        [
            ['A','A','B','B','C','C'],
            ['A','D','D','B','C','E'],
            ['F','D','G','G','C','E'],
            ['F','H','H','I','I','E'],
            ['F','J','K','K','L','L'],
            ['M','J','J','K','N','N']
        ],
        [
            ['A','A','B','B','B','C'],
            ['A','D','D','E','B','C'],
            ['F','D','G','E','H','C'],
            ['F','I','G','E','H','J'],
            ['K','I','L','L','H','J'],
            ['K','I','M','N','N','J']
        ],
        [
            ['A','A','B','B','C','C'],
            ['D','A','E','B','F','C'],
            ['D','E','E','F','F','G'],
            ['H','I','I','F','J','G'],
            ['H','K','L','L','J','G'],
            ['M','K','K','N','J','J']
        ],
        [
            ['A','A','B','B','C','C'],
            ['D','A','E','B','F','C'],
            ['D','E','E','F','F','G'],
            ['H','I','I','F','J','G'],
            ['H','K','L','L','J','G'],
            ['H','K','M','N','J','J']
        ],
        [
            ['A','A','B','B','C','C'],
            ['D','E','B','F','F','C'],
            ['D','E','E','F','G','G'],
            ['H','I','I','J','K','G'],
            ['H','L','M','J','K','N'],
            ['O','L','M','P','P','N']
        ],
        [
            ['A','A','B','B','C','D'],
            ['E','A','F','B','C','D'],
            ['E','F','F','G','G','D'],
            ['H','H','I','I','G','J'],
            ['K','L','I','M','N','J'],
            ['K','L','M','M','N','J']
        ]
    ]

    # 7x7 模板
    templates[7] = [
        [
            ['A','A','B','B','C','C','D'],
            ['A','E','E','B','F','C','D'],
            ['G','E','H','H','F','I','D'],
            ['G','J','H','K','F','I','L'],
            ['M','J','J','K','N','I','L'],
            ['M','O','P','K','N','Q','L'],
            ['R','O','P','S','N','Q','T']
        ],
        [
            ['A','A','B','B','C','C','C'],
            ['D','A','E','B','F','F','C'],
            ['D','E','E','G','G','F','H'],
            ['I','J','G','K','L','L','H'],
            ['I','J','K','K','M','N','H'],
            ['O','P','P','Q','M','N','R'],
            ['O','S','T','Q','Q','N','R']
        ],
        [
            ['A','A','B','B','C','C','D'],
            ['E','A','F','B','G','C','D'],
            ['E','F','F','G','G','H','D'],
            ['I','J','K','K','H','H','L'],
            ['I','J','M','N','N','O','L'],
            ['P','P','M','Q','N','O','R'],
            ['S','T','T','Q','U','U','R']
        ],
        [
            ['A','A','A','B','B','C','C'],
            ['D','E','A','F','B','G','C'],
            ['D','E','F','F','G','G','H'],
            ['I','J','K','L','L','M','H'],
            ['I','J','K','N','O','M','P'],
            ['Q','Q','R','N','O','S','P'],
            ['T','U','R','R','V','S','S']
        ],
        [
            ['A','A','B','B','C','C','D'],
            ['E','A','F','B','G','C','D'],
            ['E','F','F','G','G','H','D'],
            ['I','J','K','K','H','H','L'],
            ['I','J','M','N','N','O','L'],
            ['P','P','M','Q','N','O','R'],
            ['S','T','T','Q','U','U','R']
        ]
    ]

    if N not in templates:
        base = random.choice(templates[6])
    else:
        base = random.choice(templates[N])

    g = _apply_random_transform(base)
    g = _random_relabel(g)
    assert len(g) == N and all(len(row) == N for row in g), "layout size mismatch"
    return g

def pick_rule_flags(domino_expected, region_labels):
    """
    随机选择一组规则开关，确保信息性规则充足：
    - 至少启用3条规则
    - 在 '总数/横纵精确/奇偶性/横纵差值' 类的信息性规则中至少启用1条
    返回字典：
    {
        'use_h_exact': bool,
        'use_v_exact': bool,
        'use_parity_h': bool,
        'use_parity_v': bool,
        'use_hv_diff': bool,
        'use_total_count': bool,
        'use_row_parity': bool,
        'use_col_parity': bool,
        'use_border_touch': bool
    }
    """
    flags = {
        'use_h_exact': random.choice([True, False]),
        'use_v_exact': random.choice([True, False]),
        'use_parity_h': random.choice([True, False]),
        'use_parity_v': random.choice([True, False]),
        'use_hv_diff': random.choice([True, False]),
        'use_total_count': random.choice([True, False]),
        'use_row_parity': random.choice([True, False]),
        'use_col_parity': random.choice([True, False]),
        'use_border_touch': random.choice([True, False]),
    }
    # 至少启用3条
    while sum(1 for v in flags.values() if v) < 3:
        keys = list(flags.keys())
        random.shuffle(keys)
        for k in keys:
            flags[k] = True
            if sum(1 for v in flags.values() if v) >= 3:
                break
    # 信息性规则至少一条
    info_keys = ['use_total_count', 'use_h_exact', 'use_v_exact', 'use_parity_h', 'use_parity_v', 'use_hv_diff']
    if not any(flags[k] for k in info_keys):
        flags[random.choice(info_keys)] = True
    return flags

def z3_mod2_eq(expr, parity):
    """
    生成 Z3 表达式：Mod(expr, 2) == parity，用于奇偶约束。
    expr: Z3 整数表达式（如 Sum([...])）
    parity: Python 整数 0 或 1
    """
    try:
        from z3 import Mod
        return Mod(expr, 2) == parity
    except Exception:
        # 回退：如果无法导入 Mod，则退化为恒真（避免 NameError），但生成器会通过唯一性断言过滤
        return True