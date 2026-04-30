# filename: cipher_18_0.py
import random
from typing import List, Tuple, Dict

# ---------------------------
# Random helpers
# ---------------------------

def randint_inclusive(a: int, b: int) -> int:
    """Return random integer in [a, b]."""
    return random.randint(a, b)

def rand_even(a: int, b: int) -> int:
    """Return a random even integer in [a, b]. Assumes a <= b and there exists an even number."""
    lo = a if a % 2 == 0 else a + 1
    if lo > b:
        return a if a % 2 == 0 else a + 1
    evens = list(range(lo, b + 1, 2))
    return random.choice(evens)

def random_choice(seq):
    """Return a random element from a sequence."""
    return random.choice(seq)

def list_len(seq) -> int:
    """Length helper to avoid using len() in YAML formulas."""
    return len(seq)

def random_text(length: int, mode: str = 'upper', forbidden_char: str = None) -> str:
    """
    Generate random text of given length.
    mode: 'upper' -> A-Z; 'alnum' -> A-Z0-9
    forbidden_char: a character to exclude (e.g., pad_char)
    """
    if mode == 'alnum':
        pool = [chr(i) for i in range(ord('A'), ord('Z') + 1)] + [str(d) for d in range(10)]
    else:
        pool = [chr(i) for i in range(ord('A'), ord('Z') + 1)]
    if forbidden_char is not None:
        pool = [ch for ch in pool if ch != forbidden_char]
        if not pool:
            pool = [chr(i) for i in range(ord('A'), ord('Z') + 1)]
            if forbidden_char in pool:
                try:
                    pool.remove(forbidden_char)
                except ValueError:
                    pass
    return ''.join(random.choice(pool) for _ in range(length))

# ---------------------------
# Geometry helpers
# ---------------------------

def rotate_ccw(holes: List[Tuple[int, int]], n: int) -> List[Tuple[int, int]]:
    """Rotate hole positions 90 degrees counterclockwise on an n x n grid: (r,c)->(n-1-c, r)."""
    return [(n - 1 - c, r) for (r, c) in holes]

def rotate_cw(holes: List[Tuple[int, int]], n: int) -> List[Tuple[int, int]]:
    """Rotate hole positions 90 degrees clockwise on an n x n grid: (r,c)->(c, n-1-r)."""
    return [(c, n - 1 - r) for (r, c) in holes]

def generate_valid_mask(n: int) -> List[Tuple[int, int]]:
    """
    Generate a valid turning-grille mask for even n:
    - Partition grid cells into rotation orbits of size 4.
    - Choose exactly one cell from each orbit.
    - Result length is n*n/4, and its 4 rotations cover the whole grid exactly once.
    """
    assert n % 2 == 0 and n >= 4, "n must be an even integer >= 4"
    visited = [[False] * n for _ in range(n)]
    holes = []
    for r in range(n):
        for c in range(n):
            if visited[r][c]:
                continue
            p0 = (r, c)
            p1 = (n - 1 - c, r)
            p2 = (n - 1 - r, n - 1 - c)
            p3 = (c, n - 1 - r)
            orbit = [p0, p1, p2, p3]
            for rr, cc in orbit:
                visited[rr][cc] = True
            holes.append(random.choice(orbit))
    assert len(holes) * 4 == n * n, "mask size incorrect"
    assert len(set(holes)) == len(holes)
    return holes

