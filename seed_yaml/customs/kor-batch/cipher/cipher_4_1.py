# filename: cipher_4_5.py
import math
import random
import string
from typing import List, Tuple

# =========================
# 基础工具
# =========================
def _letters_only(text: str) -> str:
    """
    过滤出大写字母A-Z。
    """
    return ''.join([c for c in text.upper() if 'A' <= c <= 'Z'])

def get_plaintext() -> str:
    """
    生成用于加密的随机明文：
    - 基础由10到18个大写字母构成
    - 随机插入若干非字母字符（空格、连字符、数字等），使“仅保留A-Z”的规则真实生效
    """
    n_letters = random.randint(10, 18)
    letters = [random.choice(string.ascii_uppercase) for _ in range(n_letters)]
    # 随机插入非字母字符
    noise_pool = [' ', '-', '_', '/', '\\', '.', ',', ':', ';', '!', '?'] + [str(d) for d in range(10)]
    # 随机决定插入噪声的次数
    k_noise = random.randint(0, 5)
    s = letters[:]
    for _ in range(k_noise):
        pos = random.randint(0, len(s))
        s.insert(pos, random.choice(noise_pool))
    return ''.join(s)

def plaintext_len(text: str) -> int:
    """
    返回过滤后仅含A-Z的长度，供难度评估与参数参考。
    """
    return len(_letters_only(text))

# =========================
# 参数随机化：矩阵形态与轨迹
# =========================
def pick_matrix_mode() -> str:
    """
    返回矩阵模式：
      square: 最小方阵
      rectangle: 最小矩形
    """
    return random.choice(['square', 'rectangle'])

def matrix_desc(mode: str) -> str:
    """
    题面规则中文描述词：明确最小方阵与最小矩形的确定性选择规则。
    """
    if mode == 'rectangle':
        return '最小矩形 面积最小 若并列则选择长宽差值最小者 若仍并列则选择行数更小者'
    return '最小方阵 边长为向上取整的平方根'

def pick_fill_dir() -> str:
    """
    返回填充顺序代码：
      r_lr: 按行从左到右
      r_rl: 按行从右到左
      c_tb: 按列从上到下
      c_bt: 按列从下到上
      spiral_cw: 螺旋顺时针从外向内
      zigzag_row: 按行蛇形左右交替
      zigzag_col: 按列蛇形上下交替
    """
    return random.choice(['r_lr', 'r_rl', 'c_tb', 'c_bt', 'spiral_cw', 'zigzag_row', 'zigzag_col'])

def pick_read_dir() -> str:
    """
    返回读取顺序代码，集合同 fill_dir，可独立选择。
    """
    return random.choice(['r_lr', 'r_rl', 'c_tb', 'c_bt', 'spiral_cw', 'zigzag_row', 'zigzag_col'])

def fill_desc(code: str) -> str:
    # 简要方式名称，用于“采用X方式”
    if code == 'r_lr':
        return '行从左到右'
    if code == 'r_rl':
        return '行从右到左'
    if code == 'c_tb':
        return '列从上到下'
    if code == 'c_bt':
        return '列从下到上'
    if code == 'spiral_cw':
        return '螺旋顺时针从外向内'
    if code == 'zigzag_row':
        return '按行蛇形左右交替'
    if code == 'zigzag_col':
        return '按列蛇形上下交替'
    return '行从左到右'

def read_desc(code: str) -> str:
    # 与填充文本同一套中文解释
    return fill_desc(code)

# 详细规则文本，消除歧义
def fill_rule_long(code: str) -> str:
    if code == 'r_lr':
        return '从左上角开始 逐行扫描 每行从左到右'
    if code == 'r_rl':
        return '从右上角开始 逐行扫描 每行从右到左'
    if code == 'c_tb':
        return '从左上角开始 逐列扫描 每列从上到下'
    if code == 'c_bt':
        return '从左下角开始 逐列扫描 每列从下到上'
    if code == 'zigzag_row':
        return '从左上角开始 逐行蛇形 第一行从左到右 第二行从右到左 之后方向交替'
    if code == 'zigzag_col':
        return '从左上角开始 逐列蛇形 第一列从上到下 第二列从下到上 之后方向交替'
    if code == 'spiral_cw':
        return '从外层边界左上角开始 依次向右向下向左向上 顺时针逐层向内'
    return '从左上角开始 逐行扫描 每行从左到右'

