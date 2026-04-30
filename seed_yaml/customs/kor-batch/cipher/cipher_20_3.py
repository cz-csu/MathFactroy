# filename: cipher_20_7.py
import random
from typing import List, Tuple

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def pick_one(options):
    """Pick one element from a list."""
    if not isinstance(options, list) or len(options) == 0:
        raise ValueError("options must be a non-empty list")
    return random.choice(options)

def gen_permutation(n: int) -> List[int]:
    """
    Generate a non-degenerate permutation of 0..n-1.
    Filters:
    - not identity
    - not involutive (perm == inverse(perm))
    - not order-2 (perm^2 == identity)
    """
    if n <= 1:
        raise ValueError("Permutation length must be >= 2")
    identity = list(range(n))
    for _ in range(50):
        candidate = random.sample(range(n), n)
        if candidate == identity:
            continue
        inv = inverse_permutation(candidate)
        if candidate == inv:
            continue
        if power_permutation(candidate, 2) == identity:
            continue
        return candidate
    # fallback: simple rotation that is not involutive and not order-2
    rot = [(i + 1) % n for i in range(n)]
    if power_permutation(rot, 2) == identity:
        rot = [(i + 2) % n for i in range(n)]
    return rot

def gen_plaintext(block_size: int, rows: int, force_partial: bool = False) -> str:
    """
    Generate an uppercase plaintext whose chunk size is block_size and total rows is `rows`.
    If force_partial is True, make the last chunk shorter than block_size to trigger padding.
    The length is controlled so that ceil(len(text)/block_size) == rows, keeping text/rows consistent.
    """
    if block_size <= 0 or rows <= 0:
        raise ValueError("block_size and rows must be positive")
    full_len = block_size * rows
    if force_partial:
        if block_size == 1:
            target_len = full_len
        else:
            target_len = full_len - random.randint(1, block_size - 1)
    else:
        if random.random() < 0.5 and block_size > 1:
            target_len = full_len - random.randint(1, block_size - 1)
        else:
            target_len = full_len
    target_len = max(1, target_len)
    return ''.join(random.choice(ALPHABET) for _ in range(target_len))

def _chunk(text: str, n: int, pad_char: str = 'X') -> List[str]:
    """
    Split text into blocks of length n; pad with pad_char if needed.
    Each chunk after permutation is treated as one row.
    """
    if n <= 0:
        raise ValueError("Block size n must be positive")
    text = text.replace(" ", "")
    chunks = []
    for i in range(0, len(text), n):
        block = text[i:i+n]
        if len(block) < n:
            block = block + pad_char * (n - len(block))
        chunks.append(block)
    if not chunks:
        chunks.append(pad_char * n)
    return chunks

def inverse_permutation(perm: List[int]) -> List[int]:
    """Return the inverse permutation of perm."""
    n = len(perm)
    if sorted(perm) != list(range(n)):
        raise ValueError("perm must be a permutation of 0..n-1")
    inv = [0] * n
    for i, p in enumerate(perm):
        inv[p] = i
    return inv

def compose_perm(p: List[int], q: List[int]) -> List[int]:
    """
    Compose permutations p and q (both size n), returning p∘q, i.e., apply q then p.
    Result[i] = p[q[i]].
    """
    if len(p) != len(q):
        raise ValueError("permutations must have same length")
    return [p[q[i]] for i in range(len(p))]

def power_permutation(perm: List[int], k: int) -> List[int]:
    """Compute perm^k by fast exponentiation."""
    if k <= 0:
        raise ValueError("k must be >= 1")
    n = len(perm)
    if sorted(perm) != list(range(n)):
        raise ValueError("perm must be a permutation of 0..n-1")
    res = list(range(n))       # identity
    base = perm[:]
    kk = k
    while kk > 0:
        if kk & 1:
            res = compose_perm(base, res)
        base = compose_perm(base, base)
        kk >>= 1
    return res

def get_eff_perm(perm: List[int], perm_rounds: int) -> List[int]:
    """Return effective permutation perm^perm_rounds."""
    return power_permutation(perm, perm_rounds)

def get_inverse_perm(eff_perm: List[int]) -> List[int]:
    """Return inverse of a given effective permutation."""
    return inverse_permutation(eff_perm)

def resolve_modes(strategy: str) -> Tuple[str, str]:
    """
    Map strategy to (mode_A, mode_B).
    Modes are 'forward' or 'inverse'.
    """
    if strategy == 'same_both':
        return ('forward', 'forward')
    if strategy == 'A_forward_B_inverse':
        return ('forward', 'inverse')
    if strategy == 'A_inverse_B_forward':
        return ('inverse', 'forward')
    return ('forward', 'forward')

