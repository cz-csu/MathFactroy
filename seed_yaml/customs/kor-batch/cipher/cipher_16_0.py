# File: cipher_16_0.py
import random
import string
from typing import List, Dict, Any


def rand_upper_string(n: int) -> str:
    """Generate a random uppercase-only string of length n."""
    if not isinstance(n, int) or n <= 0:
        raise ValueError('Length must be a positive integer')
    return ''.join(random.choices(string.ascii_uppercase, k=n))


def _validate_plaintext(pt: str) -> None:
    """Validate that plaintext contains only A-Z uppercase letters."""
    if not isinstance(pt, str) or not pt:
        raise ValueError('Plaintext must be a non-empty string')
    for ch in pt:
        if ch < 'A' or ch > 'Z':
            raise ValueError('Plaintext must be uppercase letters A-Z only')


def _check_scheme(scheme: Dict[str, Any]) -> None:
    """Validate the variable cipher scheme including second-stage shift parameters."""
    required_keys = [
        'rows', 'placeholder', 'sep', 'alt_start', 'alt_run', 'seed_full',
        'offset_base_mode', 'offset_delta', 'shift_toggle_start'
    ]
    for k in required_keys:
        if k not in scheme:
            raise ValueError(f'Missing scheme key: {k}')
    rows = scheme['rows']
    ph = scheme['placeholder']
    sep = scheme['sep']
    alt_start = scheme['alt_start']
    alt_run = scheme['alt_run']
    seed_full = scheme['seed_full']
    offset_base_mode = scheme['offset_base_mode']
    offset_delta = scheme['offset_delta']
    shift_toggle_start = scheme['shift_toggle_start']

    if not isinstance(rows, int) or rows < 3 or rows > 10:
        raise ValueError('rows must be an integer between 3 and 10')
    if not isinstance(ph, str) or len(ph) != 1:
        raise ValueError('placeholder must be a single character')
    if not isinstance(sep, str) or len(sep) != 1:
        raise ValueError('sep must be a single character')
    if ph == sep:
        raise ValueError('placeholder and sep must be different characters')
    if 'A' <= ph <= 'Z':
        raise ValueError('placeholder cannot be an uppercase letter')
    if 'A' <= sep <= 'Z':
        raise ValueError('sep cannot be an uppercase letter')
    if alt_start not in ('down', 'up'):
        raise ValueError('alt_start must be down or up')
    if not isinstance(alt_run, int) or alt_run not in (1, 2):
        raise ValueError('alt_run must be an integer 1 or 2')
    if not isinstance(seed_full, bool):
        raise ValueError('seed_full must be boolean')
    if offset_base_mode not in ('sum', 'mul'):
        raise ValueError('offset_base_mode must be sum or mul')
    if not isinstance(offset_delta, int) or offset_delta not in (1, 2, 3):
        raise ValueError('offset_delta must be integer 1, 2 or 3')
    if shift_toggle_start not in ('left', 'right'):
        raise ValueError('shift_toggle_start must be left or right')


def gen_variable_cipher_scheme() -> Dict[str, Any]:
    """
    Randomly generate a cipher scheme with two stages:
      Stage A: rows in {4, 5, 6, 7}, alt_start in {down, up}, alt_run in {1, 2},
               placeholder from ['#', '@', '_', '~'], sep from ['*', '|', '+', '^'] but not equal to placeholder,
               seed_full = True.
      Stage B: row-wise cyclic shift parameters:
               offset_base_mode in {'sum', 'mul'}, offset_delta in {1, 2, 3}, shift_toggle_start in {'left', 'right'}.
    """
    rows = random.choice([4, 5, 6, 7])
    placeholders = ['#', '@', '_', '~']
    seps = ['*', '|', '+', '^']
    ph = random.choice(placeholders)
    sep_candidates = [s for s in seps if s != ph]
    sep = random.choice(sep_candidates)
    alt_start = random.choice(['down', 'up'])
    alt_run = random.choice([1, 2])
    offset_base_mode = random.choice(['sum', 'mul'])
    offset_delta = random.choice([1, 2, 3])
    shift_toggle_start = random.choice(['left', 'right'])
    scheme = {
        'rows': rows,
        'placeholder': ph,
        'sep': sep,
        'alt_start': alt_start,
        'alt_run': alt_run,
        'seed_full': True,
        'offset_base_mode': offset_base_mode,
        'offset_delta': offset_delta,
        'shift_toggle_start': shift_toggle_start
    }
    _check_scheme(scheme)
    return scheme


