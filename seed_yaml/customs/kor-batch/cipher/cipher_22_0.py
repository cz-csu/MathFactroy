# cipher_22_0.py

from typing import List, Tuple, Dict
import random
import string

# -----------------------------
# S-Box families and utilities
# -----------------------------

# Define multiple nibble S-Boxes (hex nibble 0..F -> 0..F)
S_BOXES: Dict[str, Dict[int, int]] = {
    # Family S1
    'S1': {
        0x0: 0xF, 0x1: 0xA, 0x2: 0x7, 0x3: 0x5,
        0x4: 0x9, 0x5: 0x3, 0x6: 0xD, 0x7: 0x0,
        0x8: 0xE, 0x9: 0x8, 0xA: 0x4, 0xB: 0x6,
        0xC: 0x1, 0xD: 0x2, 0xE: 0xB, 0xF: 0xC
    },
    # Family S2
    'S2': {
        0x0: 0x1, 0x1: 0x3, 0x2: 0x5, 0x3: 0x7,
        0x4: 0x9, 0x5: 0xB, 0x6: 0xD, 0x7: 0xF,
        0x8: 0x0, 0x9: 0x2, 0xA: 0x4, 0xB: 0x6,
        0xC: 0x8, 0xD: 0xA, 0xE: 0xC, 0xF: 0xE
    },
    # Family S3
    'S3': {
        0x0: 0x8, 0x1: 0x4, 0x2: 0xC, 0x3: 0x0,
        0x4: 0x2, 0x5: 0xA, 0x6: 0x6, 0x7: 0xE,
        0x8: 0x7, 0x9: 0xF, 0xA: 0x5, 0xB: 0xD,
        0xC: 0x3, 0xD: 0xB, 0xE: 0x9, 0xF: 0x1
    }
}


def _invert_sbox(sbox: Dict[int, int]) -> Dict[int, int]:
    inv = {}
    for k, v in sbox.items():
        inv[v] = k
    return inv


INV_S_BOXES: Dict[str, Dict[int, int]] = {name: _invert_sbox(box) for name, box in S_BOXES.items()}


# -----------------------------
# Rotation helpers
# -----------------------------

def _rotate_left_byte_bits(b: int, k_bits: int) -> int:
    b &= 0xFF
    k = k_bits % 8
    return ((b << k) & 0xFF) | (b >> (8 - k))


def _rotate_right_byte_bits(b: int, k_bits: int) -> int:
    b &= 0xFF
    k = k_bits % 8
    return ((b >> k) | ((b & ((1 << k) - 1)) << (8 - k))) & 0xFF


# -----------------------------
# Keystream schedule
# -----------------------------

def _xor_with_keystream(block: bytes, block_index: int, key_bytes: bytes, schedule_mode: str) -> bytes:
    """
    XOR a block with the key using per-byte schedule:
    - seq: key byte = key_bytes[((block_index * len(block)) + j) % len(key_bytes)]
    - rev: key byte = key_bytes[(len(key_bytes) - 1 - (((block_index * len(block)) + j) % len(key_bytes)))]
    """
    out = bytearray(len(block))
    L = len(key_bytes)
    base = block_index * len(block)
    if L == 0:
        return block
    if schedule_mode == 'rev':
        for j in range(len(block)):
            out[j] = block[j] ^ key_bytes[(L - 1 - ((base + j) % L))]
    else:  # 'seq' default
        for j in range(len(block)):
            out[j] = block[j] ^ key_bytes[((base + j) % L)]
    return bytes(out)


# -----------------------------
# Padding and block splitting
# -----------------------------

def _pad_to_block(b: bytes, block_size: int) -> bytes:
    if block_size <= 0:
        block_size = 8
    rem = len(b) % block_size
    if rem == 0:
        return b
    pad_len = block_size - rem
    return b + (b'\x00' * pad_len)


def _split_blocks(b: bytes, block_size: int) -> List[bytes]:
    assert block_size > 0 and len(b) % block_size == 0
    return [b[i:i + block_size] for i in range(0, len(b), block_size)]


