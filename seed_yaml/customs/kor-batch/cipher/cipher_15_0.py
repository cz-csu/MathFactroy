# -*- coding: utf-8 -*-
# cipher_15_2.py

"""
构建5x5网格的二元加密与解密规则及生成辅助函数，并加入基于校验对的唯一规则三元组推断与验证：
- 网格：25个互异大写字母，去除J
- 规则族参数：
  - 行标来源：left 行首字母 或 right 行尾字母
  - 列标来源：top 列顶字母 或 bottom 列底字母
  - 拼接顺序：rowcol 先行标后列标 或 colrow 先列标后行标
- 推理流程：
  1. 题面给出2组校验明文与密文，二者在同一网格与同一规则三元组下成立
  2. 由两组校验对在8种候选三元组中唯一确定真实三元组（允许第一组即唯一）
  3. 使用该唯一三元组完成后续加密与解密任务
- 保持往返一致性：解密后再加密应回到规范化密文
"""

import re
import random
from typing import List, Tuple


def choose_one(lst):
    """从给定列表中随机选择一个元素。"""
    return random.choice(list(lst))


def gen_alphabet_without_j() -> List[str]:
    """生成去除J的25个大写字母列表。"""
    return [ch for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if ch != 'J']


def shuffle_list(xs: List[str]) -> List[str]:
    """返回打乱后的列表副本，不修改原列表。"""
    ys = list(xs)
    random.shuffle(ys)
    return ys


def to_grid25(flat: List[str]) -> List[List[str]]:
    """将长度为25的列表转为5x5网格。"""
    if len(flat) != 25:
        raise ValueError('flat length must be 25')
    return [flat[i * 5:(i + 1) * 5] for i in range(5)]


def get_row_markers(grid: List[List[str]], mode: str) -> List[str]:
    """
    返回行标列表：
    - mode == 'left'  使用每行最左侧字母
    - mode == 'right' 使用每行最右侧字母
    """
    if mode not in ('left', 'right'):
        raise ValueError('row mode must be left or right')
    idx = 0 if mode == 'left' else -1
    return [str(row[idx]).upper() for row in grid]


def get_col_markers(grid: List[List[str]], mode: str) -> List[str]:
    """
    返回列标列表：
    - mode == 'top'    使用最上行的5个字母
    - mode == 'bottom' 使用最下行的5个字母
    """
    if mode not in ('top', 'bottom'):
        raise ValueError('col mode must be top or bottom')
    row = grid[0] if mode == 'top' else grid[-1]
    return [str(x).upper() for x in row]


def grid_to_text(grid: List[List[str]]) -> str:
    """格式化网格用于题面描述：每行用空格分隔，行与行之间用分号分隔。"""
    rows = [' '.join(str(ch).upper() for ch in row) for row in grid]
    return '; '.join(rows)


def _clean_plaintext(s: str) -> str:
    """去除非字母字符 转为大写 并移除字母J。"""
    s = re.sub(r'[^A-Za-z]', '', str(s)).upper()
    return s.replace('J', '')


def _clean_ciphertext(s: str) -> str:
    """去除非字母字符 并转为大写。"""
    return re.sub(r'[^A-Za-z]', '', str(s)).upper()


def gen_plaintext(length: int, alphabet: List[str]) -> str:
    """按指定长度从给定字母表随机生成明文字符串。"""
    if length <= 0:
        length = 1
    base = [ch for ch in alphabet if ch != 'J']
    if not base:
        base = gen_alphabet_without_j()
    return ''.join(random.choice(base) for _ in range(int(length)))


def _pos_map(grid: List[List[str]]):
    """构建字母到坐标的查找表。"""
    pos = {}
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            pos[str(ch).upper()] = (r, c)
    return pos


