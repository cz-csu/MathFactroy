# puzzle_25_7.py
# 提供Skyscrapers四向视野、温度计路径、公开给定、天际线揭示、相邻不等式、
# 骑士步约束、局部峰值、夹心和提示等辅助函数（含先解后固化版本的温度计/给定生成）

from typing import List, Tuple
import random

def _visibility_from_line(line: List[int]) -> int:
    if not line:
        return 0
    count = 1
    max_h = line[0]
    for h in line[1:]:
        if h > max_h:
            count += 1
            max_h = h
    return count

def skyscraper_clues(grid: List[List[int]]) -> Tuple[List[int], List[int], List[int], List[int]]:
    """
    计算给定已知解grid的四向视野线索
    返回 (top, bottom, left, right)，每个为长度n的整数列表
    """
    n = len(grid)
    left = [_visibility_from_line(grid[i]) for i in range(n)]
    right = [_visibility_from_line(list(reversed(grid[i]))) for i in range(n)]
    top = []
    bottom = []
    for j in range(n):
        col = [grid[i][j] for i in range(n)]
        top.append(_visibility_from_line(col))
        bottom.append(_visibility_from_from_bottom(col))
    return (top, bottom, left, right)

def _visibility_from_from_bottom(col: List[int]) -> int:
    return _visibility_from_line(list(reversed(col)))

def _neighbors(n: int, r: int, c: int) -> List[Tuple[int, int]]:
    res = []
    if r > 0: res.append((r - 1, c))
    if r < n - 1: res.append((r + 1, c))
    if c > 0: res.append((r, c - 1))
    if c < n - 1: res.append((r, c + 1))
    random.shuffle(res)
    return res

def gen_thermo_paths(n: int, t_num: int, min_len: int) -> List[List[Tuple[int, int]]]:
    """
    随机生成温度计路径列表，每条路径是相邻格的坐标序列，长度>=min_len
    尽量避免路径之间大量重叠，保证相邻性与合法性
    （旧接口，仍保留，当前规范迁移到基于解生成的版本）
    """
    paths: List[List[Tuple[int, int]]] = []
    tries = 0
    max_tries = 200
    max_len = max(min_len, min(n, min_len + 2))
    seen_paths = set()
    while len(paths) < t_num and tries < max_tries:
        tries += 1
        sr = random.randrange(0, n)
        sc = random.randrange(0, n)
        path = [(sr, sc)]
        step_tries = 0
        while len(path) < max_len and step_tries < 100:
            step_tries += 1
            last = path[-1]
            nbrs = _neighbors(n, last[0], last[1])
            nbrs = [p for p in nbrs if p not in path]
            if not nbrs:
                break
            nxt = random.choice(nbrs)
            path.append(nxt)
        if len(path) >= min_len:
            tp = tuple(path)
            if tp not in seen_paths:
                paths.append(path)
                seen_paths.add(tp)
    while len(paths) < t_num:
        r = random.randrange(0, n)
        c = random.randrange(0, n)
        horiz = [(r, j) for j in range(c, min(n, c + min_len))]
        if len(horiz) >= min_len:
            paths.append(horiz)
        else:
            vert = [(i, c) for i in range(r, min(n, r + min_len))]
            paths.append(vert)
    return paths

def gen_thermo_edges(paths: List[List[Tuple[int, int]]]) -> List[Tuple[Tuple[int, int], Tuple[int, int]]]:
    """
    将路径转换成边对序列，(cell_k, cell_{k+1})
    """
    edges: List[Tuple[Tuple[int, int], Tuple[int, int]]] = []
    for p in paths:
        for k in range(len(p) - 1):
            edges.append((p[k], p[k + 1]))
    return edges

def _inc_neighbors(n: int, grid: List[List[int]], r: int, c: int, used_in_path: set) -> List[Tuple[int, int]]:
    """
    返回比当前格更大的相邻格，且不在当前path中
    """
    v = grid[r][c]
    nbrs = _neighbors(n, r, c)
    out = []
    for nr, nc in nbrs:
        if grid[nr][nc] > v and (nr, nc) not in used_in_path:
            out.append((nr, nc))
    random.shuffle(out)
    return out

