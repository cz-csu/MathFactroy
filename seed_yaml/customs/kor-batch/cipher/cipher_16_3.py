# cipher_16_1.py
import random
from collections import deque
from typing import List, Deque


def gen_plaintext(length: int, alphabet_code: str = 'upper') -> str:
    """
    Generate a random plaintext of given length using uppercase letters A-Z.
    Excludes special characters like '#', '*', '[', ']', and other markers.
    """
    if length <= 0:
        raise ValueError('length must be positive')
    if alphabet_code != 'upper':
        alphabet_code = 'upper'
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    forbidden = set('#*[]')
    res = []
    while len(res) < length:
        ch = random.choice(alphabet)
        if ch not in forbidden:
            res.append(ch)
    return ''.join(res)


_SAFE_MARKERS = ['!', '@', '#', '$', '%', '^', '&', '+', '=', '?']


def pick_marker(exclude_list: List[str]) -> str:
    """
    Pick a single marker char from a safe set, excluding the provided list.
    Ensures distinctness and avoids letters/brackets/asterisk.
    """
    pool = [c for c in _SAFE_MARKERS if c not in exclude_list]
    if not pool:
        raise ValueError('no available marker left')
    return random.choice(pool)


def rand_bool(p: float = 0.5) -> bool:
    """
    Return True with probability p, else False.
    """
    if p <= 0.0:
        return False
    if p >= 1.0:
        return True
    return random.random() < p


def pick_from_list(lst: List[str]) -> str:
    """
    Pick one value from a provided list.
    """
    if not lst:
        raise ValueError('empty list')
    return random.choice(lst)


def _get_concat_order(lines: int, mode: str) -> List[int]:
    """
    Return the list of logical row indices in the concatenation order.
    mode:
      - 'normal': [0, 1, 2, ..., lines-1]
      - 'outer_in': [0, lines-1, 1, lines-2, 2, ...]
    """
    if lines < 1:
        return []
    if mode == 'normal':
        return list(range(lines))
    if mode == 'outer_in':
        res = []
        l, r = 0, lines - 1
        while l <= r:
            res.append(l)
            if l != r:
                res.append(r)
            l += 1
            r -= 1
        return res
    raise ValueError('unknown concat mode')


def encrypt_zigzag_general(
    plaintext: str,
    lines: int,
    start_dir: str,              # 'down' or 'up'
    up_marker: str,
    down_marker: str,
    end_marker: str,
    up_marker_row: str,          # 'top' or 'bottom' (append marker to that row)
    down_marker_row: str,        # 'top' or 'bottom'
    up_reverse: bool,            # assignment order switch
    down_reverse: bool,          # assignment order switch
    head_marker: str,            # marker appended before the very first column
    head_marker_row: str,        # 'top' or 'bottom'
    concat_mode: str             # 'normal' or 'outer_in'
) -> str:
    """
    Generalized alternating zigzag encryption with:
      - a pre-column head marker placed on the top or bottom row,
      - alternating up/down columns with row markers and configurable distribution,
      - row-wise end markers and configurable concatenation order.
    """
    if not isinstance(lines, int) or lines < 3:
        raise ValueError('lines must be an integer >= 3')
    if start_dir not in ('down', 'up'):
        raise ValueError('start_dir must be "down" or "up"')
    if up_marker_row not in ('top', 'bottom') or down_marker_row not in ('top', 'bottom'):
        raise ValueError('marker rows must be "top" or "bottom"')
    if head_marker_row not in ('top', 'bottom'):
        raise ValueError('head_marker_row must be "top" or "bottom"')
    if len({up_marker, down_marker, end_marker, head_marker}) != 4:
        raise ValueError('markers must be all distinct')

    n = len(plaintext)
    idx = 0
    rows: List[str] = ['' for _ in range(lines)]

    # Prepend head marker to the chosen boundary row before any column fill
    if head_marker_row == 'top':
        rows[0] += head_marker
    else:
        rows[lines - 1] += head_marker

    # Column 0: initial fill
    if start_dir == 'down':
        for r in range(lines):
            if idx < n:
                rows[r] += plaintext[idx]
                idx += 1
    else:
        for r in range(lines - 1, -1, -1):
            if idx < n:
                rows[r] += plaintext[idx]
                idx += 1

    # Alternate columns thereafter, starting with the opposite of start_dir
    phase_up = (start_dir == 'down')

    while idx < n:
        if phase_up:
            # Up column
            if up_marker_row == 'bottom':
                rows[lines - 1] += up_marker
            else:
                rows[0] += up_marker
            take = min(lines - 1, n - idx)
            seq = plaintext[idx: idx + take]
            idx += take
            for j in range(take):
                if up_reverse:
                    target_row = j  # reverse: rows 0..lines-2
                else:
                    target_row = (lines - 2) - j  # natural: rows lines-2..0
                rows[target_row] += seq[j]
        else:
            # Down column
            if down_marker_row == 'top':
                rows[0] += down_marker
            else:
                rows[lines - 1] += down_marker
            take = min(lines - 1, n - idx)
            seq = plaintext[idx: idx + take]
            idx += take
            for j in range(take):
                if down_reverse:
                    target_row = (lines - 1) - j  # reverse: rows lines-1..1
                else:
                    target_row = 1 + j  # natural: rows 1..lines-1
                rows[target_row] += seq[j]
        phase_up = not phase_up

    # Append end_marker to each row, then concatenate by mode
    parts = [r + end_marker for r in rows]
    order = _get_concat_order(lines, concat_mode)
    cipher = ''.join(parts[i] for i in order)
    return cipher


