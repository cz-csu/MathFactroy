# cipher_21_6.py

import random
from typing import List

# ---------------------------
# Bit utilities (generic bit_len)
# ---------------------------

def _bits_from_int(x: int, bit_len: int) -> List[int]:
    """
    Convert lower 'bit_len' bits of x into a list of bits (MSB first).
    """
    if bit_len <= 0:
        raise ValueError('bit_len must be positive.')
    res = []
    for i in range(bit_len):
        shift = (bit_len - 1 - i)
        res.append((x >> shift) & 1)
    return res

def _int_from_bits(bits: List[int]) -> int:
    """
    Convert a list of bits (MSB first) to an integer.
    """
    val = 0
    for b in bits:
        val = (val << 1) | (b & 1)
    return val

def _xor_bits(bits: List[int], key_bits: List[int]) -> List[int]:
    """
    XOR two equal-length bit lists element-wise.
    """
    if len(bits) != len(key_bits):
        raise ValueError('bits and key_bits length mismatch.')
    return [(bits[i] ^ key_bits[i]) for i in range(len(bits))]

def _permute_bits(bits: List[int], perm: List[int]) -> List[int]:
    """
    Permute bits according to perm mapping:
    new_bits[j] = bits[perm[j]]
    """
    if len(bits) != len(perm):
        raise ValueError('bits and perm length mismatch.')
    if sorted(perm) != list(range(len(perm))):
        raise ValueError('perm must be a permutation of valid indices.')
    return [bits[perm[j]] for j in range(len(perm))]

def _rotate_left_bits(bits: List[int], shift: int) -> List[int]:
    """
    Circular left rotation by 'shift' on bit list (MSB-first).
    """
    n = len(bits)
    if n == 0:
        return bits
    s = shift % n
    if s == 0:
        return bits[:]
    return bits[s:] + bits[:s]

def _swap_nibbles(bits: List[int]) -> List[int]:
    """
    Swap high nibble [0..3] with low nibble [4..7] for 8-bit MSB-first list.
    """
    if len(bits) != 8:
        raise ValueError('nibble swap defined for 8-bit only.')
    return bits[4:8] + bits[0:4]

def _popcount_str(s: str) -> int:
    """
    Count number of '1' in a bitstring.
    """
    return sum(1 for ch in s if ch == '1')

# ---------------------------
# Round operations (baseline)
# ---------------------------

def do_round(text: str, key_bits_str: str, perm: List[int], bit_len: int = 8) -> str:
    """
    Baseline single round: XOR -> permute -> rebuild.
    """
    if not isinstance(text, str):
        raise ValueError('text must be a string.')
    if len(key_bits_str) != bit_len or any(ch not in ('0', '1') for ch in key_bits_str):
        raise ValueError('key_bits_str must be a string of 0/1 with length equal to bit_len.')
    if len(perm) != bit_len or sorted(perm) != list(range(bit_len)):
        raise ValueError('perm must be a permutation of [0..bit_len-1].')

    key_bits = [int(b) for b in key_bits_str]
    out_chars = []
    mask = (1 << bit_len) - 1
    for c in text:
        byte_val = ord(c) & mask
        bits = _bits_from_int(byte_val, bit_len)
        xored = _xor_bits(bits, key_bits)
        permuted = _permute_bits(xored, perm)
        new_val = _int_from_bits(permuted) & mask
        out_chars.append(chr(new_val))
    return ''.join(out_chars)

def encrypt_rounds(plaintext: str, keys: List[str], perms: List[List[int]], bit_len: int = 8) -> str:
    """
    Apply baseline serial rounds.
    """
    if not isinstance(plaintext, str):
        raise ValueError('plaintext must be a string.')
    if len(keys) != len(perms):
        raise ValueError('keys and perms length mismatch.')
    text = plaintext
    for i in range(len(keys)):
        text = do_round(text, keys[i], perms[i], bit_len)
    return text

def encrypt_rounds_hex(plaintext: str, keys: List[str], perms: List[List[int]], bit_len: int = 8) -> str:
    """
    Baseline rounds; return uppercase hex string.
    """
    if bit_len != 8:
        raise ValueError('Only bit_len=8 is supported for hex output.')
    ct = encrypt_rounds(plaintext, keys, perms, bit_len=bit_len)
    return ''.join(f'{ord(ch):02X}' for ch in ct)

# ---------------------------
# Extended round: mixed pipeline (6 steps)
# ---------------------------