def gen_thermo_paths_pg(n: int, grid: List[List[int]], t_num: int, min_len: int) -> List[List[Tuple[int, int]]]:
    """
    基于已知解grid生成与之相容（沿路径严格递增）的温度计路径
    使用随机有界DFS，保证每条路径长度>=min_len；若构造不足t_num条，则返回已找到的路径
    降级策略：若长时间未找到，逐步降低目标长度，确保至少返回1条路径（当t_num>=1）
    """
    paths: List[List[Tuple[int, int]]] = []
    seen = set()  # 判重
    max_global_tries = 6000
    tries = 0

    def try_one_path(target_len: int) -> List[Tuple[int, int]]:
        # 随机起点（优先非最大值格）
        non_max_cells = [(r, c) for r in range(n) for c in range(n) if grid[r][c] < n]
        starts = non_max_cells if non_max_cells else [(r, c) for r in range(n) for c in range(n)]
        random.shuffle(starts)
        for sr, sc in starts[:min(len(starts), 80)]:
            # 随机DFS寻找长度>=target_len的严格递增路径
            stack = [([(sr, sc)], {(sr, sc)})]
            step = 0
            step_cap = 400
            while stack and step < step_cap:
                step += 1
                path, used_in_path = stack.pop()
                r, c = path[-1]
                cand = _inc_neighbors(n, grid, r, c, used_in_path)
                if not cand:
                    if len(path) >= target_len:
                        return path
                    continue
                # 扩展多个分支
                for nxt in cand[:4]:
                    nr, nc = nxt
                    new_path = path + [(nr, nc)]
                    new_used = set(used_in_path)
                    new_used.add((nr, nc))
                    if len(new_path) >= target_len:
                        return new_path
                    stack.append((new_path, new_used))
        return []

    target_need = t_num
    target_len = max(2, min_len)
    while len(paths) < target_need and tries < max_global_tries:
        tries += 1
        p = try_one_path(target_len)
        if p and tuple(p) not in seen:
            paths.append(p)
            seen.add(tuple(p))
        if tries % 1500 == 0 and len(paths) == 0 and target_len > 2:
            # 降级长度，提高成功率
            target_len -= 1

    # 如果仍未找到且需要至少一条路径（t_num>=1），强制给出最短合法路径
    if t_num >= 1 and len(paths) == 0:
        # 暴力找长度为2的严格递增相邻格
        for r in range(n):
            for c in range(n):
                v = grid[r][c]
                for nr, nc in _neighbors(n, r, c):
                    if grid[nr][nc] > v:
                        paths.append([(r, c), (nr, nc)])
                        return paths
        # 极端情况下返回空（不影响一致性，但文本可能不理想；常规情况下不会发生）
        return paths

    return paths

def select_givens(n: int, givens_num: int, thermo_paths: List[List[Tuple[int, int]]], inc_is_row: bool, inc_index: int) -> List[Tuple[int, int]]:
    """
    旧版：基于温度计端点和单调线条的给定选择（保留以兼容旧模板）
    """
    candidates = [(r, c) for r in range(n) for c in range(n)]
    endpoints = set()
    for p in thermo_paths:
        if len(p) >= 1:
            endpoints.add(p[0])
            endpoints.add(p[-1])
    filtered = [xy for xy in candidates if xy not in endpoints] or candidates[:]
    res: List[Tuple[int, int]] = []
    rows_used = set()
    cols_used = set()
    random.shuffle(filtered)
    for (r, c) in filtered:
        if len(res) == 0 or (r not in rows_used and c not in cols_used):
            if len(res) < max(0, givens_num - 1):
                res.append((r, c))
                rows_used.add(r)
                cols_used.add(c)
            else:
                break
    while len(res) < givens_num:
        pick = random.choice(candidates)
        if all(((rr == inc_index) if inc_is_row else (cc == inc_index)) for rr, cc in res):
            if inc_is_row and pick[0] == inc_index:
                continue
            if (not inc_is_row) and pick[1] == inc_index:
                continue
        res.append(pick)
    out = []
    seen = set()
    for rc in res:
        if rc not in seen:
            seen.add(rc)
            out.append(rc)
        if len(out) >= givens_num:
            break
    return out

