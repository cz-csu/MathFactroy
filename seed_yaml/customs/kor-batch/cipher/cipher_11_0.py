# filename: cipher_11_0.py
from typing import List, Tuple, Dict
import random
import string


# -------------------------------
# 基础工具
# -------------------------------
def randint_inclusive(a: int, b: int) -> int:
    """Inclusive randint helper."""
    return random.randint(a, b)


def choose_one(items: List):
    """Randomly choose one item from a list."""
    if not items:
        raise ValueError("choose_one requires a non-empty list")
    return random.choice(items)


def shuffle_with_seed(seq: List[str], seed: int) -> List[str]:
    """Return a shuffled copy of seq using a fixed seed."""
    rng = random.Random(seed)
    arr = list(seq)
    rng.shuffle(arr)
    return arr


def len_str(s: str) -> int:
    """返回字符串长度，避免在YAML中直接使用len。"""
    return len(s)


# -------------------------------
# 字母表与文本清洗
# -------------------------------
def build_alphabet(alpha_mode: str) -> List[str]:
    """
    根据 alpha_mode 返回 25 字母表：
    - 'drop_Q': 去除 Q
    - 'drop_J': 去除 J
    - 'merge_IJ': 合并 I 与 J，网格中去除 J
    """
    if alpha_mode not in ['drop_Q', 'drop_J', 'merge_IJ']:
        raise ValueError("alpha_mode must be one of ['drop_Q', 'drop_J', 'merge_IJ']")
    if alpha_mode == 'drop_Q':
        return [ch for ch in string.ascii_uppercase if ch != 'Q']
    # drop_J 或 merge_IJ 都生成无 J 的 25 字母表
    return [ch for ch in string.ascii_uppercase if ch != 'J']


def alpha_mode_note(alpha_mode: str) -> str:
    """返回中文说明，避免英文引号。"""
    if alpha_mode == 'drop_Q':
        return '统一使用二十五个大写字母 删除Q'
    if alpha_mode == 'drop_J':
        return '统一使用二十五个大写字母 删除J'
    # merge_IJ
    return '统一使用二十五个大写字母 合并I与J 将J按I处理'


def _clean_plaintext_general(s: str, alpha_mode: str, pad_letter: str) -> str:
    """
    明文清洗：保留字母 转为大写 按 alpha_mode 处理 J 或 Q
    若长度为奇数 在末尾补 pad_letter
    """
    filtered = ''.join(ch for ch in s if ch.isalpha()).upper()
    if alpha_mode == 'drop_Q':
        filtered = filtered.replace('Q', '')
    elif alpha_mode == 'drop_J':
        filtered = filtered.replace('J', '')
    elif alpha_mode == 'merge_IJ':
        filtered = filtered.replace('J', 'I')
    if len(filtered) % 2 == 1:
        filtered += pad_letter
    return filtered


def _clean_ciphertext(ciphertext: str) -> str:
    """密文清洗：保留字母并转为大写，若为奇数长度末尾丢弃一个字符以保证成对。"""
    ct = ''.join(ch for ch in ciphertext if ch.isalpha()).upper()
    if len(ct) % 2 == 1:
        ct = ct[:-1]
    return ct


# 对外暴露的清洗函数（供 YAML 断言调用）
def clean_plaintext_for_eval(s: str, alpha_mode: str, pad_letter: str) -> str:
    """封装对明文的清洗逻辑，供断言调用。"""
    return _clean_plaintext_general(s, alpha_mode, pad_letter)


def clean_ciphertext_for_eval(s: str) -> str:
    """封装对密文的清洗逻辑，供断言调用。"""
    return _clean_ciphertext(s)


def all_in_alphabet(s: str, alphabet: List[str]) -> bool:
    """检查字符串 s 的每个字符都在给定的 25 字母表中。"""
    allowed = set(alphabet)
    return all(ch in allowed for ch in s)


# -------------------------------
# 网格生成与展示
# -------------------------------
def generate_grid_by_seed(alphabet: List[str], seed: int) -> List[List[str]]:
    """Generate a 5x5 grid from given alphabet using a seed-based permutation."""
    perm = shuffle_with_seed(alphabet, seed)
    return [perm[i * 5:(i + 1) * 5] for i in range(5)]


def grid_to_text(grid: List[List[str]]) -> str:
    """Render a 5x5 grid into multi-line text with spaces between letters."""
    return '\n'.join([' '.join(row) for row in grid])


def _build_pos_index(grid: List[List[str]]) -> Dict[str, Tuple[int, int]]:
    """Build letter -> (row, col) position map for a 5x5 grid."""
    pos = {}
    for r in range(5):
        for c in range(5):
            pos[grid[r][c]] = (r, c)
    return pos