# -----------------------------
# Nibble substitution
# -----------------------------

def _substitute_nibbles(block: bytes, sbox: Dict[int, int]) -> bytes:
    out = bytearray(len(block))
    for i, vb in enumerate(block):
        hi = (vb >> 4) & 0x0F
        lo = vb & 0x0F
        out[i] = ((sbox[hi] & 0x0F) << 4) | (sbox[lo] & 0x0F)
    return bytes(out)


# -----------------------------
# Rotation pattern
# -----------------------------

def choose_rotation_pattern() -> str:
    """Choose rotation pattern: fixed or alternate."""
    return random.choice(['fixed', 'alternate'])


def make_rot_pattern_text(rot_pattern: str) -> str:
    """Chinese description for rotation pattern with exact parity rule."""
    if rot_pattern == 'alternate':
        return '旋转交替模式采用分组索引奇偶切换，首个分组索引为0（偶数），偶数组使用题面给定方向，奇数组使用相反方向'
    return '旋转固定模式采用题面给定方向于所有分组'


def _effective_rot_left(rot_left: bool, rot_pattern: str, block_index: int) -> bool:
    """Compute effective rotation direction for a given block."""
    if rot_pattern == 'alternate':
        return rot_left if (block_index % 2 == 0) else (not rot_left)
    return rot_left


# -----------------------------
# Mask schedule and mix stage
# -----------------------------

def choose_mask_schedule() -> str:
    """Choose round mask schedule."""
    return random.choice(['lfsr', 'xorfold'])


def make_mask_text(mask_schedule: str) -> str:
    """
    Human-readable mask schedule description with exact per-byte formulas.
    """
    if mask_schedule == 'lfsr':
        return '掩码模式为 lfsr：掩码长度等于分组长度；轮索引从1开始计数，分组索引从0开始计数；种子为（所有密钥字节之和加轮索引乘以2654435761加分组索引乘以2131635349）按32位取模；每生成一个字节先令seed等于1664525乘以seed加1013904223按32位取模，掩码第 i 个字节取seed右移((i对4取模)乘以8)后的最低8位，其中 i 从0开始计数'
    else:
        return '掩码模式为 xorfold：掩码长度等于分组长度；轮索引从1开始计数，分组索引从0开始计数；设密钥长度为L，掩码第 j 个字节等于密钥第((j加轮索引加分组索引)对L取模)个字节与密钥第((j乘以3加轮索引加分组索引)对L取模)个字节按位异或，其中 j 从0开始计数'


def _derive_mask_bytes(key_bytes: bytes, block_size: int, round_index: int, block_index: int, mask_schedule: str) -> bytes:
    """
    Derive a per-round, per-block mask of length block_size.
    - lfsr: use fast linear congruential generator seeded by key+indices
    - xorfold: XOR-folding of key bytes with offsets
    """
    if block_size <= 0:
        block_size = 8
    if len(key_bytes) == 0:
        return bytes([0] * block_size)

    if mask_schedule == 'lfsr':
        # Seed from key sum + indices; use LCG for speed
        seed = (sum(key_bytes) + (round_index * 0x9E3779B1) + (block_index * 0x7F4A7C15)) & 0xFFFFFFFF
        out = bytearray(block_size)
        for i in range(block_size):
            seed = (1664525 * seed + 1013904223) & 0xFFFFFFFF
            out[i] = (seed >> ((i % 4) * 8)) & 0xFF
        return bytes(out)
    else:
        L = len(key_bytes)
        out = bytearray(block_size)
        for j in range(block_size):
            a = key_bytes[(j + round_index + block_index) % L]
            b = key_bytes[((j * 3 + round_index + block_index) % L)]
            out[j] = a ^ b
        return bytes(out)


def _nibble_swap(b: int) -> int:
    b &= 0xFF
    return ((b & 0x0F) << 4) | (b >> 4)


def _mix_stage(block: bytes, mask: bytes) -> bytes:
    """Swap nibbles then XOR with mask."""
    return bytes((_nibble_swap(b) ^ m) for b, m in zip(block, mask))


