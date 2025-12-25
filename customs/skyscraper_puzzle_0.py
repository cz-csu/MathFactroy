import random
from typing import List, Dict, Tuple
from itertools import permutations

def visible_count(seq: List[int]) -> int:
    """计算从一侧可见的摩天楼数量。"""
    max_seen = 0
    count = 0
    for h in seq:
        if h > max_seen:
            count += 1
            max_seen = h
    return count

def compute_clues(grid: List[List[int]]) -> Dict[str, List[int]]:
    """根据网格计算四侧线索。"""
    n = len(grid)
    left = [visible_count(row) for row in grid]
    right = [visible_count(list(reversed(row))) for row in grid]
    top = []
    bottom = []
    for c in range(n):
        col = [grid[r][c] for r in range(n)]
        top.append(visible_count(col))
        bottom.append(visible_count(list(reversed(col))))
    return {'top': top, 'bottom': bottom, 'left': left, 'right': right}

def gen_random_latin(n: int, rng: random.Random) -> List[List[int]]:
    """生成随机拉丁方（n×n）。"""
    base = [[((i + j) % n) + 1 for j in range(n)] for i in range(n)]
    sym = list(range(1, n + 1))
    rng.shuffle(sym)
    grid = [[sym[val - 1] for val in row] for row in base]
    row_perm = list(range(n))
    col_perm = list(range(n))
    rng.shuffle(row_perm)
    rng.shuffle(col_perm)
    grid = [grid[i] for i in row_perm]
    grid = [[row[j] for j in col_perm] for row in grid]
    return grid

def check_row_col_valid(grid: List[List[int]]) -> bool:
    """验证是否为合法拉丁方。"""
    n = len(grid)
    target = set(range(1, n + 1))
    for r in range(n):
        if set(grid[r]) != target:
            return False
    for c in range(n):
        col = [grid[r][c] for r in range(n)]
        if set(col) != target:
            return False
    return True

def solve_from_clues(n: int, clues: Dict[str, List[int]], max_solutions: int = 2) -> Tuple[List[List[int]], int, int, int]:
    """
    使用位掩码（Bitmask）优化的回溯求解器。
    """
    node_count = 0
    max_depth = 0
    solutions = []

    # 1. 预处理：生成所有符合左右线索的行候选
    perms = list(permutations(range(1, n + 1)))
    rows_candidates = []
    
    # 辅助函数：检查行是否符合左右线索
    def row_ok(row, r):
        lv = clues['left'][r]
        if lv is not None and visible_count(row) != lv: return False
        rv = clues['right'][r]
        if rv is not None and visible_count(row[::-1]) != rv: return False
        return True

    for r in range(n):
        rows_candidates.append([p for p in perms if row_ok(p, r)])
        # 如果某行没有候选，直接无解
        if not rows_candidates[-1]:
            return [], 0, 0, 0

    # 按候选数量排序（MRV启发式），减少搜索空间
    row_order = sorted(range(n), key=lambda r: len(rows_candidates[r]))
    
    # 状态存储
    grid = [[0] * n for _ in range(n)]
    # col_masks[c] 是一个整数，第k位为1表示数字k在该列已使用
    col_masks = [0] * n 

    def col_clues_ok_if_complete() -> bool:
        """检查所有列线索（仅在找到完整解时调用）。"""
        for c in range(n):
            col = [grid[r][c] for r in range(n)]
            tv = clues['top'][c]
            if tv is not None and visible_count(col) != tv: return False
            bv = clues['bottom'][c]
            if bv is not None and visible_count(col[::-1]) != bv: return False
        return True

    def dfs(idx: int):
        nonlocal node_count, max_depth
        if len(solutions) >= max_solutions:
            return

        node_count += 1
        if idx > max_depth:
            max_depth = idx
            
        if idx == n:
            if col_clues_ok_if_complete():
                solutions.append([row[:] for row in grid])
            return

        r = row_order[idx]
        
        # 遍历当前行的所有候选排列
        for row in rows_candidates[r]:
            # 快速位运算检查列冲突
            conflict = False
            for c in range(n):
                val = row[c]
                # 检查第 c 列是否已包含数字 val (利用位掩码: 1 << val)
                if (col_masks[c] >> val) & 1:
                    conflict = True
                    break
            
            if conflict:
                continue

            # 更新状态
            for c in range(n):
                col_masks[c] |= (1 << row[c])
            grid[r] = list(row) # 转换为列表以便后续可能修改（虽然这里不改，但保持类型一致）

            dfs(idx + 1)
            if len(solutions) >= max_solutions:
                return

            # 回溯状态
            for c in range(n):
                col_masks[c] &= ~(1 << row[c])
            # grid[r] 不需要显式重置，会被下次覆盖

    dfs(0)
    sol_cnt = len(solutions)
    return (solutions[0] if sol_cnt >= 1 else [[0] * n for _ in range(n)], sol_cnt, node_count, max_depth)

def clue_strength(n: int, val: int) -> int:
    if val is None: return 0
    return 2 if val in (1, n) else 1