def encrypt_rows(plaintext: str, perm: List[int], rounds: int = 1, mode: str = 'forward', pad_char: str = 'X') -> List[str]:
    """
    Encrypt plaintext per block with perm, possibly multiple rounds and inverse.
    - rounds >= 1
    - mode in {'forward', 'inverse'}
    Returns the permuted rows list.
    Effective permutation eff_perm = perm^rounds, and inverse means applying inverse(eff_perm).
    """
    if rounds < 1:
        raise ValueError("rounds must be >= 1")
    n = len(perm)
    if n < 2 or sorted(perm) != list(range(n)):
        raise ValueError("invalid permutation")
    eff_perm = power_permutation(perm, rounds)
    if mode == 'inverse':
        eff_perm = inverse_permutation(eff_perm)
    elif mode == 'forward':
        pass
    else:
        raise ValueError("invalid mode")
    rows = _chunk(plaintext, n, pad_char=pad_char)
    out_rows = []
    for row in rows:
        new_row = ''.join(row[eff_perm[i]] for i in range(n))
        out_rows.append(new_row)
    return out_rows

def merge_rows_general(A_rows: List[str], B_rows: List[str], merge_pattern: str, start_source: str = 'A', head_rows: int = 1, alt_span: int = 1) -> List[str]:
    """
    Merge rows by a selectable pattern:
    - 'head_tail': take head_rows of start_source, then head_rows of the other, then remaining of start_source, then remaining of the other.
    - 'alternating': alternate by groups of alt_span from start_source and the other until both are exhausted.
    - 'stack': concat all rows of start_source then all rows of the other. (不在题面中使用)
    start_source in {'A', 'B'}.
    """
    if start_source not in ('A', 'B'):
        raise ValueError("start_source must be 'A' or 'B'")
    first = A_rows if start_source == 'A' else B_rows
    second = B_rows if start_source == 'A' else A_rows
    merged: List[str] = []
    if merge_pattern == 'head_tail':
        h1 = max(0, min(head_rows, len(first)))
        h2 = max(0, min(head_rows, len(second)))
        merged = first[:h1] + second[:h2] + first[h1:] + second[h2:]
    elif merge_pattern == 'alternating':
        span = max(1, alt_span)
        i = j = 0
        while i < len(first) or j < len(second):
            if i < len(first):
                t = min(span, len(first) - i)
                merged.extend(first[i:i+t])
                i += t
            if j < len(second):
                t = min(span, len(second) - j)
                merged.extend(second[j:j+t])
                j += t
    elif merge_pattern == 'stack':
        merged = first + second
    else:
        raise ValueError("invalid merge_pattern")
    return merged

def reorder_rows_general(rows: List[str], mode: str, span: int = 1) -> List[str]:
    """
    Reorder merged rows:
    - 'none': keep as is
    - 'reverse': reverse the entire rows list
    - 'group_reverse': split into groups of 'span' and reverse the order of groups, keep inner order
    """
    if mode == 'none':
        return rows[:]
    if mode == 'reverse':
        return rows[::-1]
    if mode == 'group_reverse':
        s = max(1, span)
        groups = [rows[i:i+s] for i in range(0, len(rows), s)]
        groups.reverse()
        out: List[str] = []
        for g in groups:
            out.extend(g)
        return out
    raise ValueError("invalid row reorder mode")

def compute_cipher_general(plainA: str, plainB: str, perm: List[int], perm_rounds: int, apply_mode_A: str, apply_mode_B: str, merge_pattern: str, start_source: str, head_rows: int, alt_span: int, pad_char: str = 'X', row_reorder_mode: str = 'none', row_span: int = 1) -> str:
    """Compute final cipher string under generalized rules (encrypt -> merge -> reorder -> join)."""
    A_rows = encrypt_rows(plainA, perm, rounds=perm_rounds, mode=apply_mode_A, pad_char=pad_char)
    B_rows = encrypt_rows(plainB, perm, rounds=perm_rounds, mode=apply_mode_B, pad_char=pad_char)
    merged = merge_rows_general(A_rows, B_rows, merge_pattern, start_source=start_source, head_rows=head_rows, alt_span=alt_span)
    reord = reorder_rows_general(merged, row_reorder_mode, span=row_span)
    return ''.join(reord)

