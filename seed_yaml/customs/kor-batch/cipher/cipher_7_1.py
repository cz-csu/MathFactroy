# cipher_7_5.py
import random
from typing import List

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
VOWELS = set('AEIOU')

def rand_choice(seq):
    """Return a random element from a non-empty sequence."""
    return random.choice(seq)

def gen_plaintext(n: int) -> str:
    """Generate a random uppercase A-Z plaintext of length n, ensuring at least two distinct letters."""
    if n <= 0:
        return ''
    s = ''.join(random.choice(ALPHABET) for _ in range(n))
    # Ensure non-triviality: at least two distinct letters
    if len(set(s)) < 2 and n >= 2:
        idx = random.randrange(n)
        alt = random.choice([c for c in ALPHABET if c != s[0]])
        s = s[:idx] + alt + s[idx+1:]
    return s

def _shift_char(c: str, k: int) -> str:
    """Shift uppercase A-Z by k positions mod 26 (right shift)."""
    if 'A' <= c <= 'Z':
        base = ord('A')
        return chr(base + ((ord(c) - base + (k % 26)) % 26))
    return c

def shift_char_signed(c: str, k: int) -> str:
    """
    Shift uppercase A-Z by a signed integer k.
    k > 0 means right shift by k; k < 0 means left shift by |k|.
    """
    if 'A' <= c <= 'Z':
        if k >= 0:
            return _shift_char(c, k)
        else:
            # Left shift by |k| equals right shift by (26 - |k| % 26)
            return _shift_char(c, (26 - (abs(k) % 26)) % 26)
    return c

def chunkn(text: str, block_size: int = 5, pad_char: str = 'X') -> List[str]:
    """
    Split text into blocks of fixed size, pad the last block with pad_char if needed.
    Operates on the text as-is (uppercasing to align with A-Z encryption).
    """
    if text is None:
        text = ''
    text = text.upper()
    if block_size <= 0:
        raise ValueError('block_size must be positive')
    blocks = [text[i:i+block_size] for i in range(0, len(text), block_size)]
    if not blocks:
        return []
    if len(blocks[-1]) < block_size:
        blocks[-1] = blocks[-1] + (pad_char * (block_size - len(blocks[-1])))
    return blocks

def pulse_encrypt(plaintext: str, s: int, block_size: int = 5, pad_char: str = 'X',
                  step: int = 1, modulus: int = 8) -> List[str]:
    """
    Basic encrypt: per-block Caesar with right shift by k_j = (s + j * step) % modulus.
    """
    if modulus <= 0:
        raise ValueError('modulus must be positive')
    blocks = chunkn(plaintext, block_size, pad_char)
    result = []
    for j, b in enumerate(blocks):
        k = (s + j * step) % modulus
        enc = ''.join(_shift_char(ch, k) for ch in b)
        result.append(enc)
    return result

def format_double_brackets(blocks: List[str]) -> str:
    """
    Format blocks into [[BLOCK1],[BLOCK2],...]] without spaces.
    """
    return '[[' + '],['.join(blocks) + ']]'

def block_shifts_from_text(plaintext: str, block_size: int, s: int, step: int, modulus: int) -> List[int]:
    """
    Compute base per-block shifts k_j according to number of blocks implied by plaintext and block_size, padding with 'X'.
    """
    if modulus <= 0:
        raise ValueError('modulus must be positive')
    num_blocks = len(chunkn(plaintext, block_size, 'X'))
    return [int((s + j * step) % modulus) for j in range(num_blocks)]

def format_int_list(lst: List[int]) -> str:
    """
    Format a list of integers as a compact string like [0,1,2] without spaces.
    """
    return '[' + ','.join(str(int(x)) for x in lst) + ']'

# --------- Advanced randomized rule support below ---------

def dir_word(flag: str) -> str:
    """
    Convert 'R'/'L' flag to Chinese word for human-readable description.
    R -> 右移, L -> 左移
    """
    return '右移' if flag == 'R' else '左移'

def pattern_word(pat: str) -> str:
    """
    Convert position pattern key to Chinese word.
    CONST -> 恒定步长, ALT -> 交替步长
    """
    return '恒定步长' if pat == 'CONST' else '交替步长'

def position_offsets(block_size: int, pos_step: int, pos_dir: str) -> List[int]:
    """
    Compute per-position micro-shift offsets for one block:
    offsets[i] = sign(pos_dir) * i * pos_step, i starts from 0.
    pos_dir: 'R' or 'L'
    """
    sign = 1 if pos_dir == 'R' else -1
    return [sign * i * pos_step for i in range(block_size)]

def block_shifts_from_text_adv(plaintext: str, block_size: int, s: int, step: int,
                               modulus: int, pad_char: str) -> List[int]:
    """
    Compute base per-block shifts k_j using the actual pad_char for block counting.
    """
    if modulus <= 0:
        raise ValueError('modulus must be positive')
    num_blocks = len(chunkn(plaintext, block_size, pad_char))
    return [int((s + j * step) % modulus) for j in range(num_blocks)]

