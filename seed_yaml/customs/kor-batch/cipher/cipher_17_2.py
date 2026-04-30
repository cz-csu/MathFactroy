# File: cipher_17_6.py
from typing import List, Optional, Dict
import random
import string
import math


def pick_separator() -> str:
    """
    随机选择与大写字母不冲突的安全分隔符。
    """
    pool = ['*', '|', '#', '+', '/', ';', ':']
    return random.choice(pool)


def randint_inclusive(a: int, b: int) -> int:
    """
    返回区间[a, b]内的随机整数。
    """
    return random.randint(a, b)


def gen_plaintext(length: int) -> str:
    """
    生成给定长度的大写明文。
    """
    if length <= 0:
        return ""
    letters = string.ascii_uppercase
    return ''.join(random.choice(letters) for _ in range(length))


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def _affine_perm(col_count: int, start: int, step: int) -> List[int]:
    """
    生成仿射全排列 perm，其中第k个元素为 (start + k*step) % col_count。
    要求 step 与 col_count 互素以保证为排列。
    """
    return [((start + k * step) % col_count) for k in range(col_count)]


def _is_identity_perm(p: List[int]) -> bool:
    """
    判断排列是否为恒等排列。
    """
    return all((i == p[i]) for i in range(len(p)))


def pick_rule_profile(col_count: int) -> Dict[str, object]:
    """
    随机生成一组规则画像，包含：
      - row_pattern: 行读取模式 ['ltr','rtl','zigzag']
      - col_place_dir: 列读取方向 ['topdown','bottomup']（编码时用于列读取）
      - perm_start, perm_step, perm: 仿射列置换参数与对应排列（保证非恒等）
      - col_rotation: 每列环形移位步数，取1..2（保证非零）
      - col_rotation_dir: 移位方向 ['up','down']
    约束：保证非平凡组合（非零移位 + 非恒等置换），增强逻辑深度。
    """
    row_pattern = random.choice(['ltr', 'rtl', 'zigzag'])
    col_place_dir = random.choice(['topdown', 'bottomup'])

    coprimes = [t for t in range(1, col_count) if _gcd(t, col_count) == 1]
    while True:
        step = random.choice(coprimes)
        start = random.randint(0, col_count - 1)
        perm = _affine_perm(col_count, start, step)
        if not _is_identity_perm(perm):
            break

    col_rotation = random.randint(1, 2)
    col_rotation_dir = random.choice(['up', 'down'])

    return {
        'row_pattern': row_pattern,
        'col_place_dir': col_place_dir,
        'perm_start': start,
        'perm_step': step,
        'perm': perm,
        'col_rotation': col_rotation,
        'col_rotation_dir': col_rotation_dir,
    }


def _build_grid_from_plaintext(plaintext: str, col_count: int, row_pattern: str) -> List[List[Optional[str]]]:
    """
    将明文按行模式写入网格：
      - rows = ceil(n / col_count)
      - row_pattern:
          'ltr'   每行自左向右填充
          'rtl'   每行自右向左填充
          'zigzag' 第1行左->右，第2行右->左，之后交替
    空位填None。
    """
    n = len(plaintext)
    if col_count <= 0:
        return []
    rows = math.ceil(n / col_count) if n > 0 else 0
    grid: List[List[Optional[str]]] = [[None for _ in range(col_count)] for _ in range(rows)]
    idx = 0
    for r in range(rows):
        if row_pattern == 'ltr':
            cols_iter = range(col_count)
        elif row_pattern == 'rtl':
            cols_iter = range(col_count - 1, -1, -1)
        else:  # 'zigzag'
            if r % 2 == 0:
                cols_iter = range(col_count)
            else:
                cols_iter = range(col_count - 1, -1, -1)
        for c in cols_iter:
            if idx < n:
                grid[r][c] = plaintext[idx]
                idx += 1
            else:
                break
    return grid


def _columns_from_grid(grid: List[List[Optional[str]]], col_read_dir: str) -> List[str]:
    """
    从网格按列读取为列串：
      - col_read_dir: 'topdown' 或 'bottomup'
      - 逐列读取，跳过None
    """
    if not grid:
        return []
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    out: List[str] = []
    for c in range(cols):
        chars: List[str] = []
        if col_read_dir == 'topdown':
            rng = range(rows)
        else:  # 'bottomup'
            rng = range(rows - 1, -1, -1)
        for r in rng:
            ch = grid[r][c]
            if ch is not None:
                chars.append(ch)
        out.append(''.join(chars))
    return out


