# filename: cipher_13_5.py
import random
from typing import Dict, Tuple, List

_ALPHABET_NO_J = "ABCDEFGHIKLMNOPQRSTUVWXYZ"

def rand_select(options: List[str]) -> str:
    """Return a random element from the given list."""
    if not options:
        return ""
    return random.choice(options)

def _sanitize_text_keep_letters(s: str) -> str:
    """Uppercase, keep only A-Z, merge J->I."""
    s = "".join([ch for ch in s.upper() if 'A' <= ch <= 'Z'])
    s = s.replace('J', 'I')
    return s

def sanitize_plaintext(s: str) -> str:
    """Expose sanitization to YAML as a custom operator."""
    return _sanitize_text_keep_letters(s)

def gen_plaintext(n: int) -> str:
    """Generate a random uppercase A-Z string of length n."""
    if n <= 0:
        return ""
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return "".join(random.choice(alphabet) for _ in range(n))

def gen_keyword(klen: int) -> str:
    """
    Generate a random keyword (uppercase A-Z) of length klen.
    Letters may repeat here; de-duplication happens when building the square.
    """
    if klen <= 0:
        klen = 4
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return "".join(random.choice(alphabet) for _ in range(klen))

def _build_sequence_from_keyword(keyword: str) -> List[str]:
    """
    Build the 25-letter sequence with I/J merged from keyword.
    First unique letters from keyword (J treated as I), then remaining letters without J.
    """
    seen = set()
    seq: List[str] = []
    for ch in keyword.upper():
        if not ('A' <= ch <= 'Z'):
            continue
        ch = 'I' if ch == 'J' else ch
        if ch not in seen and ch in _ALPHABET_NO_J:
            seen.add(ch)
            seq.append(ch)
    for ch in _ALPHABET_NO_J:
        if ch not in seen:
            seq.append(ch)
    return seq  # length 25

def _build_polybius_square_from_key_adv(keyword: str, fill_mode: str) -> Tuple[Dict[str, Tuple[int, int]], Dict[Tuple[int, int], str]]:
    """
    Build a 5x5 Polybius square from a keyword, with I/J merged.
    fill_mode:
      - 'row': assign letters to (r, c) in row-major order
      - 'column': assign letters to (r, c) in column-major order
    Rows/Cols are 1-based.
    Returns:
        letter_to_coord: mapping letter -> (row, col)
        coord_to_letter: mapping (row, col) -> letter
    """
    seq = _build_sequence_from_keyword(keyword)
    letter_to_coord: Dict[str, Tuple[int, int]] = {}
    coord_to_letter: Dict[Tuple[int, int], str] = {}

    idx = 0
    if fill_mode == 'column':
        for c in range(1, 6):
            for r in range(1, 6):
                ch = seq[idx]
                letter_to_coord[ch] = (r, c)
                coord_to_letter[(r, c)] = ch
                idx += 1
    else:
        for r in range(1, 6):
            for c in range(1, 6):
                ch = seq[idx]
                letter_to_coord[ch] = (r, c)
                coord_to_letter[(r, c)] = ch
                idx += 1
    return letter_to_coord, coord_to_letter

def build_square_rows_adv(keyword: str, fill_mode: str) -> List[str]:
    """
    Render 5 rows (strings) of the Polybius square built from keyword with fill_mode.
    """
    _, coord_to_letter = _build_polybius_square_from_key_adv(keyword, fill_mode)
    rows: List[str] = []
    for r in range(1, 6):
        row = "".join(coord_to_letter[(r, c)] for c in range(1, 6))
        rows.append(row)
    return rows

# Labels for rule text
def _label_fill(fill: str) -> str:
    return "按行优先填充" if fill == "row" else "按列优先填充"

def _label_order(order_mode: str) -> str:
    if order_mode == "rows_then_cols":
        return "先取本块所有行坐标再取所有列坐标"
    elif order_mode == "cols_then_rows":
        return "先取本块所有列坐标再取所有行坐标"
    elif order_mode == "interleave_cr":
        return "按顺序交替取每个字母的列坐标与行坐标"
    else:
        return "按顺序交替取每个字母的行坐标与列坐标"

