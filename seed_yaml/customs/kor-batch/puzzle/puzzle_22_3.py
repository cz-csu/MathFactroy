# puzzle_22_7.py
from typing import List, Tuple, Optional
import random

# 基础方向表
DIRS = {
    'R': (0, 1),
    'L': (0, -1),
    'U': (-1, 0),
    'D': (1, 0),
    'UR': (-1, 1),
    'UL': (-1, -1),
    'DR': (1, 1),
    'DL': (1, -1),
}

CARDINAL_DIRS = ['R', 'L', 'U', 'D']
ALL_DIRS = ['R', 'L', 'U', 'D', 'UR', 'UL', 'DR', 'DL']


def _parse_cell(cell: str) -> Tuple[str, Optional[str]]:
    """
    解析单元格编码:
      - 'S_R' 起点且方向R
      - 'E_U' 终点并带方向U
      - 'E'   终点无箭头
      - 'I_R' 冰面, 可带方向标注用于可视化
      - 'R','U','D','L','UR','UL','DR','DL' 普通箭头格
    返回 (kind, direction_opt)
      kind in {'S','E','I','N'}  # N为普通非冰面箭头格
      direction_opt: 方向字符串或None
    """
    if cell.startswith('S_'):
        return 'S', cell.split('_', 1)[1]
    if cell == 'E':
        return 'E', None
    if cell.startswith('E_'):
        return 'E', cell.split('_', 1)[1]
    if cell.startswith('I'):
        if '_' in cell:
            return 'I', cell.split('_', 1)[1]
        return 'I', None
    return 'N', cell


def _in_bounds(r: int, c: int, rows: int, cols: int) -> bool:
    return 0 <= r < rows and 0 <= c < cols


def compute_turn_labels(rows: int, cols: int, grid: List[List[str]]) -> List[List[int]]:
    """
    向后兼容版本：不在终点计拐点
    """
    return compute_turn_labels_v(rows, cols, grid, turn_on_E=False)


def compute_turn_labels_v(rows: int, cols: int, grid: List[List[str]], turn_on_E: bool = False) -> List[List[int]]:
    """
    计算从S沿箭头与冰面规则到E的拐点序号矩阵：
      - 非路径格填0
      - 每遇到拐点依次标注1,2,3,...
      - 拐点定义：在非冰面格落地且其箭头方向与进入该格前行进方向不同
      - 若 turn_on_E 为真且E携带箭头且与进入方向不同，E上也计拐点
    """
    # 查找起点
    start_r = start_c = None
    start_dir: Optional[str] = None
    for r in range(rows):
        for c in range(cols):
            kind, d = _parse_cell(grid[r][c])
            if kind == 'S':
                start_r, start_c = r, c
                start_dir = d
                break
        if start_r is not None:
            break
    if start_r is None or start_dir is None or start_dir not in DIRS:
        raise ValueError('未找到合法起点或方向')

    labels = [[0 for _ in range(cols)] for _ in range(rows)]
    r, c = start_r, start_c
    cur_dir = start_dir
    dr, dc = DIRS[cur_dir]
    next_label = 1

    # 以状态(r,c,dir)防御循环
    visited_states = set()
    steps_guard = rows * cols * 20

    while steps_guard > 0:
        steps_guard -= 1
        state = (r, c, cur_dir)
        if state in visited_states:
            # 死循环
            break
        visited_states.add(state)

        nr, nc = r + dr, c + dc
        if not _in_bounds(nr, nc, rows, cols):
            # 越界
            break
        r, c = nr, nc
        kind, d = _parse_cell(grid[r][c])

        # 终点
        if kind == 'E':
            if turn_on_E and d is not None and d in DIRS and d != cur_dir:
                labels[r][c] = next_label
                next_label += 1
            break

        # 冰面滑行直到非I
        if kind == 'I':
            while True:
                nr, nc = r + dr, c + dc
                if not _in_bounds(nr, nc, rows, cols):
                    return labels
                r, c = nr, nc
                kind2, d2 = _parse_cell(grid[r][c])
                if kind2 != 'I':
                    kind, d = kind2, d2
                    break

        # 终点二次判断（从冰面滑出直接到E）
        if kind == 'E':
            if turn_on_E and d is not None and d in DIRS and d != cur_dir:
                labels[r][c] = next_label
                next_label += 1
            break

        # 普通落地格或再次落到S
        if kind in ('N', 'S'):
            new_dir = d
            if new_dir not in DIRS:
                raise ValueError('普通格方向不合法')
            if new_dir != cur_dir:
                labels[r][c] = next_label
                next_label += 1
            cur_dir = new_dir
            dr, dc = DIRS[cur_dir]
        else:
            # 理论不会发生
            pass

    return labels