# -------------------------------
# 规则配置与描述
# -------------------------------
def make_rule_config() -> Dict[str, int]:
    """
    随机生成网格角色与坐标规则配置：
    - pos_first: 第一个明文字母定位所用网格 1..4
    - pos_second: 第二个明文字母定位所用网格 1..4 且不同于 pos_first
    - out_first: 从剩余两张网格中选一张作为第一位置取密文字母
    - out_second: 另一张作为第二位置取密文字母
    - order: 12 或 21 表示输出顺序
    - pair_mode: 'direct' 或 'swap_cols' 或 'swap_rows' 行列交叉模式
    - rc_swap_second: 0 或 1 是否将第二个明文字母的行列对调后再参与交叉
    - row_shift_f, col_shift_f: 第一输出网格的行列偏移 0..4
    - row_shift_s, col_shift_s: 第二输出网格的行列偏移 0..4
    """
    grids = [1, 2, 3, 4]
    pos_first = choose_one(grids)
    remain = [g for g in grids if g != pos_first]
    pos_second = choose_one(remain)
    remain2 = [g for g in grids if g not in [pos_first, pos_second]]
    random.shuffle(remain2)
    out_first, out_second = remain2[0], remain2[1]
    order = choose_one([12, 21])
    pair_mode = choose_one(['direct', 'swap_cols', 'swap_rows'])
    rc_swap_second = choose_one([0, 1])
    row_shift_f = randint_inclusive(0, 4)
    col_shift_f = randint_inclusive(0, 4)
    row_shift_s = randint_inclusive(0, 4)
    col_shift_s = randint_inclusive(0, 4)
    return {
        'pos_first': pos_first,
        'pos_second': pos_second,
        'out_first': out_first,
        'out_second': out_second,
        'order': order,
        'pair_mode': pair_mode,
        'rc_swap_second': rc_swap_second,
        'row_shift_f': row_shift_f,
        'col_shift_f': col_shift_f,
        'row_shift_s': row_shift_s,
        'col_shift_s': col_shift_s
    }


def _num_to_cn(n: int) -> str:
    mapping = {1: '一', 2: '二', 3: '三', 4: '四'}
    return mapping.get(n, str(n))


def rules_to_text(cfg: Dict[str, int], pad_letter: str, alpha_mode: str) -> str:
    """
    输出中文规则描述，完全对应实现：
    - 明文清洗与填充
    - 密文清洗规则
    - 两个定位网格与两个输出网格
    - 行列交叉模式与第二字母行列互换设置
    - 两个输出网格的坐标模五偏移
    - 输出顺序
    - 解密的逆过程说明
    """
    pos_f = _num_to_cn(cfg['pos_first'])
    pos_s = _num_to_cn(cfg['pos_second'])
    out_f = _num_to_cn(cfg['out_first'])
    out_s = _num_to_cn(cfg['out_second'])
    order_text = '先取第一再取第二' if cfg['order'] == 12 else '先取第二再取第一'
    alpha_note = alpha_mode_note(alpha_mode)

    mode_map = {
        'direct': '不交叉 第一输出使用第一字母所在的行与列 第二输出使用第二字母所在的行与列',
        'swap_cols': '列交叉 第一输出使用第一字母所在的行与第二字母所在的列 第二输出使用第二字母所在的行与第一字母所在的列',
        'swap_rows': '行交叉 第一输出使用第二字母所在的行与第一字母所在的列 第二输出使用第一字母所在的行与第二字母所在的列'
    }
    mode_text = mode_map.get(cfg['pair_mode'], '不交叉')

    rc_swap_text = '在定位第二个明文字母时将其行列对调后再参与交叉' if cfg['rc_swap_second'] else '在定位第二个明文字母时不进行行列对调'

    shift_f_text = f'第一输出网格行加{cfg["row_shift_f"]} 列加{cfg["col_shift_f"]} 模五'
    shift_s_text = f'第二输出网格行加{cfg["row_shift_s"]} 列加{cfg["col_shift_s"]} 模五'

    lines = []
    lines.append(f'{alpha_note}')
    lines.append(f'明文清洗规则 保留字母 转为大写 按上述字母模式处理 若长度为奇数在末尾补{pad_letter} 然后按顺序两两成对')
    lines.append('密文清洗规则 保留字母 转为大写 若为奇数长度末尾丢弃一个字符 以保证成对')
    lines.append(f'定位规则 每对中字母一在网格{pos_f}中定位取其行列 字母二在网格{pos_s}中定位取其行列')
    lines.append(f'输出网格 分别在网格{out_f}与网格{out_s}的对应行列取字母')
    lines.append(f'交叉模式 {mode_text}')
    lines.append(f'{rc_swap_text}')
    lines.append(f'坐标偏移 {shift_f_text} {shift_s_text}')
    lines.append(f'输出顺序 {order_text}')
    lines.append('解密按上述过程严格反向执行 先在密文字母对应的输出网格定位 再逆向还原到明文字母所在的定位网格 坐标偏移按模五逆加 行列交叉按对应顺序逆还原 若加密时对第二字母行列对调 解密时需再次对调')
    return '\n'.join(lines)


