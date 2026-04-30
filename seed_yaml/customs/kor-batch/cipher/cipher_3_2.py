# filename: cipher_3_6.py
from typing import List
import random
import string

def is_upper_alpha(s: str) -> bool:
    """Check if s is a non-empty string of only A-Z."""
    if not isinstance(s, str) or len(s) == 0:
        return False
    for ch in s:
        if ch < 'A' or ch > 'Z':
            return False
    return True

def pick_one(choices: List[str]) -> str:
    """Pick one element from a non-empty list of strings."""
    if not isinstance(choices, list) or len(choices) == 0:
        return ''
    return random.choice(choices)

def gen_plaintext(msg_len: int) -> str:
    """
    Generate an uppercase plaintext of length msg_len without spaces.
    Uniform random letters A-Z.
    """
    msg_len = int(msg_len)
    alphabet = string.ascii_uppercase
    return ''.join(random.choice(alphabet) for _ in range(msg_len))

def gen_key(period: int, low: int, high: int) -> List[int]:
    """
    Generate a periodic integer key sequence of length 'period', values in [low, high],
    each element not equal to 0.
    """
    period = int(period)
    low = int(low)
    high = int(high)
    if low > high:
        low, high = high, low
    domain = [k for k in range(low, high + 1) if k != 0]
    if not domain:
        domain = [-1, 1]
    key = [random.choice(domain) for _ in range(period)]
    if all(v == 0 for v in key):
        key[random.randrange(period)] = 1
    return key

# ---------- Basic mapping helpers ----------
def _letter_to_index(ch: str, map_mode: str) -> int:
    """
    Map letter to index based on mapping mode.
    - 'A1Z26': 'A'..'Z' -> 1..26
    - 'A0Z25': 'A'..'Z' -> 0..25
    """
    if map_mode == 'A0Z25':
        return ord(ch) - ord('A')
    return ord(ch) - ord('A') + 1

def _index_to_letter(idx: int, map_mode: str) -> str:
    """
    Inverse mapping based on mapping mode.
    - 'A1Z26': idx in 1..26
    - 'A0Z25': idx in 0..25
    """
    if map_mode == 'A0Z25':
        idx = idx % 26
        return chr(ord('A') + idx)
    idx = ((idx - 1) % 26) + 1
    return chr(ord('A') + (idx - 1))

def _flip_map_mode(mode: str) -> str:
    return 'A0Z25' if mode == 'A1Z26' else 'A1Z26'

def _flip_op_mode(mode: str) -> str:
    return 'minus' if mode == 'plus' else 'plus'

def _map_for_index(i: int, block_idx: int, block_size: int, base: str, schedule: str) -> str:
    if schedule == 'const':
        return base
    if schedule == 'alt_idx':
        return _flip_map_mode(base) if (i % 2 == 1) else base
    if schedule == 'alt_block':
        return _flip_map_mode(base) if (block_idx % 2 == 1) else base
    return base

def _op_for_index(i: int, base: str, schedule: str) -> str:
    if schedule == 'same':
        return base
    if schedule == 'alt_idx':
        return _flip_op_mode(base) if (i % 2 == 1) else base
    return base