def do_round_mixed(text: str, key_bits_str: str, perm: List[int], round_idx: int, bit_len: int = 8) -> str:
    """
    One mixed round on the given text (1-based odd/even for swaps):
      1) Bits from char (MSB-first)
      2) XOR with key bits
      3) Permute by perm (new_bits[j] = bits[perm[j]])
      4) Rotate left r = popcount(key) % 3 + 1
      5) XOR with mix mask = permuted(key_bits) by perm
      6) If round_idx is odd in 1-based indexing, swap nibbles (high4 <-> low4)
    """
    if not isinstance(text, str):
        raise ValueError('text must be a string.')
    if len(key_bits_str) != bit_len or any(ch not in ('0', '1') for ch in key_bits_str):
        raise ValueError('key_bits_str must be a string of 0/1 with length equal to bit_len.')
    if len(perm) != bit_len or sorted(perm) != list(range(bit_len)):
        raise ValueError('perm must be a permutation of [0..bit_len-1].')

    key_bits = [int(b) for b in key_bits_str]
    rshift = (_popcount_str(key_bits_str) % 3) + 1
    mix_mask = _permute_bits(key_bits, perm)

    out_chars = []
    mask = (1 << bit_len) - 1
    for c in text:
        byte_val = ord(c) & mask
        bits = _bits_from_int(byte_val, bit_len)                           # step 1
        xored1 = _xor_bits(bits, key_bits)                                 # step 2
        permuted = _permute_bits(xored1, perm)                             # step 3
        rotated = _rotate_left_bits(permuted, rshift)                      # step 4
        xored2 = _xor_bits(rotated, mix_mask)                              # step 5
        final_bits = _swap_nibbles(xored2) if ((round_idx + 1) % 2 == 1) else xored2  # step 6 (odd rounds 1-based)
        new_val = _int_from_bits(final_bits) & mask
        out_chars.append(chr(new_val))
    return ''.join(out_chars)

def encrypt_rounds_mixed(plaintext: str, keys: List[str], perms: List[List[int]], bit_len: int = 8) -> str:
    """
    Apply mixed rounds serially with the 6-step pipeline.
    """
    if not isinstance(plaintext, str):
        raise ValueError('plaintext must be a string.')
    if len(keys) != len(perms):
        raise ValueError('keys and perms length mismatch.')
    text = plaintext
    for i in range(len(keys)):
        text = do_round_mixed(text, keys[i], perms[i], round_idx=i, bit_len=bit_len)
    return text

def encrypt_rounds_mixed_hex(plaintext: str, keys: List[str], perms: List[List[int]], bit_len: int = 8) -> str:
    """
    Mixed rounds; return uppercase hex string of per-character codes (two hex chars per byte).
    """
    if bit_len != 8:
        raise ValueError('Only bit_len=8 is supported for hex output.')
    ct = encrypt_rounds_mixed(plaintext, keys, perms, bit_len=bit_len)
    return ''.join(f'{ord(ch):02X}' for ch in ct)

# ---------------------------
# Random generators
# ---------------------------

def gen_bitstr(n: int) -> str:
    """
    Generate a random bit-string of length n consisting of '0'/'1'.
    Ensure it is not all zeros or all ones to avoid degenerate behavior.
    """
    if n <= 0:
        raise ValueError('n must be positive.')
    while True:
        s = ''.join(random.choice('01') for _ in range(n))
        if not (all(ch == '0' for ch in s) or all(ch == '1' for ch in s)):
            return s

def gen_perm(n: int) -> List[int]:
    """
    Generate a random permutation of range(n).
    Avoid identity permutation with high probability for better variability.
    """
    if n <= 0:
        raise ValueError('n must be positive.')
    while True:
        p = random.sample(range(n), n)
        # discourage identity permutation
        if any(p[i] != i for i in range(n)):
            return p

def gen_plaintext_ascii(length: int) -> str:
    """
    Generate a random plaintext of given length from a safe ASCII set:
      Uppercase letters, lowercase letters, and digits.
    """
    if length <= 0:
        raise ValueError('length must be positive.')
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
    return ''.join(random.choice(alphabet) for _ in range(length))

def gen_round_keys(round_num: int, bit_len: int) -> List[str]:
    """
    Generate a list of bitstring keys, one per round.
    """
    if round_num <= 0:
        raise ValueError('round_num must be positive.')
    return [gen_bitstr(bit_len) for _ in range(round_num)]

def gen_round_perms(round_num: int, bit_len: int) -> List[List[int]]:
    """
    Generate a list of permutations, one per round.
    """
    if round_num <= 0:
        raise ValueError('round_num must be positive.')
    perms = []
    seen = set()
    for _ in range(round_num):
        while True:
            p = gen_perm(bit_len)
            tup = tuple(p)
            if tup not in seen:
                seen.add(tup)
                perms.append(p)
                break
    return perms

def gen_example_hex(text_len: int) -> str:
    """
    Generate a simple example hex string of the right length without revealing the actual answer.
    Uses pattern 'AA' repeated text_len times.
    """
    if text_len <= 0:
        raise ValueError('text_len must be positive.')
    return 'AA' * text_len

def gen_example_tag() -> str:
    """
    Generate a fixed example tag (two hex chars) without revealing the actual answer.
    """
    return 'AA'

# ---------------------------
# Round description (no quotes)
# ---------------------------