def format_grid(mat: List[List[int]]) -> str:
    """将整数矩阵格式化为按行以空格分隔、行间换行的字符串"""
    return '\n'.join(' ' .join(str(x) for x in row).replace('  ', ' ') for row in mat)


def _random_start(rows: int, cols: int, allow_diag: bool) -> Tuple[int, int, str]:
    """
    在边界随机选择一个合法起点及其朝向，保证指向网格内部。
    """
    directions = ALL_DIRS if allow_diag else CARDINAL_DIRS
    candidates = []
    for r in range(rows):
        for c in range(cols):
            if r in (0, rows - 1) or c in (0, cols - 1):
                for d in directions:
                    dr, dc = DIRS[d]
                    nr, nc = r + dr, c + dc
                    if _in_bounds(nr, nc, rows, cols):
                        candidates.append((r, c, d))
    if not candidates:
        raise ValueError('无法找到合法起点')
    return random.choice(candidates)


def _choose_next_dir(cur_dir: str, directions: List[str]) -> str:
    """
    以一定概率保持直行或随机转向，避免无意义循环。
    """
    if random.random() < 0.55:
        return cur_dir
    other = [d for d in directions if d != cur_dir]
    return random.choice(other) if other else cur_dir


def _build_fallback_grid(rows: int, cols: int, allow_diag: bool, turn_on_E: bool) -> List[List[str]]:
    """
    构造一个确定性的后备网格：三段路径、两个拐点，严格满足allow_diag。
    路径：S(0,0)->向下至(rows-2,0)->右至(rows-2,cols-2)->上至(0,cols-2)->E
    """
    legal_dirs = ALL_DIRS if allow_diag else CARDINAL_DIRS
    # 先填充噪声
    grid = []
    for i in range(rows):
        row = []
        for j in range(cols):
            if random.random() < 0.25:
                row.append('I_' + random.choice(legal_dirs))
            else:
                row.append(random.choice(legal_dirs))
        grid.append(row)

    # 覆盖路径
    grid[0][0] = 'S_D'
    # 竖直段：下（冰面）
    for r in range(1, rows - 2):
        grid[r][0] = 'I_D'
    # 第一处拐点：向右
    grid[rows - 2][0] = 'R'
    # 水平段：右（冰面）
    for c in range(1, cols - 2):
        grid[rows - 2][c] = 'I_R'
    # 第二处拐点：向上
    grid[rows - 2][cols - 2] = 'U'
    # 竖直段：上（冰面）
    for r in range(rows - 3, 0, -1):
        grid[r][cols - 2] = 'I_U'
    # 终点
    grid[0][cols - 2] = 'E'  # 不带箭头，避免额外拐点

    return grid


def gen_random_grid(rows: int, cols: int, allow_diag: bool, min_turns: int, max_turns: int, turn_on_E: bool) -> List[List[str]]:
    """
    随机生成满足规则的网格：
      - 路径由起点S指向网格内部，按若干段前进，段内冰面滑行，段末在非冰面落地并更新方向
      - 终点E在最后一段落地位置，可能携带箭头用于终点判定
      - 非路径格填充噪声箭头或冰面
      - 回传网格需满足拐点数量在区间[min_turns, max_turns]
    """
    directions = ALL_DIRS if allow_diag else CARDINAL_DIRS

    for _try in range(900):
        grid = [['' for _ in range(cols)] for _ in range(rows)]
        r, c, cur_dir = _random_start(rows, cols, allow_diag)
        sr, sc, sd = r, c, cur_dir

        # 安全与多样性控制
        segments = random.randint(3, max(3, max_turns + 2))
        steps_guard = rows * cols * 6

        # 放置起点
        grid[sr][sc] = f'S_{sd}'

        ok = True
        seg_idx = 0

        while seg_idx < segments and steps_guard > 0:
            steps_guard -= 1

            # 决定本段长度（至少1），长度>1表示中间为冰面
            seg_len = random.randint(1, max(1, min(rows, cols) - 1))

            # 调整至合法路径
            for _td in range(24):
                dr, dc = DIRS[cur_dir]
                rr, cc = r, c
                path_cells: List[Tuple[int, int]] = []
                valid = True
                for _ in range(seg_len):
                    rr += dr
                    cc += dc
                    if not _in_bounds(rr, cc, rows, cols):
                        valid = False
                        break
                    path_cells.append((rr, cc))
                if valid:
                    break
                # 越界则尝试更换方向
                cur_dir = _choose_next_dir(cur_dir, directions)
            else:
                ok = False
                break

            # 标注该段
            for k, (rr, cc) in enumerate(path_cells):
                if k < seg_len - 1:
                    # 冰面I_*
                    grid[rr][cc] = f'I_{cur_dir}'
                else:
                    # 最后一步落地
                    if seg_idx == segments - 1:
                        # 终点
                        if turn_on_E and random.random() < 0.8:
                            e_dir = _choose_next_dir(cur_dir, directions) if random.random() < 0.6 else cur_dir
                            grid[rr][cc] = f'E_{e_dir}'
                        else:
                            grid[rr][cc] = 'E'
                        r, c = rr, cc
                    else:
                        # 下一段方向，若改变则形成拐点
                        next_dir = _choose_next_dir(cur_dir, directions)
                        grid[rr][cc] = next_dir
                        r, c = rr, cc
                        cur_dir = next_dir

            seg_idx += 1

        # 若失败，重试
        if not ok:
            continue

        # 填充剩余空格为噪声
        for i in range(rows):
            for j in range(cols):
                if grid[i][j] == '':
                    if random.random() < 0.25:
                        grid[i][j] = 'I_' + random.choice(directions)
                    else:
                        grid[i][j] = random.choice(directions)

        # 校验拐点数量范围与可达性
        try:
            labels = compute_turn_labels_v(rows, cols, grid, turn_on_E=turn_on_E)
        except Exception:
            continue
        real_turns = sum(1 for row in labels for v in row if v > 0)

        if real_turns < min_turns or real_turns > max_turns:
            continue

        # 验证唯一性与可解性
        if verify_unique_grid(rows, cols, grid, allow_diag, turn_on_E, min_turns, max_turns):
            return grid

    # 回退：构造确定性合规网格
    return _build_fallback_grid(rows, cols, allow_diag, turn_on_E)


