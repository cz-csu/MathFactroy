import random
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