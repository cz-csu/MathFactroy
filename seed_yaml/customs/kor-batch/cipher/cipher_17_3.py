# filename: cipher_17_7.py
import random
import string
from typing import List


def _chunk_rows(text: str, width: int) -> List[str]:
    if width <= 0:
        raise ValueError("width must be positive")
    rows = []
    for i in range(0, len(text), width):
        rows.append(text[i:i + width])
    return rows


def _columns_from_rows(rows: List[str], width: int) -> List[str]:
    cols = []
    for c in range(width):
        col_chars = []
        for r in range(len(rows)):
            if c < len(rows[r]):
                col_chars.append(rows[r][c])
        cols.append(''.join(col_chars))
    return cols


def _columns_by_column_fill(text: str, width: int) -> List[str]:
    if width <= 0:
        raise ValueError("width must be positive")
    n = len(text)
    if n == 0:
        return ['' for _ in range(width)]
    row_count = (n + width - 1) // width  # ceil(n / width)
    cols = []
    for c in range(width):
        start = c * row_count
        end = min(n, start + row_count)
        cols.append(text[start:end])
    return cols


def _dir_for_col(col_idx: int, mode: str, start_down: bool) -> str:
    if mode == 'uniform':
        return 'down' if start_down else 'up'
    if start_down:
        return 'down' if (col_idx % 2 == 0) else 'up'
    else:
        return 'up' if (col_idx % 2 == 0) else 'down'


def _apply_direction_to_columns(cols: List[str], mode: str, start_down: bool) -> List[str]:
    adjusted = []
    for i, col in enumerate(cols):
        direction = _dir_for_col(i, mode, start_down)
        if direction == 'up':
            adjusted.append(col[::-1])
        else:
            adjusted.append(col)
    return adjusted


def repeat_char(ch: str, n: int) -> str:
    if not isinstance(ch, str) or len(ch) != 1:
        raise ValueError("separator must be a single character")
    if n <= 0:
        raise ValueError("repeat times must be positive")
    return ch * n


# ---------------- Legacy simple gateway (kept for completeness) ----------------
def encrypt_gateway(plaintext: str, max_len: int, sep_char: str, sep_repeat: int, mode: str, start_down: bool) -> str:
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    if not isinstance(sep_char, str):
        raise TypeError("sep_char must be a string")
    if max_len <= 0:
        raise ValueError("max_len must be positive")
    if mode not in ('uniform', 'zigzag'):
        raise ValueError("mode must be 'uniform' or 'zigzag'")

    sep_str = repeat_char(sep_char, sep_repeat)
    rows = _chunk_rows(plaintext, max_len)
    cols = _columns_from_rows(rows, max_len)
    cols = _apply_direction_to_columns(cols, mode, start_down)
    return sep_str.join(cols) + sep_str


def decrypt_gateway(ciphertext: str, max_len: int, sep_char: str, sep_repeat: int, mode: str, start_down: bool) -> str:
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    if not isinstance(sep_char, str):
        raise TypeError("sep_char must be a string")
    if mode not in ('uniform', 'zigzag'):
        raise ValueError("mode must be 'uniform' or 'zigzag'")

    sep_str = repeat_char(sep_char, sep_repeat)
    parts = [p for p in ciphertext.split(sep_str) if p != '']
    if len(parts) == 0:
        return ""
    parts = _apply_direction_to_columns(parts, mode, start_down)

    n_rows = max((len(p) for p in parts), default=0)
    rows = []
    for r in range(n_rows):
        row_chars = []
        for c in range(len(parts)):
            col = parts[c]
            if r < len(col):
                row_chars.append(col[r])
        rows.append(''.join(row_chars))
    return ''.join(rows)
# -----------------------------------------------------------------------------


# --------------------- New advanced reordering utilities ---------------------
def get_permutation(n: int, mode: str, k: int) -> List[int]:
    if n <= 0:
        return []
    if mode == 'identity':
        return list(range(n))
    elif mode == 'rotate':
        k = 0 if n == 0 else (k % n)
        # rotate-right by k: new[j] = orig[(j - k) % n]
        return [((j - k) % n) for j in range(n)]
    elif mode == 'evens_first':
        evens = [i for i in range(n) if i % 2 == 0]
        odds = [i for i in range(n) if i % 2 == 1]
        return evens + odds
    else:
        raise ValueError("perm_mode must be 'identity', 'rotate' or 'evens_first'")


def apply_perm(lst: List[str], perm: List[int]) -> List[str]:
    return [lst[i] for i in perm]


def invert_perm(lst: List[str], perm: List[int]) -> List[str]:
    if len(lst) != len(perm):
        raise ValueError("length mismatch for inverse permutation")
    res = [None] * len(lst)
    for new_idx, orig_idx in enumerate(perm):
        res[orig_idx] = lst[new_idx]
    return res