def encrypt_cipher_v2(plaintext: str,
                      grid: List[List[str]],
                      row_markers: List[str],
                      col_markers: List[str],
                      pair_order: str) -> str:
    """
    通用加密：
    - 将字母定位其所在行和列
    - 取该行的行标与该列的列标
    - 根据 pair_order 拼接二元对
      - 'rowcol' 先行标后列标
      - 'colrow' 先列标后行标
    """
    if pair_order not in ('rowcol', 'colrow'):
        raise ValueError('pair_order must be rowcol or colrow')

    s = _clean_plaintext(plaintext)
    pos = _pos_map(grid)
    out = []
    for ch in s:
        if ch not in pos:
            continue
        r, c = pos[ch]
        a = str(row_markers[r]).upper()
        b = str(col_markers[c]).upper()
        out.append(a + b if pair_order == 'rowcol' else b + a)
    return ''.join(out)


def decrypt_cipher_v2(ciphertext: str,
                      grid: List[List[str]],
                      row_markers: List[str],
                      col_markers: List[str],
                      pair_order: str) -> str:
    """
    通用解密：
    - 每两字符为一组
    - 若 pair_order 为 rowcol，则第1字符定位行标，第2字符定位列标
    - 若 pair_order 为 colrow，则第1字符定位列标，第2字符定位行标
    - 回读网格单元得到明文
    """
    if pair_order not in ('rowcol', 'colrow'):
        raise ValueError('pair_order must be rowcol or colrow')

    s = _clean_ciphertext(ciphertext)
    row_map = {str(h).upper(): i for i, h in enumerate(row_markers)}
    col_map = {str(b).upper(): j for j, b in enumerate(col_markers)}

    out = []
    for i in range(0, len(s) - 1, 2):
        x1, x2 = s[i], s[i + 1]
        if pair_order == 'rowcol':
            if x1 not in row_map or x2 not in col_map:
                continue
            r = row_map[x1]
            c = col_map[x2]
        else:
            if x1 not in col_map or x2 not in row_map:
                continue
            c = col_map[x1]
            r = row_map[x2]
        out.append(str(grid[r][c]).upper())
    return ''.join(out)


def validate_roundtrip_v2(ciphertext: str,
                          grid: List[List[str]],
                          row_markers: List[str],
                          col_markers: List[str],
                          pair_order: str) -> bool:
    """
    校验往返：decrypt 后再 encrypt 是否得到同一密文的规范化版本。
    """
    c_norm = _clean_ciphertext(ciphertext)
    decoded = decrypt_cipher_v2(c_norm, grid, row_markers, col_markers, pair_order)
    reenc = encrypt_cipher_v2(decoded, grid, row_markers, col_markers, pair_order)
    return reenc == c_norm


def rule_text_family() -> str:
    """
    生成对规则家族的说明文本，不包含具体选择：
    - 行标取自每行最左或最右
    - 列标取自最上行或最下行
    - 拼接顺序为先行后列或先列后行
    - 密文按两字符一组连续书写，所有字母为大写且不包含J
    """
    return '规则家族说明 行标取自每行最左或最右二选一 列标取自最上行或最下行二选一 拼接顺序为先行后列或先列后行 密文按两字符一组连续书写 输出为不含空格的大写字母序列 且不包含字母J'


def _all_rule_triples() -> List[Tuple[str, str, str]]:
    """枚举8种候选规则三元组。"""
    rows = ['left', 'right']
    cols = ['top', 'bottom']
    orders = ['rowcol', 'colrow']
    triples = []
    for r in rows:
        for c in cols:
            for o in orders:
                triples.append((r, c, o))
    return triples


def _encrypt_with_triple(pt: str, grid: List[List[str]],
                         triple: Tuple[str, str, str]) -> str:
    rmode, cmode, order = triple
    rmarks = get_row_markers(grid, rmode)
    cmarks = get_col_markers(grid, cmode)
    return encrypt_cipher_v2(pt, grid, rmarks, cmarks, order)


def deduce_rules_via_pairs(grid: List[List[str]],
                           pairs: List[Tuple[str, str]]) -> List[Tuple[str, str, str]]:
    """
    给定网格与一组或多组校验对(p_i, c_i)，返回所有满足 encrypt(p_i)==clean(c_i) 的候选规则三元组。
    """
    cand = []
    pairs_norm = [( _clean_plaintext(p), _clean_ciphertext(c) ) for p, c in pairs]
    for triple in _all_rule_triples():
        ok = True
        for pt, ct in pairs_norm:
            if _encrypt_with_triple(pt, grid, triple) != ct:
                ok = False
                break
        if ok:
            cand.append(triple)
    return cand