# -------------------------------
# 通用加解密（含交叉与偏移）
# -------------------------------
def _pick_grid(grids: List[List[List[str]]], idx_1_based: int) -> List[List[str]]:
    return grids[idx_1_based - 1]


def _apply_shift(r: int, c: int, dr: int, dc: int) -> Tuple[int, int]:
    return (r + dr) % 5, (c + dc) % 5


def _inv_shift(r: int, c: int, dr: int, dc: int) -> Tuple[int, int]:
    return (r - dr) % 5, (c - dc) % 5


def encrypt_general(plaintext: str,
                    grid1: List[List[str]],
                    grid2: List[List[str]],
                    grid3: List[List[str]],
                    grid4: List[List[str]],
                    cfg: Dict[str, int],
                    alpha_mode: str,
                    pad_letter: str) -> str:
    """
    通用四表位加密，包含：
    - 行列交叉模式 pair_mode
    - 第二字母行列对调 rc_swap_second
    - 输出前模五偏移
    - 固定输出顺序
    """
    pt = _clean_plaintext_general(plaintext, alpha_mode, pad_letter)
    grids = [grid1, grid2, grid3, grid4]
    pos_f_grid = _pick_grid(grids, cfg['pos_first'])
    pos_s_grid = _pick_grid(grids, cfg['pos_second'])
    out_f_grid = _pick_grid(grids, cfg['out_first'])
    out_s_grid = _pick_grid(grids, cfg['out_second'])

    pos_f = _build_pos_index(pos_f_grid)
    pos_s = _build_pos_index(pos_s_grid)

    out_chars = []
    for i in range(0, len(pt), 2):
        p1 = pt[i]
        p2 = pt[i + 1]
        r1, c1 = pos_f[p1]
        r2, c2 = pos_s[p2]
        # 可选对第二字母行列对调
        if cfg['rc_swap_second']:
            r2, c2 = c2, r2

        # 交叉规则前的坐标
        if cfg['pair_mode'] == 'direct':
            rf, cf = r1, c1
            rs, cs = r2, c2
        elif cfg['pair_mode'] == 'swap_cols':
            rf, cf = r1, c2
            rs, cs = r2, c1
        else:  # 'swap_rows'
            rf, cf = r2, c1
            rs, cs = r1, c2

        # 输出偏移
        rf, cf = _apply_shift(rf, cf, cfg['row_shift_f'], cfg['col_shift_f'])
        rs, cs = _apply_shift(rs, cs, cfg['row_shift_s'], cfg['col_shift_s'])

        c1_out = out_f_grid[rf][cf]
        c2_out = out_s_grid[rs][cs]
        if cfg['order'] == 12:
            out_chars.extend([c1_out, c2_out])
        else:
            out_chars.extend([c2_out, c1_out])
    return ''.join(out_chars)


def decrypt_general(ciphertext: str,
                    grid1: List[List[str]],
                    grid2: List[List[str]],
                    grid3: List[List[str]],
                    grid4: List[List[str]],
                    cfg: Dict[str, int],
                    alpha_mode: str,
                    pad_letter: str) -> str:
    """
    通用四表位解密：
    - 先在输出网格定位密文字母
    - 逆偏移
    - 逆交叉还原两处坐标
    - 若启用 rc_swap_second 则对第二字母坐标再行列对调一次
    - 回到定位网格取明文字母
    """
    ct = _clean_ciphertext(ciphertext)
    grids = [grid1, grid2, grid3, grid4]
    pos_f_grid = _pick_grid(grids, cfg['pos_first'])
    pos_s_grid = _pick_grid(grids, cfg['pos_second'])
    out_f_grid = _pick_grid(grids, cfg['out_first'])
    out_s_grid = _pick_grid(grids, cfg['out_second'])

    pos_out_f = _build_pos_index(out_f_grid)
    pos_out_s = _build_pos_index(out_s_grid)

    out = []
    for i in range(0, len(ct), 2):
        c_first = ct[i]
        c_second = ct[i + 1]
        if cfg['order'] == 12:
            rf, cf = pos_out_f[c_first]
            rs, cs = pos_out_s[c_second]
        else:
            rs, cs = pos_out_s[c_first]
            rf, cf = pos_out_f[c_second]

        # 逆偏移
        rf, cf = _inv_shift(rf, cf, cfg['row_shift_f'], cfg['col_shift_f'])
        rs, cs = _inv_shift(rs, cs, cfg['row_shift_s'], cfg['col_shift_s'])

        # 逆交叉：还原到交叉前的两个坐标对
        if cfg['pair_mode'] == 'direct':
            r1, c1 = rf, cf
            r2_sw, c2_sw = rs, cs
        elif cfg['pair_mode'] == 'swap_cols':
            r1, c1 = rf, cs
            r2_sw, c2_sw = rs, cf
        else:  # 'swap_rows'
            r1, c1 = rs, cs
            r2_sw, c2_sw = rf, cf

        # 若加密时对第二字母行列对调，这里还原
        if cfg['rc_swap_second']:
            r2, c2 = c2_sw, r2_sw
        else:
            r2, c2 = r2_sw, c2_sw

        p1 = pos_f_grid[r1][c1]
        p2 = pos_s_grid[r2][c2]
        out.extend([p1, p2])
    return ''.join(out)


