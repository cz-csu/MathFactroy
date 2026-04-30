# puzzle_11_0.py
import random
import time
from typing import List, Tuple, Dict, Set, Optional

# -----------------------
# 基礎工具函數
# -----------------------
def _min_sum_k(nums: List[int], k: int) -> int:
    if k <= 0:
        return 0
    a = sorted(nums)
    if k > len(a):
        return 10 ** 9
    return sum(a[:k])


def _max_sum_k(nums: List[int], k: int) -> int:
    if k <= 0:
        return 0
    a = sorted(nums, reverse=True)
    if k > len(a):
        return -10 ** 9
    return sum(a[:k])


def _build_grid_text(rows: int, cols: int, given_cells: List[Tuple[int, int, int]]) -> str:
    # 與題面答案格式保持一致：行之間用逗號分隔，逗號後不加空格
    grid = [["X" for _ in range(cols)] for __ in range(rows)]
    for r, c, v in given_cells:
        grid[r][c] = str(v)
    lines = [" ".join(row) for row in grid]
    return ",".join(lines)


def _numbers_text(numbers_set: List[int]) -> str:
    return " ".join(str(x) for x in numbers_set)


# -----------------------
# 附加規則生成與檢查
# -----------------------
def _generate_rules(sol_grid: List[List[int]]) -> Tuple[List[Dict], str]:
    """
    從最終解 sol_grid 生成隨機附加規則與中文文本
    僅加入具有效信息量的規則
    返回 (extra_rules, rule_texts)
    """
    R = len(sol_grid)
    C = len(sol_grid[0]) if R > 0 else 0

    rules: List[Dict] = []
    texts: List[str] = []

    # 生成器：返回 True 表示規則被加入；False 表示跳過（無效或無信息量）
    def add_row_even_count() -> bool:
        if R <= 0:
            return False
        r = random.randrange(R)
        cnt = sum(1 for x in sol_grid[r] if x % 2 == 0)
        rules.append({'type': 'row_even_count', 'row': r, 'count': cnt})
        texts.append(f"第{r + 1}行包含恰好{cnt}個偶數")
        return True

    def add_col_odd_count() -> bool:
        if C <= 0:
            return False
        c = random.randrange(C)
        cnt = sum(1 for r in range(R) if sol_grid[r][c] % 2 == 1)
        rules.append({'type': 'col_odd_count', 'col': c, 'count': cnt})
        texts.append(f"第{c + 1}列包含恰好{cnt}個奇數")
        return True

    def add_block_sum() -> bool:
        if R >= 2 and C >= 2:
            r = random.randrange(R - 1)
            c = random.randrange(C - 1)
            s = sol_grid[r][c] + sol_grid[r + 1][c] + sol_grid[r][c + 1] + sol_grid[r + 1][c + 1]
            rules.append({'type': 'block_sum', 'r': r, 'c': c, 'sum': s})
            texts.append(f"第{r + 1}行到第{r + 2}行第{c + 1}列到第{c + 2}列的四格之和為{s}")
            return True
        return False

    def add_diag_sum() -> bool:
        if R <= 0 or C <= 0:
            return False
        L = min(R, C)
        s = sum(sol_grid[i][i] for i in range(L))
        rules.append({'type': 'diag_sum', 'sum': s})
        texts.append(f"左上到右下的最長斜對角線之和為{s}")
        return True

    def add_row_pos_of_max() -> bool:
        if R <= 0 or C <= 0:
            return False
        r = random.randrange(R)
        row = sol_grid[r]
        mx = max(row)
        j = row.index(mx)
        rules.append({'type': 'row_pos_of_max', 'row': r, 'col': j})
        texts.append(f"第{r + 1}行的最大數位於第{j + 1}列")
        return True

    def add_col_pos_of_min() -> bool:
        if R <= 0 or C <= 0:
            return False
        c = random.randrange(C)
        col_vals = [sol_grid[r][c] for r in range(R)]
        mn = min(col_vals)
        i = col_vals.index(mn)
        rules.append({'type': 'col_pos_of_min', 'col': c, 'row': i})
        texts.append(f"第{c + 1}列的最小數位於第{i + 1}行")
        return True

    def add_row_adj_diff_at_least() -> bool:
        if R <= 0 or C <= 1:
            return False
        r = random.randrange(R)
        diffs = [abs(sol_grid[r][i + 1] - sol_grid[r][i]) for i in range(C - 1)]
        if not diffs:
            return False
        d = max(1, min(diffs))
        if d < 2:
            return False  # 避免信息量極低的規則
        rules.append({'type': 'row_adj_diff_at_least', 'row': r, 'd': d})
        texts.append(f"第{r + 1}行所有相鄰數字的差值均不小於{d}")
        return True

    def add_col_adj_diff_at_least() -> bool:
        if C <= 0 or R <= 1:
            return False
        c = random.randrange(C)
        diffs = [abs(sol_grid[i + 1][c] - sol_grid[i][c]) for i in range(R - 1)]
        if not diffs:
            return False
        d = max(1, min(diffs))
        if d < 2:
            return False
        rules.append({'type': 'col_adj_diff_at_least', 'col': c, 'd': d})
        texts.append(f"第{c + 1}列所有相鄰數字的差值均不小於{d}")
        return True

    def add_knight_diff_at_least() -> bool:
        # 全盤馬步相鄰差值，僅在最小差值至少為2時加入
        offsets = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
        pair_diffs = []
        seen = set()
        for r in range(R):
            for c in range(C):
                for dr, dc in offsets:
                    r2, c2 = r + dr, c + dc
                    if 0 <= r2 < R and 0 <= c2 < C:
                        a = (r, c)
                        b = (r2, c2)
                        key = tuple(sorted([a, b]))
                        if key in seen:
                            continue
                        seen.add(key)
                        pair_diffs.append(abs(sol_grid[r][c] - sol_grid[r2][c2]))
        if not pair_diffs:
            return False
        d = max(1, min(pair_diffs))
        if d < 2:
            return False
        rules.append({'type': 'knight_diff_at_least', 'd': d})
        texts.append(f"任意按馬步相鄰的兩格數字的差值均不小於{d}")
        return True

    def add_row_mod_count() -> bool:
        if R <= 0 or C <= 0:
            return False
        r = random.randrange(R)
        m = random.choice([3, 4])
        counts = {}
        for x in sol_grid[r]:
            counts[x % m] = counts.get(x % m, 0) + 1
        candidates = [rem for rem, cnt in counts.items() if cnt > 0]
        if not candidates:
            return False
        rem = random.choice(candidates)
        cnt = counts[rem]
        rules.append({'type': 'row_mod_count', 'row': r, 'mod': m, 'rem': rem, 'count': cnt})
        texts.append(f"第{r + 1}行中除以{m}餘{rem}的數字恰好有{cnt}個")
        return True

    def add_col_mod_count() -> bool:
        if R <= 0 or C <= 0:
            return False
        c = random.randrange(C)
        m = random.choice([3, 4])
        counts = {}
        for r in range(R):
            counts[sol_grid[r][c] % m] = counts.get(sol_grid[r][c] % m, 0) + 1
        candidates = [rem for rem, cnt in counts.items() if cnt > 0]
        if not candidates:
            return False
        rem = random.choice(candidates)
        cnt = counts[rem]
        rules.append({'type': 'col_mod_count', 'col': c, 'mod': m, 'rem': rem, 'count': cnt})
        texts.append(f"第{c + 1}列中除以{m}餘{rem}的數字恰好有{cnt}個")
        return True

    def add_antidiag_sum() -> bool:
        if R <= 0 or C <= 0:
            return False
        L = min(R, C)
        s = sum(sol_grid[i][C - 1 - i] for i in range(L))
        rules.append({'type': 'antidiag_sum', 'sum': s})
        texts.append(f"右上到左下的最長斜對角線之和為{s}")
        return True

    def add_border_sum() -> bool:
        pos = []
        for i in range(R):
            for j in range(C):
                if i == 0 or j == 0 or i == R - 1 or j == C - 1:
                    pos.append((i, j))
        if not pos:
            return False
        s = sum(sol_grid[i][j] for (i, j) in pos)
        rules.append({'type': 'border_sum', 'sum': s})
        texts.append(f"邊框所有格子的總和為{s}")
        return True

    def add_two_pair_equal_sum() -> bool:
        # 找兩對不相交格子 使得兩對之和相等
        cells = [(i, j) for i in range(R) for j in range(C)]
        pairs_by_sum: Dict[int, List[Tuple[Tuple[int, int], Tuple[int, int]]]] = {}
        for idx1 in range(len(cells)):
            for idx2 in range(idx1 + 1, len(cells)):
                (r1, c1) = cells[idx1]
                (r2, c2) = cells[idx2]
                s = sol_grid[r1][c1] + sol_grid[r2][c2]
                pairs_by_sum.setdefault(s, []).append(((r1, c1), (r2, c2)))
        sums = list(pairs_by_sum.keys())
        random.shuffle(sums)
        found = None
        for s in sums:
            ps = pairs_by_sum[s]
            random.shuffle(ps)
            for i in range(len(ps)):
                for j in range(i + 1, len(ps)):
                    a1, a2 = ps[i]
                    b1, b2 = ps[j]
                    used = {a1, a2, b1, b2}
                    if len(used) == 4:
                        found = (a1, a2, b1, b2)
                        break
                if found:
                    break
            if found:
                break
        if not found:
            return False
        (r1, c1), (r2, c2), (r3, c3), (r4, c4) = found
        rules.append({'type': 'two_pair_equal_sum', 'a': (r1, c1), 'b': (r2, c2), 'c': (r3, c3), 'd': (r4, c4)})
        texts.append(
            f"位於第{r1 + 1}行第{c1 + 1}列與第{r2 + 1}行第{c2 + 1}列的兩數之和等於第{r3 + 1}行第{c3 + 1}列與第{r4 + 1}行第{c4 + 1}列的兩數之和"
        )
        return True

    gens = [
        add_row_even_count, add_col_odd_count, add_block_sum, add_diag_sum,
        add_row_pos_of_max, add_col_pos_of_min, add_row_adj_diff_at_least,
        add_col_adj_diff_at_least, add_knight_diff_at_least, add_row_mod_count,
        add_col_mod_count, add_antidiag_sum, add_border_sum, add_two_pair_equal_sum
    ]

    # 控制規則數量與類型多樣性，且保證規則有效且有信息量
    num_rules = random.randint(3, 5)
    random.shuffle(gens)
    picked = []
    count_type = 0
    i = 0
    max_iters = len(gens) * 3
    while len(picked) < num_rules and i < max_iters:
        g = gens[i % len(gens)]
        i += 1
        if g in (add_row_mod_count, add_col_mod_count):
            if count_type >= 1:
                continue
        added = g()
        if added:
            picked.append(g)
            if g in (add_row_mod_count, add_col_mod_count):
                count_type += 1

    # 若仍不足3條，使用穩定高信息量規則補足
    fallback = [add_diag_sum, add_antidiag_sum, add_row_pos_of_max, add_col_pos_of_min, add_block_sum, add_border_sum]
    for fb in fallback:
        if len(picked) >= 3:
            break
        if fb not in picked and fb():
            picked.append(fb)

    rule_texts = "；".join(texts)
    return rules, rule_texts


