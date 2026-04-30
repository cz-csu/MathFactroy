# filename: cipher_13_6.py
import random
from typing import List, Tuple, Dict, Any

# -----------------------------
# Utility random chooser (exposed to YAML)
# -----------------------------
def choose_one(seq: List[Any]) -> Any:
    """
    Choose a random element from a Python list.
    """
    if not seq:
        raise ValueError("choose_one requires a non-empty list")
    return random.choice(seq)

# Ensure rails is valid (2 <= rails < plaintext_len and rails <= 5)
def pick_rails(plaintext_len: int) -> int:
    """
    Pick a rail count in [2, min(5, plaintext_len - 1)] to ensure rail fence is non-trivial.
    """
    max_rails = min(5, max(2, plaintext_len - 1))
    if max_rails < 2:
        return 2
    candidates = list(range(2, max_rails + 1))
    return choose_one(candidates)

def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)

def choose_nonzero_offset(b: int) -> int:
    """
    Choose a non-zero offset k in [1, 2*b - 1] such that gcd(k, 2*b) == 1.
    This reduces rotational periodicity and equivalence.
    """
    if b <= 0:
        raise ValueError("b must be positive")
    modulus = 2 * b
    candidates = [k for k in range(1, modulus) if _gcd(k, modulus) == 1]
    # In rare case (shouldn't happen for b>=1), fallback to any non-zero
    if not candidates:
        candidates = list(range(1, modulus))
    return choose_one(candidates)

# -----------------------------
# Polybius square helpers
# -----------------------------
def _build_polybius_square() -> Tuple[Dict[str, Tuple[int, int]], Dict[Tuple[int, int], str]]:
    """
    Build standard 5x5 Polybius square with I/J merged.
    Alphabet (row-major): A B C D E | F G H I K | L M N O P | Q R S T U | V W X Y Z
    Returns:
        letter_to_coords: dict mapping uppercase letter to (row, col) with rows/cols in 1..5
        coords_to_letter: dict mapping (row, col) to letter
    """
    letters = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # J merged into I
    letter_to_coords: Dict[str, Tuple[int, int]] = {}
    coords_to_letter: Dict[Tuple[int, int], str] = {}
    idx = 0
    for r in range(1, 6):
        for c in range(1, 6):
            ch = letters[idx]
            letter_to_coords[ch] = (r, c)
            coords_to_letter[(r, c)] = ch
            idx += 1
    return letter_to_coords, coords_to_letter

def render_polybius_square_text() -> str:
    """
    Render the Polybius 5x5 square rows as a Chinese-readable single string.
    Example: '第1行A B C D E；第2行F G H I K；...；第5行V W X Y Z'
    """
    letters = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    rows = []
    for i in range(5):
        row_letters = " ".join(list(letters[i * 5:(i + 1) * 5]))
        rows.append(f"第{i + 1}行{row_letters}")
    return "；".join(rows)

def _normalize_text_keep_alpha(text: str) -> str:
    """
    Uppercase letters only, merge J->I. Remove non-letters.
    """
    t = []
    for ch in text.upper():
        if ch.isalpha():
            if ch == 'J':
                ch = 'I'
            t.append(ch)
    return "".join(t)

def _to_coords_block(block: str, letter_to_coords: Dict[str, Tuple[int, int]]) -> List[Tuple[int, int]]:
    """
    Convert a block of letters to list of (row, col) coordinates.
    Text is expected normalized (J->I, A..Z without J).
    """
    coords = []
    for ch in block:
        if ch not in letter_to_coords:
            raise ValueError(f"Unsupported character in text: {ch}")
        coords.append(letter_to_coords[ch])
    return coords

# -----------------------------
# Sequence helpers
# -----------------------------
def _rotate_left(lst: List[int], k: int) -> List[int]:
    """
    Circular left rotation by k.
    """
    if not lst:
        return []
    k %= len(lst)
    if k == 0:
        return lst[:]
    return lst[k:] + lst[:k]

# -----------------------------
# Classic and generalized Bifid (period) encryption/decryption
# -----------------------------
def _build_seq_from_mode(rows: List[int], cols: List[int], mode: str) -> List[int]:
    """
    Build 2p-length sequence according to mode.
    Modes:
      - 'RC': rows + cols
      - 'CR': cols + rows
      - 'RrC': rows + reversed(cols)
      - 'rRC': reversed(rows) + cols
    """
    if mode == 'RC':
        return rows + cols
    elif mode == 'CR':
        return cols + rows
    elif mode == 'RrC':
        return rows + list(reversed(cols))
    elif mode == 'rRC':
        return list(reversed(rows)) + cols
    else:
        raise ValueError(f"Unsupported mode: {mode}")

