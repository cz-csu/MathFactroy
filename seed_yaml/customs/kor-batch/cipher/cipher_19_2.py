# filename: cipher_19_6.py
# Custom operators for generating and solving interleaved ADFGVX decoding puzzles, expanded.

from typing import Dict, List, Tuple
import random

BASE_LABELS = ['A', 'D', 'F', 'G', 'V', 'X']
BASE_ALPHABET36 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

def random_labels() -> List[str]:
    """Return a random permutation of the six labels A,D,F,G,V,X."""
    return random.sample(BASE_LABELS, 6)

def gen_square_fill(alphabet36: str) -> str:
    """
    Generate a 36-character permutation for the 6x6 square fill.
    alphabet36 must be 36 unique characters (typically A-Z + 0-9).
    """
    if not isinstance(alphabet36, str) or len(alphabet36) != 36:
        raise ValueError("alphabet36 must be a 36-character string")
    if len(set(alphabet36)) != 36:
        raise ValueError("alphabet36 must contain 36 unique characters")
    lst = list(alphabet36)
    random.shuffle(lst)
    return "".join(lst)

def adfgvx_square(square_fill: str, labels: List[str]) -> Dict[Tuple[str, str], str]:
    """
    Build the ADFGVX square mapping from (row_label, col_label) to the character.
    square_fill is 36 chars in row-major order according to labels.
    """
    if not isinstance(square_fill, str):
        raise TypeError("square_fill must be a string")
    if len(labels) != 6:
        raise ValueError("labels must contain exactly 6 items")
    if len(square_fill) != 36:
        raise ValueError("square_fill must contain exactly 36 characters")

    mapping: Dict[Tuple[str, str], str] = {}
    idx = 0
    for r in labels:
        for c in labels:
            mapping[(r, c)] = square_fill[idx]
            idx += 1
    return mapping

def _inverse_square(square_fill: str, labels: List[str]) -> Dict[str, Tuple[str, str]]:
    """
    Build inverse mapping from character -> (row_label, col_label).
    """
    forward = adfgvx_square(square_fill, labels)
    inv: Dict[str, Tuple[str, str]] = {}
    for (r, c), ch in forward.items():
        if ch in inv:
            raise ValueError("square_fill must have unique characters")
        inv[ch] = (r, c)
    if len(inv) != 36:
        raise ValueError("inverse square mapping inconsistent")
    return inv

def rand_k() -> int:
    """Choose a random k in [1, 4] for k-block interleaving."""
    return random.randint(1, 4)

def choose_mode(k: int) -> str:
    """
    Choose an interleaving mode from a richer set.
    Modes:
      - 'pair'
      - 'pair_rev'
      - 'kblock'
      - 'kblock_rev'
      - 'global_split'
      - 'global_split_rev'
    """
    modes = ['pair', 'pair_rev', 'kblock', 'kblock_rev', 'global_split', 'global_split_rev']
    return random.choice(modes)

def calc_msg_len(k: int) -> int:
    """
    Choose a plaintext length which is a positive multiple of k.
    We pick a block_count in [3, 14] to ensure reasonable and varied lengths.
    """
    block_count = random.randint(3, 14)
    return k * block_count

def gen_plaintext(alphabet36: str, length: int) -> str:
    """
    Generate a random plaintext from the 36-symbol alphabet.
    Ensure diversity for typical lengths: at least one letter and one digit if length >= 3.
    """
    if length <= 0:
        raise ValueError("length must be positive")
    letters = [ch for ch in alphabet36 if ch.isalpha()]
    digits = [ch for ch in alphabet36 if ch.isdigit()]
    while True:
        s = "".join(random.choice(alphabet36) for _ in range(length))
        if length < 3:
            return s
        if any(ch in letters for ch in s) and any(ch in digits for ch in s):
            return s