def _rules_check_partial(grid,
                         used: Set[int],
                         rows_left_cnt: List[int],
                         cols_left_cnt: List[int],
                         r: int,
                         c: int,
                         v: int,
                         rules: List[Dict],
                         all_nums: List[int]) -> bool:
    """
    在放置 (r, c) = v 之後進行局部規則檢查：
    - 行偶數/列奇數計數：不超目標且可達成目標
    - 行相鄰/列相鄰差至少 d：檢查左鄰或上鄰
    - 馬步差至少 d：檢查已填鄰居
    - 行/列模計數：不超目標且仍可達成目標
    其餘規則於最終檢查
    """
    R = len(grid)
    C = len(grid[0]) if R > 0 else 0

    def row_even_count_ok(rule):
        rr = rule['row']
        target = rule['count']
        filled = [x for x in grid[rr] if x is not None]
        cur = sum(1 for x in filled if x % 2 == 0)
        remaining = rows_left_cnt[rr]
        if cur > target:
            return False
        if cur + remaining < target:
            return False
        return True

    def col_odd_count_ok(rule):
        cc = rule['col']
        target = rule['count']
        filled = [grid[rr][cc] for rr in range(R) if grid[rr][cc] is not None]
        cur = sum(1 for x in filled if x % 2 == 1)
        remaining = cols_left_cnt[cc]
        if cur > target:
            return False
        if cur + remaining < target:
            return False
        return True

    def row_adj_diff_ok(rule):
        rr = rule['row']
        d = rule['d']
        if rr == r and c - 1 >= 0 and grid[r][c - 1] is not None:
            if abs(grid[r][c - 1] - v) < d:
                return False
        return True

    def col_adj_diff_ok(rule):
        cc = rule['col']
        d = rule['d']
        if cc == c and r - 1 >= 0 and grid[r - 1][c] is not None:
            if abs(grid[r - 1][c] - v) < d:
                return False
        return True

    def knight_diff_ok(rule):
        d = rule['d']
        offsets = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
        for dr, dc in offsets:
            r2, c2 = r + dr, c + dc
            if 0 <= r2 < R and 0 <= c2 < C and grid[r2][c2] is not None:
                if abs(grid[r2][c2] - v) < d:
                    return False
        return True

    def row_mod_count_ok(rule):
        rr = rule['row']
        m = rule['mod']
        rem = rule['rem']
        target = rule['count']
        filled_vals = [x for x in grid[rr] if x is not None]
        cur = sum(1 for x in filled_vals if x % m == rem)
        remaining_slots = rows_left_cnt[rr]
        remaining_nums = [x for x in all_nums if x not in used]
        avail = sum(1 for x in remaining_nums if x % m == rem)
        if cur > target:
            return False
        if cur + min(remaining_slots, avail) < target:
            return False
        return True

    def col_mod_count_ok(rule):
        cc = rule['col']
        m = rule['mod']
        rem = rule['rem']
        target = rule['count']
        filled_vals = [grid[rr][cc] for rr in range(R) if grid[rr][cc] is not None]
        cur = sum(1 for x in filled_vals if x % m == rem)
        remaining_slots = cols_left_cnt[cc]
        remaining_nums = [x for x in all_nums if x not in used]
        avail = sum(1 for x in remaining_nums if x % m == rem)
        if cur > target:
            return False
        if cur + min(remaining_slots, avail) < target:
            return False
        return True

    for rule in rules:
        t = rule['type']
        if t == 'row_even_count':
            if not row_even_count_ok(rule):
                return False
        elif t == 'col_odd_count':
            if not col_odd_count_ok(rule):
                return False
        elif t == 'row_adj_diff_at_least':
            if not row_adj_diff_ok(rule):
                return False
        elif t == 'col_adj_diff_at_least':
            if not col_adj_diff_ok(rule):
                return False
        elif t == 'knight_diff_at_least':
            if not knight_diff_ok(rule):
                return False
        elif t == 'row_mod_count':
            if not row_mod_count_ok(rule):
                return False
        elif t == 'col_mod_count':
            if not col_mod_count_ok(rule):
                return False
        # 其他類型在完整行/列/區塊等填滿後檢查
    return True