def block_transform(lst: List[str], block_size: int, flip_odd: bool) -> List[str]:
    if block_size <= 1:
        return list(lst)
    out = []
    n = len(lst)
    gi = 0
    for start in range(0, n, block_size):
        block = lst[start:start + block_size]
        do_flip = (gi % 2 == 1 and flip_odd) or (gi % 2 == 0 and (not flip_odd))
        if do_flip:
            block = list(reversed(block))
        out.extend(block)
        gi += 1
    return out
# -----------------------------------------------------------------------------


# ------------------------ Advanced gateway (extended) ------------------------
def encrypt_gateway_ext(plaintext: str, max_len: int, sep_char: str, sep_repeat: int,
                        mode: str, start_down: bool, read_order: str, fill_mode: str,
                        head_sep: bool, tail_times: int,
                        perm_mode: str, rot_k: int, block_size: int, flip_odd: bool) -> str:
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    if not isinstance(sep_char, str):
        raise TypeError("sep_char must be a string")
    if max_len <= 0:
        raise ValueError("max_len must be positive")
    if mode not in ('uniform', 'zigzag'):
        raise ValueError("mode must be 'uniform' or 'zigzag'")
    if read_order not in ('ltr', 'rtl'):
        raise ValueError("read_order must be 'ltr' or 'rtl'")
    if fill_mode not in ('row', 'column'):
        raise ValueError("fill_mode must be 'row' or 'column'")
    if tail_times <= 0:
        raise ValueError("tail_times must be positive")
    if perm_mode not in ('identity', 'rotate', 'evens_first'):
        raise ValueError("perm_mode invalid")
    if block_size <= 0:
        raise ValueError("block_size must be positive")

    sep_str = repeat_char(sep_char, sep_repeat)

    if fill_mode == 'row':
        rows = _chunk_rows(plaintext, max_len)
        cols = _columns_from_rows(rows, max_len)
    else:
        cols = _columns_by_column_fill(plaintext, max_len)

    cols = _apply_direction_to_columns(cols, mode, start_down)
    if read_order == 'rtl':
        cols = list(reversed(cols))

    perm = get_permutation(len(cols), perm_mode, rot_k)
    cols = apply_perm(cols, perm)

    cols = block_transform(cols, block_size, flip_odd)

    body = sep_str.join(cols)
    head = sep_str if head_sep else ''
    tail = sep_str * tail_times
    return head + body + tail


def decrypt_gateway_ext(ciphertext: str, max_len: int, sep_char: str, sep_repeat: int,
                        mode: str, start_down: bool, read_order: str, fill_mode: str,
                        head_sep: bool, tail_times: int,
                        perm_mode: str, rot_k: int, block_size: int, flip_odd: bool) -> str:
    if not isinstance(ciphertext:=''+ciphertext if isinstance(ciphertext,str) else ciphertext, str):
        raise TypeError("ciphertext must be a string")
    if not isinstance(sep_char, str):
        raise TypeError("sep_char must be a string")
    if mode not in ('uniform', 'zigzag'):
        raise ValueError("mode must be 'uniform' or 'zigzag'")
    if read_order not in ('ltr', 'rtl'):
        raise ValueError("read_order must be 'ltr' or 'rtl'")
    if fill_mode not in ('row', 'column'):
        raise ValueError("fill_mode must be 'row' or 'column'")
    if tail_times <= 0:
        raise ValueError("tail_times must be positive")
    if perm_mode not in ('identity', 'rotate', 'evens_first'):
        raise ValueError("perm_mode invalid")
    if block_size <= 0:
        raise ValueError("block_size must be positive")

    sep_str = repeat_char(sep_char, sep_repeat)
    parts = [p for p in ciphertext.split(sep_str) if p != '']
    if len(parts) == 0:
        return ""

    parts = block_transform(parts, block_size, flip_odd)
    perm = get_permutation(len(parts), perm_mode, rot_k)
    parts = invert_perm(parts, perm)

    if read_order == 'rtl':
        parts = list(reversed(parts))

    parts = _apply_direction_to_columns(parts, mode, start_down)

    if fill_mode == 'row':
        n_rows = max((len(p) for p in parts), default=0)
        rows = []
        for r in range(n_rows):
            row_chars = []
            for c in range(len(parts)):
                col = parts[c]
                if r < len(col):
                    row_chars.append(col[r])
            rows.append(''.join(row_chars))
        return ''.join(rows)
    else:
        return ''.join(parts)
# -----------------------------------------------------------------------------


def _format_answer(enc: str, dec: str) -> str:
    lb = chr(91)  # '['
    rb = chr(93)  # ']'
    open_tag = lb + lb
    close_tag = rb + rb
    pivot = close_tag + '====' + open_tag
    return open_tag + enc + pivot + dec + close_tag