def _rotate(s: str, r: int, direction: str) -> str:
    """
    对字符串进行环形移位。
    direction='up'   等价于左移r：s[r:] + s[:r]
    direction='down' 等价于右移r：s[-r:] + s[:-r]
    """
    if not s or r == 0:
        return s
    L = len(s)
    r = r % L
    if r == 0:
        return s
    if direction == 'up':
        return s[r:] + s[:r]
    else:
        return s[-r:] + s[:-r]


def encode_with_rules(plaintext: str, col_count: int, sep: str, rules: Dict[str, object]) -> str:
    """
    编码流程：
      1. 明文按row_pattern写入网格（顶部对齐）
      2. 按col_place_dir读取列串，得到自然列序列 cols_nat
      3. 依perm重排得到enc_cols: enc_cols[k] = cols_nat[perm[k]]
      4. 对每个列串按col_rotation_dir环移col_rotation位
      5. 用sep连接为密文
    """
    row_pattern = rules.get('row_pattern', 'zigzag')
    col_place_dir = rules.get('col_place_dir', 'topdown')
    perm: List[int] = rules.get('perm', [])
    col_rotation = int(rules.get('col_rotation', 0))
    col_rotation_dir = rules.get('col_rotation_dir', 'up')

    grid = _build_grid_from_plaintext(plaintext, col_count, row_pattern)
    cols_nat = _columns_from_grid(grid, col_place_dir)

    if len(cols_nat) != col_count:
        if len(cols_nat) < col_count:
            cols_nat = cols_nat + [''] * (col_count - len(cols_nat))
        else:
            cols_nat = cols_nat[:col_count]

    enc_cols = [cols_nat[perm[k]] for k in range(col_count)]
    enc_cols = [_rotate(s, col_rotation, col_rotation_dir) for s in enc_cols]

    return sep.join(enc_cols)


def cipher_split_columns(ciphertext: str, sep: str) -> List[str]:
    """
    按分隔符切分密文为列串，保留空片段以确保列数一致。
    """
    if ciphertext is None:
        return []
    return ciphertext.split(sep)


def build_grid_from_columns(columns_enc: List[str], expected_cols: int, rules: Dict[str, object]) -> List[List[Optional[str]]]:
    """
    解码回填网格（严格还原原始顶部对齐网格）：
      1. 对每列执行逆向环移：若规则方向为up，逆向为down；若规则方向为down，逆向为up
      2. 根据perm将列放回自然列位：自然列cols_nat[perm[k]] = cols_enc[k]
      3. 若编码用于列读取为bottomup，则先将自然列串逆序，恢复为topdown顺序
      4. 自上而下回填各自然列至网格（顶部对齐）
    """
    if expected_cols <= 0:
        return []
    width = expected_cols
    cols_in = columns_enc[:]

    if len(cols_in) > width:
        cols_in = cols_in[:width]
    elif len(cols_in) < width:
        cols_in = cols_in + [''] * (width - len(cols_in))

    col_rotation = int(rules.get('col_rotation', 0))
    rot_dir = rules.get('col_rotation_dir', 'up')
    undo_dir = 'down' if rot_dir == 'up' else 'up'
    perm: List[int] = rules.get('perm', [])
    col_read_dir = rules.get('col_place_dir', 'topdown')

    cols_unrot = [_rotate(s, col_rotation, undo_dir) for s in cols_in]

    cols_nat = [''] * width
    for k in range(width):
        idx_nat = perm[k]
        if 0 <= idx_nat < width:
            cols_nat[idx_nat] = cols_unrot[k]

    if col_read_dir == 'bottomup':
        cols_nat = [s[::-1] for s in cols_nat]

    rows = max((len(c) for c in cols_nat), default=0)
    grid: List[List[Optional[str]]] = [[None for _ in range(width)] for _ in range(rows)]

    for j in range(width):
        s = cols_nat[j]
        for i, ch in enumerate(s):
            grid[i][j] = ch
    return grid