def _split_seq_to_rows_cols(seq: List[int], p: int, mode: str) -> Tuple[List[int], List[int]]:
    """
    Inverse of _build_seq_from_mode for rows/cols retrieval.
    seq holds the preimage 2p-sequence corresponding to rows/cols arrangement by mode.
    """
    if len(seq) != 2 * p:
        raise ValueError("Sequence length mismatch")
    if mode == 'RC':
        rows = seq[:p]
        cols = seq[p:2 * p]
    elif mode == 'CR':
        cols = seq[:p]
        rows = seq[p:2 * p]
    elif mode == 'RrC':
        rows = seq[:p]
        cols = list(reversed(seq[p:2 * p]))
    elif mode == 'rRC':
        rows = list(reversed(seq[:p]))
        cols = seq[p:2 * p]
    else:
        raise ValueError(f"Unsupported mode: {mode}")
    return rows, cols

def bifid_period_encrypt_mode(plaintext: str, b: int, mode: str) -> str:
    """
    Classic generalized-mode encrypt (no rotation): for compatibility.
    """
    if b <= 0:
        raise ValueError("Block size b must be positive")
    pt = _normalize_text_keep_alpha(plaintext)
    letter_to_coords, coords_to_letter = _build_polybius_square()
    res = []
    for i in range(0, len(pt), b):
        block = pt[i:i + b]
        coords = _to_coords_block(block, letter_to_coords)
        p = len(coords)
        rows = [rc[0] for rc in coords]
        cols = [rc[1] for rc in coords]
        seq = _build_seq_from_mode(rows, cols, mode)
        ct_letters = []
        for k in range(p):
            rc = (seq[2 * k], seq[2 * k + 1])
            ct_letters.append(coords_to_letter[rc])
        res.append("".join(ct_letters))
    return "".join(res)

def bifid_period_decrypt_mode(ciphertext: str, b: int, mode: str) -> str:
    """
    Classic generalized-mode decrypt (no rotation): for compatibility.
    """
    if b <= 0:
        raise ValueError("Block size b must be positive")
    ct = _normalize_text_keep_alpha(ciphertext)
    letter_to_coords, coords_to_letter = _build_polybius_square()
    res = []
    for i in range(0, len(ct), b):
        block = ct[i:i + b]
        coords = _to_coords_block(block, letter_to_coords)
        p = len(coords)
        seq = []
        for (r, c) in coords:
            seq.append(r)
            seq.append(c)
        rows, cols = _split_seq_to_rows_cols(seq, p, mode)
        pt_letters = []
        for k in range(p):
            rc = (rows[k], cols[k])
            pt_letters.append(coords_to_letter[rc])
        res.append("".join(pt_letters))
    return "".join(res)

def bifid_period_encrypt_mode_offset(plaintext: str, b: int, mode: str, offset: int) -> str:
    """
    Encrypt using block-wise Bifid-Period with mode and rotation offset on the 2b-sequence.
    For each block: rows/cols -> seq_by_mode -> rotate_left(offset) -> pair -> letters.
    """
    if b <= 0:
        raise ValueError("Block size b must be positive")
    pt = _normalize_text_keep_alpha(plaintext)
    letter_to_coords, coords_to_letter = _build_polybius_square()
    res = []
    for i in range(0, len(pt), b):
        block = pt[i:i + b]
        coords = _to_coords_block(block, letter_to_coords)
        p = len(coords)
        rows = [rc[0] for rc in coords]
        cols = [rc[1] for rc in coords]
        seq = _build_seq_from_mode(rows, cols, mode)
        seq_rot = _rotate_left(seq, offset % (2 * p if 2 * p > 0 else 1))
        ct_letters = []
        for k in range(p):
            rc = (seq_rot[2 * k], seq_rot[2 * k + 1])
            ct_letters.append(coords_to_letter[rc])
        res.append("".join(ct_letters))
    return "".join(res)