def _build_letter_schedule(n: int, lines: int, start_dir: str, up_reverse: bool, down_reverse: bool) -> List[int]:
    """
    Build the row index sequence (schedule) for each of the n plaintext letters
    based on the encryption rules. This schedule ignores marker placements and
    only records the rows that receive letters, in the exact order.
    """
    schedule: List[int] = []
    remaining = n

    # Initial column
    if remaining > 0:
        if start_dir == 'down':
            order = list(range(lines))
        else:
            order = list(range(lines - 1, -1, -1))
        take = min(lines, remaining)
        schedule.extend(order[:take])
        remaining -= take

    # Alternate columns thereafter, starting with the opposite of start_dir
    phase_up = (start_dir == 'down')
    while remaining > 0:
        if phase_up:
            # Up column: rows 0..lines-2 in order depending on up_reverse
            if up_reverse:
                order = list(range(lines - 1))  # 0..lines-2
            else:
                order = list(range(lines - 2, -1, -1))  # lines-2..0
            take = min(lines - 1, remaining)
            schedule.extend(order[:take])
            remaining -= take
        else:
            # Down column: rows 1..lines-1 order depending on down_reverse
            if down_reverse:
                order = list(range(lines - 1, 0, -1))  # lines-1..1
            else:
                order = list(range(1, lines))  # 1..lines-1
            take = min(lines - 1, remaining)
            schedule.extend(order[:take])
            remaining -= take
        phase_up = not phase_up

    return schedule