def gen_rounds_desc(keys: List[str], perms: List[List[int]]) -> str:
    """
    Render a human-readable description of all rounds without quotes.
    Example:
      第一轮使用密钥比特 01010101 与置换表 [2, 0, 1, 3, 7, 5, 6, 4]，旋转位移为 2，奇数轮执行半字节交换
    """
    if len(keys) != len(perms):
        raise ValueError('keys and perms length mismatch.')
    parts = []
    cn_nums = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十']
    for i, (k, p) in enumerate(zip(keys, perms)):
        idx = cn_nums[i] if i < len(cn_nums) else f'{i+1}'
        r = (_popcount_str(k) % 3) + 1
        odd_round = ((i + 1) % 2 == 1)
        odd_text = '奇数轮执行半字节交换' if odd_round else '偶数轮不执行半字节交换'
        parts.append(f'第{idx}轮使用密钥比特 {k} 与置换表 {p}，旋转位移为 {r}，{odd_text}')
    return '；'.join(parts)

# ---------------------------
# Tag computation and uniqueness verification
# ---------------------------

def compute_tag(plaintext: str, keys: List[str], perms: List[List[int]], bit_len: int = 8) -> str:
    """
    Tag formula (explicit in problem text):
      t = (sum(ord(ch) for ch in ciphertext) + XOR_{over plaintext bytes}) % 256
      Return as two-digit uppercase hex string.
    """
    if bit_len != 8:
        raise ValueError('Only bit_len=8 is supported for tag computation.')
    ct = encrypt_rounds_mixed(plaintext, keys, perms, bit_len=bit_len)
    s = sum(ord(ch) for ch in ct)
    x = 0
    for ch in plaintext:
        x ^= ord(ch)
    t = (s + x) % 256
    return f'{t:02X}'

def verify_unique_answer(plaintext: str, keys: List[str], perms: List[List[int]], bit_len: int = 8) -> bool:
    """
    Verify constraints and exclude degenerate cases:
      - bit_len == 8
      - len(keys) == len(perms) > 0
      - each key is a valid 0/1 string of length bit_len and not all 0 or all 1
      - each perm is a valid permutation, none is identity, and all perms are distinct
      - ciphertext != plaintext (basic non-triviality)
    """
    try:
        if bit_len != 8:
            return False
        if not isinstance(plaintext, str) or len(plaintext) == 0:
            return False
        if len(keys) == 0 or len(keys) != len(perms):
            return False
        # key checks
        for k in keys:
            if len(k) != bit_len:
                return False
            if any(ch not in ('0', '1') for ch in k):
                return False
            if all(ch == '0' for ch in k) or all(ch == '1' for ch in k):
                return False
        # perm checks
        seen = set()
        for p in perms:
            if len(p) != bit_len or sorted(p) != list(range(bit_len)):
                return False
            if all(p[i] == i for i in range(bit_len)):
                return False
            tp = tuple(p)
            if tp in seen:
                return False
            seen.add(tp)
        # ciphertext not equal to plaintext
        ct = encrypt_rounds_mixed(plaintext, keys, perms, bit_len=bit_len)
        if ct == plaintext:
            return False
        return True
    except Exception:
        return False

# ---------------------------
# Strict hex format validator for answers
# ---------------------------

def verify_hex_upper_len(s: str, n: int) -> bool:
    """
    Verify that s is an uppercase hex string of exact length n (chars in 0-9A-F).
    """
    if not isinstance(s, str):
        return False
    if len(s) != n:
        return False
    allowed = set('0123456789ABCDEF')
    return all(ch in allowed for ch in s)

# ---------------------------
# Unified answer formatting helpers
# ---------------------------

def format_ct_tag(plaintext: str, keys: List[str], perms: List[List[int]], bit_len: int = 8) -> str:
    """
    Compute ciphertext hex and tag, return unified fixed-format string:
    'C: <cipher_hex>-T: <tag_hex>'
    """
    if bit_len != 8:
        raise ValueError('Only bit_len=8 is supported for unified format.')
    ct_hex = encrypt_rounds_mixed_hex(plaintext, keys, perms, bit_len=bit_len)
    tag_hex = compute_tag(plaintext, keys, perms, bit_len=bit_len)
    return f'C: {ct_hex}-T: {tag_hex}'

def verify_ct_tag_format(s: str, text_len: int) -> bool:
    """
    Verify unified answer format 'C: <cipher_hex>-T: <tag_hex>'.
    cipher_hex length must be text_len*2, tag_hex length must be 2, both uppercase hex.
    """
    if not isinstance(s, str):
        return False
    prefix = 'C: '
    mid = '-T: '
    if not s.startswith(prefix):
        return False
    if mid not in s:
        return False
    body = s[len(prefix):]
    parts = body.split(mid)
    if len(parts) != 2:
        return False
    left, right = parts[0], parts[1]
    return verify_hex_upper_len(left, text_len * 2) and verify_hex_upper_len(right, 2)