# -------------------------------
# 网格有效性与实例校验与唯一性验证
# -------------------------------
def is_valid_grid_alpha(grid: List[List[str]], alphabet: List[str]) -> bool:
    """检查网格是否是给定 25 字母表的一种排列。"""
    target = set(alphabet)
    flat = [ch for row in grid for ch in row]
    return len(flat) == 25 and set(flat) == target


def is_valid_instance_general(plaintext: str,
                              ciphertext: str,
                              grid1: List[List[str]],
                              grid2: List[List[str]],
                              grid3: List[List[str]],
                              grid4: List[List[str]],
                              cfg: Dict[str, int],
                              alpha_mode: str,
                              pad_letter: str,
                              alphabet: List[str]) -> bool:
    """校验网格有效且加解密一致。"""
    # 网格有效性
    if not (is_valid_grid_alpha(grid1, alphabet) and
            is_valid_grid_alpha(grid2, alphabet) and
            is_valid_grid_alpha(grid3, alphabet) and
            is_valid_grid_alpha(grid4, alphabet)):
        return False

    # 明文回环
    enc = encrypt_general(plaintext, grid1, grid2, grid3, grid4, cfg, alpha_mode, pad_letter)
    dec_from_enc = decrypt_general(enc, grid1, grid2, grid3, grid4, cfg, alpha_mode, pad_letter)
    if dec_from_enc != _clean_plaintext_general(plaintext, alpha_mode, pad_letter):
        return False

    # 密文回环
    ct_clean = _clean_ciphertext(ciphertext)
    dec = decrypt_general(ct_clean, grid1, grid2, grid3, grid4, cfg, alpha_mode, pad_letter)
    re_enc = encrypt_general(dec, grid1, grid2, grid3, grid4, cfg, alpha_mode, pad_letter)
    if re_enc != ct_clean:
        return False

    return True


def _bijection_check_all_bigrams(grid1: List[List[str]],
                                 grid2: List[List[str]],
                                 grid3: List[List[str]],
                                 grid4: List[List[str]],
                                 cfg: Dict[str, int],
                                 alpha_mode: str,
                                 pad_letter: str,
                                 alphabet: List[str]) -> bool:
    """
    枚举 25x25 全部二元组，检查加密是单射且解密可逆。
    复杂度固定 625 次，对每道题可在毫秒级完成。
    """
    seen: Dict[str, str] = {}
    for a in alphabet:
        for b in alphabet:
            pt = a + b
            ct = encrypt_general(pt, grid1, grid2, grid3, grid4, cfg, alpha_mode, pad_letter)
            if len(ct) != 2:
                return False
            if ct in seen and seen[ct] != pt:
                # 不唯一
                return False
            seen[ct] = pt
            back = decrypt_general(ct, grid1, grid2, grid3, grid4, cfg, alpha_mode, pad_letter)
            if back != pt:
                return False
    return True


def is_unique_instance_general(plaintext: str,
                               ciphertext: str,
                               grid1: List[List[str]],
                               grid2: List[List[str]],
                               grid3: List[List[str]],
                               grid4: List[List[str]],
                               cfg: Dict[str, int],
                               alpha_mode: str,
                               pad_letter: str,
                               alphabet: List[str]) -> bool:
    """
    唯一性验证：有效性回环 + 全二元组双向可逆与单射检查。
    """
    if not is_valid_instance_general(plaintext, ciphertext, grid1, grid2, grid3, grid4, cfg, alpha_mode, pad_letter, alphabet):
        return False
    return _bijection_check_all_bigrams(grid1, grid2, grid3, grid4, cfg, alpha_mode, pad_letter, alphabet)


# -------------------------------
# 示例与随机明文
# -------------------------------
def generate_random_plaintext(n: int, alphabet: List[str]) -> str:
    """Generate a random uppercase string of length n using provided alphabet."""
    return ''.join(random.choice(alphabet) for _ in range(max(1, n)))


def alphabet_no_q() -> List[str]:
    """兼容保留：返回去除 Q 的 25 字母表。"""
    return [ch for ch in string.ascii_uppercase if ch != 'Q']