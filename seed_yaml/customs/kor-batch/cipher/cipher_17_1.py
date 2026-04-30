# File: cipher_17_5.py
import random
import string
from typing import List, Optional


def rand_int(lo: int, hi: int) -> int:
    """Return a random integer in [lo, hi]."""
    if lo > hi:
        lo, hi = hi, lo
    return random.randint(lo, hi)


def rand_choice(seq):
    """Return a random element from a non-empty sequence."""
    if not seq:
        raise ValueError("rand_choice received an empty sequence")
    return random.choice(seq)


def gen_keyword(length: int) -> str:
    """
    Generate an uppercase keyword of given length.
    Ensures at least 3 distinct letters for variability.
    """
    letters = string.ascii_uppercase
    while True:
        kw = ''.join(random.choice(letters) for _ in range(length))
        if len(set(kw)) >= min(3, length):
            return kw


def gen_separator() -> str:
    """
    Generate a visible non-alphanumeric single-character separator from a safe set.
    """
    candidates = ['@', '#', '|', '/', ':', ';', '%', '&', '+', '=']
    return rand_choice(candidates)


def gen_plaintext(length: int, avoid: Optional[str] = None) -> str:
    """
    Generate an uppercase plaintext of given length, avoiding `avoid` if provided.
    """
    pool = [ch for ch in string.ascii_uppercase if ch != (avoid or '')]
    return ''.join(random.choice(pool) for _ in range(length))


def compute_width_general(keyword: str, rule_type: str, offset: int) -> int:
    """
    Compute width based on rule_type and offset, clamped to [3, 10].
    Supported rule_type:
      - 'len'           : base = len(keyword)
      - 'uniq'          : base = number of distinct letters in keyword
      - 'half'          : base = ceil(len(keyword) / 2)
      - 'uniq_plus1'    : base = len(set(keyword)) + 1
      - 'uniq_minus1'   : base = max(1, len(set(keyword)) - 1)
    width = clamp(base + offset, 3, 10)
    """
    distinct = len(set(keyword))
    if rule_type == 'len':
        base = len(keyword)
    elif rule_type == 'uniq':
        base = distinct
    elif rule_type == 'half':
        base = (len(keyword) + 1) // 2
    elif rule_type == 'uniq_plus1':
        base = distinct + 1
    elif rule_type == 'uniq_minus1':
        base = max(1, distinct - 1)
    else:
        raise ValueError("Unsupported rule_type")
    width = base + offset
    if width < 3:
        width = 3
    if width > 10:
        width = 10
    return width


def get_width_rule_desc(rule_type: str, offset: int) -> str:
    """
    Return a Chinese description of the width rule matching compute_width_general.
    """
    if rule_type == 'len':
        base_text = '关键字长度'
    elif rule_type == 'uniq':
        base_text = '关键字不同字母数量'
    elif rule_type == 'half':
        base_text = '关键字长度的一半向上取整'
    elif rule_type == 'uniq_plus1':
        base_text = '关键字不同字母数量加1'
    elif rule_type == 'uniq_minus1':
        base_text = '关键字不同字母数量减1'
    else:
        base_text = '关键字长度'
    if offset == 0:
        return f'宽度等于{base_text}'
    return f'宽度等于{base_text}加偏移{offset}'


def get_width_rule_desc_full(rule_type: str, offset: int, width: int) -> str:
    """
    Return the width rule description combined with the actual numeric width.
    """
    base = get_width_rule_desc(rule_type, offset)
    return f'{base}并实际宽度为{width}'


def get_row_rule_desc(start_left: bool) -> str:
    """
    Return a Chinese description of the snake writing rule by rows, using human row numbering.
    """
    if start_left:
        return '以第1行为奇数行，奇数行从左到右偶数行从右到左'
    else:
        return '以第1行为奇数行，奇数行从右到左偶数行从左到右'


def get_read_rule_desc(read_top_to_bottom: bool) -> str:
    """Return a Chinese description of the column reading direction."""
    return '按列自顶向下读取' if read_top_to_bottom else '按列自底向上读取'


def get_col_order_desc(col_left_to_right: bool) -> str:
    """Return a Chinese description for initial column traversal order."""
    return '按列从左到右依次拼接' if col_left_to_right else '按列从右到左依次拼接'


def get_sep_rule_desc(sep: str, sep_at_end: bool) -> str:
    """Return a Chinese description for where the separator is added."""
    return f'在每列末尾追加分隔符{sep}' if sep_at_end else f'在每列开头追加分隔符{sep}'


def get_empty_rule_desc() -> str:
    """Return a Chinese description for empty cell handling."""
    return '空位不产生字符读取时跳过空位'


# ------------------ Stage 2 permutation support ------------------ #

def _letter_value_sum(keyword: str) -> int:
    """Sum A=1..Z=26 over keyword letters."""
    return sum((ord(ch) - 64) for ch in keyword if 'A' <= ch <= 'Z')