def read_rule_long(code: str) -> str:
    # 读取的详细规则与填充的描述口径一致
    return fill_rule_long(code)

def read_skip_note() -> str:
    return '读取时仅取已填入字母的格子 忽略空格'

# =========================
# 参数随机化：映射与位宽
# =========================
def pick_mapping_mode() -> str:
    """
    返回映射方案：
      A1Z26: A->1, ..., Z->26
      A0Z25: A->0, ..., Z->25
      P1Z26: A->第1个素数, ..., Z->第26个素数(最大为101)
    """
    return random.choice(['A1Z26', 'A0Z25', 'P1Z26'])

def pick_digit_width(mapping_mode: str) -> int:
    """
    返回位宽（2 或 3）。确保可容纳最大值：
      A1Z26 最大 26
      A0Z25 最大 25
      P1Z26 最大 101
    """
    if mapping_mode == 'P1Z26':
        min_width = 3
    else:
        max_val = 26 if mapping_mode == 'A1Z26' else 25
        min_width = len(str(max_val))
    candidates = [w for w in [2, 3] if w >= min_width]
    return random.choice(candidates)

def map_desc(mapping_mode: str) -> str:
    if mapping_mode == 'A1Z26':
        return 'A映射为1到Z映射为26 使用左侧补零至固定位数'
    if mapping_mode == 'A0Z25':
        return 'A映射为0到Z映射为25 使用左侧补零至固定位数'
    return 'A映射为第1个素数到Z映射为第26个素数 使用左侧补零至固定位数'

# =========================
# 参数随机化：分块 补齐 变换
# =========================
def pick_block_size(n: int) -> int:
    """
    返回分块大小，范围 [4, 9]。
    可根据明文有效字母长度n做轻微偏置，但保持全局随机。
    """
    if n <= 12:
        return random.choice([4, 4, 5, 6, 7, 8, 9])
    return random.randint(4, 9)

def pick_pad_enable() -> bool:
    """
    是否对最后一块进行补齐，True/False。
    """
    return random.choice([True, False])

def pick_pad_digit(pad_enable: bool) -> int:
    """
    若需要补齐，选择补齐数字 0-9；否则返回0（无影响）。
    """
    if not pad_enable:
        return 0
    return random.randint(0, 9)

def pick_pad_side() -> str:
    """
    选择补齐侧：left 或 right
    """
    return random.choice(['left', 'right'])

def pad_desc(pad_enable: bool, pad_digit: int, pad_side: str) -> str:
    if not pad_enable:
        return '不足整块不补齐'
    if pad_side == 'left':
        return f'不足整块则在左侧以数字{pad_digit}补齐至整块'
    return f'不足整块则在右侧以数字{pad_digit}补齐至整块'

def pick_transform_mode() -> str:
    """
    选择块内变换模式：
      reverse: 反转
      rot_left: 向左循环移动k位
      rot_right: 向右循环移动k位
    """
    return random.choice(['reverse', 'rot_left', 'rot_right'])

def pick_rotate_k(block_size: int, transform_mode: str) -> int:
    """
    对于旋转模式返回1..min(3, block_size-1)之间的k；反转模式返回0。
    """
    if transform_mode == 'reverse':
        return 0
    hi = max(1, min(3, max(1, block_size - 1)))
    return random.randint(1, hi)

def transform_desc(transform_mode: str, k: int) -> str:
    if transform_mode == 'reverse':
        return '每块内部顺序整体反转'
    if transform_mode == 'rot_left':
        return f'每块内部向左循环移动{k}位'
    return f'每块内部向右循环移动{k}位'