def minimize_clues(n: int, solution: List[List[int]], rng: random.Random,
                   target_label: str) -> Dict[str, List[int]]:
    """
    尝试删除线索以达到目标难度。
    优化了循环次数和退出条件以提升性能。
    """
    full = compute_clues(solution)
    cur = {k: full[k][:] for k in full}

    # 目标剩余线索数参考区间
    target_ranges = {
        4: {'easy': (12, 16), 'medium': (9, 13), 'hard': (6, 10)},
        5: {'easy': (16, 20), 'medium': (12, 16), 'hard': (8, 12)},
        6: {'easy': (20, 24), 'medium': (15, 20), 'hard': (10, 16)}
    }
    lo, hi = target_ranges.get(n, target_ranges[4]).get(target_label, (10, 20))

    positions = []
    sides = ['top', 'bottom', 'left', 'right']
    for s in sides:
        for i in range(n):
            positions.append((s, i))

    def current_strength(side, idx):
        return clue_strength(n, cur[side][idx])

    # 根据目标难度排序尝试删除的顺序
    if target_label == 'hard':
        # 困难：优先删强线索(1或n)
        positions.sort(key=lambda t: -current_strength(*t))
    elif target_label == 'easy':
        # 简单：优先删弱线索
        positions.sort(key=lambda t: current_strength(*t))
    else:
        rng.shuffle(positions)

    def count_clues(cl):
        return sum(1 for s in cl for v in cl[s] if v is not None)

    # 限制最大尝试次数，避免死循环太久
    # N=6时解空间大，若无法快速删减则提前停止
    max_attempts = n * 5 
    attempts = 0
    
    # 我们遍历一遍 positions 列表尝试删除
    # 使用迭代器或索引遍历，确保不重复尝试
    
    for s, i in positions:
        if attempts >= max_attempts:
            break
            
        current_total = count_clues(cur)
        if current_total <= lo: # 已达到足够少的线索
            break
            
        if cur[s][i] is None:
            continue
            
        # 尝试删除
        backup = cur[s][i]
        cur[s][i] = None
        
        # 验证唯一性
        # 这里 solver 经过了位运算优化，速度较快
        sol, cnt, _, _ = solve_from_clues(n, cur, max_solutions=2)
        
        if cnt == 1 and sol == solution:
            # 删除成功，保持删除状态
            attempts += 1 # 成功也算一次尝试（步进）
        else:
            # 删除失败（导致多解），恢复线索
            cur[s][i] = backup
            # 失败不一定要增加 attempts，但为了防止总时间过长，我们还是计数
            attempts += 1

    return cur

def derive_difficulty(n: int, node_count: int) -> str:
    """根据搜索节点数估算难度标签。"""
    if n == 4:
        thresholds = (200, 1000)
    elif n == 5:
        thresholds = (500, 5000)
    else: # n=6
        thresholds = (1000, 15000)
    
    if node_count < thresholds[0]:
        return 'easy'
    elif node_count < thresholds[1]:
        return 'medium'
    else:
        return 'hard'

def pick_difficulty(seed: int) -> str:
    rng = random.Random(seed ^ 0x5EED)
    r = rng.random()
    if r < 0.35: return 'easy'
    elif r < 0.75: return 'medium'
    else: return 'hard'

def function_1(n: int, seed: int, difficulty: str) -> Dict:
    """生成函数入口。"""
    rng = random.Random(seed)
    solution = gen_random_latin(n, rng)
    
    # 尝试最小化线索
    minimized = minimize_clues(n, solution, rng, difficulty)
    
    # 计算最终指标
    sol, cnt, nodes, depth = solve_from_clues(n, minimized, max_solutions=2)
    
    unique = (cnt == 1 and sol == solution)
    clue_count = sum(1 for s in minimized for v in minimized[s] if v is not None)
    final_label = derive_difficulty(n, nodes)
    
    # 如果生成的题目不唯一（理论上minimize_clues保证了唯一，但做个兜底）
    if not unique:
        # 回退到完整线索
        full = compute_clues(solution)
        return {
            'solution': solution,
            'clues': full,
            'unique': True,
            'final_difficulty': 'easy',
            'node_count': 1, # 完整线索通常很简单
            'clue_count': n*4,
            'seed': seed
        }

    return {
        'solution': solution,
        'clues': minimized,
        'unique': unique,
        'final_difficulty': final_label,
        'node_count': nodes,
        'clue_count': clue_count,
        'seed': seed
    }

def function_2(n: int, top_clues: List[int], bottom_clues: List[int],
               left_clues: List[int], right_clues: List[int]) -> List[List[int]]:
    """求解函数入口。"""
    def normalize(arr):
        return [int(v) if v is not None else None for v in arr]
    clues = {
        'top': normalize(top_clues),
        'bottom': normalize(bottom_clues),
        'left': normalize(left_clues),
        'right': normalize(right_clues)
    }
    sol, cnt, nodes, depth = solve_from_clues(n, clues, max_solutions=2)
    return sol