def _mix_inv_stage(block: bytes, mask: bytes) -> bytes:
    """Inverse of mix stage: XOR with mask then swap nibbles."""
    return bytes(_nibble_swap(b ^ m) for b, m in zip(block, mask))


# -----------------------------
# Public operators: text helpers
# -----------------------------

def choose_sbox_id() -> str:
    """Randomly choose an S-Box family id."""
    return random.choice(list(S_BOXES.keys()))


def sbox_to_text(sbox_id: str) -> str:
    """Return a concise textual mapping for the nibble S-Box: '0->F, 1->A, ..., F->C'."""
    sb = S_BOXES.get(sbox_id, S_BOXES['S1'])
    parts = []
    for k in range(16):
        v = sb[k]
        parts.append(f"{format(k, 'X')}->{format(v, 'X')}")
    return ', '.join(parts)


def gen_key(n_len: int) -> str:
    """Generate a random key string of length n_len, consisting of uppercase letters and digits."""
    if n_len <= 0:
        n_len = 16
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(random.choice(alphabet) for _ in range(n_len))


def choose_schedule_mode() -> str:
    """Choose a keystream scheduling mode."""
    return random.choice(['seq', 'rev'])


def make_schedule_text(mode: str) -> str:
    """Make a human-readable schedule description with exact formula."""
    if mode == 'rev':
        return '按字节从密钥末端起反向循环取值并随分组偏移，索引公式为第 j 个字节使用密钥第（密钥长度减一减去（分组索引乘以分组长度加 j 再对密钥长度取模））个字节，其中 j 从0开始计数，分组索引从0开始计数'
    return '按字节从密钥起始端顺序循环取值并随分组偏移，索引公式为第 j 个字节使用密钥第（分组索引乘以分组长度加 j 再对密钥长度取模）个字节，其中 j 从0开始计数，分组索引从0开始计数'


def make_rot_dir_text(rot_left: bool) -> str:
    """Human-readable rotation direction text."""
    return '左' if rot_left else '右'


def build_alphabet_desc(use_space: bool, use_digits: bool) -> str:
    """Describe the allowed alphabet succinctly."""
    base = '大写字母'
    if use_digits and use_space:
        return base + '、数字与空格'
    if use_digits and not use_space:
        return base + '与数字'
    if use_space and not use_digits:
        return base + '与空格'
    return base


def gen_plaintext(n_len: int, use_space: bool, use_digits: bool) -> str:
    """Generate random plaintext with configured alphabet."""
    if n_len <= 0:
        n_len = 8
    alphabet = string.ascii_uppercase
    if use_digits:
        alphabet += string.digits
    out_chars = []
    for _ in range(n_len):
        r = random.random()
        if use_space and r < 0.15:
            ch = ' '
        else:
            ch = random.choice(alphabet)
        out_chars.append(ch)
    if use_space and out_chars[0] == ' ':
        out_chars[0] = random.choice(alphabet)
    if all(c == ' ' for c in out_chars):
        out_chars = [random.choice(alphabet) for _ in range(n_len)]
    return ''.join(out_chars)


def _validate_plaintext_chars(pt: str, use_space: bool, use_digits: bool) -> None:
    """Validate plaintext against the allowed alphabet."""
    for ch in pt:
        if 'A' <= ch <= 'Z':
            continue
        if use_digits and ('0' <= ch <= '9'):
            continue
        if use_space and ch == ' ':
            continue
        raise ValueError('Plaintext contains characters not permitted by the stated rules')


# -----------------------------
# V3 generalized cipher (with mix stage and mask)
# -----------------------------

def choose_pipeline_id() -> str:
    """Choose pipeline template id."""
    return random.choice(['P1', 'P2', 'P3', 'P4'])  # P3/P4 include mix stage