# 题面补充说明：最后一块不足时仍变换
def transform_edge_note() -> str:
    return '若最后一块长度不足 仍对该块按相同规则执行变换'

# =========================
# 新增：块序重排模式
# =========================
def pick_block_permute_mode() -> str:
    """
    选择块序重排模式：
      none: 不重排
      reverse: 块整体顺序反转
      even_first: 先输出偶数编号块再输出奇数编号块（编号从0开始）
    """
    return random.choice(['none', 'reverse', 'even_first'])

def permute_desc(mode: str) -> str:
    if mode == 'none':
        return '不重排 保持原顺序'
    if mode == 'reverse':
        return '将所有块整体顺序反转'
    return '先输出偶数编号块再输出奇数编号块 编号从0开始'

def permute_edge_note() -> str:
    return '块序重排时最后一块无论是否满足整块均参与重排'

def block_permute(digits: str, block_size: int, mode: str) -> str:
    """
    将字符串按 block_size 切分为若干块后，根据模式对块序进行重排，再拼接。
    最后一块若不足整块，同样作为一个块参与重排。
    """
    if block_size <= 0 or digits == '':
        return digits
    blocks: List[str] = [digits[i:i + block_size] for i in range(0, len(digits), block_size)]
    if mode == 'none':
        order = list(range(len(blocks)))
    elif mode == 'reverse':
        order = list(range(len(blocks) - 1, -1, -1))
    else:  # even_first
        evens = [i for i in range(len(blocks)) if i % 2 == 0]
        odds = [i for i in range(len(blocks)) if i % 2 == 1]
        order = evens + odds
    return ''.join(blocks[i] for i in order)

# =========================
# 网格与轨迹实现（确定性最小矩形选择）
# =========================
def _compute_dims(n: int, mode: str) -> Tuple[int, int]:
    """
    根据模式与长度返回网格行列。
    square: d x d, d = ceil(sqrt(n))
    rectangle: 面积最小的 r*c >= n 的矩形；
               若并列优先选 |r-c| 更小者；
               若仍并列选择行数更小者（确定性）。
    """
    if n <= 0:
        return (0, 0)
    if mode != 'rectangle':
        d = int(math.ceil(math.sqrt(n)))
        return (d, d)
    best = None  # (area, diff, rows, cols)
    for r in range(1, n + 1):
        c = (n + r - 1) // r
        area = r * c
        diff = abs(r - c)
        cand = (area, diff, r, c)
        if best is None or cand < best:
            best = cand
    return (best[2], best[3])

def _iter_coords(rows: int, cols: int, code: str) -> List[Tuple[int, int]]:
    coords: List[Tuple[int, int]] = []
    if rows == 0 or cols == 0:
        return coords
    if code == 'r_lr':
        for r in range(rows):
            for c in range(cols):
                coords.append((r, c))
    elif code == 'r_rl':
        for r in range(rows):
            for c in range(cols - 1, -1, -1):
                coords.append((r, c))
    elif code == 'c_tb':
        for c in range(cols):
            for r in range(rows):
                coords.append((r, c))
    elif code == 'c_bt':
        for c in range(cols):
            for r in range(rows - 1, -1, -1):
                coords.append((r, c))
    elif code == 'zigzag_row':
        for r in range(rows):
            if r % 2 == 0:
                for c in range(cols):
                    coords.append((r, c))
            else:
                for c in range(cols - 1, -1, -1):
                    coords.append((r, c))
    elif code == 'zigzag_col':
        for c in range(cols):
            if c % 2 == 0:
                for r in range(rows):
                    coords.append((r, c))
            else:
                for r in range(rows - 1, -1, -1):
                    coords.append((r, c))
    elif code == 'spiral_cw':
        top, bottom, left, right = 0, rows - 1, 0, cols - 1
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                coords.append((top, c))
            top += 1
            if top > bottom:
                break
            for r in range(top, bottom + 1):
                coords.append((r, right))
            right -= 1
            if left > right:
                break
            for c in range(right, left - 1, -1):
                coords.append((bottom, c))
            bottom -= 1
            if top > bottom:
                break
            for r in range(bottom, top - 1, -1):
                coords.append((r, left))
            left += 1
    else:
        for r in range(rows):
            for c in range(cols):
                coords.append((r, c))
    return coords