def pulse_encrypt_adv(plaintext: str, s: int, block_size: int, pad_char: str,
                      step: int, modulus: int, dir_flag: str, pos_step: int, pos_dir: str) -> List[str]:
    """
    Advanced encrypt with randomized internal rules:
    - Chunk plaintext with given block_size and pad_char.
    - Base per-block shift: k_j = (s + j * step) % modulus.
    - Block-level direction is dir_flag: 'R' (right) or 'L' (left).
    - Position micro-shift inside block: for position i (from 0), add signed i * pos_step
      with pos_dir controlling sign.
    - Effective signed shift for char at (j, i) is:
        net = base_sign * k_j + pos_sign * (i * pos_step)
      where base_sign = +1 if dir_flag == 'R' else -1,
            pos_sign = +1 if pos_dir == 'R' else -1.
    - Non-letters remain unchanged.
    Returns list of ciphertext blocks.
    """
    if modulus <= 0:
        raise ValueError('modulus must be positive')
    blocks = chunkn(plaintext, block_size, pad_char)
    base_sign = 1 if dir_flag == 'R' else -1
    pos_sign = 1 if pos_dir == 'R' else -1
    result = []
    for j, b in enumerate(blocks):
        k = int((s + j * step) % modulus)
        enc_chars = []
        for i, ch in enumerate(b):
            net = base_sign * k + pos_sign * (i * pos_step)
            enc_chars.append(shift_char_signed(ch, net))
        result.append(''.join(enc_chars))
    return result

# --------- Ultra (further enhanced) rule set ---------

def _alpha_index(c: str) -> int:
    """Map A..Z to 0..25; non-letter contributes 0."""
    if 'A' <= c <= 'Z':
        return ord(c) - ord('A')
    return 0

def block_masks_from_text_ultra(plaintext: str, block_size: int, pad_char: str,
                                m_mod: int, m_step: int, mask_dir: str) -> List[int]:
    """
    Compute content-based mask m_j per block:
      w_j = sum of A=0..Z=25 over uppercase padded block.
      m_j = sign(mask_dir) * ((w_j + j * m_step) % m_mod)
    """
    if m_mod <= 0:
        raise ValueError('m_mod must be positive')
    blocks = chunkn(plaintext, block_size, pad_char)
    sign = 1 if mask_dir == 'R' else -1
    masks = []
    for j, b in enumerate(blocks):
        wj = sum(_alpha_index(ch) for ch in b)
        masks.append(sign * int((wj + j * m_step) % m_mod))
    return masks

def position_offsets_adv(block_size: int, pos_step: int, pos_dir: str,
                         pos_pattern: str, pos_step_alt: int) -> List[int]:
    """
    Position offsets with pattern:
      CONST: offsets[i] = sign(pos_dir) * i * pos_step
      ALT:   offsets[i] = sign(pos_dir) * i * (pos_step if i even else pos_step_alt)
    """
    sign = 1 if pos_dir == 'R' else -1
    if pos_pattern == 'ALT':
        return [sign * i * (pos_step if (i % 2 == 0) else pos_step_alt) for i in range(block_size)]
    else:
        return [sign * i * pos_step for i in range(block_size)]

def pulse_encrypt_ultra(plaintext: str, s: int, block_size: int, pad_char: str,
                        step: int, modulus: int, dir_flag: str,
                        pos_step: int, pos_dir: str, pos_pattern: str, pos_step_alt: int,
                        m_mod: int, m_step: int, mask_dir: str) -> List[str]:
    """
    Ultra encrypt:
      - k_j = (s + j * step) % modulus, direction dir_flag sets base_sign
      - m_j from block content and (m_mod, m_step, mask_dir)
      - offsets[i] from (pos_step, pos_dir, pos_pattern, pos_step_alt)
      - net(j,i) = base_sign * k_j + m_j + offsets[i]
    """
    if modulus <= 0 or m_mod <= 0:
        raise ValueError('modulus and m_mod must be positive')
    blocks = chunkn(plaintext, block_size, pad_char)
    base_sign = 1 if dir_flag == 'R' else -1
    masks = block_masks_from_text_ultra(plaintext, block_size, pad_char, m_mod, m_step, mask_dir)
    offs = position_offsets_adv(block_size, pos_step, pos_dir, pos_pattern, pos_step_alt)
    result = []
    for j, b in enumerate(blocks):
        k = int((s + j * step) % modulus)
        mj = masks[j]
        enc_chars = []
        for i, ch in enumerate(b):
            net = base_sign * k + mj + offs[i]
            enc_chars.append(shift_char_signed(ch, net))
        result.append(''.join(enc_chars))
    return result

def validate_instance(plaintext: str, s: int, block_size: int, pad_char: str,
                      step: int, modulus: int, dir_flag: str,
                      pos_step: int, pos_dir: str, pos_pattern: str, pos_step_alt: int,
                      m_mod: int, m_step: int, mask_dir: str) -> bool:
    """
    Fast sanity/uniqueness gate:
      - ensure there exists at least one position where ciphertext != plaintext (nontrivial)
      - rule parameters are valid by construction; this guards degenerate 0-net cases
    """
    try:
        blocks = chunkn(plaintext, block_size, pad_char)
        cipher_blocks = pulse_encrypt_ultra(
            plaintext, s, block_size, pad_char,
            step, modulus, dir_flag,
            pos_step, pos_dir, pos_pattern, pos_step_alt,
            m_mod, m_step, mask_dir
        )
    except Exception:
        return False
    if not blocks:
        return False
    # Compare flattened text
    src = ''.join(blocks)
    tgt = ''.join(cipher_blocks)
    if len(src) != len(tgt):
        return False
    # At least one changed letter
    changed = any(sc != tc for sc, tc in zip(src, tgt))
    return changed