def sort_holes(holes: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """Return holes sorted by ascending (row, col)."""
    return sorted(holes)

# ---------------------------
# Grid IO
# ---------------------------

def _fill_grid_with_block(block: str, holes: List[Tuple[int, int]], n: int, rotate_dir: str) -> List[List[str]]:
    """
    For encryption: fill an empty n x n grid using the given block by placing characters
    through the holes of the rotating template (4 rotations).
    Rule: In each rotation, visit hole coordinates in ascending lexicographic order (row, then col).
    rotate_dir: 'ccw' or 'cw'
    """
    grid = [[''] * n for _ in range(n)]
    k = 0
    cur_holes = list(holes)
    for _ in range(4):
        sorted_holes = sorted(cur_holes)
        for (r, c) in sorted_holes:
            grid[r][c] = block[k]
            k += 1
        if rotate_dir == 'ccw':
            cur_holes = rotate_ccw(cur_holes, n)
        else:
            cur_holes = rotate_cw(cur_holes, n)
    return grid

def _read_grid_row_major(grid: List[List[str]]) -> str:
    """Read grid row by row into a single string."""
    n = len(grid)
    out = []
    for r in range(n):
        for c in range(n):
            out.append(grid[r][c])
    return ''.join(out)

def _write_grid_row_major(blk: str, n: int) -> List[List[str]]:
    """Write a block into a grid row-major."""
    grid = [[''] * n for _ in range(n)]
    k = 0
    for r in range(n):
        for c in range(n):
            grid[r][c] = blk[k]
            k += 1
    return grid

# ---------------------------
# Cipher core
# ---------------------------

def encrypt_grille(plaintext: str, block_size: int, holes: List[Tuple[int, int]],
                   rotate_dir: str = 'ccw', pad_char: str = '#') -> str:
    """
    Encrypt plaintext using an n x n turning grille.
    Deterministic rule: in each rotation, visit holes sorted ascending by (row, col).
    """
    n_sq = block_size
    n = int(n_sq ** 0.5)
    assert n * n == block_size and n % 2 == 0, "block_size must be n*n with even n"
    assert len(holes) * 4 == block_size, "invalid mask size"
    res = []
    for i in range(0, len(plaintext), block_size):
        blk = plaintext[i:i + block_size]
        if len(blk) < block_size:
            blk = blk + pad_char * (block_size - len(blk))
        grid = _fill_grid_with_block(blk, holes, n, rotate_dir)
        res.append(_read_grid_row_major(grid))
    return ''.join(res)

def decrypt_grille(ciphertext: str, block_size: int, holes: List[Tuple[int, int]],
                   rotate_dir: str = 'ccw', pad_char: str = '#') -> str:
    """
    Decrypt ciphertext for an n x n turning grille.
    Deterministic rule: in each rotation, read holes sorted ascending by (row, col).
    """
    n_sq = block_size
    n = int(n_sq ** 0.5)
    assert n * n == block_size and n % 2 == 0, "block_size must be n*n with even n"
    assert len(holes) * 4 == block_size, "invalid mask size"
    res_chars = []
    for i in range(0, len(ciphertext), block_size):
        blk = ciphertext[i:i + block_size]
        grid = _write_grid_row_major(blk, n)
        cur_holes = list(holes)
        for _ in range(4):
            sorted_holes = sorted(cur_holes)
            for (r, c) in sorted_holes:
                res_chars.append(grid[r][c])
            if rotate_dir == 'ccw':
                cur_holes = rotate_ccw(cur_holes, n)
            else:
                cur_holes = rotate_cw(cur_holes, n)
    # Strip only trailing pad characters
    return ''.join(res_chars).rstrip(pad_char)

# ---------------------------
# Presentation helpers
# ---------------------------

def make_mask_grid(holes: List[Tuple[int, int]], n: int) -> str:
    """
    Render holes as an n x n unicode grid string.
    '○' marks a hole, '·' marks empty.
    """
    grid = [['·'] * n for _ in range(n)]
    for r, c in holes:
        grid[r][c] = '○'
    lines = [''.join(row) for row in grid]
    return '\n'.join(lines)

def format_mask_list(holes: List[Tuple[int, int]]) -> str:
    """
    Render holes as a coordinate list string in ascending order by (row, col): [(r,c), ...]
    """
    holes_sorted = sorted(holes)
    return '[' + ', '.join([f'({r}, {c})' for r, c in holes_sorted]) + ']'

def format_rotation_sequence(hole: Tuple[int, int], n: int, rotate_dir: str) -> str:
    """
    Produce a canonical no-space string of the 4 positions of a given hole across the 4 rotations.
    Output format: [(r0,c0),(r1,c1),(r2,c2),(r3,c3)]
    """
    seq = []
    cur = [hole]
    for _ in range(4):
        seq.append(cur[0])
        if rotate_dir == 'ccw':
            cur = rotate_ccw(cur, n)
        else:
            cur = rotate_cw(cur, n)
    return '[' + ','.join([f'({r},{c})' for r, c in seq]) + ']'

# ---------------------------
# Inference helpers (from plaintext + ciphertext)
# ---------------------------

def char_counts(s: str) -> Dict[str, int]:
    """Return frequency dict of characters in s."""
    d: Dict[str, int] = {}
    for ch in s:
        d[ch] = d.get(ch, 0) + 1
    return d

def deduce_pad(plaintext: str, ciphertext: str) -> str:
    """
    Deduce pad character by frequency difference: ciphertext counts minus plaintext counts.
    If exactly one character has a positive difference, return it; else '?'.
    """
    cp = char_counts(plaintext)
    cc = char_counts(ciphertext)
    diffs = []
    for ch, cnt in cc.items():
        delta = cnt - cp.get(ch, 0)
        if delta > 0:
            diffs.append((ch, delta))
    if len(diffs) == 1:
        return diffs[0][0]
    return '?'

def verify_uniqueness(plaintext: str, ciphertext: str, block_size: int,
                      holes: List[Tuple[int, int]], pad_char: str) -> bool:
    """
    Verify uniqueness given plaintext (legacy).
    """
    cw_ct = encrypt_grille(plaintext, block_size, holes, 'cw', pad_char)
    ccw_ct = encrypt_grille(plaintext, block_size, holes, 'ccw', pad_char)
    if cw_ct == ccw_ct:
        return False
    dir_guess = 'cw' if ciphertext == cw_ct else ('ccw' if ciphertext == ccw_ct else 'ambiguous')
    if dir_guess not in ('cw', 'ccw'):
        return False
    pad_guess = deduce_pad(plaintext, ciphertext)
    if pad_guess != pad_char or pad_guess == '?':
        return False
    if len(plaintext) % block_size == 0:
        return False
    return True

# ---------------------------
# New helpers for decryption from ciphertext only
# ---------------------------

def _alphabet_set(mode: str) -> set:
    """Allowed plaintext characters under the given mode."""
    if mode == 'alnum':
        return set([chr(i) for i in range(ord('A'), ord('Z') + 1)] + [str(d) for d in range(10)])
    return set([chr(i) for i in range(ord('A'), ord('Z') + 1)])

def deduce_pad_from_cipher(ciphertext: str, alphabet_mode: str) -> str:
    """
    From ciphertext alone and known alphabet set, deduce the unique pad character:
    It must be the only character not in the allowed alphabet.
    """
    allowed = _alphabet_set(alphabet_mode)
    extras = sorted(set(ch for ch in ciphertext if ch not in allowed))
    if len(extras) == 1:
        return extras[0]
    return '?'

def _visiting_order(holes: List[Tuple[int, int]], n: int, rotate_dir: str) -> List[Tuple[int, int]]:
    """
    Compute the full visiting order of coordinates across 4 rotations,
    concatenating sorted holes per rotation.
    """
    order: List[Tuple[int, int]] = []
    cur = list(holes)
    for _ in range(4):
        order.extend(sorted(cur))
        if rotate_dir == 'ccw':
            cur = rotate_ccw(cur, n)
        else:
            cur = rotate_cw(cur, n)
    return order

def deduce_dir_from_cipher_auto(ciphertext: str, block_size: int, holes: List[Tuple[int, int]], alphabet_mode: str) -> str:
    """
    Deduce rotation direction uniquely from ciphertext:
    - Identify pad char from alphabet exclusion.
    - Locate pad positions in the last ciphertext block (row-major indices).
    - Simulate the last k writes (k = pad count) for cw and ccw; compare predicted pad indices.
    Return 'cw' or 'ccw' if unique; else 'ambiguous'.
    """
    pad = deduce_pad_from_cipher(ciphertext, alphabet_mode)
    if pad == '?':
        return 'ambiguous'
    if block_size <= 0 or len(ciphertext) % block_size != 0:
        return 'ambiguous'
    n = int(block_size ** 0.5)
    blocks = len(ciphertext) // block_size
    last_blk = ciphertext[(blocks - 1) * block_size: blocks * block_size] if blocks >= 1 else ciphertext
    k = last_blk.count(pad)
    if k <= 0:
        return 'ambiguous'
    # Observed pad indices in last block (row-major)
    obs_idxs = sorted([i for i, ch in enumerate(last_blk) if ch == pad])
    # Predicted pad row-major indices for both directions
    seq_cw = _visiting_order(holes, n, 'cw')
    seq_ccw = _visiting_order(holes, n, 'ccw')
    idxs_cw = sorted([r * n + c for (r, c) in seq_cw[-k:]])
    idxs_ccw = sorted([r * n + c for (r, c) in seq_ccw[-k:]])
    # Compare
    match_cw = (obs_idxs == idxs_cw)
    match_ccw = (obs_idxs == idxs_ccw)
    if match_cw and not match_ccw:
        return 'cw'
    if match_ccw and not match_cw:
        return 'ccw'
    return 'ambiguous'

def recover_plaintext(ciphertext: str, block_size: int, holes: List[Tuple[int, int]], alphabet_mode: str) -> str:
    """
    Recover plaintext by auto-deducing pad char and direction, then decrypting.
    """
    pad = deduce_pad_from_cipher(ciphertext, alphabet_mode)
    direction = deduce_dir_from_cipher_auto(ciphertext, block_size, holes, alphabet_mode)
    if pad == '?' or direction == 'ambiguous':
        return ''
    return decrypt_grille(ciphertext, block_size, holes, direction, pad)

def pad_count_from_cipher(ciphertext: str, block_size: int, holes: List[Tuple[int, int]], alphabet_mode: str) -> int:
    """
    Compute the total number of padding characters used.
    """
    if block_size <= 0:
        return 0
    blocks = len(ciphertext) // block_size
    pt = recover_plaintext(ciphertext, block_size, holes, alphabet_mode)
    return blocks * block_size - len(pt)

def first_plain_char_at_from_cipher(ciphertext: str, block_size: int, holes: List[Tuple[int, int]],
                                    alphabet_mode: str, idx: int) -> str:
    """
    Return the character at position idx (0-based) in the first plaintext block after full recovery.
    """
    pt = recover_plaintext(ciphertext, block_size, holes, alphabet_mode)
    if not pt:
        return ''
    if block_size <= 0:
        return ''
    if len(pt) < block_size:
        return pt[idx % len(pt)]
    return pt[idx % block_size]

def verify_uniqueness_from_cipher(ciphertext: str, block_size: int, holes: List[Tuple[int, int]], alphabet_mode: str) -> bool:
    """
    Verify that from ciphertext alone:
    - Pad char is uniquely deducible
    - Exactly one rotation direction matches the pad layout in the last block
    - There is at least one pad (i.e., final block was padded)
    """
    if block_size <= 0 or len(ciphertext) % block_size != 0:
        return False
    pad = deduce_pad_from_cipher(ciphertext, alphabet_mode)
    if pad == '?':
        return False
    direction = deduce_dir_from_cipher_auto(ciphertext, block_size, holes, alphabet_mode)
    if direction not in ('cw', 'ccw'):
        return False
    pads = pad_count_from_cipher(ciphertext, block_size, holes, alphabet_mode)
    if pads <= 0:
        return False
    return True

# ---------------------------
# Legacy helpers used by former queries
# ---------------------------

def last_block_ciphertext(plaintext: str, block_size: int, holes: List[Tuple[int, int]],
                          rotate_dir: str, pad_char: str) -> str:
    """
    Return the last block (length == block_size) of the full ciphertext.
    """
    ct = encrypt_grille(plaintext, block_size, holes, rotate_dir, pad_char)
    return ct[-block_size:] if len(ct) >= block_size else ct

def cipher_char_at(plaintext: str, block_size: int, holes: List[Tuple[int, int]],
                   rotate_dir: str, pad_char: str, idx: int) -> str:
    """
    Return the character at position idx (0-based) in the first ciphertext block.
    """
    ct = encrypt_grille(plaintext, block_size, holes, rotate_dir, pad_char)
    if block_size <= 0:
        return ''
    idx = idx % block_size
    return ct[idx]

# ---------------------------
# New operator: choose total_len to ensure unique direction
# ---------------------------

def _suffix_index_set(order: List[Tuple[int, int]], n: int, k: int) -> List[int]:
    """Return sorted row-major indices of last k positions of a visiting order."""
    return sorted([r * n + c for (r, c) in order[-k:]])

def pick_total_len_unique(block_size: int, block_count: int, holes: List[Tuple[int, int]]) -> int:
    """
    Choose a total_len in ((block_count * block_size) - k) such that:
    - k in [2, block_size - 1] (at least two pads; last block has at least one non-pad)
    - The set of last k write positions differs between cw and ccw
    This guarantees deduce_dir_from_cipher_auto is not 'ambiguous'.
    """
    if block_size <= 0 or block_count <= 0:
        return block_size * block_count
    n = int(block_size ** 0.5)
    order_cw = _visiting_order(holes, n, 'cw')
    order_ccw = _visiting_order(holes, n, 'ccw')
    candidates = []
    for k in range(2, block_size):
        idxs_cw = _suffix_index_set(order_cw, n, k)
        idxs_ccw = _suffix_index_set(order_ccw, n, k)
        if idxs_cw != idxs_ccw:
            candidates.append(k)
    if not candidates:
        k = 2
    else:
        k = random.choice(candidates)
    total_len = block_size * block_count - k
    if total_len <= block_size * (block_count - 1):
        total_len = block_size * (block_count - 1) + 1
    return total_len