def pipeline_to_text(pipeline_id: str, rot_dir_text: str, rot_bits: int) -> str:
    """Legacy text helper kept for compatibility (unused in v3)."""
    if pipeline_id == 'P2':
        return f"第一步与密钥按字节异或，第二步将每个字节按位{rot_dir_text}轮转{rot_bits}位，第三步对每个字节的高四位和低四位分别应用替代盒映射"
    return f"第一步与密钥按字节异或，第二步对每个字节的高四位和低四位分别应用替代盒映射，第三步将每个字节按位{rot_dir_text}轮转{rot_bits}位"


def pipeline_to_text_v3(pipeline_id: str, rot_dir_text: str, rot_bits: int, mask_text: str) -> str:
    """
    Human-readable pipeline order text in Chinese (v3).
    P1: XOR -> SBOX -> ROT
    P2: XOR -> ROT -> SBOX
    P3: XOR -> SBOX -> MIX -> ROT
    P4: XOR -> ROT -> MIX -> SBOX
    """
    if pipeline_id == 'P2':
        return f"每轮依次执行：第一步与密钥按字节异或，第二步将每个字节按位{rot_dir_text}轮转{rot_bits}位，第三步对每个字节的高四位和低四位分别应用替代盒映射"
    if pipeline_id == 'P3':
        return f"每轮依次执行：第一步与密钥按字节异或，第二步对每个字节的高四位和低四位分别应用替代盒映射，第三步混洗（先对每个字节高低四位对调，再与轮掩码按字节异或），第四步将每个字节按位{rot_dir_text}轮转{rot_bits}位。掩码序列说明：{mask_text}"
    if pipeline_id == 'P4':
        return f"每轮依次执行：第一步与密钥按字节异或，第二步将每个字节按位{rot_dir_text}轮转{rot_bits}位，第三步混洗（先对每个字节高低四位对调，再与轮掩码按字节异或），第四步对每个字节的高四位和低四位分别应用替代盒映射。掩码序列说明：{mask_text}"
    # Default P1
    return f"每轮依次执行：第一步与密钥按字节异或，第二步对每个字节的高四位和低四位分别应用替代盒映射，第三步将每个字节按位{rot_dir_text}轮转{rot_bits}位"


def encrypt_cipher_v3(
    plaintext: str,
    key_text: str,
    sbox_id: str,
    block_size: int,
    rot_left: bool,
    rot_bits: int,
    schedule_mode: str,
    use_space: bool,
    use_digits: bool,
    rot_pattern: str,
    pipeline_id: str,
    rounds: int,
    mask_schedule: str
) -> str:
    """
    Generalized encrypt (v3):
    - Uppercase plaintext for processing
    - Repeat 'rounds' times the chosen pipeline (P1/P2/P3/P4)
    - After rounds, apply a final XOR with the keystream
    Output: uppercase hex string.
    """
    if not isinstance(plaintext, str):
        plaintext = str(plaintext)
    pt = plaintext.upper()
    _validate_plaintext_chars(pt, use_space, use_digits)

    key_bytes = key_text.encode('ascii')
    sb = S_BOXES.get(sbox_id, S_BOXES['S1'])

    pt_bytes = pt.encode('ascii')
    pt_bytes = _pad_to_block(pt_bytes, block_size)
    blocks = _split_blocks(pt_bytes, block_size)

    out = bytearray()
    for bidx, blk in enumerate(blocks):
        cur = blk
        for ridx in range(max(1, rounds)):
            # Stage 1: XOR
            cur = _xor_with_keystream(cur, bidx, key_bytes, schedule_mode)
            eff_left = _effective_rot_left(rot_left, rot_pattern, bidx)
            use_mix = (pipeline_id in ('P3', 'P4'))
            # Stage 2/3/4 depend on pipeline_id
            if pipeline_id == 'P2':
                # XOR -> ROT -> SBOX
                cur = bytes(_rotate_left_byte_bits(b, rot_bits) if eff_left else _rotate_right_byte_bits(b, rot_bits) for b in cur)
                cur = _substitute_nibbles(cur, sb)
            elif pipeline_id == 'P3':
                # XOR -> SBOX -> MIX -> ROT
                cur = _substitute_nibbles(cur, sb)
                if use_mix:
                    mask = _derive_mask_bytes(key_bytes, block_size, ridx + 1, bidx, mask_schedule)
                    cur = _mix_stage(cur, mask)
                cur = bytes(_rotate_left_byte_bits(b, rot_bits) if eff_left else _rotate_right_byte_bits(b, rot_bits) for b in cur)
            elif pipeline_id == 'P4':
                # XOR -> ROT -> MIX -> SBOX
                cur = bytes(_rotate_left_byte_bits(b, rot_bits) if eff_left else _rotate_right_byte_bits(b, rot_bits) for b in cur)
                if use_mix:
                    mask = _derive_mask_bytes(key_bytes, block_size, ridx + 1, bidx, mask_schedule)
                    cur = _mix_stage(cur, mask)
                cur = _substitute_nibbles(cur, sb)
            else:
                # Default P1: XOR -> SBOX -> ROT
                cur = _substitute_nibbles(cur, sb)
                cur = bytes(_rotate_left_byte_bits(b, rot_bits) if eff_left else _rotate_right_byte_bits(b, rot_bits) for b in cur)
        # Final XOR
        cur = _xor_with_keystream(cur, bidx, key_bytes, schedule_mode)
        out.extend(cur)

    return bytes(out).hex().upper()


