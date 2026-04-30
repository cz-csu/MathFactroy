# puzzle_24_5.py
# 通用辅助函数与随机化生成、线索重构、唯一性校验（支持字母直给与数字编码混合线索）

from typing import List, Dict, Tuple, Optional
import random
import string
import re

# -----------------------------
# 基础字符编码转换
def _char_to_code(ch: str) -> int:
    ch = ch.strip().upper()
    if len(ch) != 1 or not ('A' <= ch <= 'Z'):
        raise ValueError(f'Invalid character for code: {ch}')
    return ord(ch) - ord('A')

def _code_to_char(code: int) -> str:
    if not isinstance(code, int) or code < 0 or code > 25:
        raise ValueError(f'Invalid code for char: {code}')
    return chr(code + ord('A'))

def map_words_to_codes(words: List[str]) -> List[List[int]]:
    """
    将按行的字符串列表映射为编码二维列表。
    例： ['APE','PEN','END'] -> [[0,15,4],[15,4,13],[4,13,3]]
    """
    res: List[List[int]] = []
    for w in words:
        w = w.strip().upper()
        res.append([_char_to_code(ch) for ch in w])
    return res

def format_codes_grid(codes_grid: List[List[int]]) -> str:
    """
    将编码网格格式化为答案字符串，例如 [[A,P,E],[P,E,N],[E,N,D]]
    """
    rows_str = []
    for row in codes_grid:
        letters = [_code_to_char(x) for x in row]
        rows_str.append('[' + ','.join(letters) + ']')
    return '[' + ','.join(rows_str) + ']'

# -----------------------------
# 随机与生成
def _sanitize_vowels(vowels: List[str]) -> List[str]:
    """
    保留单个大写英文字母，若为空回退到AEIOU
    """
    vs = [v.strip().upper() for v in vowels if isinstance(v, str) and len(v.strip()) == 1 and 'A' <= v.strip().upper() <= 'Z']
    if not vs:
        vs = ['A', 'E', 'I', 'O', 'U']
    return vs

def gen_word_square(n: int, vowels: List[str]) -> List[str]:
    """
    生成一个n×n关于主对角线对称的大写字母方阵（行=列），中心为元音；返回按行拼接的字符串列表
    """
    if n <= 0:
        raise ValueError('n must be positive')
    vowels = _sanitize_vowels(vowels)
    grid = [['A'] * n for _ in range(n)]
    letters = list(string.ascii_uppercase)
    mid = n // 2
    for i in range(n):
        for j in range(i, n):
            if i == j:
                # 对角线位置
                if n % 2 == 1 and i == mid and j == mid:
                    ch = random.choice(vowels)
                else:
                    ch = random.choice(letters)
            else:
                ch = random.choice(letters)
            grid[i][j] = ch
            grid[j][i] = ch
    return [''.join(row) for row in grid]

def transpose_words(words: List[str]) -> List[str]:
    """
    将按行给出的等长字符串列表转置为按列的字符串列表
    """
    if not words:
        return []
    n = len(words)
    m = len(words[0])
    for w in words:
        if len(w) != m:
            raise ValueError('All words must have the same length')
    cols = []
    for j in range(m):
        col = ''.join(words[i][j] for i in range(n))
        cols.append(col)
    return cols

def get_diag_word(words: List[str]) -> str:
    """
    提取主对角线字串
    """
    if not words:
        return ''
    n = len(words)
    m = len(words[0])
    for w in words:
        if len(w) != m:
            raise ValueError('Word list must have uniform length')
    if n != m:
        raise ValueError('Word list must form a square grid')
    return ''.join(words[i][i] for i in range(n))

def get_antidiag_word(words: List[str]) -> str:
    """
    提取副对角线字串（从左下到右上）
    """
    if not words:
        return ''
    n = len(words)
    m = len(words[0])
    for w in words:
        if len(w) != m:
            raise ValueError('Word list must have uniform length')
    if n != m:
        raise ValueError('Word list must form a square grid')
    return ''.join(words[n - 1 - i][i] for i in range(n))

# -----------------------------
# 线索选择与组装
def choose_grid_n() -> int:
    """
    随机选择网格维度，当前支持奇数阶：3或5
    """
    return random.choice([3, 5])

def _format_codes_seq(seq: List[int]) -> str:
    """
    将编码序列格式化为以英文逗号分隔的字符串，如 '0,15,4,13'
    """
    return ','.join(str(x) for x in seq)

