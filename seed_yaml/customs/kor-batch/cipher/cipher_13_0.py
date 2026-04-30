# filename: cipher_13_0.py
from typing import List, Tuple, Set, Dict, Optional
import random
import time

# -----------------------
# 基础工具
# -----------------------
def _grid_letters(omit_letter: str) -> List[str]:
    omit = (omit_letter or 'J').upper()
    return [chr(ord('A') + i) for i in range(26) if chr(ord('A') + i) != omit]

def generate_grid(omit_letter: str = 'J') -> List[List[str]]:
    letters = _grid_letters(omit_letter)
    random.shuffle(letters)
    return [letters[i * 5:(i + 1) * 5] for i in range(5)]

def grid_to_rows(grid: List[List[str]]) -> List[str]:
    return [' '.join(row) for row in grid]

def _pos_map(grid: List[List[str]]) -> Dict[str, Tuple[int, int]]:
    pos: Dict[str, Tuple[int, int]] = {}
    for r in range(5):
        for c in range(5):
            pos[grid[r][c]] = (r, c)
    return pos

def _valid_set(grid: List[List[str]]) -> Set[str]:
    return set(ch for row in grid for ch in row)

def _clean_to_grid(s: str, grid: List[List[str]]) -> str:
    valid = _valid_set(grid)
    s = (s or '').upper()
    return ''.join(ch for ch in s if ch in valid)

def generate_plain(length: int, grid: List[List[str]]) -> str:
    letters = [ch for row in grid for ch in row]
    n = max(1, int(length))
    return ''.join(random.choice(letters) for _ in range(n))

# -----------------------
# 置换与文字说明
# -----------------------
def generate_permutation() -> List[int]:
    """生成一个0..4的随机置换"""
    base = list(range(5))
    random.shuffle(base)
    return base

def _inverse_perm(perm: List[int]) -> List[int]:
    inv = [0] * len(perm)
    for i, p in enumerate(perm):
        inv[p] = i
    return inv

def permutation_to_text(perm: List[int]) -> str:
    """将置换以中文映射文字输出：如 0映射到1 1映射到4 ... 表示原坐标i映射为perm[i]"""
    items = [f"{i}映射到{perm[i]}" for i in range(5)]
    return ' '.join(items)

def perm_to_list_text(perm: List[int]) -> str:
    """将置换以数组文本输出：[p0, p1, p2, p3, p4]，表示原坐标i映射为perm[i]"""
    return '[' + ', '.join(str(x) for x in perm) + ']'

def order_to_text(concat_order: str) -> str:
    """rows_cols -> 先行后列；cols_rows -> 先列后行"""
    return '先行后列' if concat_order == 'rows_cols' else '先列后行'

def bool_to_zh(b: bool) -> str:
    """True/False -> 是/否"""
    return '是' if b else '否'

def _is_identity_perm(perm: List[int]) -> bool:
    return all(perm[i] == i for i in range(len(perm)))

# -----------------------
# 加解密核心（扩展版）
# -----------------------
def _transform_coords(rows: List[int],
                      cols: List[int],
                      row_perm: Optional[List[int]],
                      col_perm: Optional[List[int]],
                      row_shift: int,
                      col_shift: int) -> Tuple[List[int], List[int]]:
    n = len(rows)
    rp = row_perm if row_perm is not None else [0, 1, 2, 3, 4]
    cp = col_perm if col_perm is not None else [0, 1, 2, 3, 4]
    out_r = [(rp[rows[i]] + row_shift) % 5 for i in range(n)]
    out_c = [(cp[cols[i]] + col_shift) % 5 for i in range(n)]
    return out_r, out_c

def _itransform_coords(rows: List[int],
                       cols: List[int],
                       row_perm: Optional[List[int]],
                       col_perm: Optional[List[int]],
                       row_shift: int,
                       col_shift: int) -> Tuple[List[int], List[int]]:
    n = len(rows)
    rp = row_perm if row_perm is not None else [0, 1, 2, 3, 4]
    cp = col_perm if col_perm is not None else [0, 1, 2, 3, 4]
    rpi = _inverse_perm(rp)
    cpi = _inverse_perm(cp)
    out_r = [rpi[(rows[i] - row_shift) % 5] for i in range(n)]
    out_c = [cpi[(cols[i] - col_shift) % 5] for i in range(n)]
    return out_r, out_c

def _encrypt_block(block: str,
                   grid: List[List[str]],
                   concat_order: str,
                   row_shift: int,
                   col_shift: int,
                   row_perm: Optional[List[int]],
                   col_perm: Optional[List[int]],
                   reverse_each_block: bool) -> str:
    if not block:
        return ''
    pos = _pos_map(grid)
    rows: List[int] = []
    cols: List[int] = []
    for ch in block:
        r, c = pos[ch]
        rows.append(r)
        cols.append(c)
    rows2, cols2 = _transform_coords(rows, cols, row_perm, col_perm, row_shift, col_shift)
    if concat_order == 'rows_cols':
        seq = rows2 + cols2
    else:
        seq = cols2 + rows2
    if reverse_each_block:
        seq = list(reversed(seq))
    res = []
    for i in range(0, len(seq), 2):
        r = seq[i]
        c = seq[i + 1]
        res.append(grid[r][c])
    return ''.join(res)