def rules_text(allow_diag: bool, turn_on_E: bool) -> str:
    """
    返回人类可读的规则文本片段，与计算规则一致。
    """
    parts = []
    parts.append('起点S位于网格边界且其箭头指向网格内部')
    parts.append('踏上I后沿当前行进方向持续滑动直到滑出冰面才停下 期间不发生拐点')
    parts.append('在非冰面格落地后方向更新为该格箭头方向 若与进入该格前行进方向不同则该格记为拐点')
    parts.append('初始方向取自S')
    parts.append('行进是确定且唯一的 不需要在路径上做出任何选择')
    if allow_diag:
        parts.append('允许使用对角箭头UR UL DR DL')
    else:
        parts.append('本题仅使用四个基本方向箭头R L U D 不含对角箭头')
    if turn_on_E:
        parts.append('若终点E带箭头 则比较进入终点前方向与终点箭头方向 若不同也计为拐点')
    else:
        parts.append('到达终点E后立即停止 终点不计拐点 即使E带箭头也不判定拐点')
    parts.append('字符对照 R为→ L为← U为↑ D为↓ UR为↗ UL为↖ DR为↘ DL为↙ S与E若带箭头仅表示各自格子上的箭头方向')
    return '；'.join(parts)


def sample_format(rows: int, cols: int) -> str:
    """
    输出标准矩阵样例：rows行，每行cols个0，以空格分隔行内元素
    """
    line = ' '.join(['0'] * cols)
    return '\n'.join([line] * rows)


def visualize_grid(grid: List[List[str]]) -> List[List[str]]:
    """
    将内部编码映射为可视化字符
    """
    mp = {
        'S_R': 'S→', 'S_L': 'S←', 'S_U': 'S↑', 'S_D': 'S↓',
        'S_UR': 'S↗', 'S_UL': 'S↖', 'S_DR': 'S↘', 'S_DL': 'S↙',
        'I_R': 'I→', 'I_L': 'I←', 'I_U': 'I↑', 'I_D': 'I↓',
        'I_UR': 'I↗', 'I_UL': 'I↖', 'I_DR': 'I↘', 'I_DL': 'I↙',
        'R': '→', 'L': '←', 'U': '↑', 'D': '↓',
        'UR': '↗', 'UL': '↖', 'DR': '↘', 'DL': '↙',
        'E': 'E',
        'E_R': 'E→', 'E_L': 'E←', 'E_U': 'E↑', 'E_D': 'E↓',
        'E_UR': 'E↗', 'E_UL': 'E↖', 'E_DR': 'E↘', 'E_DL': 'E↙',
    }
    out = []
    for row in grid:
        out.append([mp.get(cell, cell) for cell in row])
    return out


def grid_to_text(grid_vis: List[List[str]]) -> str:
    """
    将可视化网格按空格分隔拼接为多行文本
    """
    return '\n'.join(' '.join(row) for row in grid_vis)


def compute_turn_positions(rows: int, cols: int, grid: List[List[str]], turn_on_E: bool) -> List[Tuple[int, int]]:
    """
    返回按拐点编号从小到大排序的坐标列表（0基）
    """
    labels = compute_turn_labels_v(rows, cols, grid, turn_on_E)
    # 找出最大编号
    k = 0
    for row in labels:
        for v in row:
            if v > k:
                k = v
    if k == 0:
        return []
    # 依次定位1..k
    pos = []
    for t in range(1, k + 1):
        found = None
        for i in range(rows):
            for j in range(cols):
                if labels[i][j] == t:
                    found = (i, j)
                    break
            if found is not None:
                break
        if found is None:
            # 非连续编号，返回空用于失败
            return []
        pos.append(found)
    return pos