def get_row_at_general(plainA: str, plainB: str, perm: List[int], perm_rounds: int, apply_mode_A: str, apply_mode_B: str, merge_pattern: str, start_source: str, head_rows: int, alt_span: int, idx: int, pad_char: str = 'X', row_reorder_mode: str = 'none', row_span: int = 1) -> str:
    """Get the idx-th row from the reordered rows under generalized rules."""
    A_rows = encrypt_rows(plainA, perm, rounds=perm_rounds, mode=apply_mode_A, pad_char=pad_char)
    B_rows = encrypt_rows(plainB, perm, rounds=perm_rounds, mode=apply_mode_B, pad_char=pad_char)
    merged = merge_rows_general(A_rows, B_rows, merge_pattern, start_source=start_source, head_rows=head_rows, alt_span=alt_span)
    reord = reorder_rows_general(merged, row_reorder_mode, span=row_span)
    if idx < 0 or idx >= len(reord):
        raise IndexError("row index out of range")
    return reord[idx]

def get_cipher_length_general(plainA: str, plainB: str, perm: List[int], perm_rounds: int, apply_mode_A: str, apply_mode_B: str, merge_pattern: str, start_source: str, head_rows: int, alt_span: int, pad_char: str = 'X', row_reorder_mode: str = 'none', row_span: int = 1) -> int:
    """Total length of the final concatenated cipher under generalized rules."""
    A_rows = encrypt_rows(plainA, perm, rounds=perm_rounds, mode=apply_mode_A, pad_char=pad_char)
    B_rows = encrypt_rows(plainB, perm, rounds=perm_rounds, mode=apply_mode_B, pad_char=pad_char)
    merged = merge_rows_general(A_rows, B_rows, merge_pattern, start_source=start_source, head_rows=head_rows, alt_span=alt_span)
    reord = reorder_rows_general(merged, row_reorder_mode, span=row_span)
    return len(''.join(reord))

def validate_instance_general(plainA: str, plainB: str, perm: List[int], perm_rounds: int, apply_mode_A: str, apply_mode_B: str, merge_pattern: str, start_source: str, head_rows: int, alt_span: int, pad_char: str = 'X', row_reorder_mode: str = 'none', row_span: int = 1) -> bool:
    """
    Validate that the instance is structurally sound across all generalized settings.
    Conditions:
    - perm is a valid permutation and len >= 2, not trivial
    - perm_rounds >= 1
    - apply modes are 'forward' or 'inverse'
    - both A and B produce at least 2 rows
    - for head_tail: 1 <= head_rows <= min(len(A_rows), len(B_rows)) - 1
    - for alternating: 1 <= alt_span <= min(len(A_rows), len(B_rows)) - 1
    - start_source in {'A', 'B'}
    - row_reorder_mode in {'none','reverse','group_reverse'}
    - if group_reverse: 2 <= row_span <= len(merged_rows) - 1
    - pad_char is a single uppercase letter
    - reordered rows not empty and each row length equals block size
    - A_rows and B_rows must not be identical nor reversed identical (anti-symmetry guard)
    """
    try:
        n = len(perm)
        if n < 2 or sorted(perm) != list(range(n)):
            return False
        if perm_rounds < 1:
            return False
        if apply_mode_A not in ('forward', 'inverse'):
            return False
        if apply_mode_B not in ('forward', 'inverse'):
            return False
        if merge_pattern not in ('head_tail', 'alternating', 'stack'):
            return False
        if start_source not in ('A', 'B'):
            return False
        if row_reorder_mode not in ('none', 'reverse', 'group_reverse'):
            return False
        if not isinstance(pad_char, str) or len(pad_char) != 1 or pad_char not in ALPHABET:
            return False

        A_rows = encrypt_rows(plainA, perm, rounds=perm_rounds, mode=apply_mode_A, pad_char=pad_char)
        B_rows = encrypt_rows(plainB, perm, rounds=perm_rounds, mode=apply_mode_B, pad_char=pad_char)
        if len(A_rows) < 2 or len(B_rows) < 2:
            return False

        if A_rows == B_rows or A_rows == B_rows[::-1]:
            return False

        min_pair = min(len(A_rows), len(B_rows))
        total_rows = len(A_rows) + len(B_rows)

        if merge_pattern == 'head_tail':
            if not (1 <= head_rows <= max(1, min_pair - 1)):
                return False
        if merge_pattern == 'alternating':
            if not (1 <= alt_span <= max(1, min_pair - 1)):
                return False

        merged = merge_rows_general(A_rows, B_rows, merge_pattern, start_source=start_source, head_rows=head_rows, alt_span=alt_span)

        if row_reorder_mode == 'group_reverse':
            if not (2 <= row_span <= max(2, total_rows - 1)):
                return False

        reord = reorder_rows_general(merged, row_reorder_mode, span=row_span)
        if len(reord) == 0:
            return False
        if any(len(r) != n for r in reord):
            return False
        if any(any(ch not in ALPHABET for ch in r) for r in reord):
            return False
        return True
    except Exception:
        return False