def bifid_period_decrypt_mode_offset(ciphertext: str, b: int, mode: str, offset: int) -> str:
    """
    Decrypt using block-wise Bifid-Period with mode and rotation offset.
    For each block: seq' from ct coords -> rotate_right(offset) -> split by mode -> pair rows/cols.
    """
    if b <= 0:
        raise ValueError("Block size b must be positive")
    ct = _normalize_text_keep_alpha(ciphertext)
    letter_to_coords, coords_to_letter = _build_polybius_square()
    res = []
    for i in range(0, len(ct), b):
        block = ct[i:i + b]
        coords = _to_coords_block(block, letter_to_coords)
        p = len(coords)
        seq = []
        for (r, c) in coords:
            seq.append(r)
            seq.append(c)
        rot_right = (-offset) % (2 * p if 2 * p > 0 else 1)
        seq_unrot = _rotate_left(seq, rot_right)
        rows, cols = _split_seq_to_rows_cols(seq_unrot, p, mode)
        pt_letters = []
        for k in range(p):
            rc = (rows[k], cols[k])
            pt_letters.append(coords_to_letter[rc])
        res.append("".join(pt_letters))
    return "".join(res)

# -----------------------------
# Rail Fence transposition
# -----------------------------
def _rail_pattern(n: int, rails: int) -> List[int]:
    """
    Generate the zigzag rail index pattern length n for given rails.
    """
    if rails <= 1:
        return [0] * n
    pattern = []
    r = 0
    step = 1
    for _ in range(n):
        pattern.append(r)
        r += step
        if r == 0 or r == rails - 1:
            step *= -1
    return pattern

def rail_fence_encrypt(text: str, rails: int) -> str:
    """
    Classic Rail Fence encryption: write along zigzag rails, read row by row.
    """
    n = len(text)
    if rails <= 1 or rails >= n:
        return text
    pattern = _rail_pattern(n, rails)
    rows = ['' for _ in range(rails)]
    for ch, r in zip(text, pattern):
        rows[r] += ch
    return ''.join(rows)

def rail_fence_decrypt(ciphertext: str, rails: int) -> str:
    """
    Classic Rail Fence decryption by reconstructing rail segments and reading along the zigzag path.
    """
    n = len(ciphertext)
    if rails <= 1 or rails >= n:
        return ciphertext
    pattern = _rail_pattern(n, rails)
    counts = [pattern.count(r) for r in range(rails)]
    segments = []
    idx = 0
    for r in range(rails):
        seg = ciphertext[idx: idx + counts[r]]
        segments.append(list(seg))
        idx += counts[r]
    pos = [0] * rails
    res_chars = []
    for r in pattern:
        res_chars.append(segments[r][pos[r]][0])
        pos[r] += 1
    return ''.join(res_chars)

# -----------------------------
# Mode description for text rendering
# -----------------------------
def get_mode_desc(mode: str) -> str:
    """
    Human-readable Chinese description for the mode.
    """
    mapping = {
        'RC': '先取全体行序列再拼接全体列序列',
        'CR': '先取全体列序列再拼接全体行序列',
        'RrC': '先取全体行序列再拼接反向的列序列',
        'rRC': '先取反向的行序列再拼接全体列序列',
    }
    if mode not in mapping:
        raise ValueError(f"Unsupported mode for description: {mode}")
    return mapping[mode]

# -----------------------------
# Classic APIs (compatibility)
# -----------------------------
def bifid_period_encrypt(plaintext: str, b: int) -> str:
    """
    Classic RC-mode encrypt (rows + cols).
    """
    return bifid_period_encrypt_mode(plaintext, b, 'RC')

def bifid_period_decrypt(ciphertext: str, b: int) -> str:
    """
    Classic RC-mode decrypt (rows + cols).
    """
    return bifid_period_decrypt_mode(ciphertext, b, 'RC')

# -----------------------------
# Random plaintext generator
# -----------------------------
def gen_random_plaintext(n: int) -> str:
    """
    Generate a random uppercase plaintext of length n using Polybius 25-letter alphabet (J merged into I).
    """
    if n <= 0:
        return ""
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # 25 letters, J merged into I
    return "".join(random.choice(alphabet) for _ in range(n))

# -----------------------------
# Two-layer pipeline
# -----------------------------
def encrypt_pipeline(plaintext: str, b: int, mode: str, offset: int, rails: int) -> str:
    """
    Pipeline: Block-wise Bifid-Period with mode+offset, then Rail Fence with rails.
    """
    after_bifid = bifid_period_encrypt_mode_offset(plaintext, b, mode, offset)
    return rail_fence_encrypt(after_bifid, rails)

def decrypt_pipeline(ciphertext: str, b: int, mode: str, offset: int, rails: int) -> str:
    """
    Pipeline inverse: Rail Fence decrypt, then block-wise Bifid-Period decrypt with mode+offset.
    Returns a pure string plaintext.
    """
    after_rf = rail_fence_decrypt(ciphertext, rails)
    return bifid_period_decrypt_mode_offset(after_rf, b, mode, offset)

