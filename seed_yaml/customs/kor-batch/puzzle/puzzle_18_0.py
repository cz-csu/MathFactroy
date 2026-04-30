# filename: puzzle_18_0.py
import random
import time
from typing import List, Tuple, Optional

# 方向与符号
DIRS = {
    'U': (-1, 0, '↑'),
    'D': (1, 0, '↓'),
    'L': (0, -1, '←'),
    'R': (0, 1, '→'),
}

def is_prime(x: int) -> bool:
    """标准素数判断。"""
    if x <= 1:
        return False
    if x <= 3:
        return True
    if x % 2 == 0 or x % 3 == 0:
        return False
    i = 5
    while i * i <= x:
        if x % i == 0 or x % (i + 2) == 0:
            return False
        i += 6
    return True

def make_rule_pack():
    """
    随机生成规则包（增强约束稳健性与推理深度）：
    - allowed_dirs: 固定为上下左右四向，避免“仅水平/仅垂直”导致显见线索
    - value_policy: 提高奇偶/质合策略权重，降低none的概率
      'none' / 'odd_vert_even_horiz' / 'odd_horiz_even_vert' / 'prime_vert_composite_horiz'
    - quota_mode: 'min' 或 'exact'，exact 的具体数值在唯一解确认后由生成器回写
    - no_touch: False（允许相邻但禁止重叠或交叉）
    - tiling: 生成网格时的直线铺设方向 'H' 或 'V'
    - dir_quota_min: 至少配额；与 tiling 一致的两个方向设为至少 1 或 2（随机），其它方向设为 0
    - dir_quota_exact: 精确配额字典，初始为 None，唯一解确认后写入
    """
    allowed = ['U', 'D', 'L', 'R']

    value_policy = random.choices(
        ['none', 'odd_vert_even_horiz', 'odd_horiz_even_vert', 'prime_vert_composite_horiz'],
        weights=[0.2, 0.35, 0.25, 0.2]
    )[0]

    quota_mode = random.choices(['min', 'exact'], weights=[0.4, 0.6])[0]

    no_touch = False
    tiling = random.choice(['H', 'V'])

    base_min = random.choice([1, 2])  # 与tiling一致的两向至少1或2条，增强约束
    dir_quota_min = {'U': 0, 'D': 0, 'L': 0, 'R': 0}
    if tiling == 'H':
        dir_quota_min['L'] = base_min
        dir_quota_min['R'] = base_min
    else:
        dir_quota_min['U'] = base_min
        dir_quota_min['D'] = base_min

    return {
        'allowed_dirs': allowed,
        'no_touch': no_touch,
        'tiling': tiling,
        'value_policy': value_policy,
        'quota_mode': quota_mode,
        'dir_quota_min': dir_quota_min,
        'dir_quota_exact': None
    }

def _policy_text(value_policy: str) -> str:
    if value_policy == 'none':
        return '长度与方向之间没有额外限制'
    if value_policy == 'odd_vert_even_horiz':
        return '奇数长度的箭头必须垂直 上或下 偶数长度的箭头必须水平 左或右'
    if value_policy == 'odd_horiz_even_vert':
        return '奇数长度的箭头必须水平 左或右 偶数长度的箭头必须垂直 上或下'
    if value_policy == 'prime_vert_composite_horiz':
        return '质数长度的箭头必须垂直 上或下 合数长度的箭头必须水平 左或右 数字1视为合数'
    return '长度与方向之间没有额外限制'