def _eff_key_for_index(i: int, key_seq: List[int], block_offsets: List[int], block_size: int) -> int:
    kp = max(1, len(key_seq))
    bp = max(1, len(block_offsets))
    base_k = key_seq[i % kp]
    block_idx = (i // max(1, block_size)) % bp
    return base_k + block_offsets[block_idx]

def _choose_m(wrap_max: int, noise_policy: str) -> int:
    wrap_max = int(wrap_max)
    if wrap_max < 0:
        wrap_max = 0
    if noise_policy == 'zero' or wrap_max == 0:
        return 0
    elif noise_policy == 'nonneg':
        return random.randint(0, wrap_max)
    elif noise_policy == 'nonpos':
        return random.randint(-wrap_max, 0)
    return random.randint(-wrap_max, wrap_max)

# ---------- Delimiter and parsing ----------
def pick_delim(choices: List[str]) -> str:
    """Pick a delimiter from provided choices."""
    if not isinstance(choices, list) or len(choices) == 0:
        return '^'
    # avoid '-' to not clash with negative signs
    safe_choices = [c for c in choices if c != '-']
    if not safe_choices:
        return '^'
    return random.choice(safe_choices)

def join_numbers(nums: List[int], delim: str) -> str:
    """Join a list of integers by a delimiter into a single string."""
    if delim is None or not isinstance(delim, str) or len(delim) == 0:
        delim = '^'
    return delim.join(str(int(n)) for n in nums)

def parse_cipher_text(s, delim: str) -> List[int]:
    """
    Parse a delimiter-separated cipher text into a list of integers.
    Robust to non-str inputs and leading/trailing spaces. Accepts signed integers.
    NOTE: Caller must avoid using '-' as delimiter to prevent ambiguity with negative sign.
    """
    if s is None:
        return []
    if not isinstance(s, str):
        s = str(s)
    if not isinstance(delim, str) or len(delim) == 0:
        delim = '^'
    parts = s.strip().split(delim)
    nums: List[int] = []
    for p in parts:
        p = p.strip()
        if p == '':
            continue
        sign = 1
        if p.startswith('-'):
            sign = -1
            p = p[1:]
        if p.isdigit():
            nums.append(sign * int(p))
    return nums

# ---------- Legacy general encoder/decoder ----------
def encode_numbers_general(
    plaintext: str,
    key_seq: List[int],
    wrap_max: int,
    map_mode: str,
    op_mode: str,
    noise_policy: str
) -> List[int]:
    period = max(1, len(key_seq))
    nums: List[int] = []
    for i, ch in enumerate(plaintext):
        p = _letter_to_index(ch, map_mode)
        k = key_seq[i % period]
        base = p - k if op_mode == 'minus' else p + k
        m = _choose_m(wrap_max, noise_policy)
        nums.append(base + 26 * m)
    return nums

def decode_with_key_general(
    cipher_text: str,
    delim: str,
    key_seq: List[int],
    map_mode: str,
    op_mode: str
) -> str:
    nums = parse_cipher_text(cipher_text, delim)
    period = max(1, len(key_seq))
    res_chars: List[str] = []
    for i, n in enumerate(nums):
        k = key_seq[i % period]
        t = (n + k) if op_mode == 'minus' else (n - k)
        idx = (t % 26) if map_mode == 'A0Z25' else (((t - 1) % 26) + 1)
        ch = _index_to_letter(idx, map_mode)
        res_chars.append(ch)
    return ''.join(res_chars)

def validate_cipher(
    cipher_text: str,
    delim: str,
    key_seq: List[int],
    plaintext: str,
    map_mode: str,
    op_mode: str
) -> bool:
    if not is_upper_alpha(plaintext):
        return False
    nums = parse_cipher_text(cipher_text, delim)
    if len(nums) != len(plaintext):
        return False
    period = max(1, len(key_seq))
    for i, ch in enumerate(plaintext):
        p = _letter_to_index(ch, map_mode)
        k = key_seq[i % period]
        base = p - k if op_mode == 'minus' else p + k
        if (nums[i] - base) % 26 != 0:
            return False
    return True

# ---------- Advanced layered rules ----------
def encode_numbers_advanced(
    plaintext: str,
    key_seq: List[int],
    block_offsets: List[int],
    block_size: int,
    wrap_max: int,
    map_mode_base: str,
    map_schedule: str,
    op_mode_base: str,
    op_schedule: str,
    noise_policy: str
) -> List[int]:
    nums: List[int] = []
    for i, ch in enumerate(plaintext):
        block_idx = (i // max(1, block_size)) % max(1, len(block_offsets))
        map_mode_i = _map_for_index(i, block_idx, block_size, map_mode_base, map_schedule)
        op_mode_i = _op_for_index(i, op_mode_base, op_schedule)
        p = _letter_to_index(ch, map_mode_i)
        k_eff = _eff_key_for_index(i, key_seq, block_offsets, block_size)
        base = p - k_eff if op_mode_i == 'minus' else p + k_eff
        m = _choose_m(wrap_max, noise_policy)
        nums.append(base + 26 * m)
    return nums

def decode_with_rules(
    cipher_text: str,
    delim: str,
    key_seq: List[int],
    block_offsets: List[int],
    block_size: int,
    map_mode_base: str,
    map_schedule: str,
    op_mode_base: str,
    op_schedule: str
) -> str:
    nums = parse_cipher_text(cipher_text, delim)
    res_chars: List[str] = []
    for i, n in enumerate(nums):
        block_idx = (i // max(1, block_size)) % max(1, len(block_offsets))
        map_mode_i = _map_for_index(i, block_idx, block_size, map_mode_base, map_schedule)
        op_mode_i = _op_for_index(i, op_mode_base, op_schedule)
        k_eff = _eff_key_for_index(i, key_seq, block_offsets, block_size)
        t = (n + k_eff) if op_mode_i == 'minus' else (n - k_eff)
        idx = (t % 26) if map_mode_i == 'A0Z25' else (((t - 1) % 26) + 1)
        ch = _index_to_letter(idx, map_mode_i)
        res_chars.append(ch)
    return ''.join(res_chars)

def validate_cipher_advanced(
    cipher_text: str,
    delim: str,
    key_seq: List[int],
    block_offsets: List[int],
    block_size: int,
    plaintext: str,
    map_mode_base: str,
    map_schedule: str,
    op_mode_base: str,
    op_schedule: str
) -> bool:
    if not is_upper_alpha(plaintext):
        return False
    nums = parse_cipher_text(cipher_text, delim)
    if len(nums) != len(plaintext):
        return False
    for i, ch in enumerate(plaintext):
        block_idx = (i // max(1, block_size)) % max(1, len(block_offsets))
        map_mode_i = _map_for_index(i, block_idx, block_size, map_mode_base, map_schedule)
        op_mode_i = _op_for_index(i, op_mode_base, op_schedule)
        k_eff = _eff_key_for_index(i, key_seq, block_offsets, block_size)
        p = _letter_to_index(ch, map_mode_i)
        base = p - k_eff if op_mode_i == 'minus' else p + k_eff
        if (nums[i] - base) % 26 != 0:
            return False
    return True

def has_unique_decoding(
    cipher_text: str,
    delim: str,
    key_seq: List[int],
    block_offsets: List[int],
    block_size: int,
    map_mode_base: str,
    map_schedule: str,
    op_mode_base: str,
    op_schedule: str
) -> bool:
    nums = parse_cipher_text(cipher_text, delim)
    if len(nums) == 0:
        return False
    # Deterministic per-position mapping implies unique decoding.
    for i, n in enumerate(nums):
        block_idx = (i // max(1, block_size)) % max(1, len(block_offsets))
        map_mode_i = _map_for_index(i, block_idx, block_size, map_mode_base, map_schedule)
        op_mode_i = _op_for_index(i, op_mode_base, op_schedule)
        k_eff = _eff_key_for_index(i, key_seq, block_offsets, block_size)
        t = (n + k_eff) if op_mode_i == 'minus' else (n - k_eff)
        r = t % 26
        if map_mode_i == 'A0Z25':
            if not (0 <= r <= 25):
                return False
        else:
            chosen = 26 if r == 0 else r
            if not (1 <= chosen <= 26):
                return False
    plaintext = decode_with_rules(
        cipher_text, delim, key_seq, block_offsets, block_size,
        map_mode_base, map_schedule, op_mode_base, op_schedule
    )
    if not is_upper_alpha(plaintext):
        return False
    return validate_cipher_advanced(
        cipher_text, delim, key_seq, block_offsets, block_size,
        plaintext, map_mode_base, map_schedule, op_mode_base, op_schedule
    )

# ---------- Strict output helper ----------
def strict_decode(
    cipher_text: str,
    delim: str,
    key_seq: List[int],
    block_offsets: List[int],
    block_size: int,
    map_mode_base: str,
    map_schedule: str,
    op_mode_base: str,
    op_schedule: str,
    msg_len: int
) -> str:
    """
    Decode and strictly enforce:
      - cipher length equals msg_len
      - output is A-Z only
      - consistency with advanced rules
      - uniqueness of decoding
    Return empty string if any check fails.
    """
    nums_len = len(parse_cipher_text(cipher_text, delim))
    if nums_len != int(msg_len):
        return ''
    decoded = decode_with_rules(
        cipher_text, delim, key_seq, block_offsets, block_size,
        map_mode_base, map_schedule, op_mode_base, op_schedule
    )
    if not is_upper_alpha(decoded):
        return ''
    if not validate_cipher_advanced(
        cipher_text, delim, key_seq, block_offsets, block_size,
        decoded, map_mode_base, map_schedule, op_mode_base, op_schedule
    ):
        return ''
    if not has_unique_decoding(
        cipher_text, delim, key_seq, block_offsets, block_size,
        map_mode_base, map_schedule, op_mode_base, op_schedule
    ):
        return ''
    return decoded

# ---------- Human-readable noise policy description ----------
def noise_desc(wrap_max: int, noise_policy: str) -> str:
    """
    Produce a concise Chinese description for the noise policy and range.
    When wrap_max == 0, m_i must be 0 regardless of policy.
    """
    wm = int(wrap_max)
    policy = str(noise_policy)
    if wm == 0:
        return f'当wrap_max为0时m_i恒为0'
    if policy == 'zero':
        return f'若为zero则m_i恒为0'
    if policy == 'nonneg':
        return f'若为nonneg则m_i在区间[0, {wm}]内取值'
    if policy == 'nonpos':
        return f'若为nonpos则m_i在区间[-{wm}, 0]内取值'
    return f'若为bounded则m_i在区间[-{wm}, {wm}]内取值'

# ---------- Answer formatting ----------
def to_bracket_answer(s: str) -> str:
    """
    Wrap a string into the required [[...]] answer format robustly.
    """
    if not isinstance(s, str):
        s = '' if s is None else str(s)
    return f'[[{s}]]'