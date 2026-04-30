# filename: cipher_2_7.py
import random
import string
from typing import List, Dict, Any

# =========================
# Basic generators
# =========================
def gen_upper_alnum(n: int) -> str:
    """
    Generate a random uppercase alnum string of length n.
    Ensure at least one letter and one digit for richer rule interaction.
    """
    length = max(2, int(n))
    letters = string.ascii_uppercase
    digits = string.digits
    # Guarantee at least one letter and one digit
    core = random.choice(letters) + random.choice(digits)
    pool = letters + digits
    rest = ''.join(random.choice(pool) for _ in range(length - 2))
    s = list(core + rest)
    random.shuffle(s)
    return ''.join(s)

# =========================
# Low-level helpers
# =========================
def _shift_char_letter(c: str, k: int) -> str:
    if 'A' <= c <= 'Z':
        base = ord('A')
        return chr((ord(c) - base + (k % 26)) % 26 + base)
    return c

def _shift_char_digit(c: str, d: int) -> str:
    if '0' <= c <= '9':
        return str((ord(c) - ord('0') + (d % 10)) % 10)
    return c

def _is_prime(x: int) -> bool:
    if x < 2:
        return False
    if x % 2 == 0:
        return x == 2
    i = 3
    while i * i <= x:
        if x % i == 0:
            return False
        i += 2
    return True

# =========================
# Step implementations (all bijective)
# =========================
def _step_reverse(s: str) -> str:
    return s[::-1]

def _step_shift_letters(s: str, k: int) -> str:
    return ''.join(_shift_char_letter(ch, k) for ch in s)

def _step_shift_digits(s: str, d: int) -> str:
    return ''.join(_shift_char_digit(ch, d) for ch in s)

def _step_shift_letters_idx(s: str, a: int, b: int) -> str:
    # shift letters at index i by a*i + b
    out = []
    for i, ch in enumerate(s):
        if 'A' <= ch <= 'Z':
            out.append(_shift_char_letter(ch, a * i + b))
        else:
            out.append(ch)
    return ''.join(out)

def _step_shift_digits_idx(s: str, a: int, b: int) -> str:
    # shift digits at index i by a*i + b
    out = []
    for i, ch in enumerate(s):
        if '0' <= ch <= '9':
            out.append(_shift_char_digit(ch, a * i + b))
        else:
            out.append(ch)
    return ''.join(out)

def _step_rotate_blocks(s: str, m: int, r: int) -> str:
    """
    Split s into blocks of size m; rotate each block right by r.
    Last incomplete block is rotated by r as well.
    """
    if m <= 1:
        return s
    out = []
    for i in range(0, len(s), m):
        block = s[i:i + m]
        L = len(block)
        if L <= 1:
            out.append(block)
        else:
            rr = ((r % L) + L) % L
            if rr == 0:
                out.append(block)
            else:
                out.append(block[-rr:] + block[:-rr])
    return ''.join(out)

def _step_swap_halves(s: str) -> str:
    n = len(s)
    left = n // 2
    return s[left:] + s[:left]

def _rail_fence_zigzag(s: str, rows: int) -> str:
    """
    Rail-fence style zigzag with given rows.
    rows in [2, n-1] gives nontrivial permutation.
    """
    n = len(s)
    r = int(rows)
    if r <= 1 or r >= n:
        return s
    rails: List[List[str]] = [[] for _ in range(r)]
    cur = 0
    step = 1
    for ch in s:
        rails[cur].append(ch)
        if cur == 0:
            step = 1
        elif cur == r - 1:
            step = -1
        cur += step
    return ''.join(''.join(row) for row in rails)

def _step_swap_prime_mirror(s: str) -> str:
    """
    For prime indices i, swap s[i] with s[n-1-i] if i < n-1-i. Deterministic permutation.
    """
    n = len(s)
    arr = list(s)
    for i in range(n):
        j = n - 1 - i
        if i < j and _is_prime(i):
            arr[i], arr[j] = arr[j], arr[i]
    return ''.join(arr)