def _decrypt_block(block: str,
                   grid: List[List[str]],
                   concat_order: str,
                   row_shift: int,
                   col_shift: int,
                   row_perm: Optional[List[int]],
                   col_perm: Optional[List[int]],
                   reverse_each_block: bool) -> str:
    if not block:
        return ''
    pos = _pos_map(grid)
    coords: List[int] = []
    for ch in block:
        r, c = pos[ch]
        coords.append(r)
        coords.append(c)
    if reverse_each_block:
        coords = list(reversed(coords))
    n = len(block)
    if concat_order == 'rows_cols':
        rows2 = coords[:n]
        cols2 = coords[n:]
    else:
        cols2 = coords[:n]
        rows2 = coords[n:]
    rows, cols = _itransform_coords(rows2, cols2, row_perm, col_perm, row_shift, col_shift)
    res = []
    for i in range(n):
        res.append(grid[rows[i]][cols[i]])
    return ''.join(res)

def encrypt_text(plaintext: str,
                 grid: List[List[str]],
                 concat_order: str = 'rows_cols',
                 period: int = 0,
                 row_shift: int = 0,
                 col_shift: int = 0,
                 row_perm: Optional[List[int]] = None,
                 col_perm: Optional[List[int]] = None,
                 reverse_each_block: bool = False) -> str:
    cleaned = _clean_to_grid(plaintext, grid)
    if not cleaned:
        return ''
    n = len(cleaned)
    step = n if not period or period <= 0 else period
    res: List[str] = []
    for i in range(0, n, step):
        sub = cleaned[i:i + step]
        res.append(_encrypt_block(sub, grid, concat_order, row_shift, col_shift, row_perm, col_perm, reverse_each_block))
    return ''.join(res)

def decrypt_text(ciphertext: str,
                 grid: List[List[str]],
                 concat_order: str = 'rows_cols',
                 period: int = 0,
                 row_shift: int = 0,
                 col_shift: int = 0,
                 row_perm: Optional[List[int]] = None,
                 col_perm: Optional[List[int]] = None,
                 reverse_each_block: bool = False) -> str:
    cleaned = _clean_to_grid(ciphertext, grid)
    if not cleaned:
        return ''
    n = len(cleaned)
    step = n if not period or period <= 0 else period
    res: List[str] = []
    for i in range(0, n, step):
        sub = cleaned[i:i + step]
        res.append(_decrypt_block(sub, grid, concat_order, row_shift, col_shift, row_perm, col_perm, reverse_each_block))
    return ''.join(res)

# -----------------------
# 规则中文说明（更明确的步骤表达）
# -----------------------
def rule_description(concat_order: str,
                     period: int,
                     row_shift: int,
                     col_shift: int,
                     row_perm: List[int],
                     col_perm: List[int],
                     reverse_each_block: bool) -> str:
    """
    与实现严格一致的中文规则说明：
    - 所有分段以字符数为单位进行；period为0表示不分段（整体作为一段），末段不足按实际字符数处理。
    - 置换映射方向均为“原坐标i映射为perm[i]”。
    - 对每一段内的每个字符，先定位原行号r与列号c：
        r1 = row_perm[r]；c1 = col_perm[c]
        r2 = (r1 + row_shift) mod 5；c2 = (c1 + col_shift) mod 5
    - 按拼接顺序生成序列：
        rows_cols：依次写出所有r2，再依次写出所有c2；
        cols_rows：依次写出所有c2，再依次写出所有r2。
      若设置反转，则在该段拼接完成后将整个序列反转一次。
    - 最后从该序列按顺序每两个数字作为一对行列坐标读取字母，串联得到该段的密文；解密按完全相反步骤执行。
    """
    order_text = '先依次写出所有行号 再依次写出所有列号' if concat_order == 'rows_cols' else '先依次写出所有列号 再依次写出所有行号'
    seg_text = f'按字符数每段长度为 {period} 分段 末段不足按实际字符数处理' if period and period > 0 else '不分段处理 即整个字符串视为一段'
    rev_text = '若设置为反转 则在该段拼接完成后将序列整体反转一次' if reverse_each_block else '不进行反转'
    return (
        f'所有分段以字符数为单位进行 {seg_text} 置换映射方向为原坐标i映射为perm[i] '
        f'对每个字符先定位到原行号与列号 行列均用0到4编号 '
        f'行号按映射后加{row_shift}并对5取模 列号按映射后加{col_shift}并对5取模 '
        f'对于每一段 {order_text} {rev_text} '
        f'最后从得到的序列中按顺序每两个数字作为行号与列号读取对应字母 串联成为密文 解密按完全相反步骤执行'
    )

