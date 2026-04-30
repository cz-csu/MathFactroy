# filename: cipher_12_6.py
import random
import string
from typing import List

def pick_redundancy_token(token_is_digit: bool = True) -> str:
    """
    Pick the redundancy marker token.
    If token_is_digit is True, use '0'; otherwise choose a non-digit symbol.
    """
    if token_is_digit:
        return '0'
    pool = ['X', '#', '*', '-', '|', '~', '+', ':']
    return random.choice(pool)

def remove_redundant_token(s: str, interval: int = 5, token: str = '0') -> str:
    """
    Remove the inserted redundant token at positions that are multiples of `interval`
    (1-based indexing). Only remove when the character at that position equals `token`.
    Other characters are kept.
    """
    if interval is None or interval <= 0:
        return s
    out: List[str] = []
    for i, ch in enumerate(s, start=1):
        if (i % interval == 0) and (ch == token):
            continue
        out.append(ch)
    return ''.join(out)

def reverse_after_clean(cleaned: str) -> str:
    """
    Keep only digits from the cleaned string and reverse them to form plaintext.
    """
    digits_only = ''.join(ch for ch in cleaned if ch.isdigit())
    return digits_only[::-1]

def filter_digits(s: str) -> str:
    """
    Keep only digits from s (helper if needed elsewhere).
    """
    return ''.join(ch for ch in s if ch.isdigit())

def insert_redundant_tokens(base_str: str, interval: int = 5, token: str = '0') -> str:
    """
    Insert the redundancy `token` at every position that is a multiple of `interval`
    in the final output (1-based indexing). Characters from base_str fill other positions
    in order. This guarantees tokens occupy those exact positions in the ciphertext.
    """
    if interval is None or interval <= 0:
        return base_str
    out: List[str] = []
    src_idx = 0
    L = len(base_str)
    i = 1
    while src_idx < L:
        if i % interval == 0:
            out.append(token)
        else:
            out.append(base_str[src_idx])
            src_idx += 1
        i += 1
    return ''.join(out)

def _sprinkle_noise(s: str, level: int) -> str:
    """
    Sprinkle non-digit noise into s depending on level:
      - level 0: no noise.
      - level 1: maybe append one punctuation at the end.
      - level 2: append punctuation + insert a few punctuation/letters inside.
      - level 3: level 2 + random small prefix/suffix of letters.
    Noise does not affect decode since only digits are kept after removing redundant tokens.
    """
    punct_pool = ['.', '-', '/', ':', '|', '#', '*', '+', '~']
    letters = string.ascii_uppercase
    out = s

    if level >= 1:
        if random.random() < 0.7:
            out = out + random.choice(punct_pool)

    if level >= 2:
        n_ins = max(1, int(len(out) * random.uniform(0.05, 0.10)))
        for _ in range(n_ins):
            token = random.choice(punct_pool + list(letters))
            pos = random.randint(0, len(out))
            out = out[:pos] + token + out[pos:]

    if level >= 3:
        pre_len = random.randint(1, 3)
        suf_len = random.randint(1, 3)
        prefix = ''.join(random.choice(letters) for _ in range(pre_len))
        suffix = ''.join(random.choice(letters) for _ in range(suf_len))
        out = prefix + out + suffix

    return out

def _sprinkle_noise_edges(s: str, level: int) -> str:
    """
    Add only prefix and suffix non-digit noise (no internal insertions).
    """
    if level <= 0:
        return s
    letters = string.ascii_uppercase
    pre_len = random.randint(1, 3) if level >= 1 else 0
    suf_len = random.randint(1, 3) if level >= 1 else 0
    prefix = ''.join(random.choice(letters) for _ in range(pre_len))
    suffix = ''.join(random.choice(letters) for _ in range(suf_len))
    return prefix + s + suffix

def mix_mask_digits(s: str, key: int, period: int, forward: bool = True) -> str:
    """
    Apply a position-dependent rotation mask to digits in string s.
    Non-digits remain unchanged.
    Let positions be 1-based among digits only for the mask application.
    offset(i) = (i % period) + key.
    - forward True: d -> (d + offset) % 10
    - forward False: d -> (d - offset) % 10 (positive mod)
    """
    if period <= 0:
        return s
    out: List[str] = []
    di = 0
    for ch in s:
        if ch.isdigit():
            di += 1
            o = (di % period) + key
            d = ord(ch) - 48
            if forward:
                nd = (d + (o % 10)) % 10
            else:
                nd = (d - (o % 10)) % 10
            out.append(str(nd))
        else:
            out.append(ch)
    return ''.join(out)