def combined_enc_dec(plaintext_e: str, ciphertext_d: str, max_len: int, sep_char: str,
                     sep_repeat: int, mode: str, start_down: bool) -> str:
    enc = encrypt_gateway(plaintext_e, max_len, sep_char, sep_repeat, mode, start_down)
    dec = decrypt_gateway(ciphertext_d, max_len, sep_char, sep_repeat, mode, start_down)
    return _format_answer(enc, dec)


def combined_enc_dec_ext(plaintext_e: str, ciphertext_d: str, max_len: int, sep_char: str,
                         sep_repeat: int, mode: str, start_down: bool, read_order: str,
                         fill_mode: str, head_sep: bool, tail_times: int,
                         perm_mode: str, rot_k: int, block_size: int, flip_odd: bool) -> str:
    enc = encrypt_gateway_ext(plaintext_e, max_len, sep_char, sep_repeat, mode, start_down,
                              read_order, fill_mode, head_sep, tail_times,
                              perm_mode, rot_k, block_size, flip_odd)
    dec = decrypt_gateway_ext(ciphertext_d, max_len, sep_char, sep_repeat, mode, start_down,
                              read_order, fill_mode, head_sep, tail_times,
                              perm_mode, rot_k, block_size, flip_odd)
    return _format_answer(enc, dec)


# ------------------------ Random parameter generators ------------------------
def pick_separator() -> str:
    return random.choice(['#', '|', '@', '%'])


def gen_plaintext(width: int) -> str:
    if width <= 0:
        width = 6
    n = random.randint(3 * width, 5 * width)
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(n))


def pick_direction_mode() -> str:
    return random.choice(['uniform', 'zigzag'])


def pick_start_down() -> bool:
    return random.choice([True, False])


def pick_read_order() -> str:
    return random.choice(['ltr', 'rtl'])


def pick_fill_mode() -> str:
    return random.choice(['row', 'column'])


def pick_head_sep() -> bool:
    return random.choice([True, False])


def pick_tail_times() -> int:
    return random.choice([1, 2])


def pick_perm_mode() -> str:
    return random.choice(['rotate', 'evens_first', 'identity'])


def compute_rot_k(max_len: int, sep_repeat: int, tail_times: int) -> int:
    if max_len <= 1:
        return 0
    base = (sep_repeat * 2 + tail_times) % max_len
    k = base if base != 0 else 1
    return k


def pick_block_size(max_len: int) -> int:
    upper = max(1, min(3, max_len))
    return random.randint(1, upper)


def pick_flip_parity() -> bool:
    return random.choice([True, False])
# -----------------------------------------------------------------------------


# --------------------------- Natural language desc ---------------------------
def describe_direction(mode: str, start_down: bool) -> str:
    if mode == 'uniform':
        return '统一自上而下' if start_down else '统一自下而上'
    if start_down:
        return '按列交替从第1列开始自上而下后一列自下而上依次交替'
    else:
        return '按列交替从第1列开始自下而上后一列自上而下依次交替'


def describe_order(read_order: str) -> str:
    return '从左到右' if read_order == 'ltr' else '从右到左'


def describe_fill(fill_mode: str, width: int) -> str:
    if fill_mode == 'row':
        return '行优先填充的严格定义为 将明文按行宽为{0}自左向右依次写满若干行 最后一行不足时保留实际长度 然后按列读取 每一列为各行在该列位置的字符自上而下依次拼接'.format(width)
    else:
        return '列优先填充的严格定义为 设宽度为{0} 明文长度为N 令R为向上取整N除以{0} 第c列为原明文的子串区间c乘以R到最小值N与c加一乘以R其中c从0开始'.format(width)


def describe_sep_rules(head_sep: bool, tail_times: int) -> str:
    head_part = '在开头先追加一个分隔片段' if head_sep else '开头不追加分隔片段'
    tail_part = f'在末尾追加{tail_times}次分隔片段'
    return f'{head_part} 且 {tail_part}'


def describe_perm(perm_mode: str, rot_k: int) -> str:
    if perm_mode == 'identity':
        return '保持列原始顺序不变'
    elif perm_mode == 'rotate':
        return f'循环右移{rot_k}列 即新序列第j位对应原序列第j减去{rot_k}再模列数的位置 列索引从0开始计数'
    else:
        return '先取所有偶数索引列再取所有奇数索引列且各自保持相对顺序 列索引从0开始计数'


def describe_block(block_size: int, flip_odd: bool) -> str:
    if block_size <= 1:
        return '不进行组内反转'
    parity = '奇数' if flip_odd else '偶数'
    return f'按分组编号从0开始计数 每组{block_size}列 将{parity}编号的组整体逆序 非该奇偶的组保持不变'