def select_givens_from_grid(n: int, givens_num: int, grid: List[List[int]]) -> List[Tuple[int, int]]:
    """
    基于已知解grid选择给定位置：
    - 尽量分散在不同行列
    - 对行/列的最大值位置与最小值1位置施加惩罚（避免显见线索）
    """
    cells = [(r, c) for r in range(n) for c in range(n)]
    penalties = set()
    # 行最大值与最小值位置
    for i in range(n):
        row = grid[i]
        mr = max(row)
        ml = min(row)
        for j in range(n):
            if row[j] == mr or row[j] == ml:
                penalties.add((i, j))
    # 列最大值与最小值位置
    for j in range(n):
        col = [grid[i][j] for i in range(n)]
        mc = max(col)
        mlc = min(col)
        for i in range(n):
            if col[i] == mc or col[i] == mlc:
                penalties.add((i, j))
    random.shuffle(cells)
    chosen: List[Tuple[int, int]] = []
    rows_used, cols_used = set(), set()
    for (r, c) in cells:
        if (r, c) in penalties:
            continue
        if r not in rows_used and c not in cols_used:
            chosen.append((r, c))
            rows_used.add(r)
            cols_used.add(c)
            if len(chosen) >= max(0, givens_num - 1):
                break
    ptr = 0
    while len(chosen) < givens_num and ptr < len(cells):
        rc = cells[ptr]
        ptr += 1
        if rc in chosen:
            continue
        chosen.append(rc)
    out = []
    seen = set()
    for rc in chosen:
        if rc not in seen:
            seen.add(rc)
            out.append(rc)
        if len(out) >= givens_num:
            break
    return out

def label_paths(paths: List[List[Tuple[int, int]]]) -> List[List[str]]:
    """
    将路径的坐标转换为 R{r+1}C{c+1} 字符串标签
    """
    return [[f"R{r+1}C{c+1}" for (r, c) in p] for p in paths]

def format_thermo_text(paths: List[List[Tuple[int, int]]]) -> str:
    """
    将温度计路径格式化为题面文本，形如 R1C1→R2C1；R3C2→R3C3
    """
    if not paths:
        return ""
    labels = label_paths(paths)
    return "；".join(["→".join(p) for p in labels])

def make_givens_pairs(sol_grid: List[List[int]], givens_pos: List[Tuple[int, int]]) -> List[Tuple[int, int, int]]:
    """
    将公开给定的位置和解值打包为 (r, c, v)
    """
    pairs: List[Tuple[int, int, int]] = []
    for (r, c) in givens_pos:
        pairs.append((r, c, sol_grid[r][c]))
    return pairs

def inc_line_text(inc_is_row: bool, inc_index: int, inc_asc: bool) -> str:
    """
    为题面生成人类可读的严格单调线条说明（当前未使用，保留）
    """
    if inc_is_row:
        return f"第{inc_index+1}行从左到右{'严格递增' if inc_asc else '严格递减'}"
    else:
        return f"第{inc_index+1}列从上到下{'严格递增' if inc_asc else '严格递减'}"

def select_reveal_masks(n: int,
                        top: List[int],
                        bottom: List[int],
                        left: List[int],
                        right: List[int]) -> Tuple[List[int], List[int], List[int], List[int]]:
    """
    选择四侧要公开的天际线提示位置，返回四个0/1掩码列表
    - 总公开数量在 [ceil(1.5n), 2n] 之间
    - 每侧至少公开 ceil(n/3) 个位置
    - 优先公开非极端值（不为1或n），避免显见线索
    """
    import math
    def pick_mask(vals: List[int], n: int, target: int) -> List[int]:
        idxs = list(range(n))
        non_ext = [i for i in idxs if vals[i] not in (1, n)]
        ext = [i for i in idxs if vals[i] in (1, n)]
        random.shuffle(non_ext)
        random.shuffle(ext)
        chosen = set(non_ext[:min(len(non_ext), target)])
        while len(chosen) < target:
            if not ext:
                break
            chosen.add(ext.pop())
        mask = [1 if i in chosen else 0 for i in range(n)]
        return mask

    min_side = math.ceil(n / 3)
    low = math.ceil(1.5 * n)
    high = 2 * n
    total_target = random.randint(low, min(high, 4 * n))
    per_side = [min_side, min_side, min_side, min_side]
    remain = max(0, total_target - sum(per_side))
    for _ in range(remain):
        per_side[random.randrange(0, 4)] += 1
    per_side = [min(cnt, n) for cnt in per_side]

    mask_top = pick_mask(top, n, per_side[0])
    mask_bottom = pick_mask(bottom, n, per_side[1])
    mask_left = pick_mask(left, n, per_side[2])
    mask_right = pick_mask(right, n, per_side[3])
    return mask_top, mask_bottom, mask_left, mask_right