def decrypt_cipher_v3(
    ciphertext_hex: str,
    key_text: str,
    sbox_id: str,
    block_size: int,
    rot_left: bool,
    rot_bits: int,
    schedule_mode: str,
    rot_pattern: str,
    pipeline_id: str,
    rounds: int,
    mask_schedule: str
) -> str:
    """
    Generalized decrypt (v3) that exactly inverts encrypt_cipher_v3.
    """
    if not isinstance(ciphertext_hex, str):
        ciphertext_hex = str(ciphertext_hex)
    h = ''.join(ciphertext_hex.strip().split())
    if block_size <= 0 or len(h) % (block_size * 2) != 0:
        raise ValueError('Ciphertext hex length must be a multiple of 2*block_size characters')
    ct = bytes.fromhex(h)
    blocks = _split_blocks(ct, block_size)

    key_bytes = key_text.encode('ascii')
    inv_sb = INV_S_BOXES.get(sbox_id, INV_S_BOXES['S1'])

    out = bytearray()
    for bidx, blk in enumerate(blocks):
        cur = blk
        # Undo final XOR first
        cur = _xor_with_keystream(cur, bidx, key_bytes, schedule_mode)
        # Undo each round
        for ridx in range(max(1, rounds)):
            eff_left = _effective_rot_left(rot_left, rot_pattern, bidx)
            use_mix = (pipeline_id in ('P3', 'P4'))
            if pipeline_id == 'P2':
                # Original: XOR -> ROT -> SBOX
                # Inverse: SBOX^-1 -> ROT^-1 -> XOR
                cur = _substitute_nibbles(cur, inv_sb)
                cur = bytes(_rotate_right_byte_bits(b, rot_bits) if eff_left else _rotate_left_byte_bits(b, rot_bits) for b in cur)
                cur = _xor_with_keystream(cur, bidx, key_bytes, schedule_mode)
            elif pipeline_id == 'P3':
                # Original: XOR -> SBOX -> MIX -> ROT
                # Inverse: ROT^-1 -> MIX^-1 -> SBOX^-1 -> XOR
                cur = bytes(_rotate_right_byte_bits(b, rot_bits) if eff_left else _rotate_left_byte_bits(b, rot_bits) for b in cur)
                if use_mix:
                    mask = _derive_mask_bytes(key_bytes, block_size, ridx + 1, bidx, mask_schedule)
                    cur = _mix_inv_stage(cur, mask)
                cur = _substitute_nibbles(cur, inv_sb)
                cur = _xor_with_keystream(cur, bidx, key_bytes, schedule_mode)
            elif pipeline_id == 'P4':
                # Original: XOR -> ROT -> MIX -> SBOX
                # Inverse: SBOX^-1 -> MIX^-1 -> ROT^-1 -> XOR
                cur = _substitute_nibbles(cur, inv_sb)
                if use_mix:
                    mask = _derive_mask_bytes(key_bytes, block_size, ridx + 1, bidx, mask_schedule)
                    cur = _mix_inv_stage(cur, mask)
                cur = bytes(_rotate_right_byte_bits(b, rot_bits) if eff_left else _rotate_left_byte_bits(b, rot_bits) for b in cur)
                cur = _xor_with_keystream(cur, bidx, key_bytes, schedule_mode)
            else:
                # Original: XOR -> SBOX -> ROT
                # Inverse: ROT^-1 -> SBOX^-1 -> XOR
                cur = bytes(_rotate_right_byte_bits(b, rot_bits) if eff_left else _rotate_left_byte_bits(b, rot_bits) for b in cur)
                cur = _substitute_nibbles(cur, inv_sb)
                cur = _xor_with_keystream(cur, bidx, key_bytes, schedule_mode)
        out.extend(cur)

    # Strip trailing zero bytes from padding
    out = bytes(out).rstrip(b'\x00')
    return out.decode('ascii')


