# puzzle_16_6.py
# KenKen-style cage builder and advanced global hints helpers, aiming for balanced clues and uniqueness.
import random
from typing import List, Tuple, Dict, Any

def rand_bool() -> bool:
    return random.choice([True, False])

def _pop_many(pool: List[Tuple[int, int]], k: int) -> List[Tuple[int, int]]:
    sel = []
    for _ in range(k):
        if not pool:
            break
        sel.append(pool.pop())
    return sel

def make_cages(
    sol_grid: List[List[int]],
    allow_mul: bool = False,
    allow_div: bool = False,
    single_ratio: float = 0.33
) -> List[Dict[str, Any]]:
    """
    输入: 已求得的解网格 sol_grid，1-based坐标在YAML中使用
    输出: 笼列表，每个笼为 {'cells': [(r,c), ...], 'op': 'eq'|'add'|'sub'|'mul'|'div', 'target': int}
    规则:
      - 单格: op='eq'，target为该格数值（单格比例受 single_ratio 控制）
      - 两格: 在['add','sub']以及可选['mul','div']中随机选择，div按较大数除以较小数的整数比；mul与div仅用于两格
      - 三格及以上: 采用'add'
    """
    n = len(sol_grid)
    coords = [(r+1, c+1) for r in range(n) for c in range(n)]
    random.shuffle(coords)
    cages: List[Dict[str, Any]] = []
    max_single = max(1, int(n * n * single_ratio))
    singles = 0

    two_cell_ops = ['add', 'sub']
    if allow_mul:
        two_cell_ops.append('mul')
    if allow_div:
        two_cell_ops.append('div')

    while coords:
        remaining = len(coords)
        # 以2或3格为主，尾部补1格
        if remaining >= 3:
            size = random.choice([2, 3, 2])
        elif remaining == 2:
            size = 2
        else:
            size = 1

        # 限制单格数量
        if size == 1 and singles >= max_single and remaining >= 2:
            size = 2

        cells = _pop_many(coords, size)
        if len(cells) == 0:
            break

        if len(cells) == 1:
            (r, c) = cells[0]
            target = sol_grid[r-1][c-1]
            cages.append({'cells': cells, 'op': 'eq', 'target': int(target)})
            singles += 1
        elif len(cells) == 2:
            (r1, c1), (r2, c2) = cells
            v1 = sol_grid[r1-1][c1-1]
            v2 = sol_grid[r2-1][c2-1]
            op = random.choice(two_cell_ops)
            if op == 'add':
                cages.append({'cells': cells, 'op': 'add', 'target': int(v1 + v2)})
            elif op == 'sub':
                cages.append({'cells': cells, 'op': 'sub', 'target': int(abs(v1 - v2))})
            elif op == 'mul':
                cages.append({'cells': cells, 'op': 'mul', 'target': int(v1 * v2)})
            elif op == 'div':
                a, b = max(v1, v2), min(v1, v2)
                if b == 0 or a % b != 0:
                    cages.append({'cells': cells, 'op': 'sub', 'target': int(abs(v1 - v2))})
                else:
                    cages.append({'cells': cells, 'op': 'div', 'target': int(a // b)})
            else:
                cages.append({'cells': cells, 'op': 'add', 'target': int(v1 + v2)})
        else:
            # >=3格采用求和
            s = 0
            for (r, c) in cells:
                s += sol_grid[r-1][c-1]
            cages.append({'cells': cells, 'op': 'add', 'target': int(s)})

    return cages

def cages_to_text(cages: List[Dict[str, Any]]) -> str:
    """
    将笼列表转为中文线索文本。
    单格: （r,c）为t
    加法: （r1,c1）（r2,c2）...为t+
    减法: （r1,c1）（r2,c2）为t-
    乘积: （r1,c1）（r2,c2）为t×
    整比: （r1,c1）（r2,c2）为t÷  表示较大数除以较小数等于t
    """
    parts = []
    for cage in cages:
        cells = ''.join([f'（{r},{c}）' for (r, c) in cage['cells']])
        op = cage['op']
        t = cage['target']
        if op == 'eq':
            parts.append(f'{cells}为{t}')
        elif op == 'add':
            parts.append(f'{cells}为{t}+')
        elif op == 'sub':
            parts.append(f'{cells}为{t}-')
        elif op == 'mul':
            parts.append(f'{cells}为{t}×')
        elif op == 'div':
            parts.append(f'{cells}为{t}÷')
        else:
            parts.append(f'{cells}为{t}')
    return '；'.join(parts)

def select_query_cell(n: int, cages: List[Dict[str, Any]] = None) -> Tuple[int, int]:
    """
    选择一个提问坐标（多级放宽）：
    1) 避开四角、单格等于笼、首行与首列
    2) 避开单格等于笼、首行与首列
    3) 仅避开单格等于笼
    4) 任意格
    """
    corners = {(1, 1), (1, n), (n, 1), (n, n)}
    forbidden = set()
    if cages:
        for c in cages:
            if c.get('op') == 'eq' and len(c.get('cells', [])) == 1:
                forbidden.add(tuple(c['cells'][0]))

    all_cells = [(r, c) for r in range(1, n+1) for c in range(1, n+1)]
    # 1) 避开四角、单格eq、首行首列
    candidates = [(r, c) for (r, c) in all_cells
                  if (r, c) not in corners and (r, c) not in forbidden and r != 1 and c != 1]
    if not candidates:
        # 2) 避开单格eq、首行首列
        candidates = [(r, c) for (r, c) in all_cells if (r, c) not in forbidden and r != 1 and c != 1]
    if not candidates:
        # 3) 避开单格eq
        candidates = [(r, c) for (r, c) in all_cells if (r, c) not in forbidden]
    if not candidates:
        # 4) 任意格
        candidates = all_cells
    return random.choice(candidates)

# ------------------- Advanced global hints builders -------------------

def make_row_sum_hints(sol_grid: List[List[int]], n: int, k: int = 1) -> List[Dict[str, int]]:
    """随机选择k条不同的行给出每行之和。"""
    rows = list(range(1, n+1))
    random.shuffle(rows)
    selected = rows[:max(1, min(k, n))]
    hints = []
    for r in selected:
        s = sum(sol_grid[r-1])
        hints.append({'r': r, 'target': int(s)})
    return hints

def make_col_sum_hints(sol_grid: List[List[int]], n: int, k: int = 1) -> List[Dict[str, int]]:
    """随机选择k条不同的列给出每列之和。"""
    cols = list(range(1, n+1))
    random.shuffle(cols)
    selected = cols[:max(1, min(k, n))]
    hints = []
    for c in selected:
        s = sum(sol_grid[r][c-1] for r in range(n))
        hints.append({'c': c, 'target': int(s)})
    return hints

def make_row_even_hints(sol_grid: List[List[int]], n: int, k: int = 1) -> List[Dict[str, int]]:
    """随机选择k条不同的行给出该行偶数的个数。"""
    rows = list(range(1, n+1))
    random.shuffle(rows)
    selected = rows[:max(1, min(k, n))]
    hints = []
    for r in selected:
        cnt = sum(1 for v in sol_grid[r-1] if v % 2 == 0)
        hints.append({'r': r, 'target': int(cnt)})
    return hints

def make_row_diff_hint(sol_grid: List[List[int]], n: int) -> Dict[str, int]:
    """给出两条不同行的行和差(前者减后者)。可能为负数。"""
    rows = list(range(1, n+1))
    r1, r2 = random.sample(rows, 2)
    s1 = sum(sol_grid[r1-1])
    s2 = sum(sol_grid[r2-1])
    return {'r1': r1, 'r2': r2, 'target': int(s1 - s2)}

def make_center_cross_sum_hint(sol_grid: List[List[int]], n: int) -> Dict[str, int]:
    """
    给出中心十字之和：中心行之和 + 中心列之和 - 中心格一次。
    中心索引 m = (n+1)//2。
    """
    m = (n + 1) // 2
    row_sum = sum(sol_grid[m-1])
    col_sum = sum(sol_grid[r][m-1] for r in range(n))
    center = sol_grid[m-1][m-1]
    target = row_sum + col_sum - center
    return {'m': m, 'target': int(target)}

def build_global_text(
    n: int,
    use_diag: bool, diag_sum_target: int,
    use_diag2: bool, diag2_sum_target: int,
    use_corner: bool, corner_sum_target: int,
    use_border: bool, border_sum_target: int,
    use_diag_even: bool, diag_even_count: int,
    row_sum_hints: List[Dict[str, int]],
    col_sum_hints: List[Dict[str, int]],
    row_even_hints: List[Dict[str, int]],
    row_diff_hint: Dict[str, int] or None,
    center_cross_hint: Dict[str, int] or None
) -> str:
    """
    构造中文全局线索文本。
    """
    parts: List[str] = []
    if use_diag:
        parts.append(f'主对角线之和等于{diag_sum_target}')
    if use_diag2:
        parts.append(f'副对角线之和等于{diag2_sum_target}')
    if use_corner:
        parts.append(f'四角之和等于{corner_sum_target}')
    if use_border:
        parts.append(f'边框格子之和等于{border_sum_target}')
    if use_diag_even:
        parts.append(f'主对角线上偶数个数等于{diag_even_count}')
    for h in row_sum_hints:
        parts.append(f"第{h['r']}行的和等于{h['target']}")
    for h in col_sum_hints:
        parts.append(f"第{h['c']}列的和等于{h['target']}")
    for h in row_even_hints:
        parts.append(f"第{h['r']}行的偶数个数等于{h['target']}")
    if row_diff_hint is not None:
        parts.append(f"第{row_diff_hint['r1']}行的和减第{row_diff_hint['r2']}行的和等于{row_diff_hint['target']}")
    if center_cross_hint is not None:
        parts.append(f"中心十字之和等于{center_cross_hint['target']} 中心为第{center_cross_hint['m']}行第{center_cross_hint['m']}列")
    return ' '.join(parts) if parts else ''

def limit_global_flags(flags: Dict[str, bool], k: int) -> Dict[str, bool]:
    """
    限制全局线索开关的True个数不超过k，多余的随机关闭，返回新字典。
    """
    true_keys = [key for key, val in flags.items() if val]
    if len(true_keys) <= k:
        return dict(flags)
    random.shuffle(true_keys)
    keep = set(true_keys[:k])
    return {key: (flags[key] and (key in keep)) for key in flags}