# puzzle_15_0.py
import random
from typing import List, Tuple, Dict, Optional

def format_sudoku_answer(solutions, cell, row_keys, col_keys):
    # 将求解得到的第一个模型格式化为字符串：
    # [[r1c1 r1c2 ... r1c9,r2c1 ... r2c9,...,r9c1 ... r9c9]]
    # 行内用空格分隔，行之间用逗号分隔，整体双中括号包裹
    if not solutions:
        return "[[]]"
    model = solutions[0]
    row_strs = []
    for r in row_keys:
        vals = []
        for c in col_keys:
            v = model.eval(cell[(r, c)])
            vals.append(str(int(str(v))))
        row_strs.append(" ".join(vals))
    return "[[" + ",".join(row_strs) + "]]"

def count_clues(board: List[List[int]]) -> int:
    # 统计非零格子数
    return sum(1 for r in board for v in r if v != 0)

def generate_full_sudoku(n: int = 9, block_size: int = 3) -> List[List[int]]:
    # 随机生成一个完整的数独终盘（回溯）
    digits = list(range(1, n + 1))
    board = [[0 for _ in range(n)] for _ in range(n)]

    def valid(r: int, c: int, val: int) -> bool:
        # 行列检查
        for k in range(n):
            if board[r][k] == val or board[k][c] == val:
                return False
        # 宫检查
        br = (r // block_size) * block_size
        bc = (c // block_size) * block_size
        for i in range(br, br + block_size):
            for j in range(bc, bc + block_size):
                if board[i][j] == val:
                    return False
        return True

    cells = [(i, j) for i in range(n) for j in range(n)]

    def backtrack(idx: int) -> bool:
        if idx == n * n:
            return True
        r, c = cells[idx]
        random.shuffle(digits)
        for d in digits:
            if valid(r, c, d):
                board[r][c] = d
                if backtrack(idx + 1):
                    return True
                board[r][c] = 0
        return False

    ok = backtrack(0)
    if not ok:
        # 罕见情况下重试
        return generate_full_sudoku(n, block_size)
    return [row[:] for row in board]

def _solution_count_limit(board: List[List[int]], block_size: int = 3, limit: int = 2) -> int:
    # 计数解法：回溯搜索到超过limit则提前返回
    n = len(board)

    def candidates(r: int, c: int) -> List[int]:
        if board[r][c] != 0:
            return []
        used = set()
        used.update(board[r])
        used.update(board[i][c] for i in range(n))
        br = (r // block_size) * block_size
        bc = (c // block_size) * block_size
        for i in range(br, br + block_size):
            for j in range(bc, bc + block_size):
                used.add(board[i][j])
        return [d for d in range(1, n + 1) if d not in used]

    count = 0

    def dfs():
        nonlocal count
        if count >= limit:
            return
        # 找未填格
        pick = None
        mrv_cell = None
        mrv_cands = None
        for r in range(n):
            for c in range(n):
                if board[r][c] == 0:
                    pick = (r, c)
                    break
            if pick:
                break
        if not pick:
            count += 1
            return
        # MRV 选取
        for r in range(n):
            for c in range(n):
                if board[r][c] == 0:
                    cands = candidates(r, c)
                    if mrv_cell is None or len(cands) < len(mrv_cands):
                        mrv_cell = (r, c)
                        mrv_cands = cands
                        if len(mrv_cands) <= 1:
                            break
            if mrv_cell is not None and len(mrv_cands) <= 1:
                break

        if mrv_cands is None:
            return
        random.shuffle(mrv_cands)
        r, c = mrv_cell
        for d in mrv_cands:
            board[r][c] = d
            dfs()
            if count >= limit:
                board[r][c] = 0
                return
            board[r][c] = 0

    dfs()
    return count

def carve_sudoku_givens(solution: List[List[int]],
                        target_clues_min: int,
                        target_clues_max: int,
                        block_size: int = 3,
                        symmetry: bool = True) -> List[List[int]]:
    # 从完整终盘挖空，尽可能保持唯一解，控制最终线索数量在范围内
    n = len(solution)
    givens = [row[:] for row in solution]
    positions = [(r, c) for r in range(n) for c in range(n)]
    random.shuffle(positions)

    def remove_pair(r: int, c: int):
        # 对称挖空
        r2, c2 = (n - 1 - r, n - 1 - c)
        removed = []
        if givens[r][c] != 0:
            removed.append((r, c, givens[r][c]))
            givens[r][c] = 0
        if symmetry and (r2, c2) != (r, c) and givens[r2][c2] != 0:
            removed.append((r2, c2, givens[r2][c2]))
            givens[r2][c2] = 0
        return removed

    def restore(removed):
        for (r, c, v) in removed:
            givens[r][c] = v

    target = random.randint(target_clues_min, target_clues_max)
    current = n * n

    for (r, c) in positions:
        if current <= target:
            break
        if givens[r][c] == 0:
            continue
        removed = remove_pair(r, c)
        new_count = count_clues(givens)
        if new_count < target_clues_min:
            restore(removed)
            continue
        # 唯一性检测（≤1个解）
        cnt = _solution_count_limit([row[:] for row in givens], block_size, limit=2)
        if cnt == 1:
            current = new_count
            continue
        else:
            restore(removed)

    if current > target_clues_max:
        extra_positions = [(r, c) for r in range(n) for c in range(n) if givens[r][c] != 0]
        random.shuffle(extra_positions)
        for (r, c) in extra_positions:
            if current <= target_clues_max:
                break
            removed = remove_pair(r, c)
            new_count = count_clues(givens)
            if new_count < target_clues_min:
                restore(removed)
                continue
            cnt = _solution_count_limit([row[:] for row in givens], block_size, limit=2)
            if cnt == 1:
                current = new_count
            else:
                restore(removed)

    return givens

# ---------------------------
# 规则检测与选择（扩展）
# ---------------------------

def _diag_unique_ok(board: List[List[int]], main: bool = True) -> bool:
    n = len(board)
    seen = set()
    for i in range(n):
        v = board[i][i] if main else board[i][n - 1 - i]
        if v in seen:
            return False
        seen.add(v)
    return True

def _anti_knight_ok(board: List[List[int]]) -> bool:
    n = len(board)
    offsets = [(1, 2), (2, 1), (1, -2), (2, -1), (-1, 2), (-2, 1), (-1, -2), (-2, -1)]
    for r in range(n):
        for c in range(n):
            v = board[r][c]
            for dr, dc in offsets:
                r2, c2 = r + dr, c + dc
                if 0 <= r2 < n and 0 <= c2 < n:
                    if board[r2][c2] == v:
                        return False
    return True

def _anti_king_ok(board: List[List[int]]) -> bool:
    n = len(board)
    for r in range(n):
        for c in range(n):
            v = board[r][c]
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    r2, c2 = r + dr, c + dc
                    if 0 <= r2 < n and 0 <= c2 < n:
                        if board[r2][c2] == v:
                            return False
    return True

def _non_consecutive_ok(board: List[List[int]]) -> bool:
    n = len(board)
    # 仅正交邻格判断不为相邻数
    for r in range(n):
        for c in range(n):
            v = board[r][c]
            if c + 1 < n and abs(board[r][c + 1] - v) == 1:
                return False
            if r + 1 < n and abs(board[r + 1][c] - v) == 1:
                return False
    return True

def select_rules(solution_grid: List[List[int]], block_size: int = 3) -> Dict[str, bool]:
    """
    基于完整终盘检测可用的扩展规则，并选择启用的子集。
    始终启用：use_killer, use_even_hint
    在候选（结构性规则）可用时至少启用1-2条：
      use_diag_main, use_diag_anti, use_anti_knight, use_anti_king, use_non_consecutive
    """
    ok_main = _diag_unique_ok(solution_grid, main=True)
    ok_anti = _diag_unique_ok(solution_grid, main=False)
    ok_knight = _anti_knight_ok(solution_grid)
    ok_king = _anti_king_ok(solution_grid)
    ok_noncon = _non_consecutive_ok(solution_grid)

    flags = {
        'use_diag_main': False,
        'use_diag_anti': False,
        'use_anti_knight': False,
        'use_anti_king': False,
        'use_non_consecutive': False,
        'use_killer': True,     # 始终启用信息型约束：杀手笼
        'use_even_hint': True,  # 始终启用信息型约束：偶数提示
    }
    candidates = []
    if ok_main: candidates.append('use_diag_main')
    if ok_anti: candidates.append('use_diag_anti')
    if ok_knight: candidates.append('use_anti_knight')
    if ok_king: candidates.append('use_anti_king')
    if ok_noncon: candidates.append('use_non_consecutive')

    if candidates:
        # 至少启用1条，尽量启用到2条，保证一定深度的多步推理
        num = 2 if len(candidates) >= 2 else 1
        chosen = random.sample(candidates, num)
        for k in chosen:
            flags[k] = True

    return flags

# ---------------------------
# 杀手笼与偶数提示生成
# ---------------------------

def _neighbors(n: int, r: int, c: int) -> List[Tuple[int, int]]:
    res = []
    for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
        r2, c2 = r + dr, c + dc
        if 0 <= r2 < n and 0 <= c2 < n:
            res.append((r2, c2))
    return res

def generate_killer_cages(solution_grid: List[List[int]],
                          min_cages: int = 6,
                          max_cages: int = 10) -> List[Dict[str, object]]:
    """
    基于终盘生成若干不重叠的连通杀手笼，笼内数字在终盘中互不相同，笼内数字和与终盘一致
    返回列表：每个元素为 {'cells': [(r,c),...], 'sum': S}
    """
    n = len(solution_grid)
    all_cells = [(r, c) for r in range(n) for c in range(n)]
    random.shuffle(all_cells)
    used_global = set()
    cages: List[Dict[str, object]] = []
    target_cages = random.randint(min_cages, max_cages)

    for (sr, sc) in all_cells:
        if len(cages) >= target_cages:
            break
        if (sr, sc) in used_global:
            continue

        # 为了更稳健，尝试不同的尺寸顺序
        sizes = [2, 3, 4]
        random.shuffle(sizes)
        built = False

        for size in sizes:
            # 尝试构造一个连通块（不占用全局used，除非通过distinct校验）
            cells = [(sr, sc)]
            visited_local = {(sr, sc)}
            frontier = [(sr, sc)]

            # 优先避免已占用格
            if (sr, sc) in used_global:
                continue

            while len(cells) < size and frontier:
                r, c = frontier.pop(0)
                nbrs = _neighbors(n, r, c)
                random.shuffle(nbrs)
                for (r2, c2) in nbrs:
                    if (r2, c2) in visited_local or (r2, c2) in used_global:
                        continue
                    cells.append((r2, c2))
                    visited_local.add((r2, c2))
                    frontier.append((r2, c2))
                    if len(cells) >= size:
                        break

            if len(cells) != size:
                continue

            # 校验：笼内数字在终盘中互不相同
            values = [solution_grid[r][c] for (r, c) in cells]
            if len(set(values)) != len(values):
                continue

            # 通过校验后落盘
            for xy in cells:
                used_global.add(xy)
            s = sum(values)
            cages.append({'cells': cells, 'sum': s})
            built = True
            break

        if not built:
            continue

    return cages

def generate_even_cells_hint(solution_grid: List[List[int]],
                             min_hint: int = 5,
                             max_hint: int = 10) -> List[Tuple[int, int]]:
    """
    选取若干偶数值所在坐标作为提示
    """
    n = len(solution_grid)
    evens = [(r, c) for r in range(n) for c in range(n) if solution_grid[r][c] % 2 == 0]
    if not evens:
        return []
    k = random.randint(min_hint, min(max_hint, len(evens)))
    random.shuffle(evens)
    return evens[:k]

def build_rule_desc_lines(use_diag_main: bool,
                          use_diag_anti: bool,
                          use_anti_knight: bool,
                          use_anti_king: bool,
                          use_non_consecutive: bool,
                          use_killer: bool,
                          killer_cages: List[Dict[str, object]],
                          use_even_hint: bool,
                          even_cells_hint: List[Tuple[int, int]]) -> List[str]:
    """
    根据启用标志返回规则描述文本列表（不含引号字符），坐标采用1基形式 rXcY
    """
    lines: List[str] = []
    if use_diag_main:
        lines.append("主对角线上的所有数字互不相同")
    if use_diag_anti:
        lines.append("副对角线上的所有数字互不相同")
    if use_anti_knight:
        lines.append("任意两格若为象棋马步关系则数字不相同")
    if use_anti_king:
        lines.append("任意两格若为王步相邻关系则数字不相同")
    if use_non_consecutive:
        lines.append("任意正交相邻两格的数字不为相邻数")
    if use_killer and killer_cages:
        lines.append("杀手笼规则：每个笼子中的数字互不相同且总和等于给定值")
        for idx, cage in enumerate(killer_cages):
            cells = cage['cells']  # type: ignore
            s = cage['sum']        # type: ignore
            coords = [f"r{r+1}c{c+1}" for (r, c) in cells]  # 1基
            lines.append(f"笼子{idx+1} 含坐标 {' '.join(coords)} 总和为 {s}")
    if use_even_hint and even_cells_hint:
        coords = [f"r{r+1}c{c+1}" for (r, c) in even_cells_hint]
        lines.append("偶数提示：以下坐标的数字为偶数")
        lines.append(" ".join(coords))
    return lines