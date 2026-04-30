# puzzle_13_6.py
# 扩展版自定义算子函数文件，供 YAML 中的 custom_operator 调用

from typing import List, Tuple, Set
import random

def build_neighbors_per_cell(n: int) -> List[List[Tuple[int, int]]]:
    """
    为每个单元格生成它的四邻居坐标列表，按行优先序打平为长度 n*n 的列表，
    第 i 个元素对应行 r=i//n, 列 c=i%n 的格子的邻居坐标列表。
    """
    neighbors = []
    for r in range(n):
        for c in range(n):
            nb = []
            if r - 1 >= 0:
                nb.append((r - 1, c))
            if r + 1 < n:
                nb.append((r + 1, c))
            if c - 1 >= 0:
                nb.append((r, c - 1))
            if c + 1 < n:
                nb.append((r, c + 1))
            neighbors.append(nb)
    return neighbors

def build_rows(n: int) -> List[int]:
    """生成行索引列表 0..n-1"""
    return list(range(n))

def build_cols(n: int) -> List[int]:
    """生成列索引列表 0..n-1"""
    return list(range(n))

def build_rows_str(n: int) -> List[str]:
    """生成行名列表 R0..R{n-1}（内部键名用）"""
    return ['R' + str(i) for i in range(n)]

def build_cols_str(n: int) -> List[str]:
    """生成列名列表 C0..C{n-1}（内部键名用）"""
    return ['C' + str(j) for j in range(n)]