def choose_clue_set_types(n: int, difficulty: int) -> List[str]:
    """
    根据网格大小与难度选择覆盖性足够且避免显见的线索组合，确保在主对角线对称规则下可唯一重构。
    难度说明：
      1：编码与字母混合，信息较充分但需多步推理（至少1条编码线索）
      2：编码线索占比更高（至少2条编码线索，5×5为≥3条）
      3：编码占比最高（3×3为≥3条，5×5为≥4条）
    """
    # 安全处理difficulty范围 participates in selection only
    if difficulty < 1:
        difficulty = 1
    if difficulty > 3:
        difficulty = 3

    if n == 3:
        # 3×3组合：避免同时给出first_row与first_col；保证覆盖完整且至少含一定比例编码
        easy_sets = [
            ['first_row', 'last_col_codes', 'diag'],
            ['first_row_codes', 'last_col', 'diag'],
            ['first_row', 'diag_codes', 'last_col'],
        ]
        medium_sets = [
            ['first_row_codes', 'last_col_codes', 'diag'],
            ['first_row_codes', 'diag_codes', 'last_col'],
            ['last_col_codes', 'diag_codes', 'first_row'],
        ]
        hard_sets = [
            ['first_row_codes', 'last_col_codes', 'diag_codes'],
            ['first_row_codes', 'middle_row_codes', 'diag_codes'],
        ]
        pool = [easy_sets, medium_sets, hard_sets][difficulty - 1]
        return random.choice(pool)

    elif n == 5:
        # 5×5组合：至少2条编码线索（易），中等≥3条，困难≥4条；避免全字母直给
        easy_sets = [
            ['first_row', 'last_col_codes', 'diag', 'anti_diag_codes', 'middle_row'],
            ['first_row_codes', 'last_col', 'diag_codes', 'middle_col', 'anti_diag'],
            ['first_row', 'last_col_codes', 'diag_codes', 'middle_row', 'middle_col'],
        ]
        medium_sets = [
            ['first_row_codes', 'first_col', 'diag_codes', 'anti_diag_codes', 'middle_row', 'middle_col'],
            ['last_row', 'last_col_codes', 'diag_codes', 'anti_diag_codes', 'middle_row', 'middle_col'],
            ['first_row_codes', 'first_col_codes', 'diag_codes', 'anti_diag', 'middle_row', 'middle_col'],
        ]
        hard_sets = [
            ['first_row_codes', 'last_row_codes', 'first_col_codes', 'diag_codes', 'anti_diag_codes', 'middle_col'],
            ['first_row_codes', 'last_col_codes', 'diag_codes', 'anti_diag_codes', 'middle_row'],
            ['last_row_codes', 'first_col_codes', 'diag_codes', 'anti_diag_codes', 'middle_col'],
        ]
        pool = [easy_sets, medium_sets, hard_sets][difficulty - 1]
        return random.choice(pool)

    else:
        # 默认回退到严格覆盖组合（假如未来扩展）
        return ['first_row', 'last_row', 'first_col', 'last_col', 'diag', 'anti_diag', 'middle_row', 'middle_col']