def encode_interleaved(plaintext: str, labels: List[str], square_fill: str, mode: str, k: int) -> str:
    """
    Encode plaintext into an interleaved ADFGVX ciphertext according to mode and k.
    Supported modes:
      - 'pair': r1 c1 r2 c2 ...
      - 'pair_rev': c1 r1 c2 r2 ...
      - 'kblock': for each block of k, output r1..rk then c1..ck
      - 'kblock_rev': for each block of k, output c1..ck then r1..rk
      - 'global_split': all rows followed by all cols
      - 'global_split_rev': all cols followed by all rows
    Coordinate pairs are always interpreted as row followed by column.
    """
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    if mode not in ('pair', 'pair_rev', 'kblock', 'kblock_rev', 'global_split', 'global_split_rev'):
        raise ValueError("unsupported mode")
    if k <= 0:
        raise ValueError("k must be positive")

    inv = _inverse_square(square_fill, labels)
    rows: List[str] = []
    cols: List[str] = []
    for ch in plaintext:
        if ch not in inv:
            raise ValueError("plaintext contains characters not in square fill alphabet")
        r, c = inv[ch]
        rows.append(r)
        cols.append(c)

    out: List[str] = []
    if mode == 'pair':
        for r, c in zip(rows, cols):
            out.append(r); out.append(c)
    elif mode == 'pair_rev':
        for r, c in zip(rows, cols):
            out.append(c); out.append(r)
    elif mode == 'kblock':
        if len(plaintext) % k != 0:
            raise ValueError("plaintext length must be a multiple of k for kblock mode")
        for i in range(0, len(plaintext), k):
            rb = rows[i:i+k]; cb = cols[i:i+k]
            out.extend(rb); out.extend(cb)
    elif mode == 'kblock_rev':
        if len(plaintext) % k != 0:
            raise ValueError("plaintext length must be a multiple of k for kblock_rev mode")
        for i in range(0, len(plaintext), k):
            rb = rows[i:i+k]; cb = cols[i:i+k]
            out.extend(cb); out.extend(rb)
    elif mode == 'global_split':
        out.extend(rows); out.extend(cols)
    elif mode == 'global_split_rev':
        out.extend(cols); out.extend(rows)
    return "".join(out)

def extract_pairs(ciphertext: str, mode: str, k: int) -> List[str]:
    """
    Parse ciphertext into a list of coordinate pairs 'RC',
    where the first char is the row label and the second is the column label.
    """
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    if mode not in ('pair', 'pair_rev', 'kblock', 'kblock_rev', 'global_split', 'global_split_rev'):
        raise ValueError("unsupported mode")
    if k <= 0:
        raise ValueError("k must be positive")

    pairs: List[str] = []
    n = len(ciphertext)
    if mode in ('pair', 'pair_rev'):
        if n % 2 != 0:
            raise ValueError("ciphertext length must be even for pair-like modes")
        for i in range(0, n, 2):
            a = ciphertext[i]; b = ciphertext[i+1]
            if mode == 'pair':
                pairs.append(a + b)
            else:
                pairs.append(b + a)
    elif mode in ('kblock', 'kblock_rev'):
        block_span = 2 * k
        if n % block_span != 0:
            raise ValueError("ciphertext length must be a multiple of 2*k for kblock-like modes")
        for i in range(0, n, block_span):
            block = ciphertext[i:i+block_span]
            if mode == 'kblock':
                rb = block[:k]; cb = block[k:2*k]
                for r, c in zip(rb, cb):
                    pairs.append(r + c)
            else:
                cb = block[:k]; rb = block[k:2*k]
                for r, c in zip(rb, cb):
                    pairs.append(r + c)
    else:
        if n % 2 != 0:
            raise ValueError("ciphertext length must be even for global split modes")
        half = n // 2
        first = ciphertext[:half]; second = ciphertext[half:]
        if mode == 'global_split':
            rb = first; cb = second
        else:
            cb = first; rb = second
        for r, c in zip(rb, cb):
            pairs.append(r + c)
    return pairs

