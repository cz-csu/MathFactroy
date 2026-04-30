# file: cipher_15_6.py
import string
import random
from typing import List, Optional

ALPHA = string.ascii_uppercase
IDX = {ch: i for i, ch in enumerate(ALPHA)}
VOWELS = set('AEIOU')

def normalize_upper(text: str) -> str:
    """Keep letters only and make uppercase."""
    return ''.join([c for c in text if c.isalpha()]).upper()

def split_pairs(cipher_text: str, pair_size: int) -> List[str]:
    """
    Split the cleaned uppercase cipher text into chunks of given size.
    If the length is not a multiple of pair_size, truncate the tail.
    Returns a list of substrings (each length == pair_size).
    """
    if pair_size <= 0:
        raise ValueError("pair_size must be a positive integer")
    s = normalize_upper(cipher_text)
    n = len(s) - (len(s) % pair_size)
    return [s[i:i + pair_size] for i in range(0, n, pair_size)]

def random_mode() -> str:
    """Randomly choose a mode among sum, alt, weighted with reasonable distribution."""
    return random.choices(['sum', 'alt', 'weighted'], weights=[5, 3, 2], k=1)[0]

def random_alt_start() -> int:
    """
    Randomly choose the starting sign for 'alt' mode.
    Return 0 for starting with '+', 1 for starting with '-'.
    """
    return random.choice([0, 1])

def choose_shift_policy() -> str:
    """
    Randomly choose the shift policy.
    Return 'minus' for (agg - shift) mod 26, or 'plus' for (agg + shift) mod 26.
    """
    return random.choice(['minus', 'plus'])

def gen_weights(pair_size: int, mode: str):
    """
    Generate weights for 'weighted' mode:
    - Ensure the last weight is coprime with 26 to guarantee invertibility.
    - Other weights can be any 0..25 to enrich variety.
    For non-weighted modes, return [].
    """
    if mode != 'weighted':
        return []
    if pair_size <= 0:
        raise ValueError("pair_size must be positive")
    invertible = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
    ws = [random.randint(0, 25) for _ in range(max(0, pair_size - 1))]
    ws.append(random.choice(invertible))
    return ws

def agg_values(indices: List[int], mode: str, weights: Optional[List[int]], alt_start: int = 0) -> int:
    """Aggregate a list of indices with mode in {'sum','alt','weighted'}, alt_start controls the starting sign for 'alt'."""
    if mode == 'sum':
        total = 0
        for v in indices:
            total += v
        return total
    elif mode == 'alt':
        if alt_start not in (0, 1):
            raise ValueError("alt_start must be 0 or 1")
        total = 0
        for i, v in enumerate(indices):
            total += v if ((i + alt_start) % 2 == 0) else -v
        return total
    elif mode == 'weighted':
        if not weights or len(weights) != len(indices):
            raise ValueError("weights must be provided and match pair_size for weighted mode")
        total = 0
        for w, v in zip(weights, indices):
            total += w * v
        return total
    else:
        raise ValueError("unknown mode")

def mod_inv(a: int, m: int = 26) -> int:
    """Return multiplicative inverse of a modulo m (if exists)."""
    a %= m
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    raise ValueError("no modular inverse for a under modulo m")

def pair_decrypt(cipher_text: str, pair_size: int, shift: int, mode: str = 'sum',
                 weights: Optional[List[int]] = None, alt_start: int = 0, shift_policy: str = 'minus') -> str:
    """
    Decryption pipeline:
    - Remove non-letters and uppercase
    - Split into groups of length pair_size
    - Map A-Z to 0-25
    - Aggregate per group by mode
    - Apply shift policy: minus => (agg - shift) % 26, plus => (agg + shift) % 26
    - Map back to letters and concatenate
    """
    if pair_size <= 0:
        raise ValueError("pair_size must be a positive integer")
    groups = split_pairs(cipher_text, pair_size)
    out = []
    for g in groups:
        vals = [IDX[ch] for ch in g]
        agg = agg_values(vals, mode, weights, alt_start)
        if shift_policy == 'minus':
            p = (agg - int(shift)) % 26
        else:
            p = (agg + int(shift)) % 26
        out.append(ALPHA[p])
    return ''.join(out)

def generate_plaintext(pair_count: int) -> str:
    """
    Generate a non-trivial plaintext of length pair_count:
    - At least two distinct letters
    - Contains at least one vowel and one consonant
    """
    if pair_count <= 0:
        raise ValueError("pair_count must be positive")
    for _ in range(1000):
        s = ''.join(random.choice(ALPHA) for _ in range(pair_count))
        if len(set(s)) >= 2 and any(c in VOWELS for c in s) and any(c not in VOWELS for c in s):
            return s
    base = random.choice(list(VOWELS))
    s_list = [base] * pair_count
    s_list[random.randrange(pair_count)] = random.choice([c for c in ALPHA if c != base and c not in VOWELS])
    return ''.join(s_list)