def first_stage_block_v3(
    plaintext: str,
    key_text: str,
    block_size: int,
    schedule_mode: str,
    use_space: bool,
    use_digits: bool
) -> str:
    """
    Return the uppercase hex of the first block after the first XOR stage
    (first round, first step). This is independent of pipeline order.
    """
    if not isinstance(plaintext, str):
        plaintext = str(plaintext)
    pt = plaintext.upper()
    _validate_plaintext_chars(pt, use_space, use_digits)
    key_bytes = key_text.encode('ascii')
    pt_bytes = _pad_to_block(pt.encode('ascii'), block_size)
    blocks = _split_blocks(pt_bytes, block_size)
    first_blk = blocks[0]
    x1 = _xor_with_keystream(first_blk, 0, key_bytes, schedule_mode)
    return x1.hex().upper()


def pad_len(plaintext: str, block_size: int) -> int:
    """Return the number of padding bytes that will be added for the given block size."""
    if not isinstance(plaintext, str):
        plaintext = str(plaintext)
    pt_bytes = plaintext.encode('ascii')
    rem = len(pt_bytes) % block_size
    return 0 if rem == 0 else (block_size - rem)


# -----------------------------
# Uniqueness and consistency verifier
# -----------------------------

def verify_unique_instance(
    plaintext2: str,
    ciphertext2: str,
    key_text: str,
    sbox_id: str,
    block_size: int,
    rot_left: bool,
    rot_bits: int,
    schedule_mode: str,
    use_space: bool,
    use_digits: bool,
    rot_pattern: str,
    pipeline_id: str,
    rounds: int,
    mask_schedule: str
) -> bool:
    """
    Fast verification:
    - decrypt(encrypt(plaintext2)) == plaintext2
    - encrypt(plaintext2) == ciphertext2
    - roundtrip tests for a couple of short samples
    - sbox bijection sanity (already guaranteed by construction)
    """
    try:
        ct2 = encrypt_cipher_v3(
            plaintext2, key_text, sbox_id, block_size, rot_left, rot_bits,
            schedule_mode, use_space, use_digits, rot_pattern, pipeline_id, rounds, mask_schedule
        )
        if ct2 != ciphertext2:
            return False

        dec2 = decrypt_cipher_v3(
            ciphertext2, key_text, sbox_id, block_size, rot_left, rot_bits,
            schedule_mode, rot_pattern, pipeline_id, rounds, mask_schedule
        )
        if dec2 != plaintext2:
            return False

        # Roundtrip small samples (deterministic, quick)
        samples: List[str] = []
        samples.append('TEST')
        if use_digits:
            samples.append('AB12')
        else:
            samples.append('ABCD')
        if use_space:
            samples.append('A B')
        else:
            samples.append('HELLO')

        for s in samples:
            # Validate alphabet for given instance
            _validate_plaintext_chars(s, use_space, use_digits)
            c = encrypt_cipher_v3(
                s, key_text, sbox_id, block_size, rot_left, rot_bits,
                schedule_mode, use_space, use_digits, rot_pattern, pipeline_id, rounds, mask_schedule
            )
            r = decrypt_cipher_v3(
                c, key_text, sbox_id, block_size, rot_left, rot_bits,
                schedule_mode, rot_pattern, pipeline_id, rounds, mask_schedule
            )
            if r != s:
                return False

        # S-box bijection sanity
        inv = INV_S_BOXES.get(sbox_id, INV_S_BOXES['S1'])
        sb = S_BOXES.get(sbox_id, S_BOXES['S1'])
        if len(inv) != 16 or len(sb) != 16:
            return False
        # Quick permutation sanity: values cover 0..15
        if sorted(sb.values()) != list(range(16)):
            return False

        return True
    except Exception:
        return False