def _label_end(end_mode: str) -> str:
    if end_mode == "drop":
        return "尾段不足b将被忽略"
    elif end_mode == "pad_with_x":
        return "尾段不足b以字母X填充至整块后再加密"
    else:
        return "尾段不足b也参与加密按其实际长度处理"

def _label_parity(parity_mode: str) -> str:
    if parity_mode == "none":
        return "无附加交换"
    elif parity_mode == "swap_pairs_on_odd_index":
        return "仅对从1开始编号且编号为1 3 5等奇数位置的坐标对执行交换"
    else:
        return "对整个拼接序列按相邻成对全局交换"

def calc_rotation_k(keyword_a: str, keyword_b: str, block_size: int) -> int:
    """
    Compute a deterministic rotation step k based on both keywords and block size.
    Map A=1,...,Z=26 with J treated as I. Return k in [1, block_size-1] to avoid 0-step degeneracy.
    """
    def score_key(k: str) -> int:
        s = 0
        for ch in k.upper():
            if 'A' <= ch <= 'Z':
                ch2 = 'I' if ch == 'J' else ch
                s += (ord(ch2) - ord('A') + 1)
        return s
    bs = max(1, int(block_size))
    if bs <= 1:
        return 1
    base = (score_key(keyword_a) + 2 * score_key(keyword_b))
    k = (base % (bs - 1)) + 1
    return k

def _rotate_right(arr: List[int], k: int) -> List[int]:
    n = len(arr)
    if n == 0:
        return arr[:]
    k = k % n
    if k == 0:
        return arr[:]
    return arr[-k:] + arr[:-k]

def _apply_parity_swap(combined: List[int], parity_mode: str) -> List[int]:
    """
    Apply parity swap:
      - 'swap_pairs_on_odd_index': pair the sequence as (0,1),(2,3),... and swap pairs whose 1-based index is odd (i.e., pairs #1, #3, #5, ...). In 0-based, swap when k % 2 == 0.
      - 'swap_global': swap every adjacent pair (0<->1, 2<->3, ...).
    """
    out = combined[:]
    if parity_mode == "none":
        return out
    n = len(out)
    if parity_mode == "swap_pairs_on_odd_index":
        m = n // 2
        for k in range(m):
            if k % 2 == 0:  # 1-based odd pairs
                i, j = 2 * k, 2 * k + 1
                out[i], out[j] = out[j], out[i]
        return out
    # swap_global: swap every adjacent pair 0<->1, 2<->3, ...
    for i in range(0, n - 1, 2):
        out[i], out[i + 1] = out[i + 1], out[i]
    return out