def build_merge_rule_text(merge_pattern: str, start_source: str, head_rows: int, alt_span: int) -> str:
    """
    Build human readable merge rule text in Chinese without quotes.
    """
    if merge_pattern == 'head_tail':
        return f"先取起始源的前{head_rows}行再取另一源的前{head_rows}行随后接上起始源的剩余行再接上另一源的剩余行 起始源为 {start_source}"
    if merge_pattern == 'alternating':
        return f"以组大小为{alt_span}的交替拼接从起始源开始每次从当前源取至多{alt_span}行然后切换到另一源直到两者都用尽 起始源为 {start_source}"
    if merge_pattern == 'stack':
        return f"先拼接起始源的所有行再拼接另一源的所有行 起始源为 {start_source}"
    return "合并规则未定义"

def build_perm_rule_text(apply_mode_A: str, apply_mode_B: str, perm_rounds: int) -> str:
    """
    Build human readable permutation rule text in Chinese without quotes.
    正向指按有效序列置换 逆向指按有效序列的逆置换 有效序列为将转置序列连续应用指定轮次得到的序列
    """
    mode_map = {'forward': '正向', 'inverse': '逆向'}
    a_txt = mode_map.get(apply_mode_A, '正向')
    b_txt = mode_map.get(apply_mode_B, '正向')
    return f"A使用{a_txt} B使用{b_txt} 正向指按有效序列置换 逆向指按有效序列的逆置换 有效序列由原序列连续应用{perm_rounds}次得到"

def build_reorder_rule_text(row_reorder_mode: str, row_span: int) -> str:
    """
    Build human readable row reorder rule text in Chinese without quotes.
    """
    if row_reorder_mode == 'none':
        return "行级重排为无 直接保持合并后的行序"
    if row_reorder_mode == 'reverse':
        return "行级重排为整体逆序"
    if row_reorder_mode == 'group_reverse':
        return f"行级重排为按组反转组序 组大小为 {row_span} 组内顺序保持不变"
    return "行级重排未定义"

def _safe_alts(val: int, lo: int, hi: int) -> List[int]:
    """Return a small neighborhood set within [lo,hi] around val, including boundaries."""
    cand = {val}
    for d in (-1, 1):
        cand.add(val + d)
    cand.add(lo)
    cand.add(hi)
    return sorted([x for x in cand if lo <= x <= hi])