def rule_text_from_pack(rule_pack):
    """
    将规则包转为中文规则说明。
    补充箭头符号约定、相邻定义、越界禁止与单方向选择说明。
    同时按 quota_mode 展示方向配额为“至少”或“恰好”的要求。
    """
    allowed = set(rule_pack.get('allowed_dirs', []))
    # 方向文本
    if allowed == {'U', 'D', 'L', 'R'}:
        dir_txt = '上下左右四个方向'
    elif allowed == {'L', 'R'}:
        dir_txt = '左右方向'
    elif allowed == {'U', 'D'}:
        dir_txt = '上下方向'
    else:
        mapping = {'U': '上', 'D': '下', 'L': '左', 'R': '右'}
        dir_txt = '、'.join(mapping[d] for d in ['U', 'D', 'L', 'R'] if d in allowed) + '方向'

    touch_txt = '不同箭头覆盖的格子可以相邻但不能重叠或交叉'
    border_txt = '箭头不得越出网格边界'
    policy_txt = _policy_text(rule_pack.get('value_policy', 'none'))

    mapping = {'U': '上', 'D': '下', 'L': '左', 'R': '右'}
    quota_mode = rule_pack.get('quota_mode', 'min')
    quota_min = rule_pack.get('dir_quota_min', {})
    quota_exact = rule_pack.get('dir_quota_exact', None)

    if quota_mode == 'exact' and isinstance(quota_exact, dict):
        parts = []
        for d in ['U', 'D', 'L', 'R']:
            if d in allowed and quota_exact.get(d, 0) > 0:
                parts.append(f'恰好有{quota_exact.get(d, 0)}条朝{mapping[d]}的箭头')
        quota_txt = ' 且 '.join(parts) if parts else '无方向配额要求'
    else:
        parts = []
        for d in ['U', 'D', 'L', 'R']:
            if d in allowed and quota_min.get(d, 0) > 0:
                parts.append(f'至少有{quota_min.get(d, 0)}条朝{mapping[d]}的箭头')
        quota_txt = ' 且 '.join(parts) if parts else '无方向配额要求'

    symbol_txt = '箭头符号约定为 上为↑ 下为↓ 左为← 右为→'
    one_dir_txt = '每个数字方格必须且仅能选择一个允许方向'

    return f'允许的箭头方向为{dir_txt}，{touch_txt}；{border_txt}；长度与方向约束为{policy_txt}；方向使用配额为{quota_txt}；{symbol_txt}；{one_dir_txt}'

def _dirs_by_policy(val: int, policy: str):
    if policy == 'none':
        return {'U', 'D', 'L', 'R'}
    if policy == 'odd_vert_even_horiz':
        return {'U', 'D'} if (val % 2 == 1) else {'L', 'R'}
    if policy == 'odd_horiz_even_vert':
        return {'L', 'R'} if (val % 2 == 1) else {'U', 'D'}
    if policy == 'prime_vert_composite_horiz':
        return {'U', 'D'} if is_prime(val) else {'L', 'R'}
    return {'U', 'D', 'L', 'R'}

def _build_val_filter(tiling: str, allowed_dirs, policy: str):
    """
    根据铺设方向与策略，过滤可选的段长，使数字值val=seg_len-1与方向策略一致。
    - 若tiling == 'H'，仅要求 allowed_dirs 中至少包含水平且策略允许水平
    - 若tiling == 'V'，仅要求 allowed_dirs 中至少包含垂直且策略允许垂直
    """
    allowed_set = set(allowed_dirs)

    def horizontal_ok(val: int) -> bool:
        dirs = _dirs_by_policy(val, policy)
        return ('L' in allowed_set or 'R' in allowed_set) and (('L' in dirs) or ('R' in dirs))

    def vertical_ok(val: int) -> bool:
        dirs = _dirs_by_policy(val, policy)
        return ('U' in allowed_set or 'D' in allowed_set) and (('U' in dirs) or ('D' in dirs))

    if policy == 'none':
        if tiling == 'H':
            return lambda v: (('L' in allowed_set) or ('R' in allowed_set))
        else:
            return lambda v: (('U' in allowed_set) or ('D' in allowed_set))
    if tiling == 'H':
        return lambda v: horizontal_ok(v)
    else:
        return lambda v: vertical_ok(v)

def _compose_lengths(total: int, allowed_lengths: List[int]) -> Optional[List[int]]:
    """
    在 allowed_lengths 中选取若干段长，其和恰为 total。
    允许长度均 >=2。若不存在解返回 None。
    """
    allowed = [L for L in allowed_lengths if L >= 2]
    if not allowed:
        return None
    if all(L % 2 == 0 for L in allowed) and (total % 2 == 1):
        return None

    def dfs(rem: int) -> Optional[List[int]]:
        if rem == 0:
            return []
        cands = [L for L in allowed if L <= rem]
        random.shuffle(cands)
        for L in cands:
            sub = dfs(rem - L)
            if sub is not None:
                return [L] + sub
        return None

    for _ in range(200):
        res = dfs(total)
        if res is not None:
            return res
    return None