def grid_letters(text: str, matrix_mode: str, fill_dir: str, read_dir: str) -> List[str]:
    """
    将字母按指定填充轨迹写入最小方阵或最小矩形，再按指定读取轨迹取出非空单元的字母序列。
    """
    s = _letters_only(text)
    n = len(s)
    if n == 0:
        return []
    rows, cols = _compute_dims(n, matrix_mode)
    mat: List[List[str]] = [[None for _ in range(cols)] for _ in range(rows)]
    # 按填充顺序写入
    fill_order = _iter_coords(rows, cols, fill_dir)
    idx = 0
    for r, c in fill_order:
        if idx < n:
            mat[r][c] = s[idx]
            idx += 1
        else:
            break
    # 按读取顺序读出
    read_order = _iter_coords(rows, cols, read_dir)
    out: List[str] = []
    for r, c in read_order:
        ch = mat[r][c]
        if ch is not None:
            out.append(ch)
    return out

# 向后兼容的旧函数（未在当前YAML直接调用）
def square_matrix_letters(text: str, fill_dir: str, read_dir: str) -> List[str]:
    s = _letters_only(text)
    n = len(s)
    if n == 0:
        return []
    d = int(math.ceil(math.sqrt(n)))
    mat = [[None for _ in range(d)] for _ in range(d)]
    fill_order = _iter_coords(d, d, fill_dir)
    idx = 0
    for r, c in fill_order:
        if idx < n:
            mat[r][c] = s[idx]
            idx += 1
        else:
            break
    read_order = _iter_coords(d, d, read_dir)
    out: List[str] = []
    for r, c in read_order:
        ch = mat[r][c]
        if ch is not None:
            out.append(ch)
    return out

# =========================
# 字母映射
# =========================
_FIRST_26_PRIMES = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29,
    31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
    73, 79, 83, 89, 97, 101
]

def _map_letter(ch: str, mapping_mode: str) -> int:
    """
    将字母映射为数值（非字符串），便于统一位宽格式化。
    """
    base = ord(ch) - ord('A')
    if mapping_mode == 'A1Z26':
        return base + 1  # 1..26
    if mapping_mode == 'A0Z25':
        return base      # 0..25
    # P1Z26
    return _FIRST_26_PRIMES[base]

def letters_to_digits(seq: List[str], mapping_mode: str, digit_width: int) -> str:
    """
    字母序列 -> 数字串，使用指定映射与位宽左侧补零。
    """
    parts: List[str] = []
    for ch in seq:
        v = _map_letter(ch, mapping_mode)
        parts.append(f'{v:0{digit_width}d}')
    return ''.join(parts)

# =========================
# 分块 补齐 变换
# =========================
def chunk_and_transform(digits: str,
                        block_size: int,
                        pad_enable: bool,
                        pad_digit: int,
                        pad_side: str,
                        transform_mode: str,
                        rotate_k: int) -> str:
    """
    先按需在左侧或右侧补齐到整块，再按块执行反转或循环移位，最后拼接。
    """
    if block_size <= 0:
        raise ValueError('block_size must be positive')
    if digits == '':
        return ''
    remainder = len(digits) % block_size
    if pad_enable and remainder != 0:
        need = block_size - remainder
        pad_str = str(pad_digit) * need
        if pad_side == 'left':
            digits = pad_str + digits
        else:
            digits = digits + pad_str
    out_blocks: List[str] = []
    i = 0
    while i < len(digits):
        blk = digits[i:i + block_size]
        i += block_size
        # 对最后一块，即使长度不足，也按当前模式处理
        if transform_mode == 'reverse':
            out_blocks.append(blk[::-1])
        else:
            k = rotate_k % len(blk) if len(blk) > 0 else 0
            if k == 0 or len(blk) == 0:
                out_blocks.append(blk)
            elif transform_mode == 'rot_left':
                out_blocks.append(blk[k:] + blk[:k])
            else:  # rot_right
                out_blocks.append(blk[-k:] + blk[:-k])
    return ''.join(out_blocks)