def _keyword_to_keystring(keyword: str, width: int) -> str:
    """Repeat or truncate keyword to length=width."""
    if width <= 0:
        return ''
    s = (keyword * ((width + len(keyword) - 1) // len(keyword)))[:width]
    return s


def derive_column_perm(keyword: str, width: int, perm_rule: str) -> List[int]:
    """
    Derive a permutation of column indices [0..width-1] using the keyword and rule.
    Rules (the permutation applies to the current order of columns from Stage 1):
      - 'alpha'         : repeat keyword to width, stable sort by letters (ties keep current order)
      - 'cyclic_shift'  : shift indices by s = sum(letter_value) mod width, equivalent to left rotation by s
      - 'evens_first'   : even indices ascending followed by odd indices ascending (0-based)
      - 'pair_swap'     : swap adjacent pairs: (0,1)->(1,0), (2,3)->(3,2), ...
    """
    if width <= 0:
        return []
    if perm_rule not in ['alpha', 'cyclic_shift', 'evens_first', 'pair_swap']:
        raise ValueError('Unsupported perm_rule')
    idxs = list(range(width))
    if perm_rule == 'alpha':
        ks = _keyword_to_keystring(keyword, width)
        pairs = list(enumerate(ks))
        # stable sort by letter then by original index (i.e., current order)
        pairs.sort(key=lambda x: (x[1], x[0]))
        return [p[0] for p in pairs]
    if perm_rule == 'cyclic_shift':
        s = 0 if width == 0 else (_letter_value_sum(keyword) % width)
        # left rotation by s on current order
        return [(i + s) % width for i in idxs]
    if perm_rule == 'evens_first':
        evens = [i for i in idxs if i % 2 == 0]
        odds = [i for i in idxs if i % 2 == 1]
        return evens + odds
    if perm_rule == 'pair_swap':
        out = idxs[:]
        for i in range(0, width - 1, 2):
            out[i], out[i + 1] = out[i + 1], out[i]
        return out
    return idxs


def get_perm_rule_desc(perm_rule: str, keyword: str) -> str:
    """
    Return a Chinese description for the Stage 2 permutation rule in human numbering.
    The permutation is applied to the current column sequence obtained after Stage 1.
    """
    if perm_rule == 'alpha':
        return '将关键字循环扩展至与列数相同的长度后对每一列按对应字母的字母序进行稳定排序若字母相同则保持当前列序列中的先后顺序不变'
    if perm_rule == 'cyclic_shift':
        return '以当前列序列为基准按关键字字母值之和对列数取模得到步长s将列序列整体向左循环平移s位'
    if perm_rule == 'evens_first':
        return '以当前列序列为基准先按左起第1第3第5等奇数序号的列从左到右列出再按左起第2第4第6等偶数序号的列从左到右列出'
    if perm_rule == 'pair_swap':
        return '以当前列序列为基准按列成对互换位置左起第1与第2互换第3与第4互换依此类推'
    return '不进行列置换'


# ------------------ Core encoder and helpers ------------------ #

def _build_snake_grid(text: str, width: int, start_left: bool) -> List[List[Optional[str]]]:
    """Fill text into a grid by snake rows according to start_left."""
    if width <= 0:
        raise ValueError("width must be positive")
    chunks: List[str] = [text[i:i + width] for i in range(0, len(text), width)]
    row_count = len(chunks)
    grid: List[List[Optional[str]]] = [[None for _ in range(width)] for _ in range(row_count)]
    for r, chunk in enumerate(chunks):
        odd_row = (r % 2 == 0)
        if start_left:
            if odd_row:
                for c, ch in enumerate(chunk):
                    grid[r][c] = ch
            else:
                for c, ch in enumerate(reversed(chunk)):
                    grid[r][width - 1 - c] = ch
        else:
            if odd_row:
                for c, ch in enumerate(reversed(chunk)):
                    grid[r][width - 1 - c] = ch
            else:
                for c, ch in enumerate(chunk):
                    grid[r][c] = ch
    return grid


def _read_columns(grid: List[List[Optional[str]]],
                  read_top_to_bottom: bool,
                  col_left_to_right: bool) -> List[str]:
    """Read grid by columns into text chunks according to vertical and horizontal traversal."""
    row_count = len(grid)
    if row_count == 0:
        return []
    width = len(grid[0])
    row_indices = range(row_count) if read_top_to_bottom else range(row_count - 1, -1, -1)
    col_indices = range(width) if col_left_to_right else range(width - 1, -1, -1)
    cols: List[str] = []
    for c in col_indices:
        col_chars: List[str] = []
        for r in row_indices:
            ch = grid[r][c]
            if ch is not None:
                col_chars.append(ch)
        cols.append(''.join(col_chars))
    return cols


def encode_two_stage(text: str,
                     width: int,
                     sep: str,
                     start_left: bool,
                     read_top_to_bottom: bool,
                     col_left_to_right: bool,
                     sep_at_end: bool,
                     keyword: str,
                     perm_rule: str) -> str:
    """
    Two-stage encoding:
      Stage 1: snake-fill rows then read by columns with given directions to obtain column texts in the initial order
      Stage 2: derive permutation from keyword and perm_rule, reorder columns based on the current order,
               add sep at head or tail for each column
      Finally: wrap with [[...]]
    """
    if not isinstance(sep, str) or len(sep) != 1:
        raise ValueError("sep must be a single character")
    if width <= 0:
        raise ValueError("width must be positive")

    grid = _build_snake_grid(text, width, start_left)
    cols_stage1 = _read_columns(grid, read_top_to_bottom, col_left_to_right)

    # Normalize to exactly width columns (pad empties if any)
    if len(cols_stage1) < width:
        cols_stage1 += [''] * (width - len(cols_stage1))

    perm = derive_column_perm(keyword, width, perm_rule)
    if len(perm) != width:
        raise ValueError("Permutation length mismatch with width")
    cols_stage2 = [cols_stage1[i] for i in perm]

    out_parts: List[str] = []
    for col_text in cols_stage2:
        if sep_at_end:
            out_parts.append(col_text + sep)
        else:
            out_parts.append(sep + col_text)
    encoded = ''.join(out_parts)
    return '[[' + encoded + ']]'


# ------------------ Validation and uniqueness guard ------------------ #

def check_encoded_format(ans: str, sep: str) -> bool:
    """
    Basic format check: must start with [[ and end with ]], contain at least one sep, and sep is length 1.
    """
    if not isinstance(ans, str):
        return False
    if not (isinstance(sep, str) and len(sep) == 1):
        return False
    if not (ans.startswith('[[') and ans.endswith(']]')):
        return False
    inner = ans[2:-2]
    return (sep in inner) and (len(inner) > 0)


def _parse_columns_from_answer(ans: str, sep: str, sep_at_end: bool, width: int) -> List[str]:
    """
    Parse the inside of [[...]] into a list of per-column strings, preserving empty columns.
    Since plaintext avoids `sep`, we can split deterministically.
    """
    inner = ans[2:-2]
    cols: List[str] = []
    if sep_at_end:
        # Each column ends with sep; scan and cut at sep, width times.
        tmp = ''
        count = 0
        for ch in inner:
            tmp += ch
            if ch == sep:
                cols.append(tmp[:-1])
                tmp = ''
                count += 1
                if count == width:
                    break
        while len(cols) < width:
            cols.append('')
    else:
        parts = inner.split(sep)
        for p in parts[1:width + 1]:
            cols.append(p)
        while len(cols) < width:
            cols.append('')
    return cols


def validate_encoded(ans: str,
                     plaintext: str,
                     width: int,
                     sep: str,
                     start_left: bool,
                     read_top_to_bottom: bool,
                     col_left_to_right: bool,
                     sep_at_end: bool,
                     keyword: str,
                     perm_rule: str) -> bool:
    """
    Strong validation: check format and equality with two-stage encoder.
    """
    if not check_encoded_format(ans, sep):
        return False
    expected = encode_two_stage(
        plaintext, width, sep, start_left, read_top_to_bottom, col_left_to_right, sep_at_end, keyword, perm_rule
    )
    return ans == expected


def uniqueness_guard(ans: str,
                     plaintext: str,
                     width: int,
                     sep: str,
                     start_left: bool,
                     read_top_to_bottom: bool,
                     col_left_to_right: bool,
                     sep_at_end: bool,
                     keyword: str,
                     perm_rule: str) -> bool:
    """
    Uniqueness and robustness guard:
      1) Must pass validate_encoded
      2) Structural sanity: column parsing yields exactly `width` columns
      3) Robustness: flipping any of the four boolean flags must change the encoded output
    """
    if not validate_encoded(ans, plaintext, width, sep, start_left, read_top_to_bottom, col_left_to_right, sep_at_end, keyword, perm_rule):
        return False

    cols = _parse_columns_from_answer(ans, sep, sep_at_end, width)
    if len(cols) != width:
        return False

    base = ans
    variants = [
        encode_two_stage(plaintext, width, sep, not start_left, read_top_to_bottom, col_left_to_right, sep_at_end, keyword, perm_rule),
        encode_two_stage(plaintext, width, sep, start_left, not read_top_to_bottom, col_left_to_right, sep_at_end, keyword, perm_rule),
        encode_two_stage(plaintext, width, sep, start_left, read_top_to_bottom, not col_left_to_right, sep_at_end, keyword, perm_rule),
        encode_two_stage(plaintext, width, sep, start_left, read_top_to_bottom, col_left_to_right, not sep_at_end, keyword, perm_rule),
    ]
    if any(v == base for v in variants):
        return False

    return True