def _rules_check_final(grid, rules: List[Dict]) -> bool:
    """
    所有格子填滿後的完整規則檢查。
    """
    R = len(grid)
    C = len(grid[0]) if R > 0 else 0

    def row_even_count(rule):
        rr = rule['row']
        target = rule['count']
        cur = sum(1 for x in grid[rr] if x % 2 == 0)
        return cur == target

    def col_odd_count(rule):
        cc = rule['col']
        target = rule['count']
        cur = sum(1 for r in range(R) if grid[r][cc] % 2 == 1)
        return cur == target

    def block_sum(rule):
        rr, cc, s = rule['r'], rule['c'], rule['sum']
        vals = [grid[rr][cc], grid[rr + 1][cc], grid[rr][cc + 1], grid[rr + 1][cc + 1]]
        return sum(vals) == s

    def diag_sum(rule):
        L = min(R, C)
        s = rule['sum']
        return sum(grid[i][i] for i in range(L)) == s

    def antidiag_sum(rule):
        L = min(R, C)
        s = rule['sum']
        return sum(grid[i][C - 1 - i] for i in range(L)) == s

    def row_pos_of_max(rule):
        rr = rule['row']
        jj = rule['col']
        row = grid[rr]
        mx = max(row)
        return row[jj] == mx

    def col_pos_of_min(rule):
        cc = rule['col']
        ii = rule['row']
        col_vals = [grid[r][cc] for r in range(R)]
        mn = min(col_vals)
        return col_vals[ii] == mn

    def row_adj_diff_at_least(rule):
        rr = rule['row']
        d = rule['d']
        for i in range(C - 1):
            if abs(grid[rr][i + 1] - grid[rr][i]) < d:
                return False
        return True

    def col_adj_diff_at_least(rule):
        cc = rule['col']
        d = rule['d']
        for i in range(R - 1):
            if abs(grid[i + 1][cc] - grid[i][cc]) < d:
                return False
        return True

    def knight_diff_at_least(rule):
        d = rule['d']
        offsets = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
        for r in range(R):
            for c in range(C):
                for dr, dc in offsets:
                    r2, c2 = r + dr, c + dc
                    if 0 <= r2 < R and 0 <= c2 < C:
                        if abs(grid[r2][c2] - grid[r][c]) < d:
                            return False
        return True

    def row_mod_count(rule):
        rr = rule['row']
        m = rule['mod']
        rem = rule['rem']
        target = rule['count']
        cur = sum(1 for x in grid[rr] if x % m == rem)
        return cur == target

    def col_mod_count(rule):
        cc = rule['col']
        m = rule['mod']
        rem = rule['rem']
        target = rule['count']
        cur = sum(1 for r in range(R) if grid[r][cc] % m == rem)
        return cur == target

    def border_sum(rule):
        s = rule['sum']
        pos = []
        for i in range(R):
            for j in range(C):
                if i == 0 or j == 0 or i == R - 1 or j == C - 1:
                    pos.append((i, j))
        return sum(grid[i][j] for (i, j) in pos) == s

    def two_pair_equal_sum(rule):
        r1, c1 = rule['a']
        r2, c2 = rule['b']
        r3, c3 = rule['c']
        r4, c4 = rule['d']
        return grid[r1][c1] + grid[r2][c2] == grid[r3][c3] + grid[r4][c4]

    for rule in rules:
        t = rule['type']
        if t == 'row_even_count':
            if not row_even_count(rule):
                return False
        elif t == 'col_odd_count':
            if not col_odd_count(rule):
                return False
        elif t == 'block_sum':
            if not block_sum(rule):
                return False
        elif t == 'diag_sum':
            if not diag_sum(rule):
                return False
        elif t == 'antidiag_sum':
            if not antidiag_sum(rule):
                return False
        elif t == 'row_pos_of_max':
            if not row_pos_of_max(rule):
                return False
        elif t == 'col_pos_of_min':
            if not col_pos_of_min(rule):
                return False
        elif t == 'row_adj_diff_at_least':
            if not row_adj_diff_at_least(rule):
                return False
        elif t == 'col_adj_diff_at_least':
            if not col_adj_diff_at_least(rule):
                return False
        elif t == 'knight_diff_at_least':
            if not knight_diff_at_least(rule):
                return False
        elif t == 'row_mod_count':
            if not row_mod_count(rule):
                return False
        elif t == 'col_mod_count':
            if not col_mod_count(rule):
                return False
        elif t == 'border_sum':
            if not border_sum(rule):
                return False
        elif t == 'two_pair_equal_sum':
            if not two_pair_equal_sum(rule):
                return False
    return True


