# cipher_24_1.py

from typing import List
import random
import string
import math

# ----------------------------
# 基础校验与解析
# ----------------------------

def _validate_plaintext_uppercase(plaintext_str: str) -> None:
    if not isinstance(plaintext_str, str):
        raise ValueError("plaintext_str must be a string")
    if len(plaintext_str) == 0:
        raise ValueError("plaintext_str must not be empty")
    for ch in plaintext_str:
        if not ('A' <= ch <= 'Z'):
            raise ValueError("plaintext must contain only uppercase letters A-Z")

def _parse_ciphertext_list(ciphertext_str: str) -> List[int]:
    if not isinstance(ciphertext_str, str):
        raise ValueError("ciphertext_str must be a string")
    parts = [p.strip() for p in ciphertext_str.split(',') if p.strip() != '']
    if len(parts) == 0:
        raise ValueError("ciphertext_str must contain comma-separated integers")
    nums: List[int] = []
    for p in parts:
        try:
            nums.append(int(p))
        except Exception as e:
            raise ValueError(f"ciphertext element is not an integer: {p}") from e
    return nums

# ----------------------------
# 随机生成
# ----------------------------

def gen_uppercase_string(length: int) -> str:
    """
    Generate a random uppercase string of given length.
    """
    if not isinstance(length, int):
        raise ValueError("length must be int")
    if length <= 0:
        raise ValueError("length must be positive")
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(length))

def _gcd_of_ascii(s: str) -> int:
    """
    Compute gcd of ASCII codes of a non-empty uppercase string.
    """
    _validate_plaintext_uppercase(s)
    ascii_vals = [ord(ch) for ch in s]
    g = ascii_vals[0]
    for v in ascii_vals[1:]:
        g = math.gcd(g, v)
    return g

def gen_uppercase_string_gcd1(length: int) -> str:
    """
    Generate a random uppercase string of given length whose ASCII set gcd equals 1.
    """
    if not isinstance(length, int):
        raise ValueError("length must be int")
    if length <= 0:
        raise ValueError("length must be positive")
    # Loop until gcd == 1; upper bound retries to avoid infinite loops
    for _ in range(10000):
        s = ''.join(random.choice(string.ascii_uppercase) for _ in range(length))
        if _gcd_of_ascii(s) == 1:
            return s
    # Fallback: construct a guaranteed gcd-1 string by mixing co-prime ascii values
    # 65 (A) and 66 (B) are coprime; add more letters to meet length
    base = "AB"
    if length <= 2:
        return base[:length]
    tail = ''.join(random.choice(string.ascii_uppercase) for _ in range(length - 2))
    s = base + tail
    # Ensure uppercase validity
    _validate_plaintext_uppercase(s)
    return s

# ----------------------------
# 加密、解密
# ----------------------------

def encrypt_plaintext(plaintext_str: str, k_q_x: int) -> List[int]:
    """
    Encrypt uppercase plaintext by multiplying ASCII code values by k_q_x.
    Returns a list of integers.
    """
    if not isinstance(k_q_x, int):
        raise ValueError("k_q_x must be int")
    _validate_plaintext_uppercase(plaintext_str)
    res: List[int] = []
    for ch in plaintext_str:
        x = ord(ch)
        y = x * k_q_x
        res.append(y)
    return res

def decrypt_ciphertext(ciphertext_str: str, k_q_x: int) -> str:
    """
    Decrypt comma-separated integers by integer-dividing each by k_q_x
    and mapping the quotient via ASCII to uppercase letters.
    Returns the plaintext string.
    """
    if not isinstance(k_q_x, int):
        raise ValueError("k_q_x must be int")
    nums = _parse_ciphertext_list(ciphertext_str)
    chars: List[str] = []
    for c in nums:
        if c % k_q_x != 0:
            raise ValueError(f"ciphertext element {c} is not divisible by k_q_x={k_q_x}")
        z = c // k_q_x
        if z < 65 or z > 90:
            raise ValueError(f"decoded ASCII out of uppercase range: {z}")
        chars.append(chr(z))
    return ''.join(chars)

# ----------------------------
# 格式化与辅助
# ----------------------------

def ciphertext_to_string(nums: List[int]) -> str:
    """
    Convert a list of integers into a comma-separated string.
    """
    if not isinstance(nums, list):
        raise ValueError("nums must be a list")
    return ','.join(str(v) for v in nums)

def strlen(s: str) -> int:
    """
    Return the length of a string.
    """
    if not isinstance(s, str):
        raise ValueError("s must be a string")
    return len(s)

def count_ciphertext_items(ciphertext_str: str) -> int:
    """
    Count the number of comma-separated integers in ciphertext_str.
    """
    return len(_parse_ciphertext_list(ciphertext_str))

def format_cipher_answer(nums: List[int]) -> str:
    """
    Format encrypted integer list as [[x,y,z]] string.
    """
    return '[[' + ','.join(str(v) for v in nums) + ']]'

def format_plain_answer(plaintext: str) -> str:
    """
    Format plaintext string as [[PLAINTEXT]].
    """
    _validate_plaintext_uppercase(plaintext)
    return '[[' + plaintext + ']]'

def format_key_answer(k: int) -> str:
    """
    Format key integer as [[k]].
    """
    if not isinstance(k, int):
        raise ValueError("k must be int")
    return '[[' + str(k) + ']]'

# ----------------------------
# 数学与线索支持
# ----------------------------

def ascii_sum(plaintext_str: str) -> int:
    """
    Sum of ASCII codes of an uppercase plaintext string.
    """
    _validate_plaintext_uppercase(plaintext_str)
    return sum(ord(ch) for ch in plaintext_str)