def _dir_for(col_idx: int, alt_start: str, alt_run: int) -> str:
    """
    Determine direction for a given column index with group run-length alt_run.
    col_idx starts at 0 for seed column.
    """
    group = col_idx // alt_run
    if group % 2 == 0:
        return alt_start
    return 'down' if alt_start == 'up' else 'up'


def _order_for(direction: str, rows: int) -> List[int]:
    """Return the row traversal order for a given direction."""
    if direction == 'down':
        return list(range(rows))  # 0..rows-1
    else:
        return list(range(rows - 1, -1, -1))  # rows-1..0


def _cyclic_shift(s: str, k: int, direction: str) -> str:
    """Cyclically shift string s by k steps to the left or right."""
    if not s:
        return s
    n = len(s)
    k = k % n
    if k == 0:
        return s
    if direction == 'left':
        return s[k:] + s[:k]
    else:
        # right shift
        return s[-k:] + s[:-k]


def _row_direction(r: int, start: str) -> str:
    """Return 'left' or 'right' for row r, toggling starting from 'start'."""
    if start not in ('left', 'right'):
        raise ValueError('shift_toggle_start must be left or right')
    if r % 2 == 0:
        return start
    return 'right' if start == 'left' else 'left'


def _compute_offset(rows: int, alt_run: int, row_len: int, r: int,
                    offset_base_mode: str, offset_delta: int) -> int:
    """Compute the cyclic shift offset for row r given scheme parameters."""
    base = rows + alt_run if offset_base_mode == 'sum' else rows * alt_run
    return (base + r * offset_delta) % row_len if row_len > 0 else 0


def encrypt_variable_cipher(plaintext: str, scheme: Dict[str, Any]) -> str:
    """
    Encrypt plaintext according to a generalized two-stage scheme:
      Stage A: alternating multi-row fill with placeholders and group directions.
      Stage B: per-row cyclic shift using offsets and directions defined by scheme.
    Returns: Row0_shifted + sep + Row1_shifted + sep + ... + RowR-1_shifted + sep
    """
    _validate_plaintext(plaintext)
    _check_scheme(scheme)
    R = scheme['rows']
    ph = scheme['placeholder']
    sep = scheme['sep']
    alt_start = scheme['alt_start']
    alt_run = scheme['alt_run']
    seed_full = scheme['seed_full']
    offset_base_mode = scheme['offset_base_mode']
    offset_delta = scheme['offset_delta']
    shift_toggle_start = scheme['shift_toggle_start']

    rows_arr: List[List[str]] = [[] for _ in range(R)]
    n = len(plaintext)
    i = 0

    # Column 0: seed column
    dir0 = _dir_for(0, alt_start, alt_run)
    order0 = _order_for(dir0, R)
    if seed_full:
        for r in order0:
            if i < n:
                rows_arr[r].append(plaintext[i]); i += 1
            else:
                rows_arr[r].append(ph)
    else:
        head = order0[0]
        rows_arr[head].append(ph)
        for r in order0[1:]:
            if i < n:
                rows_arr[r].append(plaintext[i]); i += 1
            else:
                rows_arr[r].append(ph)

    # Subsequent columns until all letters are placed
    c = 1
    while i < n:
        d = _dir_for(c, alt_start, alt_run)
        order = _order_for(d, R)
        head = order[0]
        rows_arr[head].append(ph)
        for r in order[1:]:
            if i < n:
                rows_arr[r].append(plaintext[i]); i += 1
            else:
                rows_arr[r].append(ph)
        c += 1

    # Pad all rows to same width with placeholders
    max_cols = max(len(row) for row in rows_arr) if rows_arr else 0
    for r in range(R):
        while len(rows_arr[r]) < max_cols:
            rows_arr[r].append(ph)

    # Stage B: cyclic shift per row
    line_strs_shifted: List[str] = []
    for r in range(R):
        row_str = ''.join(rows_arr[r])
        row_len = len(row_str)
        off = _compute_offset(R, alt_run, row_len, r, offset_base_mode, offset_delta)
        dirn = _row_direction(r, shift_toggle_start)
        shifted = _cyclic_shift(row_str, off, dirn)
        line_strs_shifted.append(shifted + sep)

    return ''.join(line_strs_shifted)