def _gen_horizontal_tiling(n: int, max_seg_len: int, val_filter, quota_min) -> Optional[List[List]]:
    allowed_lengths = [L for L in range(2, max_seg_len + 1) if val_filter(L - 1)]
    if not allowed_lengths:
        return None

    segments_by_row: List[List[Tuple[int, int]]] = []
    for r in range(n):
        comp = _compose_lengths(n, allowed_lengths)
        if comp is None:
            return None
        row_segs = []
        c = 0
        for L in comp:
            row_segs.append((L, c))
            c += L
        segments_by_row.append(row_segs)

    need_L = quota_min.get('L', 0) > 0
    need_R = quota_min.get('R', 0) > 0
    used_L = False
    used_R = False

    grid = [['' for _ in range(n)] for _ in range(n)]
    for r in range(n):
        for idx, (L, c0) in enumerate(segments_by_row[r]):
            choose_left = False
            choose_right = False
            if need_R and not used_R:
                choose_left = True   # 左端为数字，箭头向右
                used_R = True
            elif need_L and not used_L:
                choose_right = True  # 右端为数字，箭头向左
                used_L = True
            else:
                if random.random() < 0.5:
                    choose_left = True
                else:
                    choose_right = True

            if choose_left:
                grid[r][c0] = L - 1
                for k in range(1, L):
                    grid[r][c0 + k] = 'X'
            else:
                grid[r][c0 + L - 1] = L - 1
                for k in range(L - 1):
                    grid[r][c0 + k] = 'X'

    for r in range(n):
        for c in range(n):
            if grid[r][c] == '':
                return None
    return grid

def _gen_vertical_tiling(n: int, max_seg_len: int, val_filter, quota_min) -> Optional[List[List]]:
    allowed_lengths = [L for L in range(2, max_seg_len + 1) if val_filter(L - 1)]
    if not allowed_lengths:
        return None

    segments_by_col: List[List[Tuple[int, int]]] = []
    for c in range(n):
        comp = _compose_lengths(n, allowed_lengths)
        if comp is None:
            return None
        col_segs = []
        r = 0
        for L in comp:
            col_segs.append((L, r))
            r += L
        segments_by_col.append(col_segs)

    need_U = quota_min.get('U', 0) > 0
    need_D = quota_min.get('D', 0) > 0
    used_U = False
    used_D = False

    grid = [['' for _ in range(n)] for _ in range(n)]
    for c in range(n):
        for idx, (L, r0) in enumerate(segments_by_col[c]):
            choose_top = False
            choose_bottom = False
            if need_D and not used_D:
                choose_top = True    # 顶端为数字，箭头向下
                used_D = True
            elif need_U and not used_U:
                choose_bottom = True # 底端为数字，箭头向上
                used_U = True
            else:
                if random.random() < 0.5:
                    choose_top = True
                else:
                    choose_bottom = True

            if choose_top:
                grid[r0][c] = L - 1
                for k in range(1, L):
                    grid[r0 + k][c] = 'X'
            else:
                grid[r0 + L - 1][c] = L - 1
                for k in range(L - 1):
                    grid[r0 + k][c] = 'X'

    for r in range(n):
        for c in range(n):
            if grid[r][c] == '':
                return None
    return grid

def _collect_numbers_and_blanks(matrix_rows):
    n = len(matrix_rows)
    starts = []
    blanks = set()
    for r in range(n):
        for c in range(n):
            v = matrix_rows[r][c]
            if isinstance(v, int):
                starts.append((r, c, v))
            else:
                blanks.add((r, c))
    return starts, blanks

def _candidates_for_start(matrix_rows, r, c, val, rule_pack):
    """
    给定一个数字格(r,c,val)，返回在允许方向上满足长度==val且不穿过数字的候选路径列表。
    路径为[(r1,c1), (r2,c2), ..., (r_val,c_val)]。
    """
    n = len(matrix_rows)
    allowed_global = set(rule_pack.get('allowed_dirs', ['U', 'D', 'L', 'R']))
    policy_dirs = _dirs_by_policy(val, rule_pack.get('value_policy', 'none'))
    allowed = allowed_global.intersection(policy_dirs)

    cands = []
    for dkey in allowed:
        dr, dc, _ = DIRS[dkey]
        path = []
        rr, cc = r, c
        ok = True
        for _ in range(val):
            rr += dr
            cc += dc
            if rr < 0 or rr >= n or cc < 0 or cc >= n:
                ok = False
                break
            if isinstance(matrix_rows[rr][cc], int):
                ok = False
                break
            path.append((rr, cc))
        if ok and len(path) == val:
            cands.append((dkey, path))
    return cands