def gen_unique_calibrations(grid: List[List[str]],
                            row_mode: str,
                            col_mode: str,
                            pair_order: str,
                            alphabet: List[str],
                            outer_tries: int = 500,
                            inner_tries: int = 1200) -> Tuple[str, str, str, str]:
    """
    生成两组校验对，使其对8种候选三元组的约束唯一，返回 (pt1, ct1, pt2, ct2)。
    算法（改进版允许第一组即唯一）：
      1) 寻找第一对(pt1, ct1)，其候选集合cand1包含真实三元组且 |cand1| >= 1；
      2) 在此基础上寻找第二对(pt2, ct2)，使得 cand1 与 cand2 的交集唯一且等于真实三元组；
    强化兜底：若在尝试范围内未成功，扩大搜索范围，仍失败则抛出异常，避免返回空值。
    """
    base_triple = (row_mode, col_mode, pair_order)

    def rand_len1():
        return random.randint(4, 7)

    def rand_len2():
        return random.randint(4, 8)

    # 第一步：寻找合格的第一对（只需包含真实三元组，候选数>=1即可）
    cand1 = None
    pt1 = ct1 = ''
    for _ in range(outer_tries):
        l1 = rand_len1()
        pt1 = gen_plaintext(l1, alphabet)
        ct1 = _encrypt_with_triple(pt1, grid, base_triple)
        tmp = deduce_rules_via_pairs(grid, [(pt1, ct1)])
        if base_triple in tmp and len(tmp) >= 1:
            cand1 = tmp
            break
    if cand1 is None:
        # 扩大搜索范围再试一次
        for _ in range(outer_tries * 2):
            l1 = random.randint(3, 9)
            pt1 = gen_plaintext(l1, alphabet)
            ct1 = _encrypt_with_triple(pt1, grid, base_triple)
            tmp = deduce_rules_via_pairs(grid, [(pt1, ct1)])
            if base_triple in tmp and len(tmp) >= 1:
                cand1 = tmp
                break
    if cand1 is None:
        raise RuntimeError('Failed to generate a valid first calibration pair')

    # 第二步：寻找令交集唯一的第二对
    pt2 = ct2 = ''
    last_best = None
    for _ in range(inner_tries):
        l2 = rand_len2()
        # 尽量不同长度、不同内容，防退化
        if l2 == len(pt1):
            l2 = max(3, min(10, l2 + random.choice([-1, 1])))
        pt2 = gen_plaintext(l2, alphabet)
        if pt2 == pt1:
            continue
        ct2 = _encrypt_with_triple(pt2, grid, base_triple)
        cand2 = deduce_rules_via_pairs(grid, [(pt2, ct2)])
        inter = [t for t in cand1 if t in cand2]
        if inter == [base_triple]:
            return pt1, ct1, pt2, ct2
        # 记录最小非唯一交集，以便兜底
        if last_best is None or (len(inter) < len(last_best[0]) and len(inter) >= 1):
            last_best = (inter, (pt1, ct1, pt2, ct2))

    # 扩大搜索范围兜底
    for _ in range(inner_tries * 2):
        l2 = random.randint(3, 10)
        pt2 = gen_plaintext(l2, alphabet)
        if pt2 == pt1:
            continue
        ct2 = _encrypt_with_triple(pt2, grid, base_triple)
        cand2 = deduce_rules_via_pairs(grid, [(pt2, ct2)])
        inter = [t for t in cand1 if t in cand2]
        if inter == [base_triple]:
            return pt1, ct1, pt2, ct2
        if last_best is None or (len(inter) < len(last_best[0]) and len(inter) >= 1):
            last_best = (inter, (pt1, ct1, pt2, ct2))

    if last_best is not None and len(last_best[0]) >= 1:
        # 虽未达唯一，但确保不返回空，交由外层唯一性断言过滤
        _, (pt1, ct1, pt2, ct2) = last_best
        return pt1, ct1, pt2, ct2

    # 最终失败，不返回空字符串
    raise RuntimeError('Failed to generate two calibration pairs with uniqueness')