def compute_givens_bounds(seq_len: int) -> Tuple[int, int]:
    """
    计算给定数字数量上下界：
    - 最少：max(6, seq_len // 3)
    - 最多：min(seq_len - 2, seq_len // 2)
    """
    min_g = max(6, seq_len // 3)
    max_g = min(seq_len - 2, seq_len // 2)
    if min_g > max_g:
        min_g = max_g
    return (min_g, max_g)

def compute_arrow_bounds(seq_len: int) -> Tuple[int, int]:
    """
    计算方向提示数量上下界：
    - 最少：max(4, seq_len // 6)
    - 最多：max(6, seq_len // 4)
    """
    min_a = max(4, seq_len // 6)
    max_a = max(6, seq_len // 4)
    if min_a > max_a:
        min_a = max_a
    return (min_a, max_a)

def pick_anchor_r(n: int) -> int:
    """随机选择起点行索引（0..n-1）"""
    return random.randint(0, n - 1)

def pick_anchor_c(n: int) -> int:
    """随机选择起点列索引（0..n-1）"""
    return random.randint(0, n - 1)

def pick_first_step(n: int, anchor_r: int, anchor_c: int) -> Tuple[int, int]:
    """
    选择起点(1)的后继(2)所在的预设邻格，用于第一阶段加速：
    方向优先级：右 -> 下 -> 左 -> 上，只选棋盘内的可行邻居。
    注意：当前版本不在最终题目中强制该约束，仅用于潜在加速时参考。
    """
    # 右
    if anchor_c + 1 < n:
        return (anchor_r, anchor_c + 1)
    # 下
    if anchor_r + 1 < n:
        return (anchor_r + 1, anchor_c)
    # 左
    if anchor_c - 1 >= 0:
        return (anchor_r, anchor_c - 1)
    # 上（一定可行）
    return (anchor_r - 1, anchor_c)

def build_dir_constraints(arrows: List[Tuple[int, int, str]], n: int) -> List[Tuple[int, int, int, int]]:
    """
    将正向箭头提示转化为约束边列表 (r, c, nr, nc)，
    表示如果格 (r,c) 放置数字 m 且 m<seq_len，则后继 m+1 必须到达 (nr,nc)。
    arrows 中方向为 'U','D','L','R'
    """
    res = []
    for r, c, d in arrows:
        if d == 'U':
            nr, nc = r - 1, c
        elif d == 'D':
            nr, nc = r + 1, c
        elif d == 'L':
            nr, nc = r, c - 1
        elif d == 'R':
            nr, nc = r, c + 1
        else:
            continue
        if 0 <= nr < n and 0 <= nc < n:
            res.append((r, c, nr, nc))
    return res

def build_dir_forbid_constraints(arrows_neg: List[Tuple[int, int, str]], n: int) -> List[Tuple[int, int, int, int]]:
    """
    将反向箭头提示转化为禁止边列表 (r, c, nr, nc)，
    表示如果格 (r,c) 放置数字 m 且 m<seq_len，则后继 m+1 不能到达 (nr,nc)。
    arrows_neg 中方向为 'u','d','l','r'
    """
    res = []
    for r, c, d in arrows_neg:
        if d == 'u':
            nr, nc = r - 1, c
        elif d == 'd':
            nr, nc = r + 1, c
        elif d == 'l':
            nr, nc = r, c - 1
        elif d == 'r':
            nr, nc = r, c + 1
        else:
            continue
        if 0 <= nr < n and 0 <= nc < n:
            res.append((r, c, nr, nc))
    return res

def _dir_from_delta(dr: int, dc: int, upper: bool) -> str:
    """根据位移获取方向字母"""
    if dr == -1 and dc == 0:
        return 'U' if upper else 'u'
    if dr == 1 and dc == 0:
        return 'D' if upper else 'd'
    if dr == 0 and dc == -1:
        return 'L' if upper else 'l'
    if dr == 0 and dc == 1:
        return 'R' if upper else 'r'
    return ''

def select_givens_and_clues(
    sol_mat: List[List[int]],
    givens_count: int,
    arrow_count: int
) -> Tuple[
    List[Tuple[int, int, int]],       # givens
    List[Tuple[int, int, str]],       # arrows_pos
    List[Tuple[int, int, str]],       # arrows_neg
    List[Tuple[int, int, str]],       # parity_marks: (r,c,'E'/'O')
    List[Tuple[str, int, int]],       # sum_clues: ('row', r, S) or ('col', c, S)
    List[List]                        # grid_init
]:
    """
    基于已求得的解矩阵 sol_mat 选择混合提示：
    - givens: 数字给定，始终包含 1 与 n*n
    - arrows_pos: 正向箭头 U/D/L/R
    - arrows_neg: 反向箭头 u/d/l/r
    - parity_marks: E/O 奇偶标记
    - sum_clues: 行或列求和提示
    - grid_init: 题面矩阵文字化底图（数字覆盖其他标记）
    """
    n = len(sol_mat)
    seq_len = n * n

    # 建立值到坐标的索引
    pos_of = [None] * (seq_len + 1)
    for r in range(n):
        for c in range(n):
            v = sol_mat[r][c]
            if 1 <= v <= seq_len:
                pos_of[v] = (r, c)

    # 选择给定数字（包含 1 与 seq_len）
    base_givens = {1, seq_len}
    others = [k for k in range(2, seq_len) if k not in base_givens]
    random.shuffle(others)
    extra = others[:max(0, givens_count - len(base_givens))]
    giv_vals = sorted(list(base_givens.union(set(extra))))
    givens: List[Tuple[int, int, int]] = []
    given_pos: Set[Tuple[int, int]] = set()
    for k in giv_vals:
        r, c = pos_of[k]
        givens.append((r, c, k))
        given_pos.add((r, c))

    # 拆分箭头数量为正向与反向
    pos_cnt = max(1, int(round(arrow_count * 0.6)))
    pos_cnt = min(pos_cnt, seq_len - 1)
    neg_cnt = max(0, arrow_count - pos_cnt)

    # 正向箭头：从 k 指向 k+1 的真实方向
    cand_arrows = list(range(1, seq_len))
    random.shuffle(cand_arrows)
    chosen_pos = cand_arrows[:pos_cnt]
    arrows_pos: List[Tuple[int, int, str]] = []
    used_cells_pos: Set[Tuple[int, int]] = set()
    for k in chosen_pos:
        r, c = pos_of[k]
        nr, nc = pos_of[k + 1]
        dr, dc = nr - r, nc - c
        d = _dir_from_delta(dr, dc, upper=True)
        if d == '':
            continue
        # 每格仅保留一个正向箭头
        if (r, c) in used_cells_pos:
            continue
        used_cells_pos.add((r, c))
        arrows_pos.append((r, c, d))

    # 反向箭头：对某些步 k，选一个非真实后继的邻居方向作为禁止方向
    arrows_neg: List[Tuple[int, int, str]] = []
    used_cells_neg: Set[Tuple[int, int]] = set()
    cand_neg = list(range(1, seq_len))
    random.shuffle(cand_neg)
    for k in cand_neg:
        if len(arrows_neg) >= neg_cnt:
            break
        r, c = pos_of[k]
        nr_true, nc_true = pos_of[k + 1]
        neighbors = []
        if r - 1 >= 0:
            neighbors.append((r - 1, c))
        if r + 1 < n:
            neighbors.append((r + 1, c))
        if c - 1 >= 0:
            neighbors.append((r, c - 1))
        if c + 1 < n:
            neighbors.append((r, c + 1))
        # 可禁止的邻居：非真实后继
        forbid_cands = [(rr, cc) for (rr, cc) in neighbors if not (rr == nr_true and cc == nc_true)]
        if not forbid_cands:
            continue
        # 每格最多一个反向箭头，且避免和正向箭头重复同格
        if (r, c) in used_cells_pos or (r, c) in used_cells_neg:
            continue
        fr, fc = random.choice(forbid_cands)
        dr, dc = fr - r, fc - c
        d = _dir_from_delta(dr, dc, upper=False)
        if d == '':
            continue
        used_cells_neg.add((r, c))
        arrows_neg.append((r, c, d))

    # 奇偶标记：从非给定格中随机选若干个
    non_given_cells = [(r, c) for r in range(n) for c in range(n) if (r, c) not in given_pos]
    random.shuffle(non_given_cells)
    pcount = min(n, len(non_given_cells))
    pick_p = non_given_cells[:pcount]
    parity_marks: List[Tuple[int, int, str]] = []
    used_cells_par: Set[Tuple[int, int]] = set()
    for r, c in pick_p:
        if (r, c) in used_cells_pos or (r, c) in used_cells_neg:
            # 若该格已有箭头标记，给奇偶让位
            continue
        v = sol_mat[r][c]
        parity = 'E' if (v % 2 == 0) else 'O'
        parity_marks.append((r, c, parity))
        used_cells_par.add((r, c))

    # 行列求和提示：随机选择 0..2 条
    sum_clues: List[Tuple[str, int, int]] = []
    choices = []
    # 预先构建候选并保存其目标值
    for r in range(n):
        row_sum = sum(sol_mat[r][c] for c in range(n))
        choices.append(('row', r, row_sum))
    for c in range(n):
        col_sum = sum(sol_mat[r][c] for r in range(n))
        choices.append(('col', c, col_sum))
    random.shuffle(choices)
    scnt = random.randint(0, min(2, len(choices)))
    seen_rows: Set[int] = set()
    seen_cols: Set[int] = set()
    for tag, idx, s in choices:
        if len(sum_clues) >= scnt:
            break
        if tag == 'row':
            if idx in seen_rows:
                continue
            seen_rows.add(idx)
            sum_clues.append((tag, idx, s))
        else:
            if idx in seen_cols:
                continue
            seen_cols.add(idx)
            sum_clues.append((tag, idx, s))

    # 生成题面矩阵（字符或数字）
    grid_init: List[List] = [['X' for _ in range(n)] for _ in range(n)]
    # 先放反向箭头（小写）
    for r, c, d in arrows_neg:
        grid_init[r][c] = d
    # 再放奇偶标记（若空则放）
    for r, c, p in parity_marks:
        if isinstance(grid_init[r][c], str) and grid_init[r][c] == 'X':
            grid_init[r][c] = p
    # 再放正向箭头（大写，覆盖以上）
    for r, c, d in arrows_pos:
        grid_init[r][c] = d
    # 最后放给定数字（覆盖一切）
    for r, c, v in givens:
        grid_init[r][c] = v

    return givens, arrows_pos, arrows_neg, parity_marks, sum_clues, grid_init

def make_grid_text(grid_init: List[List]) -> str:
    """
    将题面矩阵转成描述用字符串：每行逗号分隔，行与行之间用分号分隔。
    """
    rows = []
    for row in grid_init:
        rows.append(', '.join([str(cell) for cell in row]))
    return '; '.join(rows)

def build_sum_desc(sum_clues: List[Tuple[str, int, int]]) -> str:
    """
    根据行列和提示生成中文描述。若无提示返回 '无'。
    """
    if not sum_clues:
        return '无'
    parts = []
    for tag, idx, s in sum_clues:
        if tag == 'row':
            parts.append(f'第{idx}行的数字之和为{s}')
        else:
            parts.append(f'第{idx}列的数字之和为{s}')
    return '；'.join(parts)

def choose_query_cell(givens: List[Tuple[int, int, int]], arrows: List[Tuple[int, int, str]], n: int) -> Tuple[int, int]:
    """
    从非给定格中随机选取一个格子作为提问位置。优先避开给定数字的位置。
    若全部为给定（极端情况），则从全盘中随机选取一个位置。
    """
    given_pos: Set[Tuple[int, int]] = {(r, c) for (r, c, _) in givens}
    candidates = [(r, c) for r in range(n) for c in range(n) if (r, c) not in given_pos]
    if not candidates:
        candidates = [(r, c) for r in range(n) for c in range(n)]
    return random.choice(candidates)

# ========================= 扩展新增函数 =========================

def build_mod3_marks(
    sol_mat: List[List[int]],
    givens: List[Tuple[int, int, int]],
    arrows_pos: List[Tuple[int, int, str]],
    arrows_neg: List[Tuple[int, int, str]]
) -> List[Tuple[int, int, int]]:
    """
    选取若干非给定且非箭头优先的格子，记录其对3取模的余数，返回列表 (r,c,rem)。
    数量不多于 n//2，至少 1 个，保障信息密度但避免过度约束。
    """
    n = len(sol_mat)
    forbidden: Set[Tuple[int, int]] = {(r, c) for (r, c, _) in givens}
    forbidden.update({(r, c) for (r, c, _) in arrows_pos})
    forbidden.update({(r, c) for (r, c, _) in arrows_neg})
    candidates = [(r, c) for r in range(n) for c in range(n) if (r, c) not in forbidden]
    random.shuffle(candidates)
    k = max(1, min(len(candidates), n // 2))
    picks = candidates[:k]
    res: List[Tuple[int, int, int]] = []
    for r, c in picks:
        rem = sol_mat[r][c] % 3
        res.append((r, c, rem))
    return res

def build_mod3_desc(mod3_marks: List[Tuple[int, int, int]]) -> str:
    """
    模三余数文字描述，若无则返回 无
    """
    if not mod3_marks:
        return '无'
    parts = [f'第{r}行第{c}列对三取模的余数为{rem}' for (r, c, rem) in mod3_marks]
    return '；'.join(parts)

def build_nbr_sum_clues(
    sol_mat: List[List[int]],
    neighbors_per_cell: List[List[Tuple[int, int]]]
) -> List[Tuple[int, int, int]]:
    """
    选取至多 2 个格子，给出其四邻居数字之和，返回 (r,c,sum)。
    仅取邻居数不少于 2 的格子，避免信息过弱。
    """
    n = len(sol_mat)
    idxs = [(r, c) for r in range(n) for c in range(n) if len(neighbors_per_cell[r * n + c]) >= 2]
    random.shuffle(idxs)
    cnt = min(2, len(idxs))
    res: List[Tuple[int, int, int]] = []
    for r, c in idxs[:cnt]:
        s = 0
        for nr, nc in neighbors_per_cell[r * n + c]:
            s += sol_mat[nr][nc]
        res.append((r, c, s))
    return res

def build_nbr_sum_desc(nbr_sum_clues: List[Tuple[int, int, int]]) -> str:
    """
    邻居求和提示的中文描述，若无则返回 无
    """
    if not nbr_sum_clues:
        return '无'
    parts = [f'第{r}行第{c}列相邻格子的数字之和等于{s}' for (r, c, s) in nbr_sum_clues]
    return '；'.join(parts)

def build_delta_pairs(
    sol_mat: List[List[int]],
    n: int
) -> List[Tuple[int, int, int, int, int]]:
    """
    选取至多 2 对格子，给出其数字差的绝对值 d，偏好 d>=2 的对，返回 (r1,c1,r2,c2,d)。
    """
    cells = [(r, c) for r in range(n) for c in range(n)]
    pairs = []
    tries = 0
    random.shuffle(cells)
    while len(pairs) < 2 and tries < 200:
        r1, c1 = random.choice(cells)
        r2, c2 = random.choice(cells)
        tries += 1
        if r1 == r2 and c1 == c2:
            continue
        v1 = sol_mat[r1][c1]
        v2 = sol_mat[r2][c2]
        d = abs(v1 - v2)
        # 避免 d==1 的弱信息，优先取 2..n 范围
        if d < 2:
            continue
        pairs.append((r1, c1, r2, c2, d))
        # 去重
        cells.remove((r1, c1)) if (r1, c1) in cells else None
        cells.remove((r2, c2)) if (r2, c2) in cells else None
    return pairs

def build_delta_desc(delta_pairs: List[Tuple[int, int, int, int, int]]) -> str:
    """
    数差提示中文描述，若无则返回 无
    """
    if not delta_pairs:
        return '无'
    parts = [
        f'第{r1}行第{c1}列与第{r2}行第{c2}列的数字差的绝对值等于{d}'
        for (r1, c1, r2, c2, d) in delta_pairs
    ]
    return '；'.join(parts)