def _solve_backtrack(matrix_rows, rule_pack, need_solution=False, max_solutions=2, time_limit_sec=10.0):
    """
    回溯求解唯一解并校验全局覆盖与方向配额。
    """
    starts, blanks = _collect_numbers_and_blanks(matrix_rows)
    all_cands = []
    for idx, (r, c, v) in enumerate(starts):
        cand_list = _candidates_for_start(matrix_rows, r, c, v, rule_pack)
        if not cand_list:
            return 0, None
        all_cands.append((idx, (r, c, v), cand_list))

    order = sorted(range(len(all_cands)), key=lambda i: len(all_cands[i][2]))
    used = set()
    solutions = []
    assign = {}

    start_time = time.perf_counter()

    def dfs(pos):
        if time.perf_counter() - start_time > time_limit_sec:
            return True
        if pos == len(order):
            if len(used) == len(blanks) and used == blanks:
                # 检查配额
                if _check_dir_quota(assign, rule_pack):
                    solutions.append(assign.copy())
            return False
        i = order[pos]
        idx, (r, c, v), cand_list = all_cands[i]
        cand_list_sorted = sorted(cand_list, key=lambda x: len(x[1]))
        for dkey, path in cand_list_sorted:
            if any(cell in used for cell in path):
                continue
            for cell in path:
                used.add(cell)
            assign[idx] = (dkey, tuple(path))
            if dfs(pos + 1):
                for cell in path:
                    used.remove(cell)
                del assign[idx]
                return True
            for cell in path:
                used.remove(cell)
            del assign[idx]
            if len(solutions) >= max_solutions:
                return False
        return False

    timed_out = dfs(0)
    if timed_out:
        return 0, None
    if need_solution:
        if len(solutions) == 1:
            return 1, solutions[0]
        return len(solutions), None
    return len(solutions), None

def _count_dir_usage(sol_map):
    cnt = {'U': 0, 'D': 0, 'L': 0, 'R': 0}
    for _, (dkey, _) in sol_map.items():
        cnt[dkey] += 1
    return cnt

def _check_dir_quota(sol_map, rule_pack):
    cnt = _count_dir_usage(sol_map)
    allowed = set(rule_pack.get('allowed_dirs', ['U', 'D', 'L', 'R']))
    quota_mode = rule_pack.get('quota_mode', 'min')
    if quota_mode == 'exact':
        qex = rule_pack.get('dir_quota_exact', None)
        if not isinstance(qex, dict):
            # 若未写入精确配额，视为不通过
            return False
        for d in ['U', 'D', 'L', 'R']:
            if d in allowed:
                if cnt.get(d, 0) != qex.get(d, 0):
                    return False
        return True
    else:
        qmin = rule_pack.get('dir_quota_min', {})
        for d in ['U', 'D', 'L', 'R']:
            if d in allowed:
                if cnt.get(d, 0) < qmin.get(d, 0):
                    return False
        return True

def _attempt_build(n, max_seg_len, rule_pack, tiling, val_filter, quota_mode, quota_min, tries=40, solve_t=12.0):
    """统一的构造+唯一性校验尝试流程。"""
    def build_once(tmode: str) -> Optional[List[List]]:
        if tmode == 'H':
            return _gen_horizontal_tiling(n, max_seg_len, val_filter, quota_min)
        else:
            return _gen_vertical_tiling(n, max_seg_len, val_filter, quota_min)

    for _ in range(tries):
        grid = build_once(tiling)
        if grid is None:
            continue
        cnt, sol_map = _solve_backtrack(grid, rule_pack, need_solution=True, max_solutions=2, time_limit_sec=solve_t)
        if cnt == 1 and sol_map is not None:
            if quota_mode == 'exact':
                # 回写精确配额
                rule_pack['dir_quota_exact'] = _count_dir_usage(sol_map)
            return grid
    return None