# =========================
# Public legacy function
# =========================
def mars_cipher(plaintext: str, shift_k: int) -> str:
    if not isinstance(plaintext, str):
        plaintext = str(plaintext)
    rev = _step_reverse(plaintext)
    return _step_shift_letters(rev, int(shift_k))

# =========================
# Scheme generator and applier
# =========================
def gen_cipher_scheme(plain_len: int, base_shift: int, digit_shift: int, block_size: int, rule_count: int) -> Dict[str, Any]:
    """
    Generate a random encryption scheme as an ordered list of bijective steps.
    Enforced:
      - at least 2 permutation steps
      - at least 2 transform steps
      - at least 1 letter-related transform and 1 digit-related transform
    Allowed steps:
      - reverse
      - shift_letters with param k
      - shift_digits with param d
      - shift_letters_idx with params a, b
      - shift_digits_idx with params a, b
      - rotate_blocks with params m, r
      - swap_halves
      - zigzag with rows R
      - swap_prime_mirror
    """
    n = max(2, int(plain_len))
    base_shift = int(base_shift)
    digit_shift = int(digit_shift)
    m = max(2, int(block_size))
    rc = max(4, min(int(rule_count), 7))

    # Random params derived and bounded
    aL = random.randint(1, 7)  # letter index slope
    bL = base_shift % 26
    aD = random.randint(1, 7)  # digit index slope
    bD = digit_shift % 10
    rot_r = random.randint(1, max(1, m - 1))
    rows = random.randint(2, max(2, min(6, n - 1)))

    # Candidate pools
    letter_transform_steps = [
        {'type': 'shift_letters', 'param': {'k': base_shift}},
        {'type': 'shift_letters_idx', 'param': {'a': aL, 'b': bL}},
    ]
    digit_transform_steps = [
        {'type': 'shift_digits', 'param': {'d': digit_shift}},
        {'type': 'shift_digits_idx', 'param': {'a': aD, 'b': bD}},
    ]
    permute_steps = [
        {'type': 'reverse'},
        {'type': 'rotate_blocks', 'param': {'m': m, 'r': rot_r}},
        {'type': 'swap_halves'},
        {'type': 'zigzag', 'param': {'rows': rows}},
        {'type': 'swap_prime_mirror'},
    ]

    random.shuffle(letter_transform_steps)
    random.shuffle(digit_transform_steps)
    random.shuffle(permute_steps)

    picked: List[Dict[str, Any]] = []
    # Enforce at least one letter-transform and one digit-transform
    picked.append(random.choice(letter_transform_steps))
    picked.append(random.choice(digit_transform_steps))
    # Enforce at least two distinct permutation steps
    perm_selected = []
    for st in permute_steps:
        if len(perm_selected) >= 2:
            break
        perm_selected.append(st)
    picked.extend(perm_selected[:2])

    # Fill remaining with distinct types
    def key_of(st: Dict[str, Any]) -> str:
        return st['type']

    all_candidates = letter_transform_steps + digit_transform_steps + permute_steps
    random.shuffle(all_candidates)
    used_types = set(key_of(x) for x in picked)
    for st in all_candidates:
        if len(picked) >= rc:
            break
        if key_of(st) not in used_types:
            picked.append(st)
            used_types.add(key_of(st))

    # Shuffle execution order
    random.shuffle(picked)
    return {'steps': picked}