def encode_from_plain(plain_text: str, pair_size: int, shift: int, mode: str,
                      weights: Optional[List[int]], alt_start: int, shift_policy: str):
    """
    Encode plaintext back into a clean cipher (letters only) so that decoding yields the plaintext.
    For each letter P, construct a group of length pair_size satisfying the chosen aggregation and shift policy.
    """
    if pair_size <= 0:
        raise ValueError("pair_size must be positive")
    if mode not in ('sum', 'alt', 'weighted'):
        raise ValueError("invalid mode")
    if mode == 'weighted':
        if not weights or len(weights) != pair_size:
            raise ValueError("weights length must equal pair_size for weighted mode")
        coeff_x = weights[-1] % 26
        if (coeff_x % 2 == 0) or (coeff_x % 13 == 0):
            raise ValueError("last weight must be coprime to 26")
        inv_coeff = mod_inv(coeff_x, 26)
    groups = []
    for ch in plain_text:
        target = IDX[ch]
        pre = [random.randint(0, 25) for _ in range(max(0, pair_size - 1))]
        if mode == 'sum':
            pre_agg = 0
            for v in pre:
                pre_agg += v
            if shift_policy == 'minus':
                rhs = (target + shift - pre_agg) % 26
                x = rhs
            else:
                rhs = (target - shift - pre_agg) % 26
                x = rhs
        elif mode == 'alt':
            s_last = 1 if (((pair_size - 1) + alt_start) % 2 == 0) else -1
            pre_agg = 0
            for i, v in enumerate(pre):
                pre_agg += v if ((i + alt_start) % 2 == 0) else -v
            base = (target - pre_agg) % 26
            if shift_policy == 'minus':
                rhs = (base + shift) % 26
            else:
                rhs = (base - shift) % 26
            if s_last == 1:
                x = rhs
            else:
                x = (rhs * 25) % 26
        else:  # weighted
            pre_agg = 0
            for w, v in zip(weights[:-1], pre):
                pre_agg += w * v
            base = (target - pre_agg) % 26
            if shift_policy == 'minus':
                rhs = (base + shift) % 26
            else:
                rhs = (base - shift) % 26
            x = (rhs * inv_coeff) % 26
        grp = ''.join(ALPHA[v] for v in pre) + ALPHA[x]
        groups.append(grp)
    return ''.join(groups)

def random_noise_mode() -> str:
    """Randomly choose noise mode."""
    return random.choices(['none', 'sprinkle', 'chunk'], weights=[3, 4, 3], k=1)[0]

