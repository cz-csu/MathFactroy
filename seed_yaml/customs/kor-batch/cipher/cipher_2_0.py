# filename: cipher_2_0.py
import random
import string

_ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def rand_upper_string(min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase string of length in [min_len, max_len], letters A-Z.
    Letters may repeat.
    """
    if min_len > max_len:
        min_len, max_len = max_len, min_len
    L = random.randint(min_len, max_len)
    return ''.join(random.choices(_ALPHABET, k=L))


def rand_plaintext(min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase plaintext string of length in [min_len, max_len], A-Z only.
    """
    return rand_upper_string(min_len, max_len)


def rand_base_type() -> str:
    """
    Randomly choose the base alphabet type: 'alpha', 'reverse', or 'rotate'.
    """
    return random.choice(['alpha', 'reverse', 'rotate'])


def rand_rotate() -> int:
    """
    Randomly choose a rotation amount in [1, 25] for the 'rotate' base type.
    """
    return random.randint(1, 25)


def rand_shift() -> int:
    """
    Randomly choose the final cyclic right shift amount in [0, 25].
    """
    return random.randint(0, 25)


def rand_bool() -> bool:
    """
    Random boolean.
    """
    return random.choice([True, False])


def rand_join_mode() -> str:
    """
    Randomly choose how to join the deduplicated keyword with the remainder:
    'front' -> keyword + remainder
    'end'   -> remainder + keyword
    'insert'-> insert keyword into remainder at a chosen index
    """
    return random.choice(['front', 'end', 'insert'])


def _dedup_keep_order(s: str) -> str:
    """
    Keep only A-Z and remove duplicates while preserving order.
    """
    seen = set()
    res = []
    for ch in (s or ''):
        ch = ch.upper()
        if ch in _ALPHABET and ch not in seen:
            seen.add(ch)
            res.append(ch)
    return ''.join(res)


def rand_insert_pos(keyword_raw: str) -> int:
    """
    Random valid insert position for placing the deduplicated keyword inside the remainder.
    If dedup keyword length is L, remainder length is 26 - L, so position is in [0, 26 - L].
    """
    kw = _dedup_keep_order((keyword_raw or '').upper())
    L = len(kw)
    rem_len = max(0, 26 - L)
    # If remainder is empty, insert position can only be 0
    return random.randint(0, rem_len)


def rand_group_size() -> int:
    """
    Randomly choose chunk size for 'reverse each chunk' step.
    0 = disabled; valid divisors of 26 such as 2 or 13 when enabled.
    """
    choices = [0, 2, 13]
    return random.choice(choices)


def _left_rotate_list(lst, r: int):
    n = len(lst)
    if n == 0:
        return lst[:]
    r = r % n
    return lst[r:] + lst[:r]


def _right_rotate_list(lst, r: int):
    n = len(lst)
    if n == 0:
        return lst[:]
    r = r % n
    return lst[-r:] + lst[:-r]


def _base_order(base_type: str, rotate_by: int):
    """
    Build base alphabet order according to base_type:
    - 'alpha': A..Z
    - 'reverse': Z..A
    - 'rotate': left-rotate A..Z by rotate_by
    """
    if base_type == 'alpha':
        return list(_ALPHABET)
    elif base_type == 'reverse':
        return list(_ALPHABET[::-1])
    elif base_type == 'rotate':
        return _left_rotate_list(list(_ALPHABET), rotate_by)
    else:
        # Fallback to alpha if unexpected input
        return list(_ALPHABET)


def _reverse_chunks(seq, size: int):
    """
    Reverse each contiguous chunk of given size in seq. If size is 0 or 1, return unchanged.
    Assumes len(seq) is a multiple of size when size > 1.
    """
    if size is None or size <= 1:
        return list(seq)
    n = len(seq)
    if n == 0:
        return []
    # If not divisible, gracefully keep unchanged
    if n % size != 0:
        return list(seq)
    res = []
    for i in range(0, n, size):
        block = seq[i:i+size]
        res.extend(reversed(block))
    return res


def _interleave_halves(seq):
    """
    Interleave two halves of length 13 each: L0, R0, L1, R1, ...
    If not length 26, return unchanged.
    """
    if len(seq) != 26:
        return list(seq)
    left = seq[:13]
    right = seq[13:]
    res = []
    for a, b in zip(left, right):
        res.append(a)
        res.append(b)
    return res


def _even_odd_shuffle(seq):
    """
    Reorder sequence by taking even indices first, then odd indices.
    """
    evens = seq[0::2]
    odds = seq[1::2]
    return list(evens) + list(odds)


def make_sub_table(
    keyword_raw: str,
    base_type: str,
    rotate_by: int,
    final_shift: int,
    final_reverse: bool
):
    """
    Legacy function: constructs substitution mapping with fixed pipeline.
    """
    keyword = _dedup_keep_order((keyword_raw or '').upper())
    base = _base_order(base_type, rotate_by)
    remainder = [ch for ch in base if ch not in keyword]
    seq = list(keyword) + remainder
    seq = _right_rotate_list(seq, final_shift)
    if final_reverse:
        seq = list(reversed(seq))
    if len(seq) != 26 or set(seq) != set(_ALPHABET):
        seq = list(_ALPHABET)
    return {plain: subst for plain, subst in zip(_ALPHABET, seq)}


def make_sub_table_general(
    keyword_raw: str,
    base_type: str,
    rotate_by: int,
    join_mode: str,
    insert_pos: int,
    final_shift: int,
    final_reverse: bool,
    swap_halves: bool,
    group_size: int,
    keyword_reverse: bool,
    interleave_halves: bool,
    even_odd_shuffle: bool
):
    """
    Generalized construction of a monoalphabetic substitution mapping:
    1) Deduplicate keyword letters (A-Z) preserving order.
    1a) Optionally reverse the deduplicated keyword if keyword_reverse is True.
    2) Build base order by base_type; if 'rotate', left-rotate A..Z by rotate_by.
    3) Remove keyword letters from base order to form remainder.
    4) Join keyword and remainder by join_mode:
       - 'front'  : keyword + remainder
       - 'end'    : remainder + keyword
       - 'insert' : remainder[:insert_pos] + keyword + remainder[insert_pos:]
       (insert_pos is clamped to [0, len(remainder)])
    5) Right-rotate the whole sequence by final_shift.
    6) If swap_halves is True, swap the first 13 letters with the last 13.
    7) If interleave_halves is True and len(seq) == 26, interleave halves: L0, R0, L1, R1, ...
    8) If group_size in {2, 13}, reverse each contiguous chunk of that size.
    9) If even_odd_shuffle is True, reorder as even indices then odd indices.
    10) If final_reverse is True, reverse the whole sequence.
    Returns a dict mapping plaintext 'A'..'Z' to substituted letters.
    """
    # 1) and 1a)
    keyword = _dedup_keep_order((keyword_raw or '').upper())
    if keyword_reverse:
        keyword = keyword[::-1]

    # 2) base
    base = _base_order(base_type, rotate_by)

    # 3) removal
    remainder = [ch for ch in base if ch not in keyword]

    # 4) join
    jm = join_mode if join_mode in ['front', 'end', 'insert'] else 'front'
    if jm == 'front':
        seq = list(keyword) + remainder
    elif jm == 'end':
        seq = remainder + list(keyword)
    else:  # 'insert'
        pos = insert_pos
        if pos < 0:
            pos = 0
        if pos > len(remainder):
            pos = len(remainder)
        left = remainder[:pos]
        right = remainder[pos:]
        seq = left + list(keyword) + right

    # 5) right shift
    seq = _right_rotate_list(seq, final_shift)

    # 6) swap halves
    if swap_halves and len(seq) == 26:
        left = seq[:13]
        right = seq[13:]
        seq = right + left

    # 7) interleave halves
    if interleave_halves:
        seq = _interleave_halves(seq)

    # 8) reverse chunks
    if group_size in (2, 13):
        seq = _reverse_chunks(seq, group_size)

    # 9) even-odd shuffle
    if even_odd_shuffle:
        seq = _even_odd_shuffle(seq)

    # 10) final reverse
    if final_reverse:
        seq = list(reversed(seq))

    # Ensure it is a permutation of A-Z
    if len(seq) != 26 or set(seq) != set(_ALPHABET):
        seq = list(_ALPHABET)

    return {plain: subst for plain, subst in zip(_ALPHABET, seq)}


def encrypt_with_params(text: str, keyword_raw: str, base_type: str, rotate_by: int, final_shift: int, final_reverse: bool) -> str:
    """
    Legacy encryption using make_sub_table.
    """
    table = make_sub_table(keyword_raw, base_type, rotate_by, final_shift, final_reverse)
    res = []
    for ch in (text or ''):
        if ch in _ALPHABET:
            res.append(table.get(ch, ch))
        else:
            res.append(ch)
    return ''.join(res)


def decrypt_with_params(text: str, keyword_raw: str, base_type: str, rotate_by: int, final_shift: int, final_reverse: bool) -> str:
    """
    Legacy decryption using make_sub_table.
    """
    table = make_sub_table(keyword_raw, base_type, rotate_by, final_shift, final_reverse)
    inv = {v: k for k, v in table.items()}
    res = []
    for ch in (text or ''):
        if ch in _ALPHABET:
            res.append(inv.get(ch, ch))
        else:
            res.append(ch)
    return ''.join(res)


def encrypt_general(
    text: str,
    keyword_raw: str,
    base_type: str,
    rotate_by: int,
    join_mode: str,
    insert_pos: int,
    final_shift: int,
    final_reverse: bool,
    swap_halves: bool,
    group_size: int,
    keyword_reverse: bool,
    interleave_halves: bool,
    even_odd_shuffle: bool
) -> str:
    """
    General encryption using make_sub_table_general.
    Non A-Z characters are kept unchanged; text is expected uppercase letters A-Z.
    """
    table = make_sub_table_general(
        keyword_raw, base_type, rotate_by, join_mode, insert_pos, final_shift,
        final_reverse, swap_halves, group_size, keyword_reverse, interleave_halves, even_odd_shuffle
    )
    res = []
    for ch in (text or ''):
        if ch in _ALPHABET:
            res.append(table.get(ch, ch))
        else:
            res.append(ch)
    return ''.join(res)


def decrypt_general(
    text: str,
    keyword_raw: str,
    base_type: str,
    rotate_by: int,
    join_mode: str,
    insert_pos: int,
    final_shift: int,
    final_reverse: bool,
    swap_halves: bool,
    group_size: int,
    keyword_reverse: bool,
    interleave_halves: bool,
    even_odd_shuffle: bool
) -> str:
    """
    General decryption using make_sub_table_general.
    Non A-Z characters are kept unchanged.
    """
    table = make_sub_table_general(
        keyword_raw, base_type, rotate_by, join_mode, insert_pos, final_shift,
        final_reverse, swap_halves, group_size, keyword_reverse, interleave_halves, even_odd_shuffle
    )
    inv = {v: k for k, v in table.items()}
    res = []
    for ch in (text or ''):
        if ch in _ALPHABET:
            res.append(inv.get(ch, ch))
        else:
            res.append(ch)
    return ''.join(res)


def verify_unique_mapping(
    keyword_raw: str,
    base_type: str,
    rotate_by: int,
    join_mode: str,
    insert_pos: int,
    final_shift: int,
    final_reverse: bool,
    swap_halves: bool,
    group_size: int,
    keyword_reverse: bool,
    interleave_halves: bool,
    even_odd_shuffle: bool
) -> bool:
    """
    Verify the produced substitution is a bijection over A-Z,
    not an identity mapping, and encrypt/decrypt are inverse operations.
    """
    table = make_sub_table_general(
        keyword_raw, base_type, rotate_by, join_mode, insert_pos, final_shift,
        final_reverse, swap_halves, group_size, keyword_reverse, interleave_halves, even_odd_shuffle
    )
    # bijection check
    keys = set(table.keys())
    vals = set(table.values())
    if keys != set(_ALPHABET) or vals != set(_ALPHABET) or len(table) != 26:
        return False
    # non-identity check (avoid trivial puzzles)
    if all(table[c] == c for c in _ALPHABET):
        return False
    # inverse check on the full alphabet
    full = _ALPHABET
    enc = ''.join(table[c] for c in full)
    inv = {v: k for k, v in table.items()}
    dec = ''.join(inv[c] for c in enc)
    return dec == full


def compute_complexity(
    base_type: str,
    final_shift: int,
    final_reverse: bool,
    join_mode: str,
    group_size: int,
    swap_halves: bool,
    keyword_reverse: bool,
    interleave_halves: bool,
    even_odd_shuffle: bool
) -> int:
    """
    Heuristic difficulty score based on enabled steps:
    - base_type: alpha/reverse=1, rotate=2
    - shift: +1 if final_shift != 0
    - final_reverse: +1 if True
    - join_mode: +1 if 'insert' else 0
    - group_size: +1 if in {2, 13}
    - swap_halves: +1 if True
    - keyword_reverse: +1 if True
    - interleave_halves: +1 if True
    - even_odd_shuffle: +1 if True
    """
    base_score = 2 if base_type == 'rotate' else 1
    shift_score = 1 if (final_shift or 0) != 0 else 0
    rev_score = 1 if bool(final_reverse) else 0
    join_score = 1 if join_mode == 'insert' else 0
    grp_score = 1 if group_size in (2, 13) else 0
    swap_score = 1 if bool(swap_halves) else 0
    kwr_score = 1 if bool(keyword_reverse) else 0
    inter_score = 1 if bool(interleave_halves) else 0
    eo_score = 1 if bool(even_odd_shuffle) else 0
    return base_score + shift_score + rev_score + join_score + grp_score + swap_score + kwr_score + inter_score + eo_score


def format_rules_desc(
    keyword_raw: str,
    base_type: str,
    rotate_by: int,
    join_mode: str,
    insert_pos: int,
    final_shift: int,
    final_reverse: bool,
    swap_halves: bool,
    group_size: int,
    keyword_reverse: bool,
    interleave_halves: bool,
    even_odd_shuffle: bool
) -> str:
    """
    Produce a clear multi-step description string of the exact rules chosen.
    Avoid embedded English quotes; return plain text.
    """
    lines = []
    # Step 1: keyword
    lines.append(f"一 去重保序地提取关键词中字母 关键词原文为 {keyword_raw}")
    # Step 1a: keyword reverse
    if keyword_reverse:
        lines.append("一之二 将去重后的关键词整体反转")
    else:
        lines.append("一之二 本步关键词反转未启用")
    # Step 2: base order
    if base_type == 'alpha':
        lines.append("二 构造基础字母顺序 按标准顺序 A 到 Z 本题基础类型为 alpha")
    elif base_type == 'reverse':
        lines.append("二 构造基础字母顺序 按逆序 Z 到 A 本题基础类型为 reverse")
    else:
        lines.append(f"二 构造基础字母顺序 将标准字母表向左循环移动 {rotate_by} 位 本题基础类型为 rotate")
    # Step 3: removal
    lines.append("三 从基础顺序中删除关键词各字母 得到剩余序列")
    # Step 4: join
    if join_mode == 'front':
        lines.append("四 将去重关键词置于序列前部 然后接上删除后的剩余序列 即前拼接模式")
    elif join_mode == 'end':
        lines.append("四 先放置删除后的剩余序列 再将去重关键词置于序列末尾 即后拼接模式")
    else:
        lines.append(f"四 在删除后的剩余序列内部按索引 {insert_pos} 插入去重关键词 即插入拼接模式")
    # Step 5: shift
    lines.append(f"五 将当前序列整体向右循环平移 {final_shift} 位")
    # Step 6: swap halves
    if swap_halves:
        lines.append("六 将序列前半段和后半段进行整体交换 即交换两半")
    else:
        lines.append("六 本步交换两半未启用")
    # Step 7: interleave halves
    if interleave_halves:
        lines.append("七 对长度为二十六的序列按前后两半交叉插入 重排为左零右零左一右一顺序")
    else:
        lines.append("七 本步半间交织未启用")
    # Step 8: reverse chunks
    if group_size in (2, 13):
        lines.append(f"八 将序列按块大小 {group_size} 切分 每个块内进行反转 然后按块顺序重新拼接")
    else:
        lines.append("八 本步分块反转未启用")
    # Step 9: even-odd shuffle
    if even_odd_shuffle:
        lines.append("九 将序列按偶位索引在前 奇位索引在后进行重排")
    else:
        lines.append("九 本步偶奇重排未启用")
    # Step 10: final reverse
    if final_reverse:
        lines.append("十 对序列整体进行最终反转")
    else:
        lines.append("十 最终反转未启用")
    # Final mapping
    lines.append("十一 用标准明文字母表与该序列按位一一对应 非字母保持不变")
    return " ".join(lines)


def rand_letter_segment(min_len: int, max_len: int) -> str:
    """
    Pick a contiguous alphabet segment of length in [min_len, max_len], from A..Z without wrap-around.
    """
    if min_len > max_len:
        min_len, max_len = max_len, min_len
    L = random.randint(min_len, max_len)
    if L > 26:
        L = 26
    start = random.randint(0, 26 - L)
    return _ALPHABET[start:start+L]


def get_mapping_list_str(
    letters: str,
    keyword_raw: str,
    base_type: str,
    rotate_by: int,
    join_mode: str,
    insert_pos: int,
    final_shift: int,
    final_reverse: bool,
    swap_halves: bool,
    group_size: int,
    keyword_reverse: bool,
    interleave_halves: bool,
    even_odd_shuffle: bool
) -> str:
    """
    For the given uppercase letters, return a bracketed list string without quotes:
    e.g., "[P, Q, R]" corresponding to mapping of input letters.
    """
    table = make_sub_table_general(
        keyword_raw, base_type, rotate_by, join_mode, insert_pos, final_shift,
        final_reverse, swap_halves, group_size, keyword_reverse, interleave_halves, even_odd_shuffle
    )
    out = []
    for ch in (letters or ''):
        if ch in _ALPHABET:
            out.append(table[ch])
    return '[' + ', '.join(out) + ']'


# Wrapper functions to format final answer strings in YAML safely
def wrap_enc(s: str) -> str:
    return '[[ENC:' + s + ']]'


def wrap_dec(s: str) -> str:
    return '[[DEC:' + s + ']]'


def wrap_map(lst_str: str) -> str:
    return '[[MAP:' + lst_str + ']]'