def apply_scheme(plaintext: str, scheme: Dict[str, Any]) -> str:
    """
    Apply the scheme steps in order to produce ciphertext.
    """
    s = plaintext if isinstance(plaintext, str) else str(plaintext)
    steps = scheme.get('steps', [])
    for st in steps:
        t = st.get('type')
        p = st.get('param', None)
        if t == 'reverse':
            s = _step_reverse(s)
        elif t == 'shift_letters':
            k = int(p.get('k')) if isinstance(p, dict) and 'k' in p else int(p if p is not None else 0)
            s = _step_shift_letters(s, k)
        elif t == 'shift_digits':
            d = int(p.get('d')) if isinstance(p, dict) and 'd' in p else int(p if p is not None else 0)
            s = _step_shift_digits(s, d)
        elif t == 'shift_letters_idx':
            a = int(p.get('a')); b = int(p.get('b'))
            s = _step_shift_letters_idx(s, a, b)
        elif t == 'shift_digits_idx':
            a = int(p.get('a')); b = int(p.get('b'))
            s = _step_shift_digits_idx(s, a, b)
        elif t == 'rotate_blocks':
            m = int(p.get('m')); r = int(p.get('r'))
            s = _step_rotate_blocks(s, m, r)
        elif t == 'swap_halves':
            s = _step_swap_halves(s)
        elif t == 'zigzag':
            rows = int(p.get('rows'))
            s = _rail_fence_zigzag(s, rows)
        elif t == 'swap_prime_mirror':
            s = _step_swap_prime_mirror(s)
        else:
            # Unknown step, treat as no-op
            s = s
    return s

# =========================
# Human readable scheme description
# =========================
def render_scheme_desc(scheme: Dict[str, Any], plain_len: int) -> str:
    """
    Render human-friendly rule descriptions without quotes.
    Use explicit newline markers \\n and explain index base where needed.
    """
    lines: List[str] = []
    steps = scheme.get('steps', [])
    n = int(plain_len)
    lines.append(f"说明 本题中字符位置索引从左到右以0开始 字母在字母表内循环 数字在数字序列内循环 非对应字符保持不变")
    lines.append(f"记 n 为字符串长度 等于 {n}")
    for idx, st in enumerate(steps, start=1):
        t = st.get('type')
        p = st.get('param', None)
        if t == 'reverse':
            lines.append(f"步骤{idx} 将整个字符串反转")
        elif t == 'shift_letters':
            k = int(p.get('k'))
            lines.append(f"步骤{idx} 将每个英文字母在字母表中向后循环移动 {k} 位 非字母字符保持不变")
        elif t == 'shift_digits':
            d = int(p.get('d'))
            lines.append(f"步骤{idx} 将每个数字在数字序列中向后循环移动 {d} 位 非数字字符保持不变")
        elif t == 'shift_letters_idx':
            a = int(p.get('a')); b = int(p.get('b'))
            lines.append(f"步骤{idx} 对位置索引为 i 的英文字母向后循环移动 a乘i加b 位 其中 a等于 {a} b等于 {b} i 的取值范围为 0 到 n减1 非字母字符保持不变")
        elif t == 'shift_digits_idx':
            a = int(p.get('a')); b = int(p.get('b'))
            lines.append(f"步骤{idx} 对位置索引为 i 的数字向后循环移动 a乘i加b 位 其中 a等于 {a} b等于 {b} i 的取值范围为 0 到 n减1 非数字字符保持不变")
        elif t == 'rotate_blocks':
            m = int(p.get('m')); r = int(p.get('r'))
            lines.append(f"步骤{idx} 将字符串按每块 {m} 个字符分块 每块整体向右循环移动 {r} 位 最后一块即使不满也同样处理")
        elif t == 'swap_halves':
            left = n // 2
            right = n - left
            lines.append(f"步骤{idx} 将字符串左右两部分交换 左半部分为前 {left} 个字符 右半部分为后 {right} 个字符")
        elif t == 'zigzag':
            rows = int(p.get('rows'))
            lines.append(f"步骤{idx} 按 {rows} 行进行之字形重排 即沿着从上到下再到上往返轨迹依次放置字符 然后按行依次读出")
        elif t == 'swap_prime_mirror':
            lines.append(f"步骤{idx} 对所有素数索引 i 将位置 i 与位置 n减1减i 进行交换 仅当 i 小于 n减1减i 时交换 n表示字符串长度")
        else:
            lines.append(f"步骤{idx} 未知操作 跳过")
    return "\\n".join(lines)