def choose_noise_count(total_len: int) -> int:
    """Choose a reasonable noise insertion count based on total length."""
    if total_len <= 0:
        return 0
    upper = min(10, max(1, total_len // 4))
    return random.randint(0, upper)

def add_noise(core: str, mode: str, count: int) -> str:
    """
    Insert non-letter noise into the clean cipher:
    - none: return core
    - sprinkle: insert 'count' single noise chars at random positions
    - chunk: insert 'count' small chunks (1-3 chars) at random boundaries
    Non-letters are digits and safe punctuation; decoding will ignore them.
    """
    if count <= 0 or mode == 'none':
        return core
    noise_pool = '0123456789-_=+*/#@!~'
    s = list(core)
    if mode == 'sprinkle':
        for _ in range(count):
            pos = random.randint(0, len(s))
            s.insert(pos, random.choice(noise_pool))
        return ''.join(s)
    elif mode == 'chunk':
        for _ in range(count):
            chunk_len = random.randint(1, 3)
            chunk = ''.join(random.choice(noise_pool) for _ in range(chunk_len))
            pos = random.randint(0, len(s))
            s[pos:pos] = list(chunk)
        return ''.join(s)
    else:
        return core

def gen_random_upper(n: int) -> str:
    """Generate a random uppercase string of length n."""
    if n <= 0:
        raise ValueError("n must be positive")
    return ''.join(random.choice(ALPHA) for _ in range(n))

def generate_rule_desc(mode: str, pair_size: int, shift: int,
                       weights_desc, alt_start: int, shift_policy: str) -> str:
    """
    Produce a human-friendly Chinese description of the current rule pack with varied templates.
    Avoid curly braces to comply with YAML desc constraints.
    """
    sp_txt = '减去偏移' if shift_policy == 'minus' else '加上偏移'
    alt_txt = '先加再按加减交替' if alt_start == 0 else '先减再按加减交替'
    if mode == 'weighted' and isinstance(weights_desc, list) and len(weights_desc) == pair_size:
        wtxt = f'使用长度为 {pair_size} 的权重向量 {weights_desc} 做加权相加'
    else:
        wtxt = '不使用权重'
    templates = []
    templates.append(f'计算规则类型为 {mode} 若为 sum 则各字母索引相加 若为 alt 则{alt_txt}相加 若为 weighted 则{wtxt} 之后对聚合值{sp_txt} {shift} 并在二十六内取模')
    templates.append(f'本题采用 {mode} 规则 分组长度为 {pair_size} 若是交替规则则{alt_txt} 权重配置为 {weights_desc if mode == "weighted" else "不适用"} 聚合值与偏移关系为{sp_txt} {shift} 并以二十六为模映射回字母')
    templates.append(f'模式 {mode} 下先计算每组的聚合值 sum 为索引总和 alt 为{alt_txt} weighted 为权重加权求和 之后{sp_txt} {shift} 再对二十六取模得到组字母')
    return random.choice(templates)

def group_aggregates(cipher_text: str, pair_size: int, mode: str, weights: Optional[List[int]], alt_start: int) -> List[int]:
    """
    Compute each group's aggregate BEFORE applying shift, reduced mod 26.
    """
    groups = split_pairs(cipher_text, pair_size)
    res = []
    for g in groups:
        vals = [IDX[ch] for ch in g]
        agg = agg_values(vals, mode, weights, alt_start) % 26
        res.append(agg)
    return res

def check_uniqueness(cipher_text: str, pair_size: int, shift: int, mode: str,
                     weights: Optional[List[int]], alt_start: int, shift_policy: str, plain_text: str) -> bool:
    """
    Verify that decoding under the given parameters yields exactly the provided plaintext.
    Deterministic mapping from groups to letters guarantees uniqueness.
    """
    decoded = pair_decrypt(cipher_text, pair_size, shift, mode, weights, alt_start, shift_policy)
    if decoded != plain_text:
        return False
    groups = split_pairs(cipher_text, pair_size)
    if len(groups) != len(plain_text):
        return False
    return all(ch in ALPHA for ch in decoded)

def validate_aggregates(cipher_text: str, pair_size: int, shift: int, mode: str,
                        weights: Optional[List[int]], alt_start: int, shift_policy: str, plain_text: str) -> bool:
    """
    Validate that the aggregate list (pre-shift, already reduced modulo 26) is consistent with the plaintext under the shift policy.
    """
    aggs = group_aggregates(cipher_text, pair_size, mode, weights, alt_start)
    if len(aggs) != len(plain_text):
        return False
    for a, ch in zip(aggs, plain_text):
        if shift_policy == 'minus':
            p = (a - shift) % 26
        else:
            p = (a + shift) % 26
        if ALPHA[p] != ch:
            return False
    return True

# ----------- New helpers for cleaner parameter presentation -----------

def alt_start_text(alt_start: int) -> str:
    """Return '先加' or '先减' for alt mode starting sign."""
    return '先加' if alt_start == 0 else '先减'

def weights_to_label(mode: str, weights: Optional[List[int]], pair_size: int) -> str:
    """Return weights as a bracketed number list for weighted mode, otherwise '不适用'."""
    if mode == 'weighted' and isinstance(weights, list) and len(weights) == pair_size:
        return '[' + ', '.join(str(x) for x in weights) + ']'
    return '不适用'

def build_param_desc(mode: str, shift_policy: str, shift: int, alt_start: int,
                     weights: Optional[List[int]], pair_size: int) -> str:
    """
    Build a compact Chinese parameter summary string with no quotes and no curly braces.
    Example: 模式 sum 偏移策略 减去偏移 偏移量 7 交替起点 先加 权重 不适用 分组长度 3
    """
    sp = '减去偏移' if shift_policy == 'minus' else '加上偏移'
    alt_txt = alt_start_text(alt_start) if mode == 'alt' else '不适用'
    wtxt = weights_to_label(mode, weights, pair_size)
    return f'模式 {mode} 偏移策略 {sp} 偏移量 {shift} 交替起点 {alt_txt} 权重 {wtxt} 分组长度 {pair_size}'

# ----------- Formatting helpers for answers (to avoid built-ins in YAML formulas) -----------

def format_groups(groups: List[str]) -> str:
    """
    Format a list of group strings like ['AB','CD'] into '(AB, CD)'.
    """
    return '(' + ', '.join(groups) + ')'

def format_tuple(values: List[int]) -> str:
    """
    Format a list of ints like [1,2,3] into '(1, 2, 3)'.
    """
    return '(' + ', '.join(str(v) for v in values) + ')'

# ----------- New assertion helpers to avoid Python built-ins in YAML -----------

def group_count_equals(cipher_text: str, pair_size: int, pair_count: int) -> bool:
    """
    Check if the number of groups equals pair_count.
    """
    groups = split_pairs(cipher_text, pair_size)
    return len(groups) == pair_count

def check_groups_shape(cipher_text: str, pair_size: int, pair_count: int) -> bool:
    """
    Check if group count equals pair_count and every group's length equals pair_size.
    """
    groups = split_pairs(cipher_text, pair_size)
    if len(groups) != pair_count:
        return False
    for g in groups:
        if len(g) != pair_size:
            return False
    return True

def verify_q1(cipher_text: str, pair_size: int, shift: int, mode: str,
              weights: Optional[List[int]], alt_start: int, shift_policy: str,
              plain_text: str, pair_count: int) -> bool:
    """
    Verify Q1 correctness without exposing Python built-ins in YAML:
    - group count equals pair_count
    - decoding result equals plaintext
    - uniqueness holds under given parameters
    """
    if not group_count_equals(cipher_text, pair_size, pair_count):
        return False
    return check_uniqueness(cipher_text, pair_size, shift, mode, weights, alt_start, shift_policy, plain_text)