def describe_decrypt(read_order: str, fill_mode: str) -> str:
    order_part = '若输出顺序为从右到左则在此处逆转顺序 否则保持不变'
    fill_part = '列优先填充时直接拼接各列 行优先填充时按行重建再拼接'
    return f'解密的严格逆序为 首先按分隔片段拆分并忽略因首尾追加导致的空段 然后依次进行分组反转 置换的逆变换 {order_part} 接着按列方向执行自反变换 最后按填充模式还原明文 {fill_part}'
# -----------------------------------------------------------------------------


# --------------------------- Validation utilities ----------------------------
def instance_is_valid(plaintext_e: str, ciphertext_d: str, max_len: int, sep_char: str,
                      sep_repeat: int, mode: str, start_down: bool) -> bool:
    try:
        sep_str = repeat_char(sep_char, sep_repeat)
        dtext = decrypt_gateway(ciphertext_d, max_len, sep_char, sep_repeat, mode, start_down)
        reenc = encrypt_gateway(dtext, max_len, sep_char, sep_repeat, mode, start_down)
        if reenc != ciphertext_d:
            return False
        enc = encrypt_gateway(plaintext_e, max_len, sep_char, sep_repeat, mode, start_down)
        if not enc.endswith(sep_str):
            return False
        if decrypt_gateway(enc, max_len, sep_char, sep_repeat, mode, start_down) != plaintext_e:
            return False
        return True
    except Exception:
        return False


def instance_is_valid_ext(plaintext_e: str, ciphertext_d: str, max_len: int, sep_char: str,
                          sep_repeat: int, mode: str, start_down: bool, read_order: str,
                          fill_mode: str, head_sep: bool, tail_times: int,
                          perm_mode: str, rot_k: int, block_size: int, flip_odd: bool) -> bool:
    try:
        dtext = decrypt_gateway_ext(ciphertext_d, max_len, sep_char, sep_repeat, mode, start_down,
                                    read_order, fill_mode, head_sep, tail_times,
                                    perm_mode, rot_k, block_size, flip_odd)
        reenc = encrypt_gateway_ext(dtext, max_len, sep_char, sep_repeat, mode, start_down,
                                    read_order, fill_mode, head_sep, tail_times,
                                    perm_mode, rot_k, block_size, flip_odd)
        if reenc != ciphertext_d:
            return False
        enc = encrypt_gateway_ext(plaintext_e, max_len, sep_char, sep_repeat, mode, start_down,
                                  read_order, fill_mode, head_sep, tail_times,
                                  perm_mode, rot_k, block_size, flip_odd)
        if decrypt_gateway_ext(enc, max_len, sep_char, sep_repeat, mode, start_down,
                               read_order, fill_mode, head_sep, tail_times,
                               perm_mode, rot_k, block_size, flip_odd) != plaintext_e:
            return False
        return True
    except Exception:
        return False


def unique_answer_check(plaintext_e: str, ciphertext_d: str, max_len: int, sep_char: str,
                        sep_repeat: int, mode: str, start_down: bool, read_order: str,
                        fill_mode: str, head_sep: bool, tail_times: int,
                        perm_mode: str, rot_k: int, block_size: int, flip_odd: bool) -> bool:
    try:
        out1 = combined_enc_dec_ext(plaintext_e, ciphertext_d, max_len, sep_char, sep_repeat,
                                    mode, start_down, read_order, fill_mode, head_sep, tail_times,
                                    perm_mode, rot_k, block_size, flip_odd)
        out2 = combined_enc_dec_ext(plaintext_e, ciphertext_d, max_len, sep_char, sep_repeat,
                                    mode, start_down, read_order, fill_mode, head_sep, tail_times,
                                    perm_mode, rot_k, block_size, flip_odd)
        return out1 == out2
    except Exception:
        return False


def answer_format_check(s: str) -> bool:
    try:
        if not isinstance(s, str):
            return False
        lb = chr(91)  # '['
        rb = chr(93)  # ']'
        open_tag = lb + lb
        close_tag = rb + rb
        pivot = close_tag + '====' + open_tag
        if not (len(s) >= 4 and s[:2] == open_tag and s[-2:] == close_tag):
            return False
        idx = s.find(pivot)
        if idx == -1:
            return False
        left = s[2:idx]
        right = s[idx + len(pivot): -2]
        if len(left) == 0 or len(right) == 0:
            return False
        if any(ch not in string.ascii_uppercase for ch in right):
            return False
        allowed = set(string.ascii_uppercase + '#|@%')
        if any(ch not in allowed for ch in left):
            return False
        return True
    except Exception:
        return False
# -----------------------------------------------------------------------------