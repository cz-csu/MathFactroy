# filename: cipher_18_7.py
from typing import List, Tuple
import random
import string
import math

def compute_cols(s: str, rows: int) -> int:
    """
    Compute the number of columns from ciphertext length and rows.
    Raises ValueError if inconsistent.
    """
    if rows <= 0:
        raise ValueError('rows must be positive')
    n = len(s)
    if n % rows != 0:
        raise ValueError('ciphertext length must be divisible by rows')
    return n // rows

def gen_cols(rows: int) -> int:
    """
    Generate a reasonable column count to ensure diversity.
    """
    return random.randint(6, 18)

def gen_perm(n: int) -> List[int]:
    """
    Generate a 1-based permutation of length n.
    Always non-identity when n >= 2 to reinforce puzzle depth.
    """
    base = list(range(1, n + 1))
    if n <= 1:
        return base[:]
    p = base[:]
    # ensure non-identity
    while p == base:
        random.shuffle(p)
    return p

def choose_fill_char() -> str:
    """
    Choose a fill character from a safe set that won't appear in plaintext.
    """
    choices = ['#', '*', '@', '~', '%', '&', '+']
    return random.choice(choices)

def choose_plaintext(rows: int, cols: int, fill_char: str) -> str:
    """
    Generate a random plaintext string using uppercase letters and digits,
    length in [ceil(0.4 * rows * cols), rows * cols - 1], ensuring at least one padding
    and ensuring fill_char is not included.
    """
    cap = rows * cols
    max_len = max(1, cap - 1)  # ensure at least one padding
    min_len = max(1, math.ceil(0.4 * cap))
    if min_len > max_len:
        min_len = max_len
    length = random.randint(min_len, max_len)
    alphabet = ''.join([ch for ch in (string.ascii_uppercase + string.digits) if ch != fill_char])
    return ''.join(random.choice(alphabet) for _ in range(length))

def choose_use_col_perm() -> bool:
    """
    Randomly decide whether to use a column permutation.
    """
    return random.random() < 0.6

def choose_orientation() -> str:
    """
    Choose spiral orientation: 'ccw' or 'cw'.
    """
    return random.choice(['ccw', 'cw'])

def choose_start_corner() -> str:
    """
    Choose start corner: 'TL', 'TR', 'BR', 'BL'.
    """
    return random.choice(['TL', 'TR', 'BR', 'BL'])

def choose_first_move(orientation: str) -> str:
    """
    Choose the first move direction consistent with the orientation cycle.
    For 'ccw': cycle is ['down', 'right', 'up', 'left'].
    For 'cw':  cycle is ['right', 'down', 'left', 'up'].
    """
    base = ['down', 'right', 'up', 'left'] if orientation == 'ccw' else ['right', 'down', 'left', 'up']
    return random.choice(base)

def choose_read_order() -> str:
    """
    Choose read order: 'row' for row-major, 'col' for column-major.
    """
    return random.choice(['row', 'col'])

def choose_flip_mode() -> str:
    """
    Choose a flip mode among: 'none', 'reverse_rows', 'reverse_cols'.
    """
    return random.choice(['none', 'reverse_rows', 'reverse_cols'])

def choose_pair_swap() -> bool:
    """
    Decide whether to enable per-row adjacent pair swap.
    """
    return random.random() < 0.6

def orientation_cn(orientation: str) -> str:
    return '逆时针' if orientation == 'ccw' else '顺时针'

def corner_cn(corner: str) -> str:
    mapping = {
        'TL': '左上角',
        'TR': '右上角',
        'BR': '右下角',
        'BL': '左下角',
    }
    return mapping.get(corner, '左上角')

def dir_cn(direction: str) -> str:
    mapping = {
        'down': '向下',
        'right': '向右',
        'up': '向上',
        'left': '向左',
    }
    return mapping.get(direction, '向下')

def read_order_cn(ro: str) -> str:
    return '按行优先' if ro == 'row' else '按列优先'

def col_perm_status_cn(use: bool) -> str:
    return '使用列置换向量' if use else '不使用列置换向量'

def flip_mode_cn(mode: str) -> str:
    mapping = {
        'none': '无行列翻转',
        'reverse_rows': '翻转行序即将第一行与最后一行互换第二行与倒数第二行互换以此类推',
        'reverse_cols': '翻转列序即将每行的列从左到右整体反转'
    }
    return mapping.get(mode, '无行列翻转')