def format_clues_text(mask_top: List[int], top: List[int],
                      mask_bottom: List[int], bottom: List[int],
                      mask_left: List[int], left: List[int],
                      mask_right: List[int], right: List[int]) -> str:
    """
    将部分天际线提示格式化为自然语言文本
    - 上下以列为序号，左右以行为序号
    """
    segs = []
    ids = [i for i, m in enumerate(mask_top) if m == 1]
    if ids:
        segs.append("上侧提示为" + "、".join([f"列{i+1}为{top[i]}" for i in sorted(ids)]))
    else:
        segs.append("上侧未公开提示")
    ids = [i for i, m in enumerate(mask_bottom) if m == 1]
    if ids:
        segs.append("下侧提示为" + "、".join([f"列{i+1}为{bottom[i]}" for i in sorted(ids)]))
    else:
        segs.append("下侧未公开提示")
    ids = [i for i, m in enumerate(mask_left) if m == 1]
    if ids:
        segs.append("左侧提示为" + "、".join([f"行{i+1}为{left[i]}" for i in sorted(ids)]))
    else:
        segs.append("左侧未公开提示")
    ids = [i for i, m in enumerate(mask_right) if m == 1]
    if ids:
        segs.append("右侧提示为" + "、".join([f"行{i+1}为{right[i]}" for i in sorted(ids)]))
    else:
        segs.append("右侧未公开提示")
    return "；".join(segs)

def _edge_set_from_thermo(thermo_edges: List[Tuple[Tuple[int, int], Tuple[int, int]]]):
    """
    将温度计边对转为无向边集合
    """
    s = set()
    for (a, b) in thermo_edges:
        if a <= b:
            s.add((a, b))
        else:
            s.add((b, a))
    return s

def choose_ineq_edges(sol_grid: List[List[int]],
                      thermo_edges: List[Tuple[Tuple[int, int], Tuple[int, int]]],
                      max_pairs: int) -> List[Tuple[int, int, int, int, int]]:
    """
    从解中选择若干相邻单元对，生成大小关系列表
    返回 [(r1, c1, r2, c2, sgn)]，sgn=1 表示 grid[r1][c1] < grid[r2][c2]，sgn=-1 表示 >
    尽量避免选择温度计边，提高信息多样性
    """
    n = len(sol_grid)
    all_edges = set()
    for r in range(n):
        for c in range(n):
            if c + 1 < n:
                a, b = (r, c), (r, c + 1)
                all_edges.add((min(a, b), max(a, b)))
            if r + 1 < n:
                a, b = (r, c), (r + 1, c)
                all_edges.add((min(a, b), max(a, b)))
    avoid = _edge_set_from_thermo(thermo_edges)
    cand = list(all_edges - avoid) or list(all_edges)
    random.shuffle(cand)
    chosen = cand[:max_pairs]
    out: List[Tuple[int, int, int, int, int]] = []
    for (a, b) in chosen:
        (r1, c1), (r2, c2) = a, b
        if random.random() < 0.5:
            r1, c1, r2, c2 = r2, c2, r1, c1
        v1 = sol_grid[r1][c1]
        v2 = sol_grid[r2][c2]
        sgn = 1 if v1 < v2 else -1
        out.append((r1, c1, r2, c2, sgn))
    return out

def ineq_pairs_text(pairs: List[Tuple[int, int, int, int, int]]) -> str:
    """
    将相邻不等式对格式化为自然语言
    例：R1C2小于R1C3；R2C1大于R3C1
    """
    if not pairs:
        return "无相邻不等式额外线索"
    segs = []
    for (r1, c1, r2, c2, sgn) in pairs:
        a = f"R{r1+1}C{c1+1}"
        b = f"R{r2+1}C{c2+1}"
        segs.append(f"{a}{'小于' if sgn == 1 else '大于'}{b}")
    return "；".join(segs)

def gen_knight_pairs(n: int) -> List[Tuple[int, int, int, int]]:
    """
    生成所有骑士步位置对 (r1,c1,r2,c2)，无向去重
    马步: 两格横一格纵或两格纵一格横
    """
    deltas = [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]
    pairs = set()
    for r in range(n):
        for c in range(n):
            for dr, dc in deltas:
                r2, c2 = r + dr, c + dc
                if 0 <= r2 < n and 0 <= c2 < n:
                    a = (r, c)
                    b = (r2, c2)
                    key = tuple(sorted([a, b]))
                    pairs.add(key)
    out: List[Tuple[int, int, int, int]] = []
    for (a, b) in pairs:
        (r1, c1), (r2, c2) = a, b
        out.append((r1, c1, r2, c2))
    out.sort()
    return out