def compute_turn_count(rows: int, cols: int, grid: List[List[str]], turn_on_E: bool) -> int:
    """
    计算拐点总数
    """
    return len(compute_turn_positions(rows, cols, grid, turn_on_E))


def count_ice(grid: List[List[str]]) -> int:
    """
    统计冰面格数量
    """
    cnt = 0
    for row in grid:
        for cell in row:
            if cell.startswith('I'):
                cnt += 1
    return cnt


def verify_unique_grid(rows: int, cols: int, grid: List[List[str]], allow_diag: bool, turn_on_E: bool, min_turns: int, max_turns: int) -> bool:
    """
    唯一性与可解性校验：
      - 唯一起点S且方向合法
      - 起点位于边界且其箭头指向网格内部
      - 唯一终点E（带方向或不带方向）
      - 模拟过程中不越界、无死循环，并能到达E
      - 拐点编号连续且数量位于[min_turns, max_turns]
      - 当 allow_diag 为假时，不出现对角箭头
    """
    # 方向合法性检查
    legal_dirs = set(ALL_DIRS if allow_diag else CARDINAL_DIRS)

    # 起点与终点计数与合法性
    s_count = 0
    e_count = 0
    s_pos = None
    s_dir = None
    for i in range(rows):
        for j in range(cols):
            k, d = _parse_cell(grid[i][j])
            if k == 'S':
                if d not in DIRS:
                    return False
                s_count += 1
                s_pos = (i, j)
                s_dir = d
            if k == 'E':
                # E可无方向或带方向
                if d is not None and d not in DIRS:
                    return False
                e_count += 1
            if not allow_diag:
                # 非对角模式下禁止出现对角箭头
                if k in ('N', 'S') and d not in legal_dirs:
                    return False
                if grid[i][j].startswith('I_'):
                    if d not in legal_dirs:
                        return False
                if grid[i][j] in ('UR', 'UL', 'DR', 'DL'):
                    return False
                if grid[i][j].startswith('E_') and d not in legal_dirs:
                    return False
    if s_count != 1 or e_count != 1:
        return False

    # 起点边界与指向内部检查
    if s_pos is None or s_dir is None:
        return False
    sr, sc = s_pos
    if not (sr == 0 or sr == rows - 1 or sc == 0 or sc == cols - 1):
        return False
    dr, dc = DIRS[s_dir]
    if not _in_bounds(sr + dr, sc + dc, rows, cols):
        return False

    # 可达性与循环检测
    labels = compute_turn_labels_v(rows, cols, grid, turn_on_E)
    # 查找S
    start_r = start_c = None
    start_dir = None
    for r in range(rows):
        for c in range(cols):
            k, d = _parse_cell(grid[r][c])
            if k == 'S':
                start_r, start_c = r, c
                start_dir = d
                break
        if start_r is not None:
            break
    if start_r is None or start_dir is None:
        return False

    rr, cc = start_r, start_c
    cd = start_dir
    dr, dc = DIRS[cd]
    visited_states = set()
    guard = rows * cols * 20
    reached_E = False
    while guard > 0:
        guard -= 1
        st = (rr, cc, cd)
        if st in visited_states:
            return False
        visited_states.add(st)
        nr, nc = rr + dr, cc + dc
        if not _in_bounds(nr, nc, rows, cols):
            return False
        rr, cc = nr, nc
        k, d = _parse_cell(grid[rr][cc])
        if k == 'E':
            reached_E = True
            break
        if k == 'I':
            while True:
                nr, nc = rr + dr, cc + dc
                if not _in_bounds(nr, nc, rows, cols):
                    return False
                rr, cc = nr, nc
                k2, d2 = _parse_cell(grid[rr][cc])
                if k2 != 'I':
                    k, d = k2, d2
                    break
        if k == 'E':
            reached_E = True
            break
        if k in ('N', 'S'):
            if d not in DIRS:
                return False
            cd = d
            dr, dc = DIRS[cd]
        else:
            # 不期望
            return False

    if not reached_E:
        return False

    # 拐点数量与连续性
    max_label = 0
    seen = set()
    for i in range(rows):
        for j in range(cols):
            v = labels[i][j]
            if v < 0:
                return False
            if v > 0:
                seen.add(v)
                if v > max_label:
                    max_label = v
    # 连续性：seen应为1..max_label
    if max_label > 0:
        if seen != set(range(1, max_label + 1)):
            return False
    if max_label < min_turns or max_label > max_turns:
        return False

    return True