# =========================
# Uniqueness validator
# =========================
def _is_step_bijective_signature(st: Dict[str, Any], n: int) -> bool:
    """
    Quick signature validation of a single step parameters to be structurally bijective.
    """
    t = st.get('type')
    p = st.get('param', None)
    if t in ('reverse', 'swap_halves', 'swap_prime_mirror'):
        return True
    if t == 'rotate_blocks':
        if not isinstance(p, dict):
            return False
        m = int(p.get('m', 0)); r = int(p.get('r', 0))
        return m >= 2 and r != 0
    if t == 'zigzag':
        if not isinstance(p, dict):
            return False
        rows = int(p.get('rows', 0))
        return 2 <= rows <= n - 1
    if t == 'shift_letters':
        if not isinstance(p, dict):
            return False
        return True
    if t == 'shift_digits':
        if not isinstance(p, dict):
            return False
        return True
    if t == 'shift_letters_idx':
        if not isinstance(p, dict):
            return False
        return True
    if t == 'shift_digits_idx':
        if not isinstance(p, dict):
            return False
        return True
    return False

def validate_scheme_uniqueness(plain_len: int, scheme: Dict[str, Any]) -> bool:
    """
    Check scheme structural validity and empirical injectivity on random samples.
    Returns True if:
      - All steps are of allowed types with valid parameters
      - Steps count >= 4
      - At least 2 permutation steps and 2 transform steps
      - At least 1 letter-related transform and 1 digit-related transform
      - Randomized collision test on 200 inputs finds no collisions
    """
    n = max(2, int(plain_len))
    steps = scheme.get('steps', [])
    if not isinstance(steps, list) or len(steps) < 4:
        return False
    # Structural check
    for st in steps:
        if not _is_step_bijective_signature(st, n):
            return False

    # Category checks
    perm_types = {'reverse', 'rotate_blocks', 'swap_halves', 'zigzag', 'swap_prime_mirror'}
    trans_types = {'shift_letters', 'shift_digits', 'shift_letters_idx', 'shift_digits_idx'}
    letter_types = {'shift_letters', 'shift_letters_idx'}
    digit_types = {'shift_digits', 'shift_digits_idx'}

    perm_cnt = sum(1 for st in steps if st.get('type') in perm_types)
    trans_cnt = sum(1 for st in steps if st.get('type') in trans_types)
    letter_cnt = sum(1 for st in steps if st.get('type') in letter_types)
    digit_cnt = sum(1 for st in steps if st.get('type') in digit_types)

    if perm_cnt < 1 or trans_cnt < 1:
        return False
    if len(steps) >= 4 and (perm_cnt < 2 or trans_cnt < 2):
        return False
    if letter_cnt < 1 or digit_cnt < 1:
        return False

    # Empirical collision test
    seen = {}
    def make_candidate(k: int) -> str:
        letters = string.ascii_uppercase
        digits = string.digits
        s = [random.choice(letters), random.choice(digits)]
        pool = letters + digits
        while len(s) < n:
            s.append(random.choice(pool))
        random.shuffle(s)
        return ''.join(s)

    for _ in range(200):
        x = make_candidate(_)
        y = apply_scheme(x, scheme)
        if y in seen and seen[y] != x:
            return False
        seen[y] = x
    return True

# =========================
# Extra validator for answer charset
# =========================
def is_upper_alnum(s: str) -> bool:
    """
    Check all characters are uppercase letters or digits and s is not empty.
    """
    if not isinstance(s, str) or len(s) == 0:
        return False
    for ch in s:
        if not (('A' <= ch <= 'Z') or ('0' <= ch <= '9')):
            return False
    return True