def encode_pipeline(plaintext: str, interval: int = 5, noise_level: int = 1,
                    token: str = '0', rule_template: int = 0,
                    mask_key: int = 3, mask_period: int = 5) -> str:
    """
    Encoding pipeline with randomized template, unified masking just before token insertion:
    Template 0: reverse -> noise(any) -> mask(digits) -> insert tokens(last)
    Template 1: noise(any) -> reverse -> mask(digits) -> insert tokens(last)
    Template 2: reverse -> edges-only noise -> mask(digits) -> insert tokens(last)
    """
    if not isinstance(plaintext, str):
        plaintext = str(plaintext)

    if rule_template == 0:
        mid = plaintext[::-1]
        mid = _sprinkle_noise(mid, noise_level)
        mid = mix_mask_digits(mid, mask_key, mask_period, forward=True)
        return insert_redundant_tokens(mid, interval, token)

    elif rule_template == 1:
        mid = _sprinkle_noise(plaintext, noise_level)
        mid = mid[::-1]
        mid = mix_mask_digits(mid, mask_key, mask_period, forward=True)
        return insert_redundant_tokens(mid, interval, token)

    else:
        mid = plaintext[::-1]
        mid = _sprinkle_noise_edges(mid, noise_level)
        mid = mix_mask_digits(mid, mask_key, mask_period, forward=True)
        return insert_redundant_tokens(mid, interval, token)

def decode_pipeline(ciphertext: str, interval: int = 5, token: str = '0',
                    mask_key: int = 3, mask_period: int = 5) -> str:
    """
    Decoding pipeline (order fixed to match encoding):
    1) Remove redundant token at positions multiple of `interval` only if that position equals `token`.
    2) Keep digits only.
    3) Apply inverse mask to digits with the same key and period.
    4) Reverse to recover plaintext order.
    """
    cleaned = remove_redundant_token(ciphertext, interval, token)
    digits_only = filter_digits(cleaned)
    unmasked = mix_mask_digits(digits_only, mask_key, mask_period, forward=False)
    plaintext = unmasked[::-1]
    return plaintext

def generate_random_digits(n: int, nonzero_first: bool = True) -> str:
    """
    Generate a random digit string of length n.
    If nonzero_first is True, the first digit is chosen from 1..9 to avoid leading zero;
    otherwise, it is chosen from 0..9.
    """
    if n <= 0:
        return ''
    first = str(random.randint(1, 9)) if nonzero_first else str(random.randint(0, 9))
    rest = ''.join(str(random.randint(0, 9)) for _ in range(n - 1))
    return first + rest

def str_len(s: str) -> int:
    """
    Return the string length; provided to avoid using Python builtins in YAML formulas if needed.
    """
    return len(s)

def build_pipeline_desc(template_id: int, interval: int, token: str,
                        mask_key: int, mask_period: int) -> str:
    """
    Build a human-readable pipeline description in Chinese (no quotes), consistent with the chosen template.
    Also includes the digit mask rule.
    """
    base = ''
    if template_id == 0:
        base = f"加密步骤 先将明文逆序 再按噪声级别在数字串中加入少量非数字噪声 然后对其中的数字位按位执行位移掩码 最后在最终密文中从左到右每逢第{interval}位插入冗余标记{token}"
    elif template_id == 1:
        base = f"加密步骤 先按噪声级别在明文中加入少量非数字噪声 再将处理后的字符整体逆序 然后对其中的数字位按位执行位移掩码 最后在最终密文中从左到右每逢第{interval}位插入冗余标记{token}"
    else:
        base = f"加密步骤 先将明文逆序 在串首尾加入少量非数字噪声 然后对其中的数字位按位执行位移掩码 最后在最终密文中从左到右每逢第{interval}位插入冗余标记{token}"
    mask_desc = f" 位移掩码规则 对第i位数字的偏移量为 i对{mask_period}的余数加上{mask_key} 编码为原数字加偏移对10取余 解码为原数字减去偏移对10取正余数 非数字字符不参与位移"
    return base + mask_desc

def is_unique_plaintext(ciphertext: str, interval: int, token: str,
                        mask_key: int, mask_period: int, template_id: int) -> bool:
    """
    Check that the decoded plaintext is the only possible one under the given rules.
    Approach:
      - Decode to get P.
      - Re-encode P with zero noise using the same template and parameters.
      - Remove tokens and keep digits from both original ciphertext and the zero-noise re-encoding.
      - If the digit sequences match, then the mapping from ciphertext to plaintext is injective
        on the core numeric channel, implying uniqueness.
    This avoids brute-force and is very fast.
    """
    p = decode_pipeline(ciphertext, interval, token, mask_key, mask_period)
    # zero-noise re-encode
    recon = encode_pipeline(p, interval, 0, token, template_id, mask_key, mask_period)
    # compare core digit sequences after removing tokens
    core1 = filter_digits(remove_redundant_token(ciphertext, interval, token))
    core2 = filter_digits(remove_redundant_token(recon, interval, token))
    return core1 == core2