def pair_swap_cn(enable: bool) -> str:
    return '启用每行相邻列成对交换例如第1列与第2列第3列与第4列' if enable else '不启用相邻列成对交换'

def dir_cycle_cn(orientation: str) -> str:
    """
    Return the Chinese cycle order text for turning (base order, not rotated).
    ccw: down -> right -> up -> left
    cw:  right -> down -> left -> up
    """
    if orientation == 'ccw':
        return '向下 向右 向上 向左'
    else:
        return '向右 向下 向左 向上'

def _rotate_order(base: List[str], first: str) -> List[str]:
    """
    Rotate cycle so that it starts from 'first'.
    """
    if first not in base:
        return base[:]
    idx = base.index(first)
    return base[idx:] + base[:idx]

def dir_cycle_cn_start(orientation: str, first_move: str) -> str:
    """
    Return the Chinese cycle order text starting from the initial move.
    Ensures the textual description matches the actual rotated cycle used in encryption/decryption.
    """
    base = ['down', 'right', 'up', 'left'] if orientation == 'ccw' else ['right', 'down', 'left', 'up']
    order = _rotate_order(base, first_move)
    mapping = {'down': '向下', 'right': '向右', 'up': '向上', 'left': '向左'}
    return ' '.join(mapping[d] for d in order)

def _iter_spiral_positions_TL_by_order(rows: int, cols: int, order: List[str]):
    """
    General spiral iterator starting from top-left with a given order cycle.
    Directions are among ['down','right','up','left'] in some cyclic order.
    """
    top, bottom, left, right = 0, rows - 1, 0, cols - 1
    while left <= right and top <= bottom:
        for d in order:
            if d == 'down':
                for i in range(top, bottom + 1):
                    yield i, left
                left += 1
            elif d == 'right':
                for j in range(left, right + 1):
                    yield bottom, j
                bottom -= 1
            elif d == 'up':
                for i in range(bottom, top - 1, -1):
                    yield i, right
                right -= 1
            elif d == 'left':
                for j in range(right, left - 1, -1):
                    yield top, j
                top += 1
            if left > right or top > bottom:
                break

def _transform_pos(i: int, j: int, rows: int, cols: int, start_corner: str) -> Tuple[int, int]:
    """
    Transform TL-based coordinates to target start corner via reflection or rotation.
    """
    if start_corner == 'TL':
        return i, j
    elif start_corner == 'TR':
        return i, cols - 1 - j
    elif start_corner == 'BR':
        return rows - 1 - i, cols - 1 - j
    elif start_corner == 'BL':
        return rows - 1 - i, j
    return i, j

def _iter_spiral_positions_general(rows: int, cols: int, orientation: str, first_move: str, start_corner: str):
    """
    General spiral iterator for any orientation, first move, and start corner.
    """
    base = ['down', 'right', 'up', 'left'] if orientation == 'ccw' else ['right', 'down', 'left', 'up']
    order = _rotate_order(base, first_move)
    for (i, j) in _iter_spiral_positions_TL_by_order(rows, cols, order):
        yield _transform_pos(i, j, rows, cols, start_corner)

def _apply_flip(M: List[List[str]], mode: str) -> List[List[str]]:
    rows = len(M)
    cols = len(M[0]) if rows > 0 else 0
    if mode == 'none':
        return [row[:] for row in M]
    if mode == 'reverse_rows':
        return [M[r][:] for r in range(rows - 1, -1, -1)]
    if mode == 'reverse_cols':
        return [list(reversed(row)) for row in M]
    return [row[:] for row in M]

def _apply_pair_swap(M: List[List[str]]) -> List[List[str]]:
    """
    Swap adjacent pairs in each row: (0,1), (2,3), ...
    """
    rows = len(M)
    cols = len(M[0]) if rows > 0 else 0
    out = []
    for r in range(rows):
        row = M[r][:]
        for c in range(0, cols - 1, 2):
            row[c], row[c + 1] = row[c + 1], row[c]
        out.append(row)
    return out