# -----------------------
# 核心求解器（唯一性與時間控制）
# -----------------------
def _solve_with_set(rows: int,
                    cols: int,
                    row_sums: List[int],
                    col_sums: List[int],
                    given_cells: List[Tuple[int, int, int]],
                    numbers_set: List[int],
                    extra_rules: List[Dict],
                    need_count: bool = True,
                    stop_at_two: bool = True,
                    deadline: Optional[float] = None) -> Tuple[int, List[List[int]]]:
    """
    帶附加規則的求解：
    - 每個數只用一次
    - 行和、列和匹配
    - 給定格子匹配
    - 附加規則可為計數、位置、區塊和、對角線和、相鄰差、馬步差、模計數、邊框和、兩對和相等
    返回 (解數量（最多 2）, 任意一個解的網格)
    """
    R, C = rows, cols
    grid = [[None for _ in range(C)] for __ in range(R)]
    rows_left_sum = row_sums[:]
    cols_left_sum = col_sums[:]
    rows_left_cnt = [C for _ in range(R)]
    cols_left_cnt = [R for _ in range(C)]
    used: Set[int] = set()

    # 放置 givens
    for (gr, gc, gv) in given_cells:
        if not (0 <= gr < R and 0 <= gc < C):
            return (0, [])
        if gv in used:
            return (0, [])
        if gv not in numbers_set:
            return (0, [])
        grid[gr][gc] = gv
        used.add(gv)
        rows_left_sum[gr] -= gv
        cols_left_sum[gc] -= gv
        rows_left_cnt[gr] -= 1
        cols_left_cnt[gc] -= 1
        if rows_left_sum[gr] < 0 or cols_left_sum[gc] < 0:
            return (0, [])
        if not _rules_check_partial(grid, used, rows_left_cnt, cols_left_cnt, gr, gc, gv, extra_rules, numbers_set):
            return (0, [])

    all_cells = [(r, c) for r in range(R) for c in range(C)]
    unfilled = [(r, c) for (r, c) in all_cells if grid[r][c] is None]
    nums = numbers_set[:]
    best_solution: List[List[int]] = []
    sol_count = 0

    def choose_cell_and_candidates():
        if deadline is not None and time.time() > deadline:
            raise TimeoutError("Solving exceeded time limit")
        best = None
        best_cands: Optional[List[int]] = None
        for (rr, cc) in unfilled:
            candidates = []
            remaining_nums = [x for x in nums if x not in used]
            for vv in remaining_nums:
                rsum_new = rows_left_sum[rr] - vv
                csum_new = cols_left_sum[cc] - vv
                rcnt_new = rows_left_cnt[rr] - 1
                ccnt_new = cols_left_cnt[cc] - 1
                if rcnt_new < 0 or ccnt_new < 0:
                    continue

                rest_nums = [x for x in remaining_nums if x != vv]
                if not (_min_sum_k(rest_nums, rcnt_new) <= rsum_new <= _max_sum_k(rest_nums, rcnt_new)):
                    continue
                if not (_min_sum_k(rest_nums, ccnt_new) <= csum_new <= _max_sum_k(rest_nums, ccnt_new)):
                    continue

                grid[rr][cc] = vv
                rows_left_sum[rr] = rsum_new
                cols_left_sum[cc] = csum_new
                rows_left_cnt[rr] = rcnt_new
                cols_left_cnt[cc] = ccnt_new
                ok = _rules_check_partial(grid, used | {vv}, rows_left_cnt, cols_left_cnt, rr, cc, vv, extra_rules, nums)
                grid[rr][cc] = None
                rows_left_sum[rr] += vv
                cols_left_sum[cc] += vv
                rows_left_cnt[rr] += 1
                cols_left_cnt[cc] += 1
                if ok:
                    candidates.append(vv)

            if best is None or len(candidates) < len(best_cands):  # type: ignore[arg-type]
                best = (rr, cc)
                best_cands = candidates
                if len(best_cands) <= 1:  # type: ignore[operator]
                    break
        return best, best_cands if best_cands is not None else []

    def dfs():
        nonlocal sol_count, best_solution
        if deadline is not None and time.time() > deadline:
            raise TimeoutError("Solving exceeded time limit")
        if sol_count >= 2 and stop_at_two:
            return
        if not unfilled:
            if not (all(x == 0 for x in rows_left_sum) and all(x == 0 for x in cols_left_sum)):
                return
            if not _rules_check_final(grid, extra_rules):
                return
            sol_count += 1
            if not best_solution:
                best_solution = [[grid[r][c] for c in range(C)] for r in range(R)]
            return

        chosen, candidates = choose_cell_and_candidates()
        if chosen is None or not candidates:
            return
        (rr, cc) = chosen
        random.shuffle(candidates)
        unfilled.remove((rr, cc))
        for vv in candidates:
            if deadline is not None and time.time() > deadline:
                raise TimeoutError("Solving exceeded time limit")
            grid[rr][cc] = vv
            used.add(vv)
            rows_left_sum[rr] -= vv
            cols_left_sum[cc] -= vv
            rows_left_cnt[rr] -= 1
            cols_left_cnt[cc] -= 1

            feasible = True
            remaining_nums = [x for x in nums if x not in used]
            for r2 in range(R):
                k = rows_left_cnt[r2]
                s = rows_left_sum[r2]
                if k < 0:
                    feasible = False
                    break
                mn = _min_sum_k(remaining_nums, k)
                mx = _max_sum_k(remaining_nums, k)
                if not (mn <= s <= mx):
                    feasible = False
                    break
            if feasible:
                for c2 in range(C):
                    k = cols_left_cnt[c2]
                    s = cols_left_sum[c2]
                    if k < 0:
                        feasible = False
                        break
                    mn = _min_sum_k(remaining_nums, k)
                    mx = _max_sum_k(remaining_nums, k)
                    if not (mn <= s <= mx):
                        feasible = False
                        break

            if feasible:
                dfs()

            rows_left_sum[rr] += vv
            cols_left_sum[cc] += vv
            rows_left_cnt[rr] += 1
            cols_left_cnt[cc] += 1
            used.remove(vv)
            grid[rr][cc] = None
            if sol_count >= 2 and stop_at_two:
                break
        unfilled.append((rr, cc))

    dfs()
    return sol_count, best_solution