def decrypt_zigzag_general(
    ciphertext: str,
    lines: int,
    start_dir: str,
    up_marker: str,
    down_marker: str,
    end_marker: str,
    up_marker_row: str,
    down_marker_row: str,
    up_reverse: bool,
    down_reverse: bool,
    head_marker: str,
    head_marker_row: str,
    concat_mode: str
) -> str:
    """
    Exact inverse of encrypt_zigzag_general using a schedule-driven approach:
      - Split by end_marker into exactly 'lines' segments in the concatenation order.
      - Map segments back to logical rows according to concat_mode.
      - Compute plaintext length by counting non-marker characters.
      - Build the per-letter row schedule based on the same rules (lines, start_dir, reverse flags).
      - Iterate the schedule: for each target row, skip leading markers in that row and pop the next letter.
    """
    if not isinstance(lines, int) or lines < 3:
        raise ValueError('lines must be an integer >= 3')
    if start_dir not in ('down', 'up'):
        raise ValueError('start_dir must be "down" or "up"')
    if len({up_marker, down_marker, end_marker, head_marker}) != 4:
        raise ValueError('markers must be distinct')

    raw_parts = ciphertext.split(end_marker)
    if raw_parts and raw_parts[-1] == '':
        raw_parts = raw_parts[:-1]
    if len(raw_parts) != lines:
        raise ValueError(f'ciphertext must contain exactly {lines} segments separated by the row terminator')

    # Map segments in concat order back to logical row indices
    order = _get_concat_order(lines, concat_mode)
    if len(order) != lines:
        raise ValueError('invalid concat mapping')
    rows_map: List[str] = ['' for _ in range(lines)]
    for seg_idx, row_idx in enumerate(order):
        rows_map[row_idx] = raw_parts[seg_idx]

    rows: List[Deque[str]] = [deque(p) for p in rows_map]

    markers_set = {up_marker, down_marker, head_marker}

    # Compute plaintext length: count non-marker characters across all rows
    n = 0
    for s in rows_map:
        for ch in s:
            if ch not in markers_set:
                n += 1

    # Build the exact letter schedule
    schedule = _build_letter_schedule(n, lines, start_dir, up_reverse, down_reverse)

    message_chars: List[str] = []
    for r in schedule:
        # Skip any leading markers on this row
        while rows[r] and rows[r][0] in markers_set:
            rows[r].popleft()
        if not rows[r]:
            # Defensive check: schedule and rows should be consistent
            raise ValueError('decryption schedule mismatch: row is empty when expecting a letter')
        ch = rows[r].popleft()
        # ch must be a letter (plaintext char)
        if ch in markers_set:
            # Should not happen due to skipping loop; keep defensive
            continue
        message_chars.append(ch)

    return ''.join(message_chars)


def verify_cipher_pair_general(
    plaintext: str,
    ciphertext: str,
    lines: int,
    start_dir: str,
    up_marker: str,
    down_marker: str,
    end_marker: str,
    up_marker_row: str,
    down_marker_row: str,
    up_reverse: bool,
    down_reverse: bool,
    head_marker: str,
    head_marker_row: str,
    concat_mode: str
) -> bool:
    """
    Verify both directions with exact configuration.
    """
    try:
        enc = encrypt_zigzag_general(
            plaintext, lines, start_dir,
            up_marker, down_marker, end_marker,
            up_marker_row, down_marker_row,
            up_reverse, down_reverse,
            head_marker, head_marker_row,
            concat_mode
        )
        if enc != ciphertext:
            return False
        dec = decrypt_zigzag_general(
            ciphertext, lines, start_dir,
            up_marker, down_marker, end_marker,
            up_marker_row, down_marker_row,
            up_reverse, down_reverse,
            head_marker, head_marker_row,
            concat_mode
        )
        return dec == plaintext
    except Exception:
        return False