def build_clues_from_grid(words: List[str], clue_types: List[str]) -> Dict[str, str]:
    """
    根据所选线索类型，从按行的字串列表中提取线索字典
    支持字母直给：first_row, last_row, first_col, last_col, diag, anti_diag, middle_row, middle_col
    支持编码线索：first_row_codes, last_row_codes, first_col_codes, last_col_codes, diag_codes, anti_diag_codes, middle_row_codes, middle_col_codes
    """
    n = len(words)
    cols = transpose_words(words)
    codes_grid = map_words_to_codes(words)
    clues: Dict[str, str] = {}
    for ct in clue_types:
        if ct == 'first_row':
            clues['first_row'] = words[0]
        elif ct == 'last_row':
            clues['last_row'] = words[n - 1]
        elif ct == 'first_col':
            clues['first_col'] = cols[0]
        elif ct == 'last_col':
            clues['last_col'] = cols[n - 1]
        elif ct == 'diag':
            clues['diag'] = get_diag_word(words)
        elif ct == 'anti_diag':
            clues['anti_diag'] = get_antidiag_word(words)
        elif ct == 'middle_row':
            if n % 2 == 1:
                clues['middle_row'] = words[n // 2]
        elif ct == 'middle_col':
            if n % 2 == 1:
                clues['middle_col'] = cols[n // 2]
        # 编码类
        elif ct == 'first_row_codes':
            clues['first_row_codes'] = _format_codes_seq(codes_grid[0])
        elif ct == 'last_row_codes':
            clues['last_row_codes'] = _format_codes_seq(codes_grid[n - 1])
        elif ct == 'first_col_codes':
            clues['first_col_codes'] = _format_codes_seq([codes_grid[i][0] for i in range(n)])
        elif ct == 'last_col_codes':
            clues['last_col_codes'] = _format_codes_seq([codes_grid[i][n - 1] for i in range(n)])
        elif ct == 'diag_codes':
            clues['diag_codes'] = _format_codes_seq([codes_grid[i][i] for i in range(n)])
        elif ct == 'anti_diag_codes':
            clues['anti_diag_codes'] = _format_codes_seq([codes_grid[n - 1 - i][i] for i in range(n)])
        elif ct == 'middle_row_codes':
            if n % 2 == 1:
                i = n // 2
                clues['middle_row_codes'] = _format_codes_seq(codes_grid[i])
        elif ct == 'middle_col_codes':
            if n % 2 == 1:
                j = n // 2
                clues['middle_col_codes'] = _format_codes_seq([codes_grid[i][j] for i in range(n)])
        else:
            # 未知线索类型忽略
            pass
    return clues

def format_clues_text(clues: Dict[str, str]) -> str:
    """
    将线索字典格式化为自然语言文本，按固定顺序拼接，避免英文引号
    """
    order = [
        'first_row', 'first_row_codes',
        'first_col', 'first_col_codes',
        'last_row', 'last_row_codes',
        'last_col', 'last_col_codes',
        'diag', 'diag_codes',
        'anti_diag', 'anti_diag_codes',
        'middle_row', 'middle_row_codes',
        'middle_col', 'middle_col_codes'
    ]
    name_map = {
        'first_row': '第一行为',
        'last_row': '最后一行为',
        'first_col': '最左一列为',
        'last_col': '最右一列为',
        'diag': '主对角线为',
        'anti_diag': '副对角线为',
        'middle_row': '中间一行为',
        'middle_col': '中间一列为',
        # 编码线索的中文说明
        'first_row_codes': '第一行的编码序列为',
        'last_row_codes': '最后一行的编码序列为',
        'first_col_codes': '最左一列的编码序列为',
        'last_col_codes': '最右一列的编码序列为',
        'diag_codes': '主对角线的编码序列为',
        'anti_diag_codes': '副对角线的编码序列为',
        'middle_row_codes': '中间一行的编码序列为',
        'middle_col_codes': '中间一列的编码序列为',
    }
    parts: List[str] = []
    for k in order:
        if k in clues:
            parts.append(f"{name_map[k]} {clues[k]}")
    if not parts:
        return ''
    # 使用中文顿号与逗号拼接，末尾不加英文标点
    return '，'.join(parts)

def vowel_rule_text(include_y: bool) -> str:
    """
    返回是否将Y视作元音的中文说明
    """
    return '本题将Y视作元音' if include_y else '本题不将Y视作元音'

def answer_example(n: int) -> str:
    """
    根据维度生成对角线对称且中心为元音的示例答案字符串（不含空格）
    """
    if n == 3:
        grid = [
            ['A','B','C'],
            ['B','E','D'],
            ['C','D','F'],
        ]
        rows = [''.join(row) for row in grid]
        return format_codes_grid(map_words_to_codes(rows))
    elif n == 5:
        grid = [
            ['A','B','C','D','E'],
            ['B','F','G','H','I'],
            ['C','G','E','J','K'],
            ['D','H','J','M','N'],
            ['E','I','K','N','O'],
        ]
        rows = [''.join(row) for row in grid]
        return format_codes_grid(map_words_to_codes(rows))
    else:
        # 通用构造：确保中心为E并对称
        mid = n // 2
        letters = list(string.ascii_uppercase)
        grid = [['A'] * n for _ in range(n)]
        for i in range(n):
            for j in range(i, n):
                ch = 'E' if (i == j == mid and n % 2 == 1) else random.choice(letters)
                grid[i][j] = ch
                grid[j][i] = ch
        rows = [''.join(row) for row in grid]
        return format_codes_grid(map_words_to_codes(rows))

# -----------------------------
# 通用重构与唯一性校验
def _parse_codes_seq(s: str, n: int) -> List[int]:
    """
    从字符串中解析长度为n的编码序列（0到25），允许任意非数字分隔符
    """
    if not isinstance(s, str):
        raise ValueError('Code sequence must be a string')
    nums = [int(x) for x in re.findall(r'\d+', s)]
    if len(nums) != n:
        raise ValueError('Code sequence length mismatch')
    for v in nums:
        if v < 0 or v > 25:
            raise ValueError('Code out of range 0..25')
    return nums

def reconstruct_from_clues_general(clues: Dict[str, str], n: int) -> str:
    """
    在关于主对角线对称规则下，根据线索重构n×n网格，输出统一答案格式字符串
    线索键支持：
      字母类：first_row, last_row, first_col, last_col, diag, anti_diag, middle_row, middle_col
      编码类：first_row_codes, last_row_codes, first_col_codes, last_col_codes, diag_codes, anti_diag_codes, middle_row_codes, middle_col_codes
    """
    def _norm(s: Optional[str]) -> Optional[str]:
        return s.strip().upper() if isinstance(s, str) else None

    normalized = {k: _norm(v) for k, v in clues.items()}
    # 对字母类线索长度校验
    letter_keys = ['first_row', 'last_row', 'first_col', 'last_col', 'diag', 'anti_diag', 'middle_row', 'middle_col']
    for k in letter_keys:
        v = normalized.get(k)
        if v is not None and len(v) != n:
            raise ValueError(f'Clue length mismatch: {k}')

    grid: List[List[Optional[str]]] = [[None] * n for _ in range(n)]

    def set_cell(i: int, j: int, ch: str):
        # 设置grid[i][j]并同步对称位置grid[j][i]
        curr = grid[i][j]
        if curr is not None and curr != ch:
            raise ValueError('Clue conflict at cell')
        grid[i][j] = ch
        # 对称位置
        curr_sym = grid[j][i]
        if curr_sym is not None and curr_sym != ch:
            raise ValueError('Symmetric conflict at cell')
        grid[j][i] = ch

    # 应用字母类行列线索
    fr = normalized.get('first_row')
    if fr:
        for j in range(n):
            set_cell(0, j, fr[j])
    lr = normalized.get('last_row')
    if lr:
        for j in range(n):
            set_cell(n - 1, j, lr[j])
    fc = normalized.get('first_col')
    if fc:
        for i in range(n):
            set_cell(i, 0, fc[i])
    lc = normalized.get('last_col')
    if lc:
        for i in range(n):
            set_cell(i, n - 1, lc[i])

    # 主对角线字母类
    dg = normalized.get('diag')
    if dg:
        for i in range(n):
            set_cell(i, i, dg[i])

    # 副对角线字母类（左下到右上）
    ad = normalized.get('anti_diag')
    if ad:
        for i in range(n):
            ch = ad[i]
            set_cell(n - 1 - i, i, ch)  # 同步grid[i][n-1-i]

    # 中间行列（仅奇数）字母类
    if n % 2 == 1:
        mr = normalized.get('middle_row')
        if mr:
            i = n // 2
            for j in range(n):
                set_cell(i, j, mr[j])
        mc = normalized.get('middle_col')
        if mc:
            j = n // 2
            for i in range(n):
                set_cell(i, j, mc[i])

    # 应用编码类线索（解析后转字母再填充）
    # 行编码
    frc = clues.get('first_row_codes')
    if frc:
        seq = _parse_codes_seq(frc, n)
        for j in range(n):
            set_cell(0, j, _code_to_char(seq[j]))
    lrc = clues.get('last_row_codes')
    if lrc:
        seq = _parse_codes_seq(lrc, n)
        for j in range(n):
            set_cell(n - 1, j, _code_to_char(seq[j]))
    # 列编码
    fcc = clues.get('first_col_codes')
    if fcc:
        seq = _parse_codes_seq(fcc, n)
        for i in range(n):
            set_cell(i, 0, _code_to_char(seq[i]))
    lcc = clues.get('last_col_codes')
    if lcc:
        seq = _parse_codes_seq(lcc, n)
        for i in range(n):
            set_cell(i, n - 1, _code_to_char(seq[i]))
    # 对角线编码
    dgc = clues.get('diag_codes')
    if dgc:
        seq = _parse_codes_seq(dgc, n)
        for i in range(n):
            set_cell(i, i, _code_to_char(seq[i]))
    adc = clues.get('anti_diag_codes')
    if adc:
        seq = _parse_codes_seq(adc, n)
        for i in range(n):
            ch = _code_to_char(seq[i])
            set_cell(n - 1 - i, i, ch)  # 同步grid[i][n-1-i]
    # 中间行列编码
    if n % 2 == 1:
        mrc = clues.get('middle_row_codes')
        if mrc:
            seq = _parse_codes_seq(mrc, n)
            i = n // 2
            for j in range(n):
                set_cell(i, j, _code_to_char(seq[j]))
        mcc = clues.get('middle_col_codes')
        if mcc:
            seq = _parse_codes_seq(mcc, n)
            j = n // 2
            for i in range(n):
                set_cell(i, j, _code_to_char(seq[i]))

    # 检查是否所有格子都已确定
    for i in range(n):
        for j in range(n):
            if grid[i][j] is None:
                raise ValueError('Clues are insufficient for a unique reconstruction')

    # 转为编码网格并格式化
    codes_grid: List[List[int]] = [[_char_to_code(grid[i][j]) for j in range(n)] for i in range(n)]
    return format_codes_grid(codes_grid)

def validate_unique_clues_general(clues: Dict[str, str], n: int, include_y: bool) -> bool:
    """
    验证线索在主对角线对称与中心为元音的环境下能否唯一重构。
    标准：reconstruct_from_clues_general成功且所有单元均被确定，并额外检查：
      1）中心格为元音（是否包含Y由include_y决定）
      2）答案矩阵关于主对角线对称（grid[i][j] == grid[j][i]）
    """
    try:
        ans = reconstruct_from_clues_general(clues, n)
        letters = re.findall(r'[A-Z]', ans)
        if len(letters) != n * n:
            return False
        # 组装矩阵
        grid: List[List[str]] = [letters[i * n:(i + 1) * n] for i in range(n)]
        # 对称性校验
        for i in range(n):
            for j in range(n):
                if grid[i][j] != grid[j][i]:
                    return False
        # 中心元音校验（奇数阶）
        if n % 2 == 1:
            mid = n // 2
            center = grid[mid][mid]
            vowels = ['A', 'E', 'I', 'O', 'U'] + (['Y'] if include_y else [])
            if center not in vowels:
                return False
        return True
    except Exception:
        return False

# -----------------------------
# 兼容旧版函数（供3×3专用）
def reconstruct_from_clues(first_row: str, first_col: str, last_col: str, diag: str) -> str:
    """
    3×3专用重构，保留以兼容旧版
    """
    fr = first_row.strip().upper()
    fc = first_col.strip().upper()
    lc = last_col.strip().upper()
    dg = diag.strip().upper()
    if not (len(fr) == len(fc) == len(lc) == len(dg) == 3):
        raise ValueError('All clues must be 3 letters long')
    a, b, c = fr[0], fr[1], fr[2]
    e = dg[1]
    i = dg[2]
    f = lc[1]
    if fc[0] != a or fc[1] != b or fc[2] != c:
        raise ValueError('first_col is inconsistent with first_row under symmetry')
    if lc[0] != c or lc[2] != i:
        raise ValueError('last_col is inconsistent with first_row/diag under symmetry')
    if dg[0] != a:
        raise ValueError('diag is inconsistent with first_row under symmetry')
    grid_chars = [
        [a, b, c],
        [b, e, f],
        [c, f, i],
    ]
    codes_grid: List[List[int]] = [[_char_to_code(ch) for ch in row] for row in grid_chars]
    return format_codes_grid(codes_grid)

def validate_unique_3x3_clues(first_row: str, first_col: str, last_col: str, diag: str) -> bool:
    """
    3×3线索唯一性验证（兼容旧版）
    """
    fr = first_row.strip().upper()
    fc = first_col.strip().upper()
    lc = last_col.strip().upper()
    dg = diag.strip().upper()
    if not (len(fr) == len(fc) == len(lc) == len(dg) == 3):
        return False
    if dg[0] != fr[0]:
        return False
    if fc != fr:
        return False
    if lc[0] != fr[2] or lc[2] != dg[2]:
        return False
    try:
        _ = reconstruct_from_clues(fr, fc, lc, dg)
    except Exception:
        return False
    return True