def bifid_period_encrypt_dual_adv(plaintext: str, block_size: int, keyword_a: str, keyword_b: str,
                                  order_mode: str, end_mode: str,
                                  fill_mode_a: str, fill_mode_b: str,
                                  parity_mode: str, rotation_k: int) -> str:
    """
    Dual-square Bifid-like encryption:
      - Square A for coordinate extraction,
      - concatenate row/col per order_mode to length 2b for a block of length b,
      - cyclic right rotation by k on the 2b-length coordinate sequence,
      - parity swap mode,
      - Square B for mapping back to letters,
      - period block_size and end modes.
    """
    pt = _sanitize_text_keep_letters(plaintext)
    n = int(block_size)
    if n <= 0:
        return ""
    A_letter_to_coord, _ = _build_polybius_square_from_key_adv(keyword_a, fill_mode_a)
    _, B_coord_to_letter = _build_polybius_square_from_key_adv(keyword_b, fill_mode_b)

    result: List[str] = []
    i = 0
    L = len(pt)

    def process_block(block: str) -> str:
        m = len(block)
        rows: List[int] = []
        cols: List[int] = []
        for ch in block:
            ch2 = 'I' if ch == 'J' else ch
            r, c = A_letter_to_coord[ch2]
            rows.append(r)
            cols.append(c)
        if order_mode == 'rows_then_cols':
            combined = rows + cols
        elif order_mode == 'cols_then_rows':
            combined = cols + rows
        elif order_mode == 'interleave_cr':
            combined = []
            for k in range(m):
                combined.append(cols[k])
                combined.append(rows[k])
        else:
            combined = []
            for k in range(m):
                combined.append(rows[k])
                combined.append(cols[k])
        rotated = _rotate_right(combined, int(rotation_k))
        swapped = _apply_parity_swap(rotated, parity_mode)
        out = []
        for k in range(m):
            r = swapped[2 * k]
            c = swapped[2 * k + 1]
            out.append(B_coord_to_letter.get((r, c), ""))
        return "".join(out)

    if end_mode == 'drop':
        total_len = (L // n) * n
        while i < total_len:
            block = pt[i:i + n]
            result.append(process_block(block))
            i += n
    elif end_mode == 'pad_with_x':
        while i + n <= L:
            block = pt[i:i + n]
            result.append(process_block(block))
            i += n
        if i < L:
            tail = pt[i:]
            pad_len = n - len(tail)
            tail_padded = tail + "X" * pad_len
            result.append(process_block(tail_padded))
    else:
        while i + n <= L:
            block = pt[i:i + n]
            result.append(process_block(block))
            i += n
        if i < L:
            tail = pt[i:]
            result.append(process_block(tail))
    return "".join(result)

def bifid_period_encrypt_dual_blocks(plaintext: str, block_size: int, keyword_a: str, keyword_b: str,
                                     order_mode: str, end_mode: str,
                                     fill_mode_a: str, fill_mode_b: str,
                                     parity_mode: str, rotation_k: int) -> List[str]:
    """
    Same as bifid_period_encrypt_dual_adv but returns the list of ciphertext segments per block.
    """
    pt = _sanitize_text_keep_letters(plaintext)
    n = int(block_size)
    if n <= 0:
        return []
    A_letter_to_coord, _ = _build_polybius_square_from_key_adv(keyword_a, fill_mode_a)
    _, B_coord_to_letter = _build_polybius_square_from_key_adv(keyword_b, fill_mode_b)

    segments: List[str] = []
    i = 0
    L = len(pt)

    def process_block(block: str) -> str:
        m = len(block)
        rows: List[int] = []
        cols: List[int] = []
        for ch in block:
            ch2 = 'I' if ch == 'J' else ch
            r, c = A_letter_to_coord[ch2]
            rows.append(r)
            cols.append(c)
        if order_mode == 'rows_then_cols':
            combined = rows + cols
        elif order_mode == 'cols_then_rows':
            combined = cols + rows
        elif order_mode == 'interleave_cr':
            combined = []
            for k in range(m):
                combined.append(cols[k])
                combined.append(rows[k])
        else:
            combined = []
            for k in range(m):
                combined.append(rows[k])
                combined.append(cols[k])
        rotated = _rotate_right(combined, int(rotation_k))
        swapped = _apply_parity_swap(rotated, parity_mode)
        out = []
        for k in range(m):
            r = swapped[2 * k]
            c = swapped[2 * k + 1]
            out.append(B_coord_to_letter.get((r, c), ""))
        return "".join(out)

    if end_mode == 'drop':
        total_len = (L // n) * n
        while i < total_len:
            block = pt[i:i + n]
            segments.append(process_block(block))
            i += n
    elif end_mode == 'pad_with_x':
        while i + n <= L:
            block = pt[i:i + n]
            segments.append(process_block(block))
            i += n
        if i < L:
            tail = pt[i:]
            pad_len = n - len(tail)
            tail_padded = tail + "X" * pad_len
            segments.append(process_block(tail_padded))
    else:
        while i + n <= L:
            block = pt[i:i + n]
            segments.append(process_block(block))
            i += n
        if i < L:
            tail = pt[i:]
            segments.append(process_block(tail))
    return segments

def build_rules_text_dual(block_size: int,
                          fill_mode_a: str, fill_mode_b: str,
                          order_mode: str, end_mode: str,
                          parity_mode: str, rotation_k: int,
                          keyword_a: str, keyword_b: str) -> str:
    """
    规则文本（不含英文引号），统一术语为b：
      - 使用方阵A取坐标，方阵B回映射
      - 每块长度为b，坐标拼接后得到长度为2b的整数序列
      - 右旋为循环右移
      - 奇偶交换的坐标对从1开始编号
    注：为避免冗余，规则不再展示关键字原文，方阵具体内容以题面给出的各行文本为准。
    """
    parts = [
        "采用双方阵Bifid Period加密并合并I与J",
        "行列编号自上到下与自左到右分别为1到5",
        "方阵A用于取坐标 方阵B用于回映射",
        f"方阵A{_label_fill(fill_mode_a)}",
        f"方阵B{_label_fill(fill_mode_b)}",
        f"分块大小b等于{int(block_size)}",
        "每块长度为b 坐标拼接后得到长度为2b的整数序列",
        f"坐标拼接规则为{_label_order(order_mode)}",
        f"将该序列整体右旋{int(rotation_k)}步为循环右移",
        f"再执行奇偶交换规则为{_label_parity(parity_mode)}",
        _label_end(end_mode)
    ]
    return "，".join(parts)

def uniqueness_check(plaintext: str, block_size: int,
                     keyword_a: str, keyword_b: str,
                     order_mode: str, end_mode: str,
                     fill_mode_a: str, fill_mode_b: str,
                     parity_mode: str, rotation_k: int) -> bool:
    """
    Verify the uniqueness of the ciphertext under the displayed parameters by
    checking that small perturbations of parameters change the output.
    """
    base = bifid_period_encrypt_dual_adv(
        plaintext, block_size, keyword_a, keyword_b,
        order_mode, end_mode, fill_mode_a, fill_mode_b, parity_mode, rotation_k
    )

    pt_s = _sanitize_text_keep_letters(plaintext)
    m_first = min(int(block_size), len(pt_s)) if end_mode != 'pad_with_x' else int(block_size)
    seq_len = max(2 * m_first, 2)
    rk = int(rotation_k)

    alt_parities = ["swap_pairs_on_odd_index", "swap_global"]
    alt_parities = [p for p in alt_parities if p != parity_mode]
    alts: List[str] = []

    for p in alt_parities[:2]:
        alts.append(bifid_period_encrypt_dual_adv(
            plaintext, block_size, keyword_a, keyword_b,
            order_mode, end_mode, fill_mode_a, fill_mode_b, p, rotation_k
        ))

    new_rk1 = (rk % seq_len) + 1
    new_rk2 = (rk % seq_len) - 1
    if new_rk2 <= 0:
        new_rk2 = rk + 2

    alts.append(bifid_period_encrypt_dual_adv(
        plaintext, block_size, keyword_a, keyword_b,
        order_mode, end_mode, fill_mode_a, fill_mode_b, parity_mode, new_rk1
    ))
    alts.append(bifid_period_encrypt_dual_adv(
        plaintext, block_size, keyword_a, keyword_b,
        order_mode, end_mode, fill_mode_a, fill_mode_b, parity_mode, new_rk2
    ))

    alt_fill_a = "column" if fill_mode_a == "row" else "row"
    alt_fill_b = "column" if fill_mode_b == "row" else "row"
    alts.append(bifid_period_encrypt_dual_adv(
        plaintext, block_size, keyword_a, keyword_b,
        order_mode, end_mode, alt_fill_a, fill_mode_b, parity_mode, rotation_k
    ))
    alts.append(bifid_period_encrypt_dual_adv(
        plaintext, block_size, keyword_a, keyword_b,
        order_mode, end_mode, fill_mode_a, alt_fill_b, parity_mode, rotation_k
    ))

    orders = ["rows_then_cols", "cols_then_rows", "interleave_rc", "interleave_cr"]
    alt_orders = [o for o in orders if o != order_mode]
    for o in alt_orders[:2]:
        alts.append(bifid_period_encrypt_dual_adv(
            plaintext, block_size, keyword_a, keyword_b,
            o, end_mode, fill_mode_a, fill_mode_b, parity_mode, rotation_k
        ))

    for x in alts:
        if x == base:
            return False
    return True

def is_upper_letters(s: str) -> bool:
    """
    Check that s is a non-empty string consisting only of uppercase A-Z.
    """
    if not isinstance(s, str):
        return False
    if len(s) < 1:
        return False
    for ch in s:
        if not ('A' <= ch <= 'Z'):
            return False
    return True

def validate_blocks(blocks: List[str]) -> bool:
    """
    Validate that blocks is a non-empty list of non-empty uppercase strings A-Z.
    """
    if not isinstance(blocks, list):
        return False
    if len(blocks) < 1:
        return False
    for x in blocks:
        if not isinstance(x, str):
            return False
        if len(x) < 1:
            return False
        for ch in x:
            if not ('A' <= ch <= 'Z'):
                return False
    return True

def wrap_double_brackets(s: str) -> str:
    """
    Wrap a string as [[...]] for q1 output format.
    """
    return f"[[{s}]]"

def blocks_to_str_no_quotes(blocks: List[str]) -> str:
    """
    Render blocks like [ABC, DEF] without English quotes, matching the problem text example.
    """
    if not isinstance(blocks, list):
        return "[]"
    return "[" + ", ".join(blocks) + "]"

def join_equals_full(plaintext: str, block_size: int, keyword_a: str, keyword_b: str,
                     order_mode: str, end_mode: str,
                     fill_mode_a: str, fill_mode_b: str,
                     parity_mode: str, rotation_k: int,
                     blocks: List[str]) -> bool:
    """
    Check that the provided blocks match exactly the recomputed blocks,
    ensuring their concatenation equals the full ciphertext under the same parameters.
    """
    if not validate_blocks(blocks):
        return False
    recomputed = bifid_period_encrypt_dual_blocks(
        plaintext, block_size, keyword_a, keyword_b,
        order_mode, end_mode, fill_mode_a, fill_mode_b, parity_mode, rotation_k
    )
    return recomputed == blocks

# --- Helpers for q3: first-block sequence visibility and validation ---

def first_block_sequence(plaintext: str, block_size: int,
                         keyword_a: str, order_mode: str, end_mode: str,
                         fill_mode_a: str, parity_mode: str, rotation_k: int) -> List[int]:
    """
    Compute the 2b-length integer sequence for the FIRST block after:
      - extracting rows, cols via Square A
      - concatenation per order_mode
      - cyclic right rotation by k
      - parity swap per mode
    This returns the final integer sequence of length 2b (values in 1..5) when len(plaintext) >= b.
    """
    pt = _sanitize_text_keep_letters(plaintext)
    n = int(block_size)
    if n <= 0:
        return []
    A_letter_to_coord, _ = _build_polybius_square_from_key_adv(keyword_a, fill_mode_a)

    # Determine m for the first block (plaintext length guaranteed >= b in YAML)
    m = min(n, len(pt))

    # Extract first block
    block = pt[:m]
    rows: List[int] = []
    cols: List[int] = []
    for ch in block:
        ch2 = 'I' if ch == 'J' else ch
        r, c = A_letter_to_coord[ch2]
        rows.append(r)
        cols.append(c)

    if order_mode == 'rows_then_cols':
        combined = rows + cols
    elif order_mode == 'cols_then_rows':
        combined = cols + rows
    elif order_mode == 'interleave_cr':
        combined = []
        for k in range(m):
            combined.append(cols[k])
            combined.append(rows[k])
    else:
        combined = []
        for k in range(m):
            combined.append(rows[k])
            combined.append(cols[k])

    rotated = _rotate_right(combined, int(rotation_k))
    swapped = _apply_parity_swap(rotated, parity_mode)
    return swapped

def render_int_list_no_quotes(seq: List[int]) -> str:
    """
    Render integer list as [1, 2, 3] without quotes, matching q3 requirement.
    """
    if not isinstance(seq, list):
        return "[]"
    return "[" + ", ".join(str(int(x)) for x in seq) + "]"

def validate_int_seq(seq: List[int]) -> bool:
    """
    Validate that seq is a non-empty even-length list of integers in 1..5.
    """
    if not isinstance(seq, list):
        return False
    if len(seq) < 2:
        return False
    if len(seq) % 2 != 0:
        return False
    for x in seq:
        if not isinstance(x, int):
            return False
        if x < 1 or x > 5:
            return False
    return True

def validate_int_seq_len(seq: List[int], block_size: int) -> bool:
    """
    Validate seq is an integer list with exact length 2*block_size and each element in 1..5.
    """
    if not validate_int_seq(seq):
        return False
    try:
        b = int(block_size)
    except Exception:
        return False
    return len(seq) == 2 * b

def seq_equals_first_block(plaintext: str, block_size: int,
                           keyword_a: str, order_mode: str, end_mode: str,
                           fill_mode_a: str, parity_mode: str, rotation_k: int,
                           seq: List[int]) -> bool:
    """
    Check whether the provided seq equals the recomputed first-block sequence under the same parameters.
    """
    if not validate_int_seq(seq):
        return False
    recomputed = first_block_sequence(
        plaintext, block_size, keyword_a, order_mode, end_mode, fill_mode_a, parity_mode, rotation_k
    )
    return recomputed == seq

# Backward compatible helpers (not used by YAML directly, but kept benign)
def build_square_rows(keyword: str) -> List[str]:
    return build_square_rows_adv(keyword, 'row')

def bifid_period_encrypt_with_key(plaintext: str, block_size: int, keyword: str) -> str:
    return bifid_period_encrypt_dual_adv(plaintext, block_size, keyword, keyword,
                                         'rows_then_cols', 'keep_partial', 'row', 'row',
                                         'swap_global', 1)

if __name__ == "__main__":
    # Simple variability smoke test for the dual pipeline
    for _ in range(3):
        bs = random.randint(3, 7)
        kla = random.randint(4, 10)
        klb = random.randint(4, 10)
        key_a = gen_keyword(kla)
        key_b = gen_keyword(klb)
        fill_a = rand_select(['row', 'column'])
        fill_b = rand_select(['row', 'column'])
        order = rand_select(['rows_then_cols', 'cols_then_rows', 'interleave_rc', 'interleave_cr'])
        endm = rand_select(['keep_partial', 'pad_with_x'])
        parity = rand_select(['swap_pairs_on_odd_index', 'swap_global'])
        rot_k = calc_rotation_k(key_a, key_b, bs)
        pl = gen_plaintext(random.randint(bs, bs * 3))
        rows_a = build_square_rows_adv(key_a, fill_a)
        rows_b = build_square_rows_adv(key_b, fill_b)
        ct = bifid_period_encrypt_dual_adv(pl, bs, key_a, key_b, order, endm, fill_a, fill_b, parity, rot_k)
        cblocks = bifid_period_encrypt_dual_blocks(pl, bs, key_a, key_b, order, endm, fill_a, fill_b, parity, rot_k)
        seq1 = first_block_sequence(pl, bs, key_a, order, endm, fill_a, parity, rot_k)
        print("b:", bs, "keyA:", key_a, "keyB:", key_b, "fillA:", fill_a, "fillB:", fill_b,
              "order:", order, "end:", endm, "parity:", parity, "rot:", rot_k,
              "rowsA:", rows_a, "rowsB:", rows_b, "pt:", sanitize_plaintext(pl), "ct:", ct,
              "ok_blocks:", join_equals_full(pl, bs, key_a, key_b, order, endm, fill_a, fill_b, parity, rot_k, cblocks),
              "seq1_valid:", validate_int_seq_len(seq1, bs))