# 向后兼容旧函数
def chunk_and_reverse(digits: str, block_size: int, pad_enable: bool, pad_digit: int) -> str:
    return chunk_and_transform(digits, block_size, pad_enable, pad_digit, 'right', 'reverse', 0)

# 向后兼容示例函数
def square_matrix_digits(text: str) -> str:
    seq = square_matrix_letters(text, 'r_lr', 'c_tb')
    digits = letters_to_digits(seq, 'A1Z26', 2)
    return digits

def reverse_blocks(digits: str, block_size: int = 6) -> str:
    return chunk_and_transform(digits, block_size, False, 0, 'right', 'reverse', 0)

# =========================
# 衍生辅助：中间结果与维度
# =========================
def dims_value(text: str, matrix_mode: str) -> list:
    """
    返回过滤后字母构成的网格尺寸 [rows, cols]。
    """
    s = _letters_only(text)
    rows, cols = _compute_dims(len(s), matrix_mode)
    return [rows, cols]

def encrypt_until_permute(text: str,
                          matrix_mode: str,
                          fill_dir: str,
                          read_dir: str,
                          mapping_mode: str,
                          block_size: int,
                          pad_enable: bool,
                          pad_digit: int,
                          pad_side: str,
                          digit_width: int,
                          transform_mode: str,
                          rotate_k: int) -> str:
    """
    返回块序重排之前的数字串，形式为 [[...]]。
    """
    letters = grid_letters(text, matrix_mode, fill_dir, read_dir)
    digits = letters_to_digits(letters, mapping_mode, digit_width)
    transformed = chunk_and_transform(digits, block_size, pad_enable, pad_digit, pad_side, transform_mode, rotate_k)
    return f'[[{transformed}]]'

# =========================
# 总流程与唯一性校验
# =========================
def encrypt_deepsea(text: str,
                    matrix_mode: str,
                    fill_dir: str,
                    read_dir: str,
                    mapping_mode: str,
                    block_size: int,
                    pad_enable: bool,
                    pad_digit: int,
                    pad_side: str,
                    digit_width: int,
                    transform_mode: str,
                    rotate_k: int,
                    permute_mode: str) -> str:
    """
    总流程：
      1 最小方阵或最小矩形按fill_dir填入
      2 按read_dir读取
      3 映射为固定位数字
      4 分块与按规则补齐
      5 每块变换后拼接
      6 对块序进行重排后拼接
      输出形式为 [[...]]
    """
    letters = grid_letters(text, matrix_mode, fill_dir, read_dir)
    digits = letters_to_digits(letters, mapping_mode, digit_width)
    transformed = chunk_and_transform(digits, block_size, pad_enable, pad_digit, pad_side, transform_mode, rotate_k)
    final_digits = block_permute(transformed, block_size, permute_mode)
    return f'[[{final_digits}]]'

def verify_unique_answer(ans: str,
                         text: str,
                         matrix_mode: str,
                         fill_dir: str,
                         read_dir: str,
                         mapping_mode: str,
                         block_size: int,
                         pad_enable: bool,
                         pad_digit: int,
                         pad_side: str,
                         digit_width: int,
                         transform_mode: str,
                         rotate_k: int,
                         permute_mode: str) -> bool:
    """
    用同一组参数重新计算并比较，与 ans 必须一致。用于题目生成阶段的唯一解校验。
    """
    recomputed = encrypt_deepsea(text, matrix_mode, fill_dir, read_dir, mapping_mode,
                                 block_size, pad_enable, pad_digit, pad_side,
                                 digit_width, transform_mode, rotate_k, permute_mode)
    return recomputed == ans