def verify_uniqueness_fast(
    plaintext: str,
    ciphertext: str,
    lines: int,
    start_dir: str,
    up_marker: str,
    down_marker: str,
    end_marker: str,
    up_marker_row: str,
    down_marker_row: str,
    up_reverse: bool,
    down_reverse: bool,
    head_marker: str,
    head_marker_row: str,
    concat_mode: str
) -> bool:
    """
    Fast uniqueness check focusing on real ambiguity:
      - exact pair verification
      - structure sanity checks
      - collision checks via re-encryption under alternative parameters:
        * different concat_mode
        * different start_dir
        * toggled reverse flags
      If any alternative configuration yields the SAME ciphertext for the SAME plaintext,
      the puzzle is ambiguous and should be filtered. Otherwise, it's considered unique.
    """
    # Exact verification
    if not verify_cipher_pair_general(
        plaintext, ciphertext, lines, start_dir,
        up_marker, down_marker, end_marker,
        up_marker_row, down_marker_row,
        up_reverse, down_reverse,
        head_marker, head_marker_row,
        concat_mode
    ):
        return False

    # Structural checks
    parts = ciphertext.split(end_marker)
    if parts and parts[-1] == '':
        parts = parts[:-1]
    if len(parts) != lines:
        return False
    # Plaintext should not contain markers by construction
    for m in (up_marker, down_marker, end_marker, head_marker):
        if m in plaintext:
            return False

    # Collision check: change concat_mode
    alt_modes = ['normal', 'outer_in']
    alt_modes = [m for m in alt_modes if m != concat_mode]
    for alt_mode in alt_modes:
        try:
            enc_alt = encrypt_zigzag_general(
                plaintext, lines, start_dir,
                up_marker, down_marker, end_marker,
                up_marker_row, down_marker_row,
                up_reverse, down_reverse,
                head_marker, head_marker_row,
                alt_mode
            )
            if enc_alt == ciphertext:
                return False
        except Exception:
            # ignore invalid variants
            pass

    # Collision check: change start_dir
    alt_start = 'up' if start_dir == 'down' else 'down'
    try:
        enc_alt_start = encrypt_zigzag_general(
            plaintext, lines, alt_start,
            up_marker, down_marker, end_marker,
            up_marker_row, down_marker_row,
            up_reverse, down_reverse,
            head_marker, head_marker_row,
            concat_mode
        )
        if enc_alt_start == ciphertext:
            return False
    except Exception:
        pass

    # Collision check: toggle reverse flags jointly
    try:
        enc_toggled = encrypt_zigzag_general(
            plaintext, lines, start_dir,
            up_marker, down_marker, end_marker,
            up_marker_row, down_marker_row,
            not up_reverse, not down_reverse,
            head_marker, head_marker_row,
            concat_mode
        )
        if enc_toggled == ciphertext:
            return False
    except Exception:
        pass

    return True


def wrap_double_square_brackets(s: str) -> str:
    return f'[[{s}]]'


def build_rule_summary(
    lines: int,
    start_dir: str,
    up_marker: str,
    down_marker: str,
    end_marker: str,
    up_marker_row: str,
    down_marker_row: str,
    up_reverse: bool,
    down_reverse: bool,
    head_marker: str,
    head_marker_row: str,
    concat_mode: str
) -> str:
    """
    Produce a quote-free Chinese rule summary string matching the generalized cipher.
    """
    start_text = '从上到下' if start_dir == 'down' else '从下到上'
    first_col_type = '上行列' if start_dir == 'down' else '下行列'
    second_col_type = '下行列' if first_col_type == '上行列' else '上行列'

    up_marker_row_text = '最底行' if up_marker_row == 'bottom' else '最顶行'
    down_marker_row_text = '最顶行' if down_marker_row == 'top' else '最底行'
    head_marker_row_text = '最顶行' if head_marker_row == 'top' else '最底行'

    up_order_text = '倒序' if up_reverse else '顺序'
    down_order_text = '倒序' if down_reverse else '顺序'

    # Describe ranges in 1-indexed row notation
    up_rows_range = f'第{lines - 1}行至第1行'
    down_rows_range = f'第2行至第{lines}行'

    if concat_mode == 'normal':
        concat_text = '由上到下'
    else:
        # outer_in
        if lines == 3:
            example_seq = '第1行、第3行、第2行'
        else:
            example_seq = f'第1行、第{lines}行、第2行、第{lines - 1}行、…'
        concat_text = f'外向内顺序例如{example_seq}'

    s0 = f'共有{lines}行。'
    s1 = f'在正式填充前，先在{head_marker_row_text}追加{head_marker}作为首列前置标记。'
    s2 = f'首列按{start_text}逐行填入最多{lines}个字母。'
    s3 = f'随后各列交替进行，首先为{first_col_type}，然后为{second_col_type}。'
    s4 = f'每个上行列先在{up_marker_row_text}追加{up_marker}，再取最多{lines - 1}个字母按{up_order_text}分配到{up_rows_range}。'
    s5 = f'每个下行列先在{down_marker_row_text}追加{down_marker}，再取最多{lines - 1}个字母按{down_order_text}分配到{down_rows_range}。'
    s6 = f'每一行的字符序列最后都以{end_marker}结尾，并按{concat_text}拼接各行形成密文。'
    return s0 + s1 + s2 + s3 + s4 + s5 + s6