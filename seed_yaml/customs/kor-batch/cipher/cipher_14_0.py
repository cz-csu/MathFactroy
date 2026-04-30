# filename: cipher_14_0.py
import random
import json
import re
from typing import List, Tuple, Dict


# ---------------------------
# Basic grid tools
# ---------------------------
def _shuffle_letters_with_hash() -> List[str]:
    letters = [chr(ord('A') + i) for i in range(26)] + ['#']
    random.shuffle(letters)
    return letters


def _build_grid(rows: int, cols: int, symbols: List[str]) -> List[List[str]]:
    assert len(symbols) == rows * cols
    grid = []
    idx = 0
    for _ in range(rows):
        grid.append(symbols[idx:idx + cols])
        idx += cols
    return grid


def _build_pos_map(grid: List[List[str]]) -> Dict[str, Tuple[int, int]]:
    pos = {}
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            pos[ch] = (r, c)
    return pos


def _grid3_numbers() -> List[int]:
    nums = list(range(1, 9 + 1))
    random.shuffle(nums)
    return nums


def _build_grid3() -> List[List[int]]:
    nums = _grid3_numbers()
    return _build_grid(3, 3, [str(n) for n in nums])  # store as strings for uniform join/print


def _parse_profile(profile_json: str) -> Dict:
    prof = json.loads(profile_json)
    if 'grid1' not in prof or 'grid2' not in prof or 'grid3' not in prof:
        raise ValueError('Invalid profile JSON')
    return prof


def _allowed_letters_from_profile(profile_json: str) -> List[str]:
    prof = _parse_profile(profile_json)
    allowed = [ch for row in prof['grid1'] for ch in row if ch != '#']
    return allowed


def _clean_plaintext(s: str) -> str:
    return ''.join(ch for ch in s.upper() if 'A' <= ch <= 'Z')