def read_rows_by_rules(grid: List[List[Optional[str]]], rules: Dict[str, object]) -> str:
    """
    按行模式读取网格得到明文：
      - 'ltr'   每行从左到右，跳过None
      - 'rtl'   每行从右到左，跳过None
      - 'zigzag' 第1行自左向右，第2行自右向左，之后依次交替，跳过None
    """
    if not grid:
        return ""
    row_pattern = rules.get('row_pattern', 'zigzag')
    rows = len(grid)
    result: List[str] = []
    for r in range(rows):
        row_vals = [ch for ch in grid[r] if ch is not None]
        if row_pattern == 'ltr':
            result.extend(row_vals)
        elif row_pattern == 'rtl':
            result.extend(reversed(row_vals))
        else:
            if r % 2 == 0:
                result.extend(row_vals)
            else:
                result.extend(reversed(row_vals))
    return ''.join(result)


def build_rule_text(col_count: int, sep: str, rules: Dict[str, object]) -> str:
    """
    构造面向玩家的规则说明文本 共五步 无英文引号。
    使用人类列号一基，并直接给出本题的列号排列序列与映射对。
    注：列回填至顶端，若编码列读取为自下而上则需先逆序每列再回填。
    """
    head = f"列数为{col_count} 分隔符为{sep}"

    step1 = f"步骤一 将给定密文按分隔符切分为列串 切分后列串数量应为{col_count} 列顺序以切分结果自左向右依次记为第1列至第{col_count}列 保留空片段以确保列数一致"

    rot = int(rules.get('col_rotation', 0))
    rdir = rules.get('col_rotation_dir', 'up')
    undo_txt = "向下" if rdir == 'up' else "向上"
    step2 = f"步骤二 对每个列串执行{undo_txt}环形移位{rot}位 若列长度小于移位数则按长度取模"

    perm_list: List[int] = rules.get('perm', [])
    perm_1based = ' '.join(str(x + 1) for x in perm_list)
    pairs = ' '.join(f"j{j + 1}→P{perm_list[j] + 1}" for j in range(len(perm_list)))
    step3 = f"步骤三 将切分得到的第j个列串回填到自然列位号为Pj的位置 j从1开始依次对应切分后的列串 P为自然列位号 其中排列P依次为 {perm_1based} 映射对 {pairs}"

    cpd = rules.get('col_place_dir', 'topdown')
    if cpd == 'topdown':
        step4 = "步骤四 将各自然列自上而下回填至网格 顶部对齐 允许最后一行部分为空"
    else:
        step4 = "步骤四 若编码列读取为自下而上 则先将每个自然列内容逆序 再自上而下回填至网格 顶部对齐 允许顶部或底部出现空位"

    rp = rules.get('row_pattern', 'zigzag')
    if rp == 'ltr':
        step5 = "步骤五 按行读取明文 每一行自左向右 跳过空位"
    elif rp == 'rtl':
        step5 = "步骤五 按行读取明文 每一行自右向左 跳过空位"
    else:
        step5 = "步骤五 按行读取明文 第1行自左向右 第2行自右向左 之后依次交替 跳过空位"

    return f"{head} 规则 共五步 {step1} {step2} {step3} {step4} {step5}"


def verify_unique_decode(ciphertext: str, col_count: int, sep: str, rules: Dict[str, object]) -> bool:
    """
    一致性与结构性验证：
      - 切分列数应等于col_count 且保留空片段
      - perm有效且长度正确 且非恒等排列
      - 列内移位步数非零
      - 解码得到候选明文 后续重编码应与原密文一致
    """
    if col_count <= 0:
        return False
    perm = rules.get('perm', [])
    if not isinstance(perm, list) or len(perm) != col_count:
        return False
    if sorted(perm) != list(range(col_count)):
        return False
    if _is_identity_perm(perm):
        return False

    col_rotation = int(rules.get('col_rotation', 0))
    if col_rotation <= 0:
        return False

    cols = cipher_split_columns(ciphertext, sep)
    if len(cols) != col_count:
        return False

    grid = build_grid_from_columns(cols, col_count, rules)
    pt = read_rows_by_rules(grid, rules)
    rec = encode_with_rules(pt, col_count, sep, rules)
    return rec == ciphertext