def assert_unique_instance_general(plainA: str, plainB: str, perm: List[int], perm_rounds: int, apply_mode_A: str, apply_mode_B: str, merge_pattern: str, start_source: str, head_rows: int, alt_span: int, pad_char: str = 'X', row_reorder_mode: str = 'none', row_span: int = 1) -> bool:
    """
    Ensure the final cipher string is unique under the provided rules by checking that
    no nearby configurations under the SAME pattern/mode generate the same final cipher.
    - Explore apply_mode pairs neighborhood among {'forward','inverse'}^2
    - Explore small spans neighborhoods for the CURRENT merge_pattern only
    - Explore row_span neighborhood only if CURRENT row_reorder_mode is 'group_reverse'
    """
    try:
        target = compute_cipher_general(
            plainA, plainB, perm, perm_rounds, apply_mode_A, apply_mode_B,
            merge_pattern, start_source, head_rows, alt_span, pad_char,
            row_reorder_mode, row_span
        )

        A_rows = encrypt_rows(plainA, perm, rounds=perm_rounds, mode=apply_mode_A, pad_char=pad_char)
        B_rows = encrypt_rows(plainB, perm, rounds=perm_rounds, mode=apply_mode_B, pad_char=pad_char)
        lenA, lenB = len(A_rows), len(B_rows)
        min_pair = max(1, min(lenA, lenB))
        total_rows = lenA + lenB

        alt_head_rows = _safe_alts(head_rows, 1, max(1, min_pair - 1))
        alt_alt_span = _safe_alts(alt_span, 1, max(1, min_pair - 1))
        alt_row_span = _safe_alts(row_span, 2, max(2, total_rows - 1))

        # 1) explore alternative apply mode pairs within same merge/reorder settings
        mode_pairs = [('forward','forward'), ('forward','inverse'), ('inverse','forward'), ('inverse','inverse')]
        for a_m, b_m in mode_pairs:
            if a_m == apply_mode_A and b_m == apply_mode_B:
                continue
            if not validate_instance_general(plainA, plainB, perm, perm_rounds, a_m, b_m, merge_pattern, start_source, head_rows, alt_span, pad_char, row_reorder_mode, row_span):
                continue
            cand = compute_cipher_general(
                plainA, plainB, perm, perm_rounds, a_m, b_m,
                merge_pattern, start_source, head_rows, alt_span, pad_char,
                row_reorder_mode, row_span
            )
            if cand == target:
                return False

        # 2) explore merge neighborhood ONLY for current pattern and same start_source
        if merge_pattern == 'head_tail':
            for hr2 in alt_head_rows:
                if hr2 == head_rows:
                    continue
                if not validate_instance_general(plainA, plainB, perm, perm_rounds, apply_mode_A, apply_mode_B, merge_pattern, start_source, hr2, alt_span, pad_char, row_reorder_mode, row_span):
                    continue
                cand = compute_cipher_general(
                    plainA, plainB, perm, perm_rounds, apply_mode_A, apply_mode_B,
                    merge_pattern, start_source, hr2, alt_span, pad_char,
                    row_reorder_mode, row_span
                )
                if cand == target:
                    return False
        elif merge_pattern == 'alternating':
            for sp2 in alt_alt_span:
                if sp2 == alt_span:
                    continue
                if not validate_instance_general(plainA, plainB, perm, perm_rounds, apply_mode_A, apply_mode_B, merge_pattern, start_source, head_rows, sp2, pad_char, row_reorder_mode, row_span):
                    continue
                cand = compute_cipher_general(
                    plainA, plainB, perm, perm_rounds, apply_mode_A, apply_mode_B,
                    merge_pattern, start_source, head_rows, sp2, pad_char,
                    row_reorder_mode, row_span
                )
                if cand == target:
                    return False

        # 3) explore row reorder neighborhood ONLY for current mode
        if row_reorder_mode == 'group_reverse':
            for rsp in alt_row_span:
                if rsp == row_span:
                    continue
                if not validate_instance_general(plainA, plainB, perm, perm_rounds, apply_mode_A, apply_mode_B, merge_pattern, start_source, head_rows, alt_span, pad_char, row_reorder_mode, rsp):
                    continue
                cand = compute_cipher_general(
                    plainA, plainB, perm, perm_rounds, apply_mode_A, apply_mode_B,
                    merge_pattern, start_source, head_rows, alt_span, pad_char,
                    row_reorder_mode, rsp
                )
                if cand == target:
                    return False

        return True
    except Exception:
        return False

def gen_head_rows(rows_A: int, rows_B: int) -> int:
    """
    Generate head_rows for 'head_tail' pattern:
    1 <= head_rows <= min(rows_A, rows_B) - 1
    """
    min_pair = max(2, min(rows_A, rows_B))
    hi = max(1, min_pair - 1)
    return random.randint(1, hi)

def gen_alt_span(rows_A: int, rows_B: int) -> int:
    """
    Generate alt_span for 'alternating' pattern:
    1 <= alt_span <= min(rows_A, rows_B) - 1
    """
    min_pair = max(2, min(rows_A, rows_B))
    hi = max(1, min_pair - 1)
    return random.randint(1, hi)

def gen_row_span(rows_A: int, rows_B: int) -> int:
    """
    Generate row_span for 'group_reverse' pattern:
    2 <= row_span <= rows_A + rows_B - 1
    """
    total = rows_A + rows_B
    lo = 2
    hi = max(lo, total - 1)
    return random.randint(lo, hi)

def gen_question_row_index(rows_A: int, rows_B: int) -> int:
    """
    Generate a valid index for final reordered rows:
    0 <= idx <= rows_A + rows_B - 1
    """
    total = rows_A + rows_B
    return random.randint(0, max(0, total - 1))

def format_triple(s1: str, s2: str, n3: int) -> str:
    """
    Format the three-part answer as a single string: q1|q2|q3.
    q1, q2 are uppercase strings; q3 is integer length.
    """
    return f"{s1}|{s2}|{n3}"