# ---------------------------
# Pairing and triple logic
# ---------------------------
def _pairs_in_chunk(chunk: List[str], pair_mode: str) -> List[Tuple[str, str]]:
    g = len(chunk)
    pairs = []
    if pair_mode == 'adjacent':
        for j in range(0, g, 2):
            pairs.append((chunk[j], chunk[j + 1]))
    elif pair_mode == 'mirror':
        for j in range(g // 2):
            pairs.append((chunk[j], chunk[g - 1 - j]))
    elif pair_mode == 'half_cross':
        half = g // 2
        for j in range(half):
            pairs.append((chunk[j], chunk[j + half]))
    else:
        raise ValueError('Unknown pair_mode')
    return pairs


def _build_digit_triple(l1_row: int, l1_col: int, l2_row: int, l2_col: int, grid3: List[List[str]], triple_mode: str) -> Tuple[int, int, int]:
    # third-grid number uses row from grid1 and col from grid2
    n3 = int(grid3[l1_row][l2_col])
    if triple_mode == 'LC_N3_LR':
        return (l1_col, n3, l2_row)
    elif triple_mode == 'LR_N3_LC':
        # Non-invertible; kept for backward text support, not used in generation
        return (l1_row, n3, l1_col)
    elif triple_mode == 'LC_LR_N3':
        return (l1_col, l2_row, n3)
    else:
        raise ValueError('Unknown triple_mode')


def _decode_triple(x: int, y: int, z: int, triple_mode: str) -> Dict[str, int]:
    if triple_mode == 'LC_N3_LR':
        return {'l1_col': x, 'n3': y, 'l2_row': z}
    elif triple_mode == 'LR_N3_LC':
        # Non-invertible; decode returns only l1_row and l1_col plus n3
        return {'l1_row': x, 'n3': y, 'l1_col': z}
    elif triple_mode == 'LC_LR_N3':
        return {'l1_col': x, 'l2_row': y, 'n3': z}
    else:
        raise ValueError('Unknown triple_mode')


# ---------------------------
# Masking, permutation, checksum helpers
# ---------------------------
def _inv_mod_10(a: int) -> int:
    # a must be in {1,3,7,9}
    inv = {1: 1, 3: 7, 7: 3, 9: 9}
    if a not in inv:
        raise ValueError('a must be coprime with 10')
    return inv[a]


def _apply_mask_to_triple(tri: Tuple[int, int, int], mask: List[Tuple[int, int]]) -> Tuple[int, int, int]:
    x, y, z = tri
    a1, b1 = mask[0]
    a2, b2 = mask[1]
    a3, b3 = mask[2]
    x2 = (a1 * x + b1) % 10
    y2 = (a2 * y + b2) % 10
    z2 = (a3 * z + b3) % 10
    return (x2, y2, z2)


def _remove_mask_from_triple(tri: Tuple[int, int, int], mask: List[Tuple[int, int]]) -> Tuple[int, int, int]:
    x, y, z = tri
    a1, b1 = mask[0]
    a2, b2 = mask[1]
    a3, b3 = mask[2]
    inv1 = _inv_mod_10(a1)
    inv2 = _inv_mod_10(a2)
    inv3 = _inv_mod_10(a3)
    x2 = (inv1 * ((x - b1) % 10)) % 10
    y2 = (inv2 * ((y - b2) % 10)) % 10
    z2 = (inv3 * ((z - b3) % 10)) % 10
    return (x2, y2, z2)


def _permute_triples(triples: List[Tuple[int, int, int]], mode: str) -> List[Tuple[int, int, int]]:
    if mode == 'identity':
        return list(triples)
    elif mode == 'reverse':
        return list(reversed(triples))
    elif mode == 'swap_adjacent':
        out = list(triples)
        for i in range(0, len(out) - 1, 2):
            out[i], out[i + 1] = out[i + 1], out[i]
        return out
    else:
        raise ValueError('Unknown perm_mode')


def _inverse_permute_triples(triples: List[Tuple[int, int, int]], mode: str) -> List[Tuple[int, int, int]]:
    # All defined modes are self-inverse
    return _permute_triples(triples, mode)


def _compute_checks(digits: List[int]) -> Tuple[int, int]:
    c1 = sum(digits) % 10
    c2 = sum((i + 1) * d for i, d in enumerate(digits)) % 10
    return c1, c2


# ---------------------------
# Profile generation with uniqueness validation
# ---------------------------
def make_rule_profile_json() -> str:
    """
    Build a randomized rule profile as a JSON string and validate invertibility:
      - grid1: 3x9 letters, randomized
      - grid2: 9x3 letters, randomized
      - grid3: 3x3 digits 1..9 randomized
      - pair_mode: one of ['adjacent', 'mirror', 'half_cross']
      - triple_mode: one of ['LC_N3_LR', 'LC_LR_N3']  # Only invertible modes
      - digit_mask: list of three (a, b) for per-position affine map mod 10, a in {1,3,7,9}
      - perm_mode: one of ['identity', 'reverse', 'swap_adjacent']
      - checksum: 'two' indicates two trailing check digits
    Invertibility is validated by random round-trip checks and injectivity on a sample set.
    """
    retries = 12
    profile = None
    for _ in range(retries):
        letters1 = _shuffle_letters_with_hash()
        letters2 = _shuffle_letters_with_hash()
        grid1 = _build_grid(3, 9, letters1)
        grid2 = _build_grid(9, 3, letters2)
        grid3 = _build_grid3()

        pair_mode = random.choice(['adjacent', 'mirror', 'half_cross'])
        # Exclude non-invertible 'LR_N3_LC'
        triple_mode = random.choice(['LC_N3_LR', 'LC_LR_N3'])

        def rand_a():
            return random.choice([1, 3, 7, 9])

        digit_mask = [(rand_a(), random.randint(0, 9)) for _ in range(3)]
        perm_mode = random.choice(['identity', 'reverse', 'swap_adjacent'])
        checksum = 'two'

        profile = {
            'grid1': grid1,
            'grid2': grid2,
            'grid3': grid3,
            'pair_mode': pair_mode,
            'triple_mode': triple_mode,
            'digit_mask': digit_mask,
            'perm_mode': perm_mode,
            'checksum': checksum,
            'version': 2,
        }
        prof_json = json.dumps(profile)

        if _validate_profile(prof_json):
            return prof_json
    if profile is None:
        raise RuntimeError('Profile generation failed')
    return json.dumps(profile)


def _validate_profile(profile_json: str) -> bool:
    """
    Validate invertibility and sample injectivity quickly.
    Test multiple even group sizes and random plaintexts.
    """
    sizes = [4, 6, 8, 10]
    allowed = _allowed_letters_from_profile(profile_json)
    if len(allowed) < 4:
        return False

    for g in sizes:
        pts = set()
        for _ in range(20):
            L = random.randint(g, max(g + 3, g * 2))
            s = ''.join(random.choice(allowed) for _ in range(L))
            pts.add(s)
        pts = list(pts)
        ct_seen = {}
        for pt in pts:
            ct = encrypt_with_profile_v2(pt, g, profile_json)
            dec = decrypt_with_profile_v2(ct, g, profile_json)
            if dec != _clean_plaintext(pt):
                return False
            if ct in ct_seen and ct_seen[ct] != pt:
                return False
            ct_seen[ct] = pt
    return True


# ---------------------------
# Encryption and decryption (legacy)
# ---------------------------
def encrypt_with_profile(plaintext: str, group_size: int, profile_json: str) -> str:
    if group_size < 2 or group_size % 2 != 0:
        raise ValueError('group_size must be an even integer >= 2')

    prof = _parse_profile(profile_json)
    grid1 = prof['grid1']
    grid2 = prof['grid2']
    grid3 = prof['grid3']
    pair_mode = prof['pair_mode']
    triple_mode = prof['triple_mode']

    pos1 = _build_pos_map(grid1)
    pos2 = _build_pos_map(grid2)

    p = _clean_plaintext(plaintext)
    res_digits: List[str] = []
    i = 0
    while i < len(p):
        chunk = list(p[i:i + group_size])
        if len(chunk) < group_size:
            chunk += ['#'] * (group_size - len(chunk))
        pairs = _pairs_in_chunk(chunk, pair_mode)
        for L1, L2 in pairs:
            if L1 not in pos1 or L2 not in pos2:
                raise ValueError('Character not found in grids')
            l1_row, l1_col = pos1[L1]
            l2_row, l2_col = pos2[L2]
            x, y, z = _build_digit_triple(l1_row, l1_col, l2_row, l2_col, grid3, triple_mode)
            res_digits.append(str(x))
            res_digits.append(str(y))
            res_digits.append(str(z))
        i += group_size
    return ''.join(res_digits)


def decrypt_with_profile(ciphertext: str, profile_json: str) -> str:
    prof = _parse_profile(profile_json)
    grid1 = prof['grid1']
    grid2 = prof['grid2']
    grid3 = prof['grid3']
    triple_mode = prof['triple_mode']

    ct = ''.join(ch for ch in ciphertext if ch.isdigit())
    if len(ct) % 3 != 0:
        raise ValueError('Ciphertext length must be a multiple of 3')

    out_chars: List[str] = []
    for i in range(0, len(ct), 3):
        x = int(ct[i])
        y = int(ct[i + 1])
        z = int(ct[i + 2])
        decoded = _decode_triple(x, y, z, triple_mode)

        l1_row = decoded.get('l1_row', None)
        l1_col = decoded.get('l1_col', None)
        l2_row = decoded.get('l2_row', None)
        n3 = decoded['n3']
        if not (1 <= n3 <= 9):
            raise ValueError('Middle digit n3 must be in 1..9')

        l2_col = None
        if l1_row is None:
            found = False
            for r in range(3):
                for c in range(3):
                    if int(grid3[r][c]) == n3:
                        l1_row = r
                        l2_col = c
                        found = True
                        break
                if found:
                    break
            if not found:
                raise ValueError('n3 not found in grid3')
        else:
            for c in range(3):
                if int(grid3[l1_row][c]) == n3:
                    l2_col = c
                    break
            if l2_col is None:
                raise ValueError('n3 not found in the expected grid3 row')

        if l1_col is None or l2_row is None:
            raise ValueError('Missing coordinates in decoded triple')
        if not (0 <= l1_row < 3 and 0 <= l1_col < 9):
            raise ValueError('Grid1 index out of range')
        if not (0 <= l2_row < 9 and 0 <= l2_col < 3):
            raise ValueError('Grid2 index out of range')

        p1 = grid1[l1_row][l1_col]
        p2 = grid2[l2_row][l2_col]
        out_chars.append(p1)
        out_chars.append(p2)

    return ''.join(out_chars).rstrip('#')


# ---------------------------
# Encryption and decryption (v2 with mask, permutation, checksum)
# ---------------------------
def encrypt_with_profile_v2(plaintext: str, group_size: int, profile_json: str) -> str:
    """
    New pipeline:
      base triples -> per-position mask -> per-block permutation -> entire-text checksums appended
    """
    if group_size < 2 or group_size % 2 != 0:
        raise ValueError('group_size must be an even integer >= 2')

    prof = _parse_profile(profile_json)
    grid1 = prof['grid1']
    grid2 = prof['grid2']
    grid3 = prof['grid3']
    pair_mode = prof['pair_mode']
    triple_mode = prof['triple_mode']
    digit_mask = prof.get('digit_mask', [(1, 0), (1, 0), (1, 0)])
    perm_mode = prof.get('perm_mode', 'identity')
    checksum = prof.get('checksum', 'none')

    pos1 = _build_pos_map(grid1)
    pos2 = _build_pos_map(grid2)

    p = _clean_plaintext(plaintext)
    triples_all: List[Tuple[int, int, int]] = []

    i = 0
    while i < len(p):
        chunk = list(p[i:i + group_size])
        if len(chunk) < group_size:
            chunk += ['#'] * (group_size - len(chunk))
        pairs = _pairs_in_chunk(chunk, pair_mode)
        block_triples = []
        for L1, L2 in pairs:
            if L1 not in pos1 or L2 not in pos2:
                raise ValueError('Character not found in grids')
            l1_row, l1_col = pos1[L1]
            l2_row, l2_col = pos2[L2]
            tri = _build_digit_triple(l1_row, l1_col, l2_row, l2_col, grid3, triple_mode)
            tri = _apply_mask_to_triple(tri, digit_mask)
            block_triples.append(tri)
        block_triples = _permute_triples(block_triples, perm_mode)
        triples_all.extend(block_triples)
        i += group_size

    digits = []
    for x, y, z in triples_all:
        digits.extend([x, y, z])

    if checksum == 'two':
        c1, c2 = _compute_checks(digits)
        digits.extend([c1, c2])

    return ''.join(str(d) for d in digits)


def decrypt_with_profile_v2(ciphertext: str, group_size: int, profile_json: str) -> str:
    """
    Inverse pipeline:
      remove trailing checks -> split triples -> per-block inverse permutation -> unmask -> decode -> strip '#'
    """
    if group_size < 2 or group_size % 2 != 0:
        raise ValueError('group_size must be an even integer >= 2')

    prof = _parse_profile(profile_json)
    grid1 = prof['grid1']
    grid2 = prof['grid2']
    grid3 = prof['grid3']
    triple_mode = prof['triple_mode']
    digit_mask = prof.get('digit_mask', [(1, 0), (1, 0), (1, 0)])
    perm_mode = prof.get('perm_mode', 'identity')
    checksum = prof.get('checksum', 'none')

    ds = [int(ch) for ch in ciphertext if ch.isdigit()]
    if checksum == 'two':
        if len(ds) < 2:
            raise ValueError('Ciphertext too short for checksum')
        ds = ds[:-2]  # ignore trailing checksum digits

    if len(ds) % 3 != 0:
        raise ValueError('Ciphertext core length must be a multiple of 3')

    triples = []
    for i in range(0, len(ds), 3):
        triples.append((ds[i], ds[i + 1], ds[i + 2]))

    pairs_per_block = group_size // 2
    out_chars: List[str] = []
    # Process per block to invert permutation
    for bi in range(0, len(triples), pairs_per_block):
        block = triples[bi:bi + pairs_per_block]
        block = _inverse_permute_triples(block, perm_mode)
        # Unmask and decode each triple
        for xt, yt, zt in block:
            x0, y0, z0 = _remove_mask_from_triple((xt, yt, zt), digit_mask)
            decoded = _decode_triple(x0, y0, z0, triple_mode)

            l1_row = decoded.get('l1_row', None)
            l1_col = decoded.get('l1_col', None)
            l2_row = decoded.get('l2_row', None)
            n3 = decoded['n3']
            if not (1 <= n3 <= 9):
                raise ValueError('Middle digit n3 must be in 1..9')

            # find l2_col by scanning grid3 row derived from l1_row and n3
            l2_col = None
            if l1_row is None:
                found = False
                for r in range(3):
                    for c in range(3):
                        if int(grid3[r][c]) == n3:
                            l1_row = r
                            l2_col = c
                            found = True
                            break
                    if found:
                        break
                if not found:
                    raise ValueError('n3 not found in grid3')
            else:
                for c in range(3):
                    if int(grid3[l1_row][c]) == n3:
                        l2_col = c
                        break
                if l2_col is None:
                    raise ValueError('n3 not found in the expected grid3 row')

            if l1_col is None or l2_row is None:
                # If triple_mode were 'LR_N3_LC', l2_row would be missing; generation excludes this mode.
                raise ValueError('Missing coordinates in decoded triple')
            if not (0 <= l1_row < 3 and 0 <= l1_col < 9):
                raise ValueError('Grid1 index out of range')
            if not (0 <= l2_row < 9 and 0 <= l2_col < 3):
                raise ValueError('Grid2 index out of range')

            p1 = grid1[l1_row][l1_col]
            p2 = grid2[l2_row][l2_col]
            out_chars.append(p1)
            out_chars.append(p2)

    return ''.join(out_chars).rstrip('#')


# ---------------------------
# Public text helpers
# ---------------------------
def gen_plaintext_with_profile(length: int, profile_json: str) -> str:
    if length <= 0:
        raise ValueError('length must be positive')
    letters = _allowed_letters_from_profile(profile_json)
    return ''.join(random.choice(letters) for _ in range(length))


def grid_text_from_profile(profile_json: str, which: str) -> str:
    prof = _parse_profile(profile_json)
    if which not in ('grid1', 'grid2', 'grid3'):
        raise ValueError('which must be one of grid1, grid2, grid3')
    grid = prof[which]
    rows = []
    for row in grid:
        rows.append(' '.join(str(x) for x in row))
    return '; '.join(rows)


def pair_rule_text(profile_json: str) -> str:
    prof = _parse_profile(profile_json)
    pm = prof['pair_mode']
    if pm == 'adjacent':
        return '每组内按相邻顺序两两配对'
    elif pm == 'mirror':
        return '每组内按首尾镜像两两配对'
    elif pm == 'half_cross':
        return '每组前半与后半一一配对'
    else:
        return '配对规则未知'


def triple_rule_text(profile_json: str) -> str:
    prof = _parse_profile(profile_json)
    tm = prof['triple_mode']
    if tm == 'LC_N3_LR':
        return '第一位为第一网格列号 第二位为第三网格数字 第三位为第二网格行号'
    elif tm == 'LR_N3_LC':
        return '第一位为第一网格行号 第二位为第三网格数字 第三位为第一网格列号'
    elif tm == 'LC_LR_N3':
        return '第一位为第一网格列号 第二位为第二网格行号 第三位为第三网格数字'
    else:
        return '数字编码次序未知'


def mask_rule_text(profile_json: str) -> str:
    prof = _parse_profile(profile_json)
    mask = prof.get('digit_mask', [(1, 0), (1, 0), (1, 0)])
    a1, b1 = mask[0]
    a2, b2 = mask[1]
    a3, b3 = mask[2]
    return f'每个三位数字依次应用同余映射 d -> (a d + b) mod 10 掩码后每位均为0到9 第一位 a={a1} b={b1} 第二位 a={a2} b={b2} 第三位 a={a3} b={b3}'


def perm_rule_text(profile_json: str) -> str:
    prof = _parse_profile(profile_json)
    mode = prof.get('perm_mode', 'identity')
    if mode == 'identity':
        return '本题采用重排模式 identity 即分组内三元数字不改变顺序'
    elif mode == 'reverse':
        return '本题采用重排模式 reverse 即分组内三元数字整体逆序'
    elif mode == 'swap_adjacent':
        return '本题采用重排模式 swap_adjacent 即分组内相邻三元数字成对交换'
    else:
        return '重排模式未知'


def checksum_rule_text(profile_json: str) -> str:
    prof = _parse_profile(profile_json)
    if prof.get('checksum', 'none') == 'two':
        return '整段密文尾部附加两位校验码 第一位为所有数字之和模10 第二位为按位从1开始的加权和模10 解密时忽略末尾两位校验码'
    return '本题不附加校验码'


def indexing_rule_text(profile_json: str) -> str:
    return '行号与列号均采用0起始计数 第一网格行号为0到2 列号为0到8 第二网格行号为0到8 列号为0到2 第三网格数字为1到9 掩码仅作用于数字本身 解密通过去掩码自动恢复行列与第三网格数字'


def allowed_letters_text(profile_json: str) -> str:
    """
    Return allowed plaintext letters (A-Z without '#') as a space-separated string for display.
    """
    letters = _allowed_letters_from_profile(profile_json)
    letters_sorted = sorted(set(letters))
    return ' '.join(letters_sorted)


# --- Utility operators for variable generation ---
def pick_even_in_range(lo: int, hi: int) -> int:
    evens = [x for x in range(lo, hi + 1) if x % 2 == 0]
    if not evens:
        raise ValueError('No even numbers in the given range')
    return random.choice(evens)


def pick_length_relative(group_size: int) -> int:
    # Keep puzzles hand-solvable: length within [group_size, 2 * group_size]
    lo = group_size
    hi = group_size * 2
    return random.randint(lo, hi)


# --- Format validators for answer assertions and helpers ---
def ensure_digits_string(s: str) -> bool:
    return isinstance(s, str) and len(s) > 0 and all(ch.isdigit() for ch in s)


def ensure_upper_letters(s: str) -> bool:
    return isinstance(s, str) and len(s) > 0 and all('A' <= ch <= 'Z' for ch in s)


def wrap_double_brackets(s: str) -> str:
    return f'[[{s}]]'


def get_bracket_payload(s: str) -> str:
    if isinstance(s, str) and s.startswith('[[') and s.endswith(']]'):
        return s[2:-2]
    return ''


def is_bracketed_digits(s: str) -> bool:
    return isinstance(s, str) and re.fullmatch(r'\[\[[0-9]+\]\]', s) is not None


def is_bracketed_upper(s: str) -> bool:
    return isinstance(s, str) and re.fullmatch(r'\[\[[A-Z]+\]\]', s) is not None


# --- Legacy helpers kept for compatibility (unused by YAML but safe to keep) ---
def encrypt_cipher(plaintext: str, group_size: int = 6) -> str:
    grid1 = [
        ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O'],
        ['P', 'A', 'S', 'D', 'F', 'G', 'H', 'J', 'K'],
        ['L', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', '#'],
    ]
    grid2 = [
        ['Q', 'W', 'E'],
        ['R', 'T', 'Y'],
        ['U', 'I', 'O'],
        ['P', 'A', 'S'],
        ['D', 'F', 'G'],
        ['H', 'J', 'K'],
        ['L', 'Z', 'X'],
        ['C', 'V', 'B'],
        ['N', 'M', '#'],
    ]
    grid3 = [
        ['1', '2', '3'],
        ['4', '5', '6'],
        ['7', '8', '9'],
    ]
    profile = json.dumps({
        'grid1': grid1,
        'grid2': grid2,
        'grid3': grid3,
        'pair_mode': 'adjacent',
        'triple_mode': 'LC_N3_LR',
        'digit_mask': [(1, 0), (1, 0), (1, 0)],
        'perm_mode': 'identity',
        'checksum': 'none',
        'version': 2,
    })
    return encrypt_with_profile_v2(plaintext, group_size, profile)


def decrypt_cipher(ciphertext: str) -> str:
    grid1 = [
        ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O'],
        ['P', 'A', 'S', 'D', 'F', 'G', 'H', 'J', 'K'],
        ['L', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', '#'],
    ]
    grid2 = [
        ['Q', 'W', 'E'],
        ['R', 'T', 'Y'],
        ['U', 'I', 'O'],
        ['P', 'A', 'S'],
        ['D', 'F', 'G'],
        ['H', 'J', 'K'],
        ['L', 'Z', 'X'],
        ['C', 'V', 'B'],
        ['N', 'M', '#'],
    ]
    grid3 = [
        ['1', '2', '3'],
        ['4', '5', '6'],
        ['7', '8', '9'],
    ]
    profile = json.dumps({
        'grid1': grid1,
        'grid2': grid2,
        'grid3': grid3,
        'pair_mode': 'adjacent',
        'triple_mode': 'LC_N3_LR',
        'digit_mask': [(1, 0), (1, 0), (1, 0)],
        'perm_mode': 'identity',
        'checksum': 'none',
        'version': 2,
    })
    return decrypt_with_profile_v2(ciphertext, 6, profile)


def gen_ciphertext_from_plaintext(plaintext: str, group_size: int) -> str:
    return encrypt_cipher(plaintext, group_size)


def grid1_text() -> str:
    grid1 = [
        ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O'],
        ['P', 'A', 'S', 'D', 'F', 'G', 'H', 'J', 'K'],
        ['L', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', '#'],
    ]
    rows = [' '.join(row) for row in grid1]
    return '; '.join(rows)


def grid2_text() -> str:
    grid2 = [
        ['Q', 'W', 'E'],
        ['R', 'T', 'Y'],
        ['U', 'I', 'O'],
        ['P', 'A', 'S'],
        ['D', 'F', 'G'],
        ['H', 'J', 'K'],
        ['L', 'Z', 'X'],
        ['C', 'V', 'B'],
        ['N', 'M', '#'],
    ]
    rows = [' '.join(row) for row in grid2]
    return '; '.join(rows)


def grid3_text() -> str:
    grid3 = [
        ['1', '2', '3'],
        ['4', '5', '6'],
        ['7', '8', '9'],
    ]
    rows = [' '.join(row) for row in grid3]
    return '; '.join(rows)