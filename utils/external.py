# External.py
# -------------------
# Put custom functions here, and then you can import them into the specification file through the "custom_operator" field.
# Example:
# "custom_operator": {
#     "generate_sudoku": "utils/external.py",
#     "generate_sudoku_positions": "utils/external.py"
# }

import random
from datetime import datetime, timedelta

# Auxiliary functions for the Sudoku puzzle
def is_valid(grid, row, col, num):
    """检查数字num是否可以放在grid[row][col]位置"""
    # 检查行
    if num in grid[row]:
        return False
    # 检查列
    if num in [grid[i][col] for i in range(9)]:
        return False
    # 检查3x3宫格
    start_row, start_col = 3 * (row // 3), 3 * (col // 3)
    for i in range(3):
        for j in range(3):
            if grid[start_row + i][start_col + j] == num:
                return False
    return True

def solve_sudoku(grid):
    """使用回溯算法求解数独，返回解的个数"""
    for row in range(9):
        for col in range(9):
            if grid[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(grid, row, col, num):
                        grid[row][col] = num
                        if solve_sudoku(grid) == 1:
                            return 1
                        grid[row][col] = 0
                return 0
    return 1

def generate_sudoku():
    """生成一个完整的数独解"""
    grid = [[0] * 9 for _ in range(9)]
    # 随机填充第一行
    first_row = random.sample(range(1, 10), 9)
    grid[0] = first_row
    # 解数独（此时会生成一个随机解）
    solve_sudoku(grid)
    return grid

def generate_sparse_matrix(n=20, rows=9, cols=9):
    """
    生成一个稀疏矩阵，满足：
    - 每行 2~4 个非零数
    - 每列 2~4 个非零数
    - 总共 n 个非零数
    - 非零值为 1~9 的随机数
    """
    # 初始化全零矩阵
    matrix = [[0 for _ in range(cols)] for _ in range(rows)]
    
    # 记录每行/列的非零数
    row_counts = [0] * rows
    col_counts = [0] * cols
    
    # 可填充的位置（避免重复）
    available_positions = [(i, j) for i in range(rows) for j in range(cols)]
    random.shuffle(available_positions)
    
    non_zero = 0
    
    # 第一阶段：随机填充非零数
    while non_zero < n and available_positions:
        i, j = available_positions.pop()
        
        # 检查行/列是否已达上限（4）
        if row_counts[i] >= 4 or col_counts[j] >= 4:
            continue
        
        # 填充随机值 1~9
        matrix[i][j] = random.randint(1, 9)
        row_counts[i] += 1
        col_counts[j] += 1
        non_zero += 1
    
    # 第二阶段：确保每行至少有2个非零
    for i in range(rows):
        while row_counts[i] < 2:
            # 随机选一个可填充的列
            possible_cols = [j for j in range(cols) if matrix[i][j] == 0 and col_counts[j] < 4]
            if not possible_cols:
                break  # 无法调整
            j = random.choice(possible_cols)
            matrix[i][j] = random.randint(1, 9)
            row_counts[i] += 1
            col_counts[j] += 1
            non_zero += 1
    
    # 第三阶段：确保每列至少有2个非零
    for j in range(cols):
        while col_counts[j] < 2:
            # 随机选一个可填充的行
            possible_rows = [i for i in range(rows) if matrix[i][j] == 0 and row_counts[i] < 4]
            if not possible_rows:
                break  # 无法调整
            i = random.choice(possible_rows)
            matrix[i][j] = random.randint(1, 9)
            row_counts[i] += 1
            col_counts[j] += 1
            non_zero += 1
    
    return matrix

def get_nonzero_indices(matrix):
    """
    返回矩阵中所有非零元素的下标 (row, col)
    """
    return [(i, j) for i in range(len(matrix)) 
                   for j in range(len(matrix[0])) 
                   if matrix[i][j] != 0]

def generate_sudoku_positions(n):
    matrix = generate_sparse_matrix(n)
    nonzero_indices = get_nonzero_indices(matrix)
    return nonzero_indices

# Auxiliary functions for the Ant puzzle
def pos_A(t, S, v):
    # 输入时间t，两地距离，A的速度，返回t时间A的位置，行走的总距离，以及行走的朝向
    d = v * t
    times = int(d // S)
    if times % 2 == 0:
        return d % S, d, "right"
    else:
        return S - (d % S), d, "left"

def pos_B(t, S, v):
    d = v * t
    times = int(d // S)
    if times % 2 == 0:
        return S - (d % S), d, "left"
    else:
        return d % S, d, "right"

def find_nth_meeting(n, S, a, b, dt=0.0001, max_t=1000):
    meetings = []
    t = 0
    last_met = False
    last_abs = S

    while len(meetings) < n or (len(meetings) == n and last_met):
        pA, sA, dirA = pos_A(t, S, a)
        pB, sB, dirB = pos_B(t, S, b)
        meeting_type = "反向" if dirA != dirB else "同向"

        this_abs = abs(pA - pB)
        if this_abs < 0.1:  # 相遇
            if last_met:
                if this_abs < last_abs:
                    meetings[-1] = (t, pA, pB, sA, sB, dirA, dirB, meeting_type)
                    last_abs = this_abs
            else:
                meetings.append((t, pA, pB, sA, sB, dirA, dirB, meeting_type))
                last_abs = this_abs
                last_met = True
        else:
            last_met = False

        t += dt

        if t > max_t:
            break  # 防止无限循环
    return meetings

# Auxiliary functions for the score puzzle
def count_possible_scores(total_questions, correct_score, no_answer_score, wrong_score):
    possible_scores = set()

    for a in range(total_questions + 1):  # 答对的题数
        for b in range(total_questions - a + 1):  # 不答的题数
            c = total_questions - a - b  # 答错的题数
            total = correct_score * a + no_answer_score * b + wrong_score * c
            if total < 0:
                total = 0
            possible_scores.add(total)

    return len(possible_scores)

# Auxiliary functions for the nurse puzzle
def is_rest_day(day_in_cycle, work_rest_pattern):
    """
    判断某一天是否是休息日
    day_in_cycle: 当前是周期内的第几天（从0开始）
    work_rest_pattern: [工作天数, 休息天数]
    """
    work_days, rest_days = work_rest_pattern
    cycle = work_days + rest_days
    return (day_in_cycle % cycle) >= work_days

def count_substitute_days(start_date, end_date, worker_info, m):
    """
    主函数：统计替补护士代班天数
    
    参数：
    start_date: 起始日期 [year, month, day]
    end_date: 结束日期 [year, month, day]（ year_start < year_end < year_start + 10 ）
    worker_info: 护士工作制二维数组 [[work_days1, rest_days1], ...]，如 [[3,1], [5,2]]
    m: 少于m个护士上班时需要替补护士上班，（0 < m < n）
    
    返回：
    替补护士需要代班的总天数
    """
    # 转换为 datetime 对象
    start = datetime(*start_date)
    end = datetime(*end_date)

    # 检查起始和结束日期是否合法
    if start > end:
        raise ValueError("起始日期不能晚于结束日期")

    # 计算总天数
    total_days = (end - start).days + 1

    substitute_days = 0

    for day in range(total_days):
        current_day_in_cycle = day  # 假设周期从第一天开始计算

        working_nurses = 0
        for pattern in worker_info:
            if not is_rest_day(current_day_in_cycle, pattern):
                working_nurses += 1

        if working_nurses < m:
            substitute_days += 1

    return substitute_days