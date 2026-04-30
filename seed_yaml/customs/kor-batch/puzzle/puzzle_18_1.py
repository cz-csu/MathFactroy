# filename: puzzle_18_5.py
import random
from typing import List, Tuple, Optional, Set, Dict, Any

# -------------------------
# Utility random generators
# -------------------------
def assign_random_dirs(k: int) -> List[str]:
    """
    为 k 个数字格随机分配箭头方向，方向集为 ['U', 'D', 'L', 'R']。
    返回方向列表，长度为 k，顺序与数字格列表一致。
    """
    dirs = ['U', 'D', 'L', 'R']
    return [random.choice(dirs) for _ in range(k)]

def gen_num_count(rows: int, cols: int) -> int:
    """
    根据棋盘面积生成数字格数量，避免过密或过疏。
    返回一个在合理范围内的整数。
    策略：随机取值，范围约为面积的 1/8 到 1/5。
    """
    total = rows * cols
    low = max(3, total // 8)
    high = max(4, total // 5)
    if low > high:
        low, high = high, low
    return random.randint(low, high)

# -------------------------
# Board construction
# -------------------------
def generate_board(rows: int, cols: int, num_count: int, min_val: int, max_val: int) -> List[List[Optional[int]]]:
    """
    随机生成一个 rows x cols 的棋盘：
    - 共 num_count 个数字格，值在 [min_val, max_val] 内（含端点），可重复
    - 其余为 None 表示空白格
    - 数字格位置不重复
    """
    total = rows * cols
    num_count = max(1, min(num_count, total - 1))  # 至少1个，最多留1个空格
    all_indices = list(range(total))
    random.shuffle(all_indices)
    picks = all_indices[:num_count]
    board = [[None for _ in range(cols)] for __ in range(rows)]
    for idx in picks:
        r = idx // cols
        c = idx % cols
        board[r][c] = random.randint(min_val, max_val)
    return board

# -------------------------
# Board utilities
# -------------------------
def extract_numbers(board: List[List[Optional[int]]]) -> List[Tuple[int, int, int]]:
    """
    按行优先顺序提取所有数字格，返回 (r, c, val) 列表。
    """
    nums: List[Tuple[int, int, int]] = []
    for r, row in enumerate(board):
        for c, v in enumerate(row):
            if v is not None:
                nums.append((r, c, int(v)))
    return nums

def count_numbers(board: List[List[Optional[int]]]) -> int:
    """
    统计棋盘中的数字格数量。
    """
    return len(extract_numbers(board))

def format_board(board: List[List[Optional[int]]]) -> str:
    """
    将棋盘转换为可读字符串，空白格显示为 X，行之间用换行分隔，列之间用空格分隔。
    注意 棋盘展示不对是否阻挡做单独标记 若规则视为不阻挡的数字格在展示中仍显示为数字
    """
    lines: List[str] = []
    for row in board:
        items = []
        for v in row:
            if v is None:
                items.append('X')
            else:
                items.append(str(int(v)))
        lines.append(' '.join(items))
    return '\n'.join(lines)

def dirs_to_text(arrow_dirs: List[str]) -> str:
    """
    将方向代码列表转换为中文描述串，方向顺序与数字格读取顺序一致。
    U,D,L,R 分别对应 上,下,左,右。用中文顿号分隔。
    """
    mapping = {'U': '上', 'D': '下', 'L': '左', 'R': '右'}
    return '、'.join([mapping.get(d, '?') for d in arrow_dirs])

def dir_codes_text(arrow_dirs: List[str]) -> str:
    """
    将方向代码列表渲染为无引号的代码序列文本，形如 [U, D, L, R]。
    """
    return '[' + ', '.join(arrow_dirs) + ']'

def coords_list_text(board: List[List[Optional[int]]]) -> str:
    """
    输出数字格坐标阅读顺序列表的文本表示，形如 [[r,c], [r,c], ...]。
    顺序与 extract_numbers 一致。
    """
    coords = [[r, c] for (r, c, _v) in extract_numbers(board)]
    return '[' + ', '.join([f'[{r},{c}]' for r, c in coords]) + ']'

def coords_dirs_text(board: List[List[Optional[int]]], arrow_dirs: List[str]) -> str:
    """
    将数字格坐标与对应方向逐项配对，输出形如 [[[r,c],D], ...] 的文本。
    顺序与 extract_numbers 和 arrow_dirs 一致。
    """
    nums = extract_numbers(board)
    if len(nums) != len(arrow_dirs):
        return '[]'
    pairs = []
    for (r, c, _), d in zip(nums, arrow_dirs):
        pairs.append(f'[[{r},{c}],{d}]')
    return '[' + ', '.join(pairs) + ']'

# -------------------------
# Rule generation and rendering
# -------------------------
def gen_rule_config(min_val: int, max_val: int, rows: int, cols: int) -> Dict[str, Any]:
    """
    生成规则配置：
    - mode: 'next_number' | 'fixed_steps' | 'start_value_steps' | 'second_number'
    - obstacle_threshold: None 表示所有数字格阻挡；否则仅数值 >= 阈值 才阻挡
    - k: 固定步数（当 mode='fixed_steps' 时使用，且 k>=2）
    - row_boosts: 触发加速的行索引集合（至少 2 行，若行数不足则至少 1 行）
    - col_nocount: 不计数的列索引集合（至少 2 列，若列数不足则至少 1 列）
    """
    modes = ['fixed_steps', 'start_value_steps', 'second_number', 'next_number']
    weights = [0.4, 0.3, 0.2, 0.1]
    mode = random.choices(modes, weights=weights, k=1)[0]

    # 阻挡阈值
    obstacle_threshold: Optional[int]
    if random.random() < 0.9:
        obstacle_threshold = random.randint(min_val, max_val)
    else:
        obstacle_threshold = None

    cfg: Dict[str, Any] = {'mode': mode, 'obstacle_threshold': obstacle_threshold}

    if mode == 'fixed_steps':
        max_k = max(2, (max(rows, cols) + 1) // 2)
        cfg['k'] = random.randint(2, max_k)

    # 行加速集
    if rows >= 2:
        rb_min = 2
        rb_max = min(3, rows)
        rb_size = random.randint(rb_min, rb_max)
    else:
        rb_size = 1
    row_indices = list(range(rows))
    random.shuffle(row_indices)
    cfg['row_boosts'] = sorted(row_indices[:rb_size])

    # 列不计数集
    if cols >= 2:
        cn_min = 2
        cn_max = min(3, cols)
        cn_size = random.randint(cn_min, cn_max)
    else:
        cn_size = 1
    col_indices = list(range(cols))
    random.shuffle(col_indices)
    cfg['col_nocount'] = sorted(col_indices[:cn_size])

    return cfg

def _list_to_range_text(sorted_list: List[int]) -> str:
    """
    将排序后的整数列表序列化为中文说明：若为空返回 无 ，否则用逗号分隔。
    """
    if not sorted_list:
        return '无'
    return ', '.join([str(x) for x in sorted_list])

def render_rule_text(rule_config: Dict[str, Any]) -> str:
    """
    根据规则配置生成题面中的规则说明文本。
    不包含任何英文引号。
    """
    mode = rule_config.get('mode')
    threshold = rule_config.get('obstacle_threshold', None)
    row_boosts = rule_config.get('row_boosts', [])
    col_nocount = rule_config.get('col_nocount', [])

    # 阻挡规则文字
    if threshold is None:
        block_text = '所有数字格都视为阻挡会终止路径'
    else:
        block_text = f'仅数值不小于 {threshold} 的数字格视为阻挡其他数字格视为空白格'

    # 模式文字（与实现严格一致）
    if mode == 'next_number':
        mode_text = '从每个数字格按箭头方向出发沿直线行进直到遇到阻挡或回到起点停止路径不包含起点与阻挡的数字格'
    elif mode == 'fixed_steps':
        k = rule_config.get('k', 2)
        mode_text = f'从每个数字格按箭头方向最多前进 {k} 步每步前进后若遇到阻挡的数字格或回到起点则立即停止路径不包含起点与阻挡的数字格'
    elif mode == 'start_value_steps':
        mode_text = '从每个数字格按箭头方向最多前进等于该起点格上数字值的步数每步前进后若遇到阻挡的数字格或回到起点则立即停止路径不包含起点与阻挡的数字格'
    elif mode == 'second_number':
        mode_text = '从每个数字格按箭头方向行进遇到的第一个阻挡数字格被忽略不会计入路径也不会停止在忽略第一个阻挡后继续行进在遇到第二个阻挡或回到起点时停止路径不包含起点与所有阻挡的数字格'
    else:
        mode_text = '从每个数字格按箭头方向出发沿直线行进直到遇到阻挡或回到起点停止路径不包含起点与阻挡的数字格'

    # 行加速与列不计数说明（与实现严格一致）
    rb_text = _list_to_range_text(row_boosts)
    cn_text = _list_to_range_text(col_nocount)
    mix_text = (
        f'每次行动的处理顺序为 先执行一次标准前进一步若此时回到起点则立即停止否则若该格为阻挡则按上述模式规则处理若非阻挡则该格视为空白'
        f' 若该格所在列属于集合 C 则该步不计数但可继续行进 然后若该次标准前进后的落点所在行为集合 R 则立即额外前进一格'
        f' 该额外前进不再触发新的额外前进但会计入步数上限若后续新的标准前进再次落在 R 中仍可再次触发'
        f' R 为 {rb_text} C 为 {cn_text} 行与列编号从 0 开始'
    )

    # 展示与统计一致性补充
    note_text = '依规则不视为阻挡的数字格在行进与统计中等同空白格仅在棋盘展示中显示为数字'

    return f'{block_text} 具体行进规则为 {mode_text} 另外 {mix_text} {note_text}'

# -------------------------
# Torus walking and answer (generalized)
# -------------------------
def _delta(dir_code: str) -> Tuple[int, int]:
    """将方向代码映射为坐标增量。"""
    if dir_code == 'U':
        return (-1, 0)
    if dir_code == 'D':
        return (1, 0)
    if dir_code == 'L':
        return (0, -1)
    if dir_code == 'R':
        return (0, 1)
    raise ValueError(f'Invalid dir_code: {dir_code}')

def _is_blocker(board: List[List[Optional[int]]], r: int, c: int, threshold: Optional[int]) -> bool:
    """
    判断 (r, c) 是否为阻挡的数字格。
    threshold=None 表示所有数字格阻挡；否则仅数值 >= threshold 才阻挡。
    被视为空白的数字格在展示中仍显示数值 但在统计与行进时视为可通过且计数
    """
    v = board[r][c]
    if v is None:
        return False
    if threshold is None:
        return True
    return int(v) >= int(threshold)

def generalized_walk(board: List[List[Optional[int]]],
                     start_r: int, start_c: int,
                     dir_code: str,
                     rule_config: Dict[str, Any]) -> List[Tuple[int, int]]:
    """
    通用行进：
    - 环面坐标
    - 根据 rule_config 的 mode、obstacle_threshold、row_boosts、col_nocount 计算路径
    - 路径仅包含经过的空白格坐标，不包含起点与阻挡数字格
    - 若某数字格依规则不视为阻挡 则在统计与行进时等同空白格
    - second_number 模式下忽略的第一个阻挡不计入路径但落点依然有效 可触发行加速
    - 每一步处理顺序与 render_rule_text 描述一致
    """
    rows = len(board)
    cols = len(board[0]) if rows > 0 else 0
    dr, dc = _delta(dir_code)
    path: List[Tuple[int, int]] = []
    r, c = start_r, start_c

    mode = rule_config.get('mode', 'next_number')
    threshold = rule_config.get('obstacle_threshold', None)
    row_boosts: List[int] = rule_config.get('row_boosts', [])
    col_nocount: List[int] = rule_config.get('col_nocount', [])

    k_fixed = int(rule_config.get('k', 0)) if mode == 'fixed_steps' else 0
    skip_blockers = 1 if mode == 'second_number' else 0
    if mode == 'start_value_steps':
        start_val = board[start_r][start_c]
        max_steps = int(start_val) if start_val is not None else 0
    elif mode == 'fixed_steps':
        max_steps = k_fixed
    else:
        max_steps = None  # 不限制步数

    steps_done = 0

    def step_once(cur_r: int, cur_c: int) -> Tuple[Optional[int], Optional[int], bool]:
        """
        执行一次标准前进一步：
        返回 (nr, nc, stopped) 若停止则 stopped=True，nr,nc 可为 None。
        先判断是否回到起点；再判断阻挡（含可忽略一次的情形）；非阻挡则按列不计数规则决定是否计数。
        """
        nonlocal skip_blockers
        nr = (cur_r + dr) % rows
        nc = (cur_c + dc) % cols
        # 回到起点则结束
        if nr == start_r and nc == start_c:
            return None, None, True
        blocker = _is_blocker(board, nr, nc, threshold)
        if blocker:
            if skip_blockers > 0:
                # 忽略一个阻挡，继续前进（不加入阻挡格）
                skip_blockers -= 1
                return nr, nc, False
            else:
                # 阻挡生效，停止（不加入阻挡格）
                return None, None, True
        else:
            # 空白格（含依规则不阻挡的数字格）是否计入
            if nc not in col_nocount:
                path.append((nr, nc))
            return nr, nc, False

    while True:
        nr, nc, stopped = step_once(r, c)
        if stopped:
            break
        r, c = nr, nc
        steps_done += 1
        if max_steps is not None and steps_done >= max_steps:
            break

        # 行加速：仅在一次标准前进后立即触发一次，额外步本身不再触发新的额外前进
        if r in row_boosts:
            nr2, nc2, stopped2 = step_once(r, c)
            if stopped2:
                break
            r, c = nr2, nc2
            steps_done += 1
            if max_steps is not None and steps_done >= max_steps:
                break

    return path

def _union_visited(board: List[List[Optional[int]]],
                   arrow_dirs: List[str],
                   rule_config: Dict[str, Any]) -> Set[Tuple[int, int]]:
    """
    计算所有路径的空白格并集坐标集合。
    """
    nums = extract_numbers(board)
    if len(nums) != len(arrow_dirs):
        raise ValueError('arrow_dirs length mismatch with number cells')
    visited: Set[Tuple[int, int]] = set()
    for (r, c, _v), d in zip(nums, arrow_dirs):
        path = generalized_walk(board, r, c, d, rule_config)
        for pos in path:
            visited.add(pos)
    return visited

def compute_answer(board: List[List[Optional[int]]],
                   arrow_dirs: List[str],
                   rule_config: Dict[str, Any]) -> int:
    """
    计算所有箭头经过的不同空白格数量。
    """
    visited = _union_visited(board, arrow_dirs, rule_config)
    return len(visited)

def compute_coords(board: List[List[Optional[int]]],
                   arrow_dirs: List[str],
                   rule_config: Dict[str, Any]) -> List[List[int]]:
    """
    计算所有箭头经过的不同空白格坐标列表，按行升序再按列升序输出。
    返回 [[r, c], ...] 的列表。
    """
    visited = _union_visited(board, arrow_dirs, rule_config)
    sorted_pts = sorted(list(visited), key=lambda x: (x[0], x[1]))
    return [[r, c] for (r, c) in sorted_pts]

# -------------------------
# Validation for nontriviality gate
# -------------------------
def validate_puzzle(board: List[List[Optional[int]]],
                    arrow_dirs: List[str],
                    rule_config: Dict[str, Any]) -> bool:
    """
    验证题目不至于过于简单且具备多步推演特征：
    - 合法性检查：arrow_dirs 数量与数字格数量相同
    - 至少两个箭头路径非空
    - 联合访问的空白格数量 > 0
    - 联合访问数 < 各路径长度之和（存在重叠，避免直接相加即可得）
    - 覆盖至少两个不同行且至少两列（避免过窄或过短路径）
    - 特殊模式下仍需满足上述复杂性
    """
    nums = extract_numbers(board)
    if len(nums) != len(arrow_dirs):
        return False

    paths: List[List[Tuple[int, int]]] = []
    non_empty = 0
    for (r, c, _), d in zip(nums, arrow_dirs):
        p = generalized_walk(board, r, c, d, rule_config)
        paths.append(p)
        if len(p) > 0:
            non_empty += 1

    unique_visited: Set[Tuple[int, int]] = set()
    total_len = 0
    for p in paths:
        total_len += len(p)
        unique_visited.update(p)

    if len(unique_visited) <= 0:
        return False
    if non_empty < 2:
        return False
    if len(unique_visited) >= total_len and total_len > 0:
        # 没有重叠，直接相加即可得到答案，降低了推理复杂度
        return False

    rows_cov = {r for (r, c) in unique_visited}
    cols_cov = {c for (r, c) in unique_visited}
    if len(rows_cov) < 2 or len(cols_cov) < 2:
        return False

    # start_value_steps 模式合理性校验：避免全部 0
    if rule_config.get('mode') == 'start_value_steps':
        zeros = 0
        for (_r, _c, v) in nums:
            if v is None or int(v) == 0:
                zeros += 1
        if zeros >= len(nums):
            return False

    return True

# -------------------------
# Uniqueness validation (relaxed but strong)
# -------------------------
def validate_uniqueness(board: List[List[Optional[int]]],
                        arrow_dirs: List[str],
                        rule_config: Dict[str, Any]) -> bool:
    """
    放宽但仍较强的唯一性验证：
    1) 单点扰动：对每个位置尝试替换为另外三个方向，
       - 统计能改变并集的位置数量 change_positions
       - 允许少量固定位点（任何替换都不改变并集），invariance_count 上限为 k//4
       - 要求 change_positions >= ceil(0.6*k)
    2) 双点扰动随机采样：采样若干对位置，至少一次改变并集
    3) 小比例多点扰动随机采样：至少一次改变并集
    """
    base_set = _union_visited(board, arrow_dirs, rule_config)
    dirs = ['U', 'D', 'L', 'R']
    k = len(arrow_dirs)

    # 1) 单点扰动统计
    change_positions = 0
    invariance_count = 0
    for i in range(k):
        ori = arrow_dirs[i]
        alt_dirs = [d for d in dirs if d != ori]
        changed_any = False
        unchanged_any = False
        for d in alt_dirs:
            mutated = list(arrow_dirs)
            mutated[i] = d
            try:
                new_set = _union_visited(board, mutated, rule_config)
            except Exception:
                continue
            if new_set == base_set:
                unchanged_any = True
            else:
                changed_any = True
        if changed_any:
            change_positions += 1
        if unchanged_any and not changed_any:
            invariance_count += 1

    min_change_needed = max(1, (6 * k + 9) // 10)  # 约 60% 的位置需可改变并集
    max_invariance_allowed = k // 4
    if change_positions < min_change_needed:
        return False
    if invariance_count > max_invariance_allowed:
        return False

    # 2) 双点扰动随机采样（减少采样强度，至少一次改变并集）
    if k >= 2:
        pair_trials = min(12, max(2, k))
        pair_change_ok = False
        for _ in range(pair_trials):
            i, j = random.sample(range(k), 2)
            mi = random.choice([d for d in dirs if d != arrow_dirs[i]])
            mj = random.choice([d for d in dirs if d != arrow_dirs[j]])
            mutated = list(arrow_dirs)
            mutated[i] = mi
            mutated[j] = mj
            try:
                new_set = _union_visited(board, mutated, rule_config)
            except Exception:
                continue
            if new_set != base_set:
                pair_change_ok = True
                break
        if not pair_change_ok:
            return False

    # 3) 多点扰动随机采样（至少一次改变并集）
    multi_trials = 6
    multi_change_ok = False
    for _ in range(multi_trials):
        mutated = list(arrow_dirs)
        m = max(2, max(1, int(round(0.1 * k))))
        idxs = random.sample(range(k), min(m, k))
        for t in idxs:
            mutated[t] = random.choice([d for d in dirs if d != mutated[t]])
        try:
            new_set = _union_visited(board, mutated, rule_config)
        except Exception:
            continue
        if new_set != base_set:
            multi_change_ok = True
            break
    if not multi_change_ok:
        return False

    return True

# -------------------------
# Guided direction generation with validation
# -------------------------
def _make_balanced_dirs(k: int) -> List[str]:
    """
    构造一个包含四种方向均衡分布的初始方向列表，打破对称性。
    """
    base = ['U', 'D', 'L', 'R']
    q = k // 4
    rem = k - 4 * q
    dirs = []
    for d in base:
        dirs.extend([d] * q)
    dirs.extend(random.sample(base, rem))
    random.shuffle(dirs)
    return dirs

def gen_valid_dirs(board: List[List[Optional[int]]],
                   rule_config: Dict[str, Any],
                   tries: int = 2000) -> List[str]:
    """
    生成满足复杂度与唯一性的箭头方向列表：
    - 周期性采用均衡初始值，其余采用随机
    - 局部微调提升成功率
    - 使用放宽但仍强的 validate_uniqueness 判定
    若多次尝试后仍未找到，抛出异常促使框架整体重试。
    """
    k = count_numbers(board)
    if k <= 0:
        raise ValueError('No number cells on board')

    for t in range(tries):
        # 周期性采用均衡初始值，其余采用随机
        if t % 5 == 0:
            dirs = _make_balanced_dirs(k)
        else:
            dirs = assign_random_dirs(k)

        # 局部扰动提升成功率
        for _ in range(120):
            try:
                ok_complex = validate_puzzle(board, dirs, rule_config)
            except Exception:
                ok_complex = False
            if ok_complex and validate_uniqueness(board, dirs, rule_config):
                return dirs
            # 随机挑一个位置微调方向
            i = random.randrange(k)
            choices = ['U', 'D', 'L', 'R']
            choices.remove(dirs[i])
            dirs[i] = random.choice(choices)

    raise ValueError(f'Failed to generate valid unique directions after {tries} attempts')