# -----------------------
# 逆向生成唯一解實例（時間限制）
# -----------------------
def gen_unique_grid_instance(rows: int,
                             cols: int,
                             min_val: int,
                             max_val: int,
                             givens_low: int,
                             givens_high: int,
                             max_attempts: int,
                             time_limit_sec: int) -> Dict:
    """
    逆向生成：
      1) 在 [min_val, max_val] 中抽取 rows*cols 個互不相同的數作為最終解網格
      2) 構造行和與列和
      3) 從最終解生成 3~5 條隨機附加規則（僅保留具有效信息量者）
      4) 逐步揭示給定格 驗證唯一解 直至唯一 或時間截止
    返回字典包含行列和 給定格 數集 當前網格文本 規則文本等
    """
    start_time = time.time()
    deadline = start_time + max(1, int(time_limit_sec))
    R, C = rows, cols
    total = R * C
    if max_val - min_val + 1 < total:
        raise ValueError("Value range too small for distinct numbers.")

    base_low = max(0, int(givens_low))
    base_high = max(base_low, int(givens_high))
    base_high = min(base_high, total - 1)
    base_low = min(base_low, base_high)

    attempts = 0
    while attempts < max_attempts:
        if time.time() > deadline:
            raise TimeoutError("Generation exceeded time limit")
        attempts += 1

        # 構造隨機解
        numbers = random.sample(range(min_val, max_val + 1), total)
        random.shuffle(numbers)
        sol_grid = [numbers[i * C:(i + 1) * C] for i in range(R)]
        row_sums = [sum(sol_grid[r]) for r in range(R)]
        col_sums = [sum(sol_grid[r][c] for r in range(R)) for c in range(C)]
        numbers_set = sorted(numbers)

        # 生成附加規則與文本（已過濾低信息規則）
        extra_rules, rule_texts = _generate_rules(sol_grid)

        # 逐步揭示 givens 以求唯一
        all_cells = [(r, c) for r in range(R) for c in range(C)]
        random.shuffle(all_cells)
        givens_idx = set()

        for base_givens in range(base_low, base_high + 1):
            if time.time() > deadline:
                raise TimeoutError("Generation exceeded time limit")
            while len(givens_idx) < base_givens and len(givens_idx) < len(all_cells):
                idx = all_cells[len(givens_idx)]
                givens_idx.add(idx)

            given_cells = [(r, c, sol_grid[r][c]) for (r, c) in sorted(givens_idx)]
            cnt, _ = _solve_with_set(R, C, row_sums, col_sums, given_cells, numbers_set, extra_rules,
                                     need_count=True, stop_at_two=True, deadline=deadline)
            if cnt == 1:
                grid_text = _build_grid_text(R, C, given_cells)
                return {
                    'row_sums': row_sums,
                    'col_sums': col_sums,
                    'given_cells': given_cells,
                    'numbers_set': numbers_set,
                    'grid_text': grid_text,
                    'numbers_text': _numbers_text(numbers_set),
                    'extra_rules': extra_rules,
                    'rule_texts': rule_texts
                }
            elif cnt == 0:
                continue
            else:
                continue

    raise RuntimeError("Failed to generate a unique-solution instance within the attempt limit.")


# -----------------------
# 對外求解函數：返回標準答案格式
# -----------------------
def solve_grid_fill(rows: int,
                    cols: int,
                    row_sums: List[int],
                    col_sums: List[int],
                    given_cells: List[Tuple[int, int, int]],
                    numbers_set: List[int],
                    extra_rules: List[Dict],
                    time_limit_sec: int = 120) -> str:
    """
    返回標準答案格式：
      '[[a b c d,e f g h,i j k l]]'
    求解時限由 time_limit_sec 控制，需與題面一致。
    """
    deadline = time.time() + max(1, int(time_limit_sec))
    cnt, grid = _solve_with_set(rows, cols, row_sums, col_sums, given_cells, numbers_set, extra_rules,
                                need_count=True, stop_at_two=True, deadline=deadline)
    if cnt != 1 or not grid:
        raise RuntimeError("Puzzle is not uniquely solvable under the given constraints.")
    rows_str = [" ".join(str(x) for x in row) for row in grid]
    return "[[" + ",".join(rows_str) + "]]"