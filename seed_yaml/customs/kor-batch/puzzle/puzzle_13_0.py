# puzzle_13_0.py
import random

def format_grid_bracketed(grid):
    """
    将完整答案网格格式化为双方括号包裹、行用逗号分隔、行内以空格分隔的字符串。
    例如：[[1 2,3 4]]
    """
    rows = [' '.join(str(x) for x in row) for row in grid]
    return '[[' + ','.join(rows) + ']]'


def _rotate90(grid):
    n = len(grid)
    # 顺时针旋转90度
    new_g = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            new_g[c][n - 1 - r] = grid[r][c]
    return new_g


def _flip_h(grid):
    # 水平翻转（左右镜像）
    return [list(reversed(row)) for row in grid]


def gen_snake_hamiltonian(n, base_dir, rotation, flip_code):
    """
    生成一种确定可行的哈密顿路径网格（蛇形走法），再做旋转/翻转，得到丰富变体。
    base_dir: 0 表示首行从左到右，1 表示首行从右到左
    rotation: 旋转次数（0,1,2,3）分别对应 0/90/180/270 度
    flip_code: 0 不翻转；1 水平翻转
    返回：二维列表 grid，grid[r][c] = 该格的数字（1..n*n）
    """
    grid = [[0] * n for _ in range(n)]
    num = 1
    # 基础蛇形
    for r in range(n):
        left_to_right = ((r % 2 == 0) and base_dir == 0) or ((r % 2 == 1) and base_dir == 1)
        if left_to_right:
            for c in range(n):
                grid[r][c] = num
                num += 1
        else:
            for c in range(n - 1, -1, -1):
                grid[r][c] = num
                num += 1
    # 旋转
    rot = rotation % 4
    for _ in range(rot):
        grid = _rotate90(grid)
    # 水平翻转
    if flip_code == 1:
        grid = _flip_h(grid)
    return grid


def _num_pos_map(grid):
    """返回 num->(r,c) 的映射（0-based）。"""
    n = len(grid)
    pos = {}
    for r in range(n):
        for c in range(n):
            pos[grid[r][c]] = (r, c)
    return pos


def _compute_turn_indices(pos_by_num, n):
    """
    计算路径中方向变化的拐点下标集合（返回数字集合）。
    若 num-1 -> num -> num+1 的方向不一致，则 num 为转折点。
    """
    turns = set()
    max_num = n * n
    for k in range(2, max_num):
        r1, c1 = pos_by_num[k - 1]
        r2, c2 = pos_by_num[k]
        r3, c3 = pos_by_num[k + 1]
        dr1, dc1 = (r2 - r1), (c2 - c1)
        dr2, dc2 = (r3 - r2), (c3 - c2)
        if dr1 != dr2 or dc1 != dc2:
            turns.add(k)
    return turns