def choose_local_max_cells(sol_grid: List[List[int]], peak_num: int) -> List[Tuple[int, int]]:
    """
    选择若干局部峰值单元（高度严格大于其上下左右邻居），返回坐标列表
    若可选数量不足则从行内最大值位置补充
    """
    n = len(sol_grid)
    peaks: List[Tuple[int, int]] = []
    for r in range(n):
        for c in range(n):
            v = sol_grid[r][c]
            ok = True
            if r > 0 and sol_grid[r-1][c] >= v: ok = False
            if r < n-1 and sol_grid[r+1][c] >= v: ok = False
            if c > 0 and sol_grid[r][c-1] >= v: ok = False
            if c < n-1 and sol_grid[r][c+1] >= v: ok = False
            if ok:
                peaks.append((r, c))
    random.shuffle(peaks)
    sel = peaks[:peak_num]
    while len(sel) < peak_num:
        r = random.randrange(0, n)
        row = sol_grid[r]
        maxv = max(row)
        cand = [(r, c) for c in range(n) if row[c] == maxv]
        random.shuffle(cand)
        for xy in cand:
            if xy not in sel:
                sel.append(xy)
                break
    return sel

def peak_neighbor_pairs(peak_cells: List[Tuple[int, int]], n: int) -> List[Tuple[int, int, int, int]]:
    """
    对每个峰值单元，返回与其上下左右邻居的有向比较对 (r,c,rn,cn)
    """
    out: List[Tuple[int, int, int, int]] = []
    for (r, c) in peak_cells:
        if r > 0: out.append((r, c, r-1, c))
        if r < n-1: out.append((r, c, r+1, c))
        if c > 0: out.append((r, c, r, c-1))
        if c < n-1: out.append((r, c, r, c+1))
    return out

def format_peak_text(peak_cells: List[Tuple[int, int]]) -> str:
    """
    题面描述峰值位置
    """
    if not peak_cells:
        return "无局部峰值额外线索"
    tags = [f"R{r+1}C{c+1}" for (r, c) in peak_cells]
    return "标注的单元为" + "、".join(tags) + "，这些单元是局部峰值"

def select_sandwich_masks(n: int, r_num: int, c_num: int) -> Tuple[List[int], List[int]]:
    """
    随机选择若干行与若干列发布夹心和提示，返回两个0/1掩码
    """
    row_idxs = list(range(n))
    col_idxs = list(range(n))
    random.shuffle(row_idxs)
    random.shuffle(col_idxs)
    rsel = set(row_idxs[:min(r_num, n)])
    csel = set(col_idxs[:min(c_num, n)])
    rmask = [1 if i in rsel else 0 for i in range(n)]
    cmask = [1 if j in csel else 0 for j in range(n)]
    return rmask, cmask

def compute_sandwich_sums(grid: List[List[int]], row_mask: List[int], col_mask: List[int]) -> Tuple[List[int], List[int]]:
    """
    计算夹心和：每行/列中数字1与n之间的所有数字之和
    仅在掩码=1的位置有效，其余位置填0作为占位
    """
    n = len(grid)
    row_sums = [0]*n
    col_sums = [0]*n
    for i in range(n):
        if row_mask[i] == 1:
            row = grid[i]
            p1 = row.index(1)
            pn = row.index(n)
            lo = min(p1, pn)+1
            hi = max(p1, pn)
            s = 0
            for j in range(lo, hi):
                s += row[j]
            row_sums[i] = s
    for j in range(n):
        if col_mask[j] == 1:
            col = [grid[i][j] for i in range(n)]
            p1 = col.index(1)
            pn = col.index(n)
            lo = min(p1, pn)+1
            hi = max(p1, pn)
            s = 0
            for i in range(lo, hi):
                s += col[i]
            col_sums[j] = s
    return row_sums, col_sums

def format_sandwich_text(row_mask: List[int], col_mask: List[int], row_sums: List[int], col_sums: List[int]) -> str:
    """
    格式化夹心和提示文本
    """
    segs = []
    rids = [i for i, m in enumerate(row_mask) if m == 1]
    if rids:
        segs.append("行的夹心和提示为" + "、".join([f"第{i+1}行为{row_sums[i]}" for i in sorted(rids)]))
    else:
        segs.append("未公布任何行的夹心和")
    cids = [j for j, m in enumerate(col_mask) if m == 1]
    if cids:
        segs.append("列的夹心和提示为" + "、".join([f"第{j+1}列为{col_sums[j]}" for j in sorted(cids)]))
    else:
        segs.append("未公布任何列的夹心和")
    return "；".join(segs)

def format_givens_text(giv_pairs: List[Tuple[int, int, int]]) -> str:
    """
    将给定三元组 (r,c,v) 格式化为题面可读文本
    """
    if not giv_pairs:
        return "未公布任何给定"
    parts = [f"R{r+1}C{c+1}为{v}" for (r, c, v) in giv_pairs]
    return "、".join(parts)