def decode_interleaved(ciphertext: str, labels: List[str], square_fill: str, mode: str, k: int) -> str:
    """Decode an interleaved ADFGVX ciphertext according to any supported mode."""
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    if len(labels) != 6:
        raise ValueError("labels must contain exactly 6 items")
    if mode not in ('pair', 'pair_rev', 'kblock', 'kblock_rev', 'global_split', 'global_split_rev'):
        raise ValueError("unsupported mode")
    if k <= 0:
        raise ValueError("k must be positive")
    if any(ch not in labels for ch in ciphertext):
        raise ValueError("ciphertext contains characters not in labels")

    sq = adfgvx_square(square_fill, labels)
    res_chars: List[str] = []
    pairs = extract_pairs(ciphertext, mode, k)
    for rc in pairs:
        r = rc[0]; c = rc[1]
        res_chars.append(sq[(r, c)])
    return "".join(res_chars)

def row_freq_list(ciphertext: str, labels: List[str], mode: str, k: int) -> List[int]:
    """Compute frequency list of row labels aligned with labels order."""
    pairs = extract_pairs(ciphertext, mode, k)
    counts = {lab: 0 for lab in labels}
    for rc in pairs:
        counts[rc[0]] += 1
    return [counts[lab] for lab in labels]

def col_freq_list(ciphertext: str, labels: List[str], mode: str, k: int) -> List[int]:
    """Compute frequency list of column labels aligned with labels order."""
    pairs = extract_pairs(ciphertext, mode, k)
    counts = {lab: 0 for lab in labels}
    for rc in pairs:
        counts[rc[1]] += 1
    return [counts[lab] for lab in labels]

def sum_list(lst: List[int]) -> int:
    """Return the sum of integer list lst."""
    s = 0
    for v in lst:
        s += v
    return s

def rule_text(mode: str, k: int) -> str:
    """Human-readable Chinese description of the interleaving rule."""
    if mode == 'pair':
        return "采用逐对交错模式 坐标对由行标签在前列标签在后 顺序为 r1 c1 r2 c2 直至结束"
    elif mode == 'pair_rev':
        return "采用逐对反向交错模式 坐标对由行标签在前列标签在后 但密文书写顺序为 c1 r1 c2 r2 直至结束"
    elif mode == 'kblock':
        return f"采用分块交错模式 每块大小为 {k} 对 先写出该块的 k 个行标签 r1 到 r{k} 再写出该块的 k 个列标签 c1 到 c{k} 按块重复直到结束"
    elif mode == 'kblock_rev':
        return f"采用分块反向交错模式 每块大小为 {k} 对 先写出该块的 k 个列标签 c1 到 c{k} 再写出该块的 k 个行标签 r1 到 r{k} 按块重复直到结束"
    elif mode == 'global_split':
        return "采用全局分段模式 先写出所有行标签 然后写出所有列标签 全部写完"
    elif mode == 'global_split_rev':
        return "采用全局反向分段模式 先写出所有列标签 然后写出所有行标签 全部写完"
    else:
        return "未知模式"

def combined_signature_from_ct(ciphertext1: str, labels: List[str], mode1: str, k1: int,
                               ciphertext2: str, mode2: str, k2: int) -> List[int]:
    """
    Compute a 6-length signature vector:
    sig[i] = (2 * row_freq1[i] + col_freq2[(i+1)%6]) mod 10
    """
    rf1 = row_freq_list(ciphertext1, labels, mode1, k1)
    cf2 = col_freq_list(ciphertext2, labels, mode2, k2)
    sig = []
    for i in range(6):
        val = (2 * rf1[i] + cf2[(i + 1) % 6]) % 10
        sig.append(val)
    return sig

def secret_code_from_sig(sig: List[int]) -> str:
    """Map signature list to a 6-digit string by concatenating digits."""
    if len(sig) != 6:
        raise ValueError("signature must have length 6")
    for x in sig:
        if not isinstance(x, int) or x < 0 or x > 9:
            raise ValueError("signature digits must be integers in 0..9")
    return "".join(str(x) for x in sig)