def _split_rows(ciphertext: str, sep: str, rows: int) -> List[str]:
    """Split ciphertext into exactly rows segments by sep; allow trailing sep."""
    if not isinstance(ciphertext, str) or not ciphertext:
        raise ValueError('Ciphertext must be a non-empty string')
    parts = ciphertext.split(sep)
    if parts and parts[-1] == '':
        parts = parts[:-1]
    if len(parts) != rows:
        raise ValueError('Ciphertext must contain exactly the configured number of rows segments')
    return parts


def decrypt_variable_cipher(ciphertext: str, scheme: Dict[str, Any]) -> str:
    """
    Decrypt a ciphertext produced by encrypt_variable_cipher using the same scheme:
      1) Split rows by sep
      2) Invert Stage B per-row cyclic shift
      3) Reconstruct Stage A by column-wise reading and removing placeholders
    """
    _check_scheme(scheme)
    R = scheme['rows']
    ph = scheme['placeholder']
    sep = scheme['sep']
    alt_start = scheme['alt_start']
    alt_run = scheme['alt_run']
    offset_base_mode = scheme['offset_base_mode']
    offset_delta = scheme['offset_delta']
    shift_toggle_start = scheme['shift_toggle_start']

    row_strs_shifted = _split_rows(ciphertext, sep, R)

    # Invert Stage B: reverse cyclic shifts per row
    row_strs: List[str] = []
    for r in range(R):
        rs = row_strs_shifted[r]
        row_len = len(rs)
        off = _compute_offset(R, alt_run, row_len, r, offset_base_mode, offset_delta)
        dirn = _row_direction(r, shift_toggle_start)
        inv_dirn = 'right' if dirn == 'left' else 'left'
        orig = _cyclic_shift(rs, off, inv_dirn)
        row_strs.append(orig)

    max_cols = max(len(rs) for rs in row_strs) if row_strs else 0

    # Stage A reconstruction
    raw: List[str] = []
    for c in range(max_cols):
        d = _dir_for(c, alt_start, alt_run)
        order = _order_for(d, R)
        for r in order:
            if c < len(row_strs[r]):
                raw.append(row_strs[r][c])

    plaintext = ''.join(ch for ch in raw if ch != ph)
    _validate_plaintext(plaintext)
    return plaintext


def row_offsets_for_cipher(ciphertext: str, scheme: Dict[str, Any]) -> List[int]:
    """
    Compute the per-row cyclic shift offsets used in Stage B for the given ciphertext.
    Offsets are listed from row 0 to row R-1.
    """
    _check_scheme(scheme)
    R = scheme['rows']
    sep = scheme['sep']
    alt_run = scheme['alt_run']
    offset_base_mode = scheme['offset_base_mode']
    offset_delta = scheme['offset_delta']
    row_strs_shifted = _split_rows(ciphertext, sep, R)
    offsets: List[int] = []
    for r in range(R):
        row_len = len(row_strs_shifted[r])
        off = _compute_offset(R, alt_run, row_len, r, offset_base_mode, offset_delta)
        offsets.append(off)
    return offsets


