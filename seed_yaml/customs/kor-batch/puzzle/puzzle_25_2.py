# puzzle_25_6.py
# 自定义操作符文件：用于从模型中提取网格数值、计算四侧线索、选择给定格，
# 以及新增的上升计数签名、行加权和、选择行列子集、格式化答案输出

from typing import List, Tuple, Optional, Dict
import random

def _to_int(z3_val):
    """将Z3值安全转换为Python int。"""
    try:
        return z3_val.as_long()
    except Exception:
        try:
            return int(str(z3_val))
        except Exception:
            return z3_val

def format_grid(sol, grid_s, rows, cols):
    """
    将解sol中的grid_s值格式化为字符串：
    - 行内元素用空格分隔
    - 行与行之间用逗号分隔
    - 最外层用双方括号包裹
    形如：[[1 2 3, 2 3 1, ...]]
    参数 rows, cols 应为字符串键列表（如 ['1','2',...], ['1','2',...]）
    """
    lines = []
    for r in rows:
        vals = []
        for c in cols:
            z3_expr = grid_s[(r, c)]
            v = sol.eval(z3_expr, model_completion=True)
            vals.append(str(_to_int(v)))
        lines.append(' '.join(vals))
    return '[[' + ', '.join(lines) + ']]'

def extract_grid(sol, grid_s, rows, cols):
    """
    从模型解中提取二维整型网格，返回list[list[int]]，按行排列。
    参数 rows, cols 应为字符串键列表。
    """
    grid = []
    for r in rows:
        row_vals = []
        for c in cols:
            z3_expr = grid_s[(r, c)]
            v = sol.eval(z3_expr, model_completion=True)
            row_vals.append(_to_int(v))
        grid.append(row_vals)
    return grid

def _visible_count_from_line(line: List[int]) -> int:
    """
    计算从一侧看一行/一列的可见塔数量：
    严格递增峰值计数（遇到比当前最高更高的值，计数+1并更新最高值）。
    """
    count = 0
    max_h = -10**9
    for h in line:
        if h > max_h:
            count += 1
            max_h = h
    return count

def compute_clues(grid: List[List[int]]) -> Dict[str, List[int]]:
    """
    给定完整网格grid（list of list），计算四侧线索：
    返回字典 {'top': [...], 'bottom': [...], 'left': [...], 'right': [...]}
    """
    n = len(grid)
    # left/right
    left = []
    right = []
    for r in range(n):
        row = grid[r]
        left.append(_visible_count_from_line(row))
        right.append(_visible_count_from_line(list(reversed(row))))
    # top/bottom
    top = []
    bottom = []
    for c in range(n):
        col = [grid[r][c] for r in range(n)]
        top.append(_visible_count_from_line(col))
        bottom.append(_visible_count_from_line(list(reversed(col))))
    return {'top': top, 'bottom': bottom, 'left': left, 'right': right}