def generate_instance(n, max_seg_len, rule_pack):
    """
    逆向生成：构造满足规则包且唯一解的实例。
    多阶段回退策略提高成功率：
    1) 原规则尝试：优先当前tiling，失败则尝试对向tiling
    2) 放宽value_policy为'none'，重试两种tiling
    3) 扩展allowed_dirs为全向，设quota_mode='min'并重置dir_quota_min，重试两种tiling
    唯一解确认后：
    - 若 quota_mode == 'exact'，将唯一解的方向使用计数写入 rule_pack['dir_quota_exact']
    - 若 quota_mode == 'min'，保持原最小配额
    返回：由 int 与 'X' 组成的矩阵；失败返回 None（尽量避免）。
    """
    if n < 3:
        n = 5
    if max_seg_len < 2:
        max_seg_len = 3

    allowed_dirs = list(rule_pack.get('allowed_dirs', ['U', 'D', 'L', 'R']))
    tiling = rule_pack.get('tiling', 'H')
    policy = rule_pack.get('value_policy', 'none')
    quota_min = dict(rule_pack.get('dir_quota_min', {'U': 0, 'D': 0, 'L': 0, 'R': 0}))
    quota_mode = rule_pack.get('quota_mode', 'min')

    # 首选当前 tiling
    val_filter_main = _build_val_filter(tiling, allowed_dirs, policy)
    grid = _attempt_build(n, max_seg_len, rule_pack, tiling, val_filter_main, quota_mode, quota_min, tries=40, solve_t=12.0)
    if grid is not None:
        return grid

    # 尝试对向 tiling
    alt = 'V' if tiling == 'H' else 'H'
    val_filter_alt = _build_val_filter(alt, allowed_dirs, policy)
    grid = _attempt_build(n, max_seg_len, rule_pack, alt, val_filter_alt, quota_mode, quota_min, tries=40, solve_t=12.0)
    if grid is not None:
        rule_pack['tiling'] = alt
        return grid

    # 放宽value_policy为 'none'
    policy_relaxed = 'none'
    val_filter_main = _build_val_filter(tiling, allowed_dirs, policy_relaxed)
    grid = _attempt_build(n, max_seg_len, rule_pack, tiling, val_filter_main, quota_mode, quota_min, tries=32, solve_t=12.0)
    if grid is not None:
        rule_pack['value_policy'] = policy_relaxed
        return grid
    val_filter_alt = _build_val_filter(alt, allowed_dirs, policy_relaxed)
    grid = _attempt_build(n, max_seg_len, rule_pack, alt, val_filter_alt, quota_mode, quota_min, tries=32, solve_t=12.0)
    if grid is not None:
        rule_pack['tiling'] = alt
        rule_pack['value_policy'] = policy_relaxed
        return grid

    # 扩展allowed_dirs为全向（已是全向），设quota_mode='min'并重置dir_quota_min
    allowed_dirs_full = ['U', 'D', 'L', 'R']
    rule_pack['allowed_dirs'] = allowed_dirs_full
    rule_pack['quota_mode'] = 'min'
    rule_pack['dir_quota_exact'] = None
    quota_min_new = {'U': 0, 'D': 0, 'L': 0, 'R': 0}
    if tiling == 'H':
        quota_min_new['L'] = 1
        quota_min_new['R'] = 1
    else:
        quota_min_new['U'] = 1
        quota_min_new['D'] = 1
    rule_pack['dir_quota_min'] = quota_min_new

    val_filter_main = _build_val_filter(tiling, allowed_dirs_full, 'none')
    grid = _attempt_build(n, max_seg_len, rule_pack, tiling, val_filter_main, 'min', quota_min_new, tries=36, solve_t=12.0)
    if grid is not None:
        rule_pack['value_policy'] = 'none'
        return grid

    val_filter_alt = _build_val_filter(alt, allowed_dirs_full, 'none')
    grid = _attempt_build(n, max_seg_len, rule_pack, alt, val_filter_alt, 'min', quota_min_new, tries=36, solve_t=12.0)
    if grid is not None:
        rule_pack['tiling'] = alt
        rule_pack['value_policy'] = 'none'
        return grid

    return None

def compute_answer(matrix_rows, rule_pack):
    """
    计算唯一解的箭头填充答案：
    返回不含外层括号的字符串，每行用逗号分隔，行内元素空格分隔。
    """
    cnt, sol = _solve_backtrack(matrix_rows, rule_pack, need_solution=True, max_solutions=2, time_limit_sec=12.0)
    if cnt != 1 or sol is None:
        raise ValueError('Instance is not uniquely solvable')
    if not _check_dir_quota(sol, rule_pack):
        raise ValueError('Solution violates direction quota policy')
    n = len(matrix_rows)
    arrows = [['' for _ in range(n)] for _ in range(n)]
    for r in range(n):
        for c in range(n):
            v = matrix_rows[r][c]
            if isinstance(v, int):
                arrows[r][c] = str(v)
    for _, (dkey, path) in sol.items():
        arrow_char = DIRS[dkey][2]
        for (r, c) in path:
            arrows[r][c] = arrow_char
    rows = []
    for r in range(n):
        row_str = ' '.join(arrows[r][c] for c in range(n))
        rows.append(row_str)
    return ','.join(rows)

def format_double_brackets(ans):
    """
    外层包装为[[...]]格式。
    """
    return f'[[{ans}]]'

def rows_to_str(matrix_rows):
    """
    将矩阵转为题面展示字符串：
    - 行内元素空格分隔
    - 行与行之间用逗号分隔（不带空格）
    """
    if matrix_rows is None:
        raise ValueError('Matrix generation failed')
    rows = []
    for row in matrix_rows:
        rows.append(' '.join(str(c) for c in row))
    return ','.join(rows)