def verify_offsets_for_cipher(ciphertext: str, scheme: Dict[str, Any], offsets: List[int]) -> bool:
    """
    Verify that provided offsets match the scheme-derived per-row offsets for ciphertext.
    """
    try:
        derived = row_offsets_for_cipher(ciphertext, scheme)
        return isinstance(offsets, list) and len(offsets) == len(derived) and all(oi == di for oi, di in zip(offsets, derived))
    except Exception:
        return False


def check_unique_solution(ciphertext: str, scheme: Dict[str, Any]) -> bool:
    """
    Uniqueness check: decrypt then re-encrypt and require exact match.
    Deterministic bijection guarantees uniqueness if this holds.
    """
    try:
        pt = decrypt_variable_cipher(ciphertext, scheme)
        ct2 = encrypt_variable_cipher(pt, scheme)
        return ct2 == ciphertext
    except Exception:
        return False


def render_scheme_desc(scheme: Dict[str, Any]) -> str:
    """
    Render a human friendly Chinese description for the two-stage scheme without any English quotes.
    明确索引为0基：第1行对应r等于0。
    """
    _check_scheme(scheme)
    R = scheme['rows']
    ph = scheme['placeholder']
    sep = scheme['sep']
    alt_start = scheme['alt_start']
    alt_run = scheme['alt_run']
    offset_base_mode = scheme['offset_base_mode']
    offset_delta = scheme['offset_delta']
    shift_toggle_start = scheme['shift_toggle_start']

    start_cn = '向下' if alt_start == 'down' else '向上'
    opp_cn = '向上' if alt_start == 'down' else '向下'
    run_cn = f'每{alt_run}列为一组'
    base_cn = '行数加上分组列数' if offset_base_mode == 'sum' else '行数乘以分组列数'
    toggle_cn = '从左移开始逐行交替左右' if shift_toggle_start == 'left' else '从右移开始逐行交替左右'

    lines: List[str] = []
    lines.append(f'本题采用两阶段多行交替填充加密规则共有{R}行')
    lines.append(f'第一阶段 列的行遍历方向按组交替{run_cn}先{start_cn}后{opp_cn}再{start_cn}依此循环 列索引从0开始第c列所在的组由c整除分组列数取整得到组索引据此决定该列方向')
    lines.append(f'第一列为种子列按{start_cn}方向依次放置明文字母若本列放置过程中用完明文字母则在剩余行填入占位符{ph}')
    lines.append(f'其余各列在该列起始行位置填入占位符{ph}随后按该列方向在其余行依次放置明文字母若不足则以{ph}补齐使所有行长度一致')
    lines.append(f'第二阶段 对第一阶段生成的每一行字符串进行循环位移说明 行号从0开始计数即第1行的r为0第2行的r为1以此类推 位移方向{toggle_cn}')
    lines.append(f'位移步数计算摘要 设第r行长度为L_r 位移步数记作k_r 则k_r等于{base_cn}再加上r乘以位移增量{offset_delta}与L_r取模 即 k_r 等于 基数加上 r 乘以位移增量 后对 L_r 取模 其中基数取{base_cn}')
    lines.append(f'最后将每一行位移后的字符串在行尾添加行分隔符{sep}并按第1行到第{R}行顺序连接得到密文')
    lines.append(f'分隔符与占位符均为单字符且不是大写字母具体字符为 分隔符{sep} 占位符{ph}')
    lines.append(f'密文的每一行末尾都会添加分隔符{sep}整体密文也以{sep}结尾读取密文时请注意分隔符存在')
    lines.append(f'解密时先按上述规则逆向恢复每行的位移再按列读取并去除占位符{ph}即可得到原始明文')
    return '\n'.join(lines)