def select_givens(grid, n, ratio_percent, policy_code):
    """
    从答案网格抽取给定数（num,r,c）列表，0-based 行列。
    - 必含端点（1 和 n*n）、中点（(n*n+1)//2）
    - 优先加入若干转折点
    - 视策略加入每行/每列代表点或等间距数字
    - 最后随机补齐到目标数量
    """
    assert 5 <= n <= 12, "n out of designed range"
    pos = _num_pos_map(grid)
    max_num = n * n
    target = max(int((max_num * ratio_percent + 99) // 100), n + 3)
    target = min(target, max_num - 2)

    picks = set()
    # 端点与中点
    picks.add(1)
    picks.add(max_num)
    picks.add((max_num + 1) // 2)

    # 转折点优先（但不超过目标的约三分之一）
    turns = list(_compute_turn_indices(pos, n))
    random.shuffle(turns)
    limit_turns = max(target // 3, n // 3)
    for t in turns[:limit_turns]:
        picks.add(t)
        if len(picks) >= target:
            break

    if len(picks) < target:
        if policy_code % 3 == 0:
            # 策略0：每行挑一个最靠左或最靠右的数（增强行约束）
            for r in range(n):
                row_nums = [(grid[r][c], r, c) for c in range(n)]
                candidates = [row_nums[0][0], row_nums[-1][0]]
                picks.add(random.choice(candidates))
                if len(picks) >= target:
                    break
        elif policy_code % 3 == 1:
            # 策略1：等间隔采样
            step = max(2, n // 2)
            for k in range(1, max_num + 1, step):
                picks.add(k)
                if len(picks) >= target:
                    break
        else:
            # 策略2：每列挑一个最上或最下（增强列约束）
            for c in range(n):
                col_nums = [(grid[r][c], r, c) for r in range(n)]
                candidates = [col_nums[0][0], col_nums[-1][0]]
                picks.add(random.choice(candidates))
                if len(picks) >= target:
                    break

    # 补齐
    if len(picks) < target:
        pool = list(range(1, max_num + 1))
        random.shuffle(pool)
        for k in pool:
            picks.add(k)
            if len(picks) >= target:
                break

    # 生成三元组
    res = []
    for num in sorted(picks):
        r, c = pos[num]
        res.append((num, r, c))
    return res


def render_partial_grid(n, givens):
    """
    将部分给定数字渲染为题面文本：X 表示空格
    返回多行字符串，每行元素以空格分隔。
    """
    m = {}
    for num, r, c in givens:
        m[(r, c)] = num
    lines = []
    for r in range(n):
        row_cells = []
        for c in range(n):
            if (r, c) in m:
                row_cells.append(str(m[(r, c)]))
            else:
                row_cells.append('X')
        lines.append(' '.join(row_cells))
    return '\n'.join(lines)


# ============================
# 扩展：规则候选与规则文本渲染（轴向、非局部、棋盘色、边界）
# ============================
def get_h_pairs(grid):
    """返回必须水平相邻的连续对的候选列表（k 表示 k 与 k+1）。"""
    pos = _num_pos_map(grid)
    n = len(grid)
    max_num = n * n
    res = []
    for k in range(1, max_num):
        r1, c1 = pos[k]
        r2, c2 = pos[k + 1]
        if r1 == r2:
            res.append(k)
    return res


def get_v_pairs(grid):
    """返回必须垂直相邻的连续对的候选列表（k 表示 k 与 k+1）。"""
    pos = _num_pos_map(grid)
    n = len(grid)
    max_num = n * n
    res = []
    for k in range(1, max_num):
        r1, c1 = pos[k]
        r2, c2 = pos[k + 1]
        if c1 == c2:
            res.append(k)
    return res


def get_turn_indices(grid):
    """返回转折点候选列表（数字 k，表示在 k 处方向发生改变）。"""
    pos = _num_pos_map(grid)
    return sorted(list(_compute_turn_indices(pos, len(grid))))


def choose_axis_hints(h_pairs, v_pairs, n, level):
    """
    选择若干水平/垂直方向提示。
    level: 0 少量，1 中等，2 较多
    返回 (h_list, v_list)
    """
    base_h = max(1, n // 3)  # 下调基础规模
    base_v = max(1, n // 4)
    mult = [1, 2, 3][level]
    h_cnt = min(len(h_pairs), base_h * mult)
    v_cnt = min(len(v_pairs), base_v * mult)
    random.shuffle(h_pairs)
    random.shuffle(v_pairs)
    return (sorted(h_pairs[:h_cnt]), sorted(v_pairs[:v_cnt]))


def choose_turn_hints(turns, n, level):
    """
    选择若干转折点提示。
    level: 0 少量，1 中等，2 较多
    """
    base_t = max(1, n // 3)  # 下调基础规模
    mult = [1, 1, 2][level]
    t_cnt = min(len(turns), base_t * mult)
    turns = list(turns)
    random.shuffle(turns)
    return sorted(turns[:t_cnt])


def get_mid_hint(grid, mode):
    """
    返回中点提示：(is_row, idx)
    mode: 0 表示给出行，1 表示给出列
    """
    pos = _num_pos_map(grid)
    n = len(grid)
    m = (n * n + 1) // 2
    r, c = pos[m]
    if mode % 2 == 0:
        return (True, r)
    else:
        return (False, c)


def rand_bool(p):
    """以概率 p 返回 True。"""
    return random.random() < max(0.0, min(1.0, p))


def get_row_gap_pairs(grid, min_gap=2):
    """
    返回若干非连续但同一行的成对数字 (a, b)，其中 b = a + gap 且 gap >= min_gap。
    """
    pos = _num_pos_map(grid)
    n = len(grid)
    max_num = n * n
    res = []
    # 适度收集，避免过量
    for gap in range(min_gap, max(3, n)):  # gap范围随n扩展
        for a in range(1, max_num - gap + 1):
            b = a + gap
            if pos[a][0] == pos[b][0]:
                res.append((a, b))
    return res


def get_col_gap_pairs(grid, min_gap=2):
    """
    返回若干非连续但同一列的成对数字 (a, b)，其中 b = a + gap 且 gap >= min_gap。
    """
    pos = _num_pos_map(grid)
    n = len(grid)
    max_num = n * n
    res = []
    for gap in range(min_gap, max(3, n)):
        for a in range(1, max_num - gap + 1):
            b = a + gap
            if pos[a][1] == pos[b][1]:
                res.append((a, b))
    return res


def choose_nonlocal_hints(row_pairs, col_pairs, n, level):
    """
    从非连续同一行/列候选中，选择适量提示。
    过滤包含端点的对，避免直接锁定端点路径。
    返回 (row2_list, col2_list)
    """
    max_num = n * n
    row_pairs = [(a, b) for (a, b) in row_pairs if a != 1 and b != max_num]
    col_pairs = [(a, b) for (a, b) in col_pairs if a != 1 and b != max_num]
    # 控制规模：随 n 和 level 增加，但不过量
    base = max(2, n // 3)
    mult = [1, 2, 3][level]
    r_cnt = min(len(row_pairs), base * mult)
    c_cnt = min(len(col_pairs), base * mult)
    random.shuffle(row_pairs)
    random.shuffle(col_pairs)
    row2 = sorted(row_pairs[:r_cnt])
    col2 = sorted(col_pairs[:c_cnt])
    return (row2, col2)


def get_edge_nums(grid):
    """
    返回位于边界的数字列表（边界指行号或列号为0或n-1）。
    """
    n = len(grid)
    pos = _num_pos_map(grid)
    res = []
    for k in range(1, n * n + 1):
        r, c = pos[k]
        if r == 0 or c == 0 or r == n - 1 or c == n - 1:
            res.append(k)
    return res


def choose_edge_hints(edge_nums, n, level):
    """
    从边界数字中选择适量必须在边界的数字。
    """
    base = max(1, n // 3)  # 下调基础规模
    mult = [1, 2, 3][level]
    cnt = min(len(edge_nums), base * mult)
    picks = list(edge_nums)
    random.shuffle(picks)
    return sorted(picks[:cnt])


def choose_parity_hints(grid, n, level):
    """
    棋盘色提示：选择若干数字必须位于黑格或白格。
    黑格定义为行加列为偶数；白格为行加列为奇数。
    返回 (parity_set, parity_value)
    parity_value: 0 表示黑格，1 表示白格。
    """
    pos = _num_pos_map(grid)
    blacks = []
    whites = []
    for k in range(1, n * n + 1):
        r, c = pos[k]
        if ((r + c) % 2) == 0:
            blacks.append(k)
        else:
            whites.append(k)
    # 选择哪一种格子
    parity_value = random.choice([0, 1])
    pool = blacks if parity_value == 0 else whites
    base = max(2, n // 3)  # 下调基础规模
    mult = [1, 2, 3][level]
    cnt = min(len(pool), base * mult)
    picks = list(pool)
    random.shuffle(picks)
    parity_set = sorted(picks[:cnt])
    return (parity_set, parity_value)


def render_rule_lines(h_list, v_list, t_list, corner1_enabled, cornerN_enabled, is_mid_row, mid_idx, n,
                      row2_list, col2_list, parity_set, parity_value, edge_list):
    """
    生成规则文本，避免使用英文引号与花括号。
    规则说明尽量通俗易懂，并解释棋盘黑白格的定义。
    """
    lines = []
    # 轴向相邻约束
    if h_list:
        lines.append('以下连续对必须在同一行')
        pairs = ['{}-{}'.format(k, k + 1) for k in h_list]
        lines.append('同一行连续对为 ' + ' '.join(pairs))
    if v_list:
        lines.append('以下连续对必须在同一列')
        pairs = ['{}-{}'.format(k, k + 1) for k in v_list]
        lines.append('同一列连续对为 ' + ' '.join(pairs))
    # 转折点
    if t_list:
        lines.append('以下数字为转折点其含义是该数字的前后两个步方向不同')
        lines.append('转折点为 ' + ' '.join(str(x) for x in t_list))
    # 边界端点提示
    if corner1_enabled:
        lines.append('数字1位于四个角之一')
    if cornerN_enabled:
        lines.append('数字' + str(n * n) + '位于四个角之一')
    # 中点提示
    m = (n * n + 1) // 2
    if is_mid_row:
        lines.append('中点数字' + str(m) + '位于第' + str(mid_idx + 1) + '行')
    else:
        lines.append('中点数字' + str(m) + '位于第' + str(mid_idx + 1) + '列')
    # 非局部行列对约束
    if row2_list:
        lines.append('以下成对数字虽然并非连续但位于同一行')
        lines.append('同一行成对为 ' + ' '.join(['{}-{}'.format(a, b) for a, b in row2_list]))
    if col2_list:
        lines.append('以下成对数字虽然并非连续但位于同一列')
        lines.append('同一列成对为 ' + ' '.join(['{}-{}'.format(a, b) for a, b in col2_list]))
    # 棋盘色提示
    if parity_set:
        lines.append('棋盘黑白格定义为行加列为偶数的格为黑格奇数的格为白格')
        if parity_value == 0:
            lines.append('下列数字位于黑格 ' + ' '.join(str(x) for x in parity_set))
        else:
            lines.append('下列数字位于白格 ' + ' '.join(str(x) for x in parity_set))
    # 边界提示
    if edge_list:
        lines.append('下列数字位于棋盘边界格边界指最上行最下行最左列最右列')
        lines.append('边界数字为 ' + ' '.join(str(x) for x in edge_list))
    return '\n'.join(lines)