def select_given_positions(
    grid: List[List[int]],
    count: int,
    avoid_first_row: bool = True,
    avoid_first_col: bool = False,
    prefer_extremes: bool = True,
    seed: Optional[int] = None
) -> List[Tuple[int, int]]:
    """
    基于已解网格选择若干给定格的位置（1-based坐标）。
    策略：
      - 可选地避开首行与首列的坐标
      - 优先选择值为1或N的极值格（若prefer_extremes为True）
      - 保证位置唯一，尽量避免在某一行或列给太多格子（简单贪心）
    """
    rng = random.Random(seed)
    n = len(grid)
    allowed = [(r + 1, c + 1)
               for r in range(n)
               for c in range(n)
               if not (avoid_first_row and r == 0)
               and not (avoid_first_col and c == 0)]
    # 候选分组
    N_val = n
    extremes = [(r + 1, c + 1)
                for r in range(n)
                for c in range(n)
                if (not (avoid_first_row and r == 0))
                and (not (avoid_first_col and c == 0))
                and (grid[r][c] == 1 or grid[r][c] == N_val)]
    non_extremes = [pos for pos in allowed if pos not in extremes]

    selected: List[Tuple[int, int]] = []
    # 行列计数，避免过多集中
    row_cnt = {r + 1: 0 for r in range(n)}
    col_cnt = {c + 1: 0 for c in range(n)}

    def try_pick(pool: List[Tuple[int, int]], need: int):
        # 随机顺序贪心挑选
        cand = list(pool)
        rng.shuffle(cand)
        picked = []
        for (r, c) in cand:
            if len(picked) >= need:
                break
            # 简单规则：尽量不超过一行或一列中两个给定
            if row_cnt[r] >= 2 or col_cnt[c] >= 2:
                continue
            picked.append((r, c))
            row_cnt[r] += 1
            col_cnt[c] += 1
        return picked

    if prefer_extremes:
        k = min(count, len(extremes))
        picked_ext = try_pick(extremes, k)
        selected.extend(picked_ext)

    if len(selected) < count:
        k2 = count - len(selected)
        picked_ne = try_pick(non_extremes, k2)
        selected.extend(picked_ne)

    # 如果仍不足，从全部允许中继续挑
    if len(selected) < count:
        remain = count - len(selected)
        rest = [p for p in allowed if p not in selected]
        picked_more = try_pick(rest, remain)
        selected.extend(picked_more)

    # 截断到指定数量
    if len(selected) > count:
        rng.shuffle(selected)
        selected = selected[:count]

    # 简单排序，题面展示更友好
    selected.sort()
    return selected

def compute_signatures(grid: List[List[int]]) -> Dict[str, List[int]]:
    """
    计算行/列的上升段计数签名：
    - 行上升计数：一行中统计相邻对 (c-1, c) 满足 grid[r][c] > grid[r][c-1] 的次数
    - 列上升计数：一列中统计相邻对 (r-1, r) 满足 grid[r][c] > grid[r-1][c] 的次数
    返回 {'row_asc': [...], 'col_asc': [...]}
    """
    n = len(grid)
    row_asc = []
    for r in range(n):
        cnt = 0
        for c in range(1, n):
            if grid[r][c] > grid[r][c - 1]:
                cnt += 1
        row_asc.append(cnt)
    col_asc = []
    for c in range(n):
        cnt = 0
        for r in range(1, n):
            if grid[r][c] > grid[r - 1][c]:
                cnt += 1
        col_asc.append(cnt)
    return {'row_asc': row_asc, 'col_asc': col_asc}

def compute_weighted_checksums(grid: List[List[int]], weights: List[int]) -> List[int]:
    """
    计算每一行的加权和：sum_c weights[c] * grid[r][c]
    返回长度为n的列表。
    """
    n = len(grid)
    assert len(weights) == n, "权重长度必须等于维度N"
    checksums = []
    for r in range(n):
        s = 0
        for c in range(n):
            s += weights[c] * grid[r][c]
        checksums.append(s)
    return checksums

def _pick_indices(n: int, count: int, avoid_first: bool, seed: Optional[int] = None) -> List[int]:
    """
    从1..n选count个不同索引，按需避开首位，返回排序后的列表。
    """
    rng = random.Random(seed)
    pool = [i for i in range(1, n + 1) if not (avoid_first and i == 1)]
    rng.shuffle(pool)
    picked = sorted(pool[:max(0, min(count, len(pool)))])
    return picked

def select_rows_for_checksums(n: int, count: int, avoid_first_row: bool = False, seed: Optional[int] = None) -> List[int]:
    """选择用于行加权和约束的行索引（1-based）。"""
    return _pick_indices(n, count, avoid_first_row, seed)

def select_rows_for_asc(n: int, count: int, avoid_first_row: bool = False, seed: Optional[int] = None) -> List[int]:
    """选择用于行上升计数约束的行索引（1-based）。"""
    return _pick_indices(n, count, avoid_first_row, seed)

def select_cols_for_asc(n: int, count: int, avoid_first_col: bool = False, seed: Optional[int] = None) -> List[int]:
    """选择用于列上升计数约束的列索引（1-based）。"""
    return _pick_indices(n, count, avoid_first_col, seed)