def unique_rules_ok(grid: List[List[str]],
                    pt1: str, ct1: str,
                    pt2: str, ct2: str,
                    row_mode: str, col_mode: str, pair_order: str) -> bool:
    """
    校验唯一性与正确性：两组校验对在8个候选中唯一定位到给定三元组。
    """
    cand = deduce_rules_via_pairs(grid, [(pt1, ct1), (pt2, ct2)])
    if len(cand) != 1:
        return False
    r, c, o = cand[0]
    return (r == row_mode) and (c == col_mode) and (o == pair_order)


def format_triple(row_mode: str, col_mode: str, pair_order: str) -> str:
    """将三元规则格式化为'left, top, rowcol'这样的字符串。"""
    return f'{row_mode}, {col_mode}, {pair_order}'


# 兼容旧版演示函数
def encrypt_cipher(plaintext: str,
                   grid: List[List[str]],
                   row_headers: List[str],
                   col_bottoms: List[str]) -> str:
    return encrypt_cipher_v2(plaintext, grid, row_headers, col_bottoms, 'rowcol')


def decrypt_cipher(ciphertext: str,
                   grid: List[List[str]],
                   row_headers: List[str],
                   col_bottoms: List[str]) -> str:
    return decrypt_cipher_v2(ciphertext, grid, row_headers, col_bottoms, 'rowcol')


def validate_roundtrip(ciphertext: str,
                       grid: List[List[str]],
                       row_headers: List[str],
                       col_bottoms: List[str]) -> bool:
    return validate_roundtrip_v2(ciphertext, grid, row_headers, col_bottoms, 'rowcol')


def _only_AZ_no_J(s: str) -> bool:
    """检查仅含A-Z且不含J。"""
    if not s:
        return False
    if any((ch < 'A' or ch > 'Z') for ch in s):
        return False
    return 'J' not in s


def validate_encrypt_submission(ans: str,
                                plaintext: str,
                                grid: List[List[str]],
                                row_markers: List[str],
                                col_markers: List[str],
                                pair_order: str) -> bool:
    """
    校验加密题的提交：
    - ans 只包含大写字母且不含 J
    - 长度等于 2 * len(plaintext)
    - 解密 ans 的结果等于 plaintext
    """
    if pair_order not in ('rowcol', 'colrow'):
        return False
    pt = _clean_plaintext(plaintext)
    a = _clean_ciphertext(ans)
    if len(a) != 2 * len(pt):
        return False
    if not _only_AZ_no_J(a):
        return False
    back = decrypt_cipher_v2(a, grid, row_markers, col_markers, pair_order)
    return back == pt


if __name__ == '__main__':
    # 简单自检与唯一性演示
    alphabet = gen_alphabet_without_j()
    flat = shuffle_list(alphabet)
    grid = to_grid25(flat)
    row_mode = choose_one(['left', 'right'])
    col_mode = choose_one(['top', 'bottom'])
    order = choose_one(['rowcol', 'colrow'])
    pt1, ct1, pt2, ct2 = gen_unique_calibrations(grid, row_mode, col_mode, order, alphabet)
    ok = unique_rules_ok(grid, pt1, ct1, pt2, ct2, row_mode, col_mode, order)
    rows = get_row_markers(grid, row_mode)
    cols = get_col_markers(grid, col_mode)
    pt = gen_plaintext(12, alphabet)
    ct = encrypt_cipher_v2(pt, grid, rows, cols, order)
    back = decrypt_cipher_v2(ct, grid, rows, cols, order)
    print('Grid:', grid_to_text(grid))
    print('Family:', rule_text_family())
    print('Cal1:', pt1, '->', ct1)
    print('Cal2:', pt2, '->', ct2)
    print('Unique OK:', ok)
    print('Triple:', format_triple(row_mode, col_mode, order))
    print('PT:', pt)
    print('CT:', ct)
    print('Back:', back)
    print('Roundtrip OK:', validate_roundtrip_v2(ct, grid, rows, cols, order))