# -----------------------
# 答案与字符合法性校验（用于断言）
# -----------------------
def is_valid_chars(s: str, grid: List[List[str]]) -> bool:
    """检查字符串是否为大写且仅由网格字母组成"""
    if not s:
        return False
    valid = _valid_set(grid)
    if any(not ('A' <= ch <= 'Z') for ch in s):
        return False
    if any(ch not in valid for ch in s):
        return False
    return True

# -----------------------
# 唯一解与可逆性验证（加强格式与复杂度检查）
# -----------------------
def verify_puzzle(grid: List[List[str]],
                  concat_order: str,
                  period: int,
                  row_shift: int,
                  col_shift: int,
                  row_perm: List[int],
                  col_perm: List[int],
                  reverse_each_block: bool,
                  plaintext: str,
                  ciphertext: str,
                  time_limit: float = 2.0) -> bool:
    """
    验证：
    1) 至少存在两个非平凡变换：下列条件中至少有2项为真：
       - 分段长度>0；
       - 反转为真；
       - 行位移或列位移非零；
       - 拼接顺序为先列后行；
       - 行置换或列置换非恒等。
    2) 给定明文与给定密文不相同；
    3) 25个单字母映射互不相同（单字符为置换）；
    4) 若干随机字符串满足 解密(加密(x))==x；
    5) 题面给定的明文与密文分别与规则自洽：
       - 解密(加密(plaintext)) == plaintext；
       - 加密(解密(ciphertext)) == ciphertext。
    6) 所有参与字符串均为网格字母集合子集且为大写；
    带时间上限，失败返回False。
    """
    start = time.time()
    letters = [ch for row in grid for ch in row]
    valid = set(letters)

    # 基本格式检查：题面明文与密文字符合法
    pt = (plaintext or '').upper()
    ct_given = (ciphertext or '').upper()
    if any(ch not in valid for ch in pt):
        return False
    if any(ch not in valid for ch in ct_given):
        return False

    # 1) 非平凡复杂度约束（至少两项）
    complexity_flags = [
        bool(period and period > 0),
        bool(reverse_each_block),
        (row_shift % 5) != 0,
        (col_shift % 5) != 0,
        concat_order == 'cols_rows',
        not _is_identity_perm(row_perm),
        not _is_identity_perm(col_perm),
    ]
    if sum(1 for f in complexity_flags if f) < 2:
        return False

    # 2) 明文与密文不相同，避免显见线索
    if pt == ct_given:
        return False

    # 3) 单字符置换检查（period=0 保证单字符不被分段）
    single_map = set()
    for ch in letters:
        ct = encrypt_text(ch, grid, concat_order, 0, row_shift, col_shift, row_perm, col_perm, reverse_each_block)
        if len(ct) != 1:
            return False
        if ct[0] not in valid:
            return False
        single_map.add(ct[0])
        if time.time() - start > time_limit:
            return False
    if len(single_map) != 25:
        return False

    # 4) 随机回环检查
    for _ in range(60):
        L = random.randint(1, 10)
        rnd = ''.join(random.choice(letters) for _ in range(L))
        ct = encrypt_text(rnd, grid, concat_order, period, row_shift, col_shift, row_perm, col_perm, reverse_each_block)
        pt_back = decrypt_text(ct, grid, concat_order, period, row_shift, col_shift, row_perm, col_perm, reverse_each_block)
        if rnd != pt_back:
            return False
        if any(ch not in valid for ch in ct):
            return False
        if any(ch not in valid for ch in pt_back):
            return False
        if time.time() - start > time_limit:
            return False

    # 5) 题面自洽性检查
    ct_from_pt = encrypt_text(pt, grid, concat_order, period, row_shift, col_shift, row_perm, col_perm, reverse_each_block)
    pt_back2 = decrypt_text(ct_from_pt, grid, concat_order, period, row_shift, col_shift, row_perm, col_perm, reverse_each_block)
    if pt_back2 != pt or len(ct_from_pt) == 0:
        return False
    if any(ch not in valid for ch in ct_from_pt):
        return False
    if any(ch not in valid for ch in pt_back2):
        return False

    pt_from_ct = decrypt_text(ct_given, grid, concat_order, period, row_shift, col_shift, row_perm, col_perm, reverse_each_block)
    ct_back2 = encrypt_text(pt_from_ct, grid, concat_order, period, row_shift, col_shift, row_perm, col_perm, reverse_each_block)
    if ct_back2 != ct_given or len(pt_from_ct) == 0:
        return False
    if any(ch not in valid for ch in pt_from_ct):
        return False
    if any(ch not in valid for ch in ct_back2):
        return False

    return True