# -----------------------------
# Uniqueness and sanity checker
# -----------------------------
def _neighbors(vals: List[Any], current: Any, limit: int = None) -> List[Any]:
    """
    Helper: return alternative values except current, optionally truncated by limit.
    """
    alt = [v for v in vals if v != current]
    if limit is not None and len(alt) > limit:
        random.shuffle(alt)
        alt = alt[:limit]
    return alt

def quick_unique_param_sanity(plaintext: str, b: int, mode: str, offset: int, rails: int) -> bool:
    """
    Local uniqueness sanity check: changing any single parameter within a small neighborhood
    should not preserve the ciphertext for the given plaintext.
    """
    base_ct = encrypt_pipeline(plaintext, b, mode, offset, rails)

    # 1) modes
    for m in _neighbors(['RC', 'CR', 'RrC', 'rRC'], mode):
        if encrypt_pipeline(plaintext, b, m, offset, rails) == base_ct:
            return False

    # 2) rails (adapt to text length)
    max_rails = min(5, max(2, len(plaintext) - 1))
    rail_candidates = list(range(2, max_rails + 1))
    for r in _neighbors(rail_candidates, rails):
        if encrypt_pipeline(plaintext, b, mode, offset, r) == base_ct:
            return False

    # 3) offsets: sample a few salient non-zero positions
    all_offsets = [i for i in range(1, 2 * b)]
    sample_offsets = []
    for candidate in [1, b - 1 if b - 1 > 0 else 1, b, b + 1 if b + 1 < 2 * b else 2 * b - 1, 2 * b - 1, (offset + 1) % (2 * b) or 1, (offset + b) % (2 * b) or 1]:
        if candidate in all_offsets and candidate not in sample_offsets:
            sample_offsets.append(candidate)
    for off in sample_offsets:
        if off != offset and encrypt_pipeline(plaintext, b, mode, off, rails) == base_ct:
            return False

    return True

def strong_unique_solution(ciphertext: str, b: int, mode: str, offset: int, rails: int) -> bool:
    """
    Strong uniqueness (legacy): verify decrypt->encrypt consistency and perform a broader,
    but not fully exhaustive, neighborhood search across modes/rails/offsets.
    Note: kept for backward compatibility; YAML 不再依赖该函数作硬性断言。
    """
    pt = decrypt_pipeline(ciphertext, b, mode, offset, rails)
    if encrypt_pipeline(pt, b, mode, offset, rails) != ciphertext:
        return False

    # modes
    for m in ['RC', 'CR', 'RrC', 'rRC']:
        if m != mode and encrypt_pipeline(pt, b, m, offset, rails) == ciphertext:
            return False

    # rails neighborhood
    max_rails = min(5, max(2, len(pt) - 1))
    for r in [rails - 1, rails + 1]:
        if 2 <= r <= max_rails and encrypt_pipeline(pt, b, mode, offset, r) == ciphertext:
            return False

    # a few offsets
    for off in [1, b - 1 if b - 1 > 0 else 1, b, 2 * b - 1]:
        if off != offset and encrypt_pipeline(pt, b, mode, off, rails) == ciphertext:
            return False
    return True

def check_unique_solution(ciphertext: str, b: int, mode: str, offset: int, rails: int) -> bool:
    """
    Verify decrypt+re-encrypt and quick local sanity.
    """
    pt = decrypt_pipeline(ciphertext, b, mode, offset, rails)
    if encrypt_pipeline(pt, b, mode, offset, rails) != ciphertext:
        return False
    return quick_unique_param_sanity(pt, b, mode, offset, rails)

# -----------------------------
# Answer validity checker for Polybius alphabet
# -----------------------------
def is_valid_polybius_text(s: str) -> bool:
    """
    Returns True iff s is non-empty, consists only of A-Z uppercase letters from Polybius 25-letter alphabet (J merged into I),
    and contains no non-letter characters.
    """
    if not isinstance(s, str):
        return False
    if len(s) == 0:
        return False
    allowed = set("ABCDEFGHIKLMNOPQRSTUVWXYZ")
    for ch in s:
        if ch not in allowed:
            return False
    return True

# -----------------------------
# Fixed-format answer wrapper
# -----------------------------
def format_bracket(s: str) -> str:
    """
    Wrap the given string s into the fixed answer format [[...]] to ensure stable comparison.
    """
    if not isinstance(s, str):
        s = str(s)
    return f"[[{s}]]"