def encrypt_general(plaintext: str,
                    rows: int,
                    cols: int,
                    perm_rows: List[int],
                    use_col_perm: bool,
                    perm_cols: List[int],
                    fill_char: str,
                    start_corner: str,
                    orientation: str,
                    first_move: str,
                    read_order: str,
                    flip_mode: str = 'none',
                    pair_swap: bool = False) -> str:
    """
    General encryption:
      1) Write plaintext into rows×cols along chosen spiral path. Pad with fill_char.
      2) Apply row permutation perm_rows (1-based).
      3) Optionally apply column permutation perm_cols (1-based) if use_col_perm is True.
      4) Apply flip_mode: none | reverse_rows | reverse_cols.
      5) If pair_swap enabled, swap adjacent pairs in each row.
      6) Read out in row-major or column-major order to form ciphertext.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError('rows and cols must be positive')
    if len(perm_rows) != rows or sorted(perm_rows) != list(range(1, rows + 1)):
        raise ValueError('perm_rows must be a 1..rows permutation')
    if use_col_perm:
        if len(perm_cols) != cols or sorted(perm_cols) != list(range(1, cols + 1)):
            raise ValueError('perm_cols must be a 1..cols permutation')

    cap = rows * cols
    pt = plaintext[:cap]

    # Spiral write with padding
    M = [[fill_char for _ in range(cols)] for _ in range(rows)]
    it = iter(pt)
    for (i, j) in _iter_spiral_positions_general(rows, cols, orientation, first_move, start_corner):
        try:
            ch = next(it)
        except StopIteration:
            ch = fill_char
        M[i][j] = ch

    # Row permutation
    M2 = [M[p - 1][:] for p in perm_rows]

    # Column permutation
    if use_col_perm:
        M3 = []
        for r in range(rows):
            row = M2[r]
            new_row = [row[p - 1] for p in perm_cols]
            M3.append(new_row)
    else:
        M3 = M2

    # Flip mode
    M4 = _apply_flip(M3, flip_mode)

    # Pair swap per row
    M5 = _apply_pair_swap(M4) if pair_swap else [row[:] for row in M4]

    # Read out
    if read_order == 'row':
        return ''.join(''.join(row) for row in M5)
    else:
        out = []
        for c in range(cols):
            for r in range(rows):
                out.append(M5[r][c])
        return ''.join(out)

def decrypt_general(ciphertext: str,
                    rows: int,
                    perm_rows: List[int],
                    use_col_perm: bool,
                    perm_cols: List[int],
                    fill_char: str,
                    start_corner: str,
                    orientation: str,
                    first_move: str,
                    read_order: str,
                    flip_mode: str = 'none',
                    pair_swap: bool = False) -> str:
    """
    General decryption, inverse of encrypt_general(). Removes fill_char at the end.
    Steps:
      1) Determine cols from ciphertext length and rows.
      2) Reconstruct the matrix from ciphertext according to read_order.
      3) Undo pair swap if enabled.
      4) Undo flip_mode.
      5) Invert column permutation (if used).
      6) Invert row permutation.
      7) Traverse the same spiral to reconstruct the written sequence.
      8) Strip fill_char to obtain plaintext.
    """
    cols = compute_cols(ciphertext, rows)

    # Step 2: reconstruct final matrix
    if read_order == 'row':
        M5 = [list(ciphertext[r * cols:(r + 1) * cols]) for r in range(rows)]
    else:
        M5 = [[None for _ in range(cols)] for _ in range(rows)]
        k = 0
        for c in range(cols):
            for r in range(rows):
                M5[r][c] = ciphertext[k]
                k += 1

    # Step 3: undo pair swap (self-inverse)
    M4 = _apply_pair_swap(M5) if pair_swap else [row[:] for row in M5]

    # Step 4: undo flip mode (self-inverse)
    M3 = _apply_flip(M4, flip_mode)

    # Step 5: invert column permutation
    if use_col_perm:
        if len(perm_cols) != cols or sorted(perm_cols) != list(range(1, cols + 1)):
            raise ValueError('perm_cols must be a 1..cols permutation')
        inv_cols = [0] * cols
        for new_idx, orig_one_based in enumerate(perm_cols):
            orig_idx = orig_one_based - 1
            inv_cols[orig_idx] = new_idx
        M2 = []
        for r in range(rows):
            row = M3[r]
            old_row = [row[inv_cols[c]] for c in range(cols)]
            M2.append(old_row)
    else:
        M2 = M3

    # Step 6: invert row permutation
    if len(perm_rows) != rows or sorted(perm_rows) != list(range(1, rows + 1)):
        raise ValueError('perm_rows must be a 1..rows permutation')
    inv_rows = [0] * rows
    for new_idx, orig_one_based in enumerate(perm_rows):
        orig_idx = orig_one_based - 1
        inv_rows[orig_idx] = new_idx
    M = [M2[inv_rows[r]][:] for r in range(rows)]

    # Step 7: read along spiral
    res_chars = []
    base = ['down', 'right', 'up', 'left'] if orientation == 'ccw' else ['right', 'down', 'left', 'up']
    order = _rotate_order(base, first_move)
    for (i, j) in _iter_spiral_positions_TL_by_order(rows, cols, order):
        ii, jj = _transform_pos(i, j, rows, cols, start_corner)
        res_chars.append(M[ii][jj])

    # Step 8: strip fillers (safe because fill_char never appears in plaintext)
    fc = fill_char if fill_char is not None else '#'
    plaintext = ''.join(ch for ch in res_chars if ch != fc)
    return plaintext

def compute_pad_num(rows: int, cols: int, plaintext: str) -> int:
    """
    Compute the number of padding characters used, i.e.,
    matrix capacity minus original plaintext length.
    """
    if rows <= 0 or cols <= 0:
        raise ValueError('rows and cols must be positive')
    cap = rows * cols
    n = len(plaintext)
    if n > cap:
        n = cap
    return cap - n

def verify_unique(ciphertext: str,
                  rows: int,
                  perm_rows: List[int],
                  use_col_perm: bool,
                  perm_cols: List[int],
                  fill_char: str,
                  start_corner: str,
                  orientation: str,
                  first_move: str,
                  read_order: str,
                  flip_mode: str,
                  pair_swap: bool) -> bool:
    """
    Lightweight uniqueness verification:
      - Decrypt and then re-encrypt; must match ciphertext.
      - Checks structural consistency only (deterministic inverse).
      - Runs in O(n).
    """
    pt = decrypt_general(ciphertext, rows, perm_rows, use_col_perm, perm_cols,
                         fill_char, start_corner, orientation, first_move,
                         read_order, flip_mode, pair_swap)
    cols = compute_cols(ciphertext, rows)
    re_ct = encrypt_general(pt, rows, cols, perm_rows, use_col_perm, perm_cols,
                            fill_char, start_corner, orientation, first_move,
                            read_order, flip_mode, pair_swap)
    return re_ct == ciphertext

def strict_verify_unique(ciphertext: str,
                         rows: int,
                         cols: int,
                         perm_rows: List[int],
                         use_col_perm: bool,
                         perm_cols: List[int],
                         fill_char: str,
                         start_corner: str,
                         orientation: str,
                         first_move: str,
                         read_order: str,
                         flip_mode: str,
                         pair_swap: bool) -> bool:
    """
    Strict uniqueness verification:
      - Ensure computed cols from ciphertext equals given cols.
      - Decrypt and re-encrypt must match ciphertext.
      - Check permutations validity.
    """
    try:
        computed = compute_cols(ciphertext, rows)
    except Exception:
        return False
    if computed != cols:
        return False
    if len(perm_rows) != rows or sorted(perm_rows) != list(range(1, rows + 1)):
        return False
    if use_col_perm:
        if len(perm_cols) != cols or sorted(perm_cols) != list(range(1, cols + 1)):
            return False
    pt = decrypt_general(ciphertext, rows, perm_rows, use_col_perm, perm_cols,
                         fill_char, start_corner, orientation, first_move,
                         read_order, flip_mode, pair_swap)
    re_ct = encrypt_general(pt, rows, cols, perm_rows, use_col_perm, perm_cols,
                            fill_char, start_corner, orientation, first_move,
                            read_order, flip_mode, pair_swap)
    return re_ct == ciphertext

def perm_cols_text(use_col_perm: bool, perm_cols: List[int]) -> str:
    """
    Return a human-readable text for column permutation vector:
    - If not used, return '未使用'
    - If used, return like '[3, 1, 2, ...]' (1-based indices as given)
    """
    if not use_col_perm:
        return '未使用'
    return '[' + ', '.join(str(x) for x in perm_cols) + ']'

def is_valid_plaintext(s: str) -> bool:
    """
    Validate plaintext: non-empty, only uppercase A-Z and digits 0-9.
    """
    if not isinstance(s, str) or len(s) == 0:
        return False
    for ch in s:
        if not (('A' <= ch <= 'Z') or ('0' <= ch <= '9')):
            return False
    return True