def verify_instance_full(
    plaintext1: str,
    plaintext2: str,
    ciphertext2: str,
    key_text: str,
    sbox_id: str,
    block_size: int,
    rot_left: bool,
    rot_bits: int,
    schedule_mode: str,
    use_space: bool,
    use_digits: bool,
    rot_pattern: str,
    pipeline_id: str,
    rounds: int,
    mask_schedule: str
) -> bool:
    """
    Stronger verification used by YAML assertions:
    - encrypt(plaintext2) == ciphertext2 and decrypt(ciphertext2) == plaintext2
    - roundtrip for plaintext1: decrypt(encrypt(plaintext1)) == plaintext1
    - preserve basic sanity tests and sbox bijection check
    """
    if not verify_unique_instance(
        plaintext2, ciphertext2, key_text, sbox_id, block_size, rot_left, rot_bits,
        schedule_mode, use_space, use_digits, rot_pattern, pipeline_id, rounds, mask_schedule
    ):
        return False

    try:
        # Validate alphabet and roundtrip for plaintext1
        _validate_plaintext_chars(plaintext1, use_space, use_digits)
        c1 = encrypt_cipher_v3(
            plaintext1, key_text, sbox_id, block_size, rot_left, rot_bits,
            schedule_mode, use_space, use_digits, rot_pattern, pipeline_id, rounds, mask_schedule
        )
        r1 = decrypt_cipher_v3(
            c1, key_text, sbox_id, block_size, rot_left, rot_bits,
            schedule_mode, rot_pattern, pipeline_id, rounds, mask_schedule
        )
        if r1 != plaintext1:
            return False
        return True
    except Exception:
        return False


# -----------------------------
# Answer format check helpers (for YAML ans_assertion)
# -----------------------------

def check_upper_hex_str(s: str) -> bool:
    """Return True iff s is a non-empty uppercase hex string without spaces/prefix."""
    if not isinstance(s, str) or len(s) == 0:
        return False
    for ch in s:
        if not ('0' <= ch <= '9' or 'A' <= ch <= 'F'):
            return False
    return True


def check_hex_len(s: str, expected_bytes: int) -> bool:
    """Check hex string length equals expected_bytes * 2."""
    if not isinstance(s, str):
        return False
    return len(s) == expected_bytes * 2


def check_ascii_text_format(s: str, use_space: bool, use_digits: bool) -> bool:
    """
    Return True iff s is uppercase ASCII within the configured alphabet:
    - Letters A..Z always allowed
    - Digits 0..9 allowed only if use_digits
    - Space allowed only if use_space
    """
    if not isinstance(s, str) or len(s) == 0:
        return False
    for ch in s:
        if 'A' <= ch <= 'Z':
            continue
        if use_digits and ('0' <= ch <= '9'):
            continue
        if use_space and ch == ' ':
            continue
        return False
    return True


def check_nonneg_int(x) -> bool:
    """Return True iff x is a non-negative integer."""
    return isinstance(x, int) and x >= 0


# -----------------------------
# Utility: text length (avoid using len() directly in YAML)
# -----------------------------

def text_len(s: str) -> int:
    """Return the ASCII byte length of the input string."""
    if not isinstance(s, str):
        s = str(s)
    return len(s.encode('ascii'))