def ascii_min(plaintext_str: str) -> int:
    """
    Minimum ASCII code in the uppercase plaintext string.
    """
    _validate_plaintext_uppercase(plaintext_str)
    return min(ord(ch) for ch in plaintext_str)

def ascii_max(plaintext_str: str) -> int:
    """
    Maximum ASCII code in the uppercase plaintext string.
    """
    _validate_plaintext_uppercase(plaintext_str)
    return max(ord(ch) for ch in plaintext_str)

def gcd_list(nums: List[int]) -> int:
    """
    Compute GCD of a list of positive integers.
    """
    if not isinstance(nums, list) or len(nums) == 0:
        raise ValueError("nums must be a non-empty list")
    g = abs(nums[0])
    for v in nums[1:]:
        g = math.gcd(g, abs(v))
    return g

def _divisors(n: int) -> List[int]:
    """
    Return all positive divisors (> 0) of n.
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive int")
    ds: List[int] = []
    r = int(math.isqrt(n))
    for i in range(1, r + 1):
        if n % i == 0:
            ds.append(i)
            j = n // i
            if j != i:
                ds.append(j)
    ds.sort()
    return ds

def _quotients_in_range(nums: List[int], k: int, lo: int, hi: int) -> bool:
    """
    Check whether all nums are divisible by k and their quotients are in [lo, hi].
    """
    if not isinstance(k, int) or k <= 0:
        return False
    if not isinstance(lo, int) or not isinstance(hi, int):
        return False
    if lo > hi:
        return False
    for c in nums:
        if c % k != 0:
            return False
        z = c // k
        if z < lo or z > hi:
            return False
    return True

def valid_keys_for_clues(ciphertext_str: str, ascii_sum_plain: int, ascii_lo: int, ascii_hi: int, clue_mode: str = 'sum') -> List[int]:
    """
    Given ciphertext string, ASCII range and optional sum clue, return all keys k
    such that:
    - every ciphertext item is divisible by k
    - the quotients lie within [ascii_lo, ascii_hi]
    - optional: if clue_mode == 'sum', the sum of quotients equals ascii_sum_plain
    """
    nums = _parse_ciphertext_list(ciphertext_str)
    g = gcd_list(nums)
    candidates = _divisors(g)
    valids: List[int] = []
    for k in candidates:
        if _quotients_in_range(nums, k, ascii_lo, ascii_hi):
            if clue_mode == 'sum':
                if sum(c // k for c in nums) == ascii_sum_plain:
                    valids.append(k)
            else:
                # 'range' mode: only range check
                valids.append(k)
    return valids

def is_unique_key(ciphertext_str: str, ascii_sum_plain: int, ascii_lo: int, ascii_hi: int, clue_mode: str = 'sum') -> bool:
    """
    Check if there is exactly one valid key k satisfying the given clues and clue_mode.
    """
    valids = valid_keys_for_clues(ciphertext_str, ascii_sum_plain, ascii_lo, ascii_hi, clue_mode)
    return len(valids) == 1

def clue_description(clue_mode: str, ascii_sum_plain: int, ascii_lo: int, ascii_hi: int) -> str:
    """
    Human-friendly description of clues.
    """
    if clue_mode == 'sum':
        return f'所有密文项除以真正密钥后的商必须落在上述ASCII范围内且这些商的总和等于 {ascii_sum_plain}'
    else:
        return '所有密文项除以真正密钥后的商必须落在上述ASCII范围内'

# ----------------------------
# 增强线索与唯一性校验（新增）
# ----------------------------

def clue_description_sum_and_diff(ascii_sum_plain: int, ascii_lo: int, ascii_hi: int, diff_span: int) -> str:
    """
    Description combining sum clue and max-min difference clue.
    """
    return (
        f'所有密文项除以真正密钥后的商必须落在上述ASCII范围内且这些商的总和等于 {ascii_sum_plain}，'
        f'并且这些商的最大值与最小值之差等于 {diff_span}'
    )

def is_unique_key_sum_and_diff(ciphertext_str: str, ascii_sum_plain: int, ascii_lo: int, ascii_hi: int, diff_span: int) -> bool:
    """
    Check uniqueness under both sum and max-min difference clues.
    """
    nums = _parse_ciphertext_list(ciphertext_str)
    g = gcd_list(nums)
    candidates = _divisors(g)
    valids: List[int] = []
    for k in candidates:
        if _quotients_in_range(nums, k, ascii_lo, ascii_hi):
            qs = [c // k for c in nums]
            if sum(qs) == ascii_sum_plain and (max(qs) - min(qs)) == diff_span:
                valids.append(k)
    return len(valids) == 1

# ----------------------------
# 随机化规则与描述（保留）
# ----------------------------

def choose_rule_type() -> str:
    """
    Randomly choose rule type for key selection: 'max' or 'min'.
    Kept for possible future extensions.
    """
    return random.choice(['max', 'min'])

def choose_clue_mode() -> str:
    """
    Randomly choose clue mode: 'sum' or 'range'.
    Retained for compatibility; YAML 固定使用 'sum'。
    """
    return 'sum'

def rule_description(rule_type: str) -> str:
    """
    Human-friendly description of a selection rule, reserved for future use.
    """
    if rule_type == 'max':
        return '密钥为满足上述线索的最大整数'
    elif rule_type == 'min':
        return '密钥为满足上述线索的最小整数'
    else:
        return '密钥为满足上述线索的唯一整数'