def same_positions_from_ct(ciphertext1: str, labels: List[str], square_fill: str, mode1: str, k1: int,
                           ciphertext2: str, mode2: str, k2: int) -> List[int]:
    """
    Decode both ciphertexts and return 0-based indices where plaintext1[i] == plaintext2[i].
    Truncate comparison to min(len(p1), len(p2)).
    """
    p1 = decode_interleaved(ciphertext1, labels, square_fill, mode1, k1)
    p2 = decode_interleaved(ciphertext2, labels, square_fill, mode2, k2)
    m = min(len(p1), len(p2))
    res: List[int] = []
    for i in range(m):
        if p1[i] == p2[i]:
            res.append(i)
    return res

def verify_signature(ciphertext1: str, labels: List[str], mode1: str, k1: int,
                     ciphertext2: str, mode2: str, k2: int, sig: List[int]) -> bool:
    """Verify the provided signature matches the computed combined signature."""
    try:
        expect = combined_signature_from_ct(ciphertext1, labels, mode1, k1, ciphertext2, mode2, k2)
        return list(sig) == list(expect)
    except Exception:
        return False

def verify_instance(labels: List[str], square_fill: str, ciphertext: str, mode: str, k: int, decoded: str) -> bool:
    """
    Verify internal consistency for a single ciphertext instance:
    - Labels are a permutation of BASE_LABELS
    - square_fill has 36 unique characters
    - Ciphertext letters all belong to labels
    - Re-encoding the decoded plaintext reproduces the ciphertext (bijective mapping)
    - For kblock-like modes, decoded length is a multiple of k
    """
    try:
        if sorted(labels) != sorted(BASE_LABELS):
            return False
        if not isinstance(square_fill, str) or len(square_fill) != 36 or len(set(square_fill)) != 36:
            return False
        if any(ch not in labels for ch in ciphertext):
            return False
        if mode not in ('pair', 'pair_rev', 'kblock', 'kblock_rev', 'global_split', 'global_split_rev'):
            return False
        if k <= 0:
            return False
        decoded_len = len(decoded)
        if mode in ('kblock', 'kblock_rev') and (decoded_len % k != 0):
            return False
        rec = encode_interleaved(decoded, labels, square_fill, mode, k)
        return rec == ciphertext
    except Exception:
        return False

def verify_expanded_instance(labels: List[str], square_fill: str,
                             ciphertext1: str, mode1: str, k1: int,
                             ciphertext2: str, mode2: str, k2: int) -> bool:
    """
    Verify the expanded setting with two ciphertexts:
    - Each ciphertext decodes consistently and re-encodes back
    - Combined signature is well-defined and digits in 0..9
    """
    try:
        p1 = decode_interleaved(ciphertext1, labels, square_fill, mode1, k1)
        p2 = decode_interleaved(ciphertext2, labels, square_fill, mode2, k2)
        if not verify_instance(labels, square_fill, ciphertext1, mode1, k1, p1):
            return False
        if not verify_instance(labels, square_fill, ciphertext2, mode2, k2, p2):
            return False
        sig = combined_signature_from_ct(ciphertext1, labels, mode1, k1, ciphertext2, mode2, k2)
        if len(sig) != 6:
            return False
        if any((not isinstance(x, int)) or x < 0 or x > 9 for x in sig):
            return False
        return True
    except Exception:
        return False

def complexity_score(ciphertext1: str, ciphertext2: str) -> int:
    """A simple complexity heuristic proportional to total coordinates."""
    return (len(ciphertext1) // 2) + (len(ciphertext2) // 2)

# --------- Formatting helpers to comply with desc no-quote rule and answer text consistency ---------

def format_labels_nq(labels: List[str]) -> str:
    """Return labels as a no-quote bracketed list string, e.g., [A, D, F, G, V, X]."""
    return "[" + ", ".join(labels) + "]"

def format_pair_list_nq(pairs: List[str]) -> str:
    """Return pairs as a no-quote bracketed list string, e.g., [AD, FX, GV]."""
    return "[" + ", ".join(pairs) + "]"

def format_int_list(lst: List[int]) -> str:
    """Return int list as a bracketed list string, e.g., [1, 2, 3, 4, 5, 6]."""
    return "[" + ", ".join(str(x) for x in lst) + "]"