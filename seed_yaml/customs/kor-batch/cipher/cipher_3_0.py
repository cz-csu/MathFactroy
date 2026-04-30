# filename: cipher_3_0.py
import re
import random
from typing import Dict, List, Tuple

_GROUPS: List[str] = [
    'ABC',   # 3 letters
    'DEF',   # 3 letters
    'GHI',   # 3 letters
    'JKL',   # 3 letters
    'MNO',   # 3 letters
    'PQRS',  # 4 letters
    'TUV',   # 3 letters
    'WXYZ'   # 4 letters
]

_DIGITS: List[str] = ['2', '3', '4', '5', '6', '7', '8', '9']


def generate_layout() -> Dict[str, str]:
    """
    Randomly assign digits 2-9 to the 8 letter groups and produce
    a mapping from each uppercase letter A-Z to a code 'd^k',
    where d is the assigned digit of its group and k is the 1-based index.
    """
    digits = _DIGITS[:]
    random.shuffle(digits)
    layout: Dict[str, str] = {}
    for group_idx, letters in enumerate(_GROUPS):
        d = digits[group_idx]
        for pos, ch in enumerate(letters, start=1):
            layout[ch] = f'{d}^{pos}'
    return layout


def layout_to_desc(layout: Dict[str, str]) -> str:
    """
    Render the mapping table as a space-separated string in alphabetical order.
    Example: 'A=2^1 B=2^2 C=2^3 ... Z=9^4'
    """
    parts = []
    for code in range(ord('A'), ord('Z') + 1):
        ch = chr(code)
        parts.append(f'{ch}={layout[ch]}')
    return ' '.join(parts)


def pick_separator() -> str:
    """
    Randomly choose a separator from ['', '-', '|', ':'].
    """
    return random.choice(['', '-', '|', ':'])


def sep_to_desc(sep: str) -> str:
    """
    Human-readable description for separator rule.
    """
    return '无分隔符' if sep == '' else f'使用分隔符 {sep}'


def gen_plaintext(n: int) -> str:
    """
    Generate a random uppercase plaintext of length n from A-Z.
    """
    return ''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(n))


def _invert_layout(layout: Dict[str, str]) -> Dict[str, str]:
    """
    Build code -> letter dict from layout.
    """
    return {v: k for k, v in layout.items()}


def _tokenize(ciphertext: str, separator: str) -> List[str]:
    """
    Tokenize ciphertext into code tokens:
    - If separator is non-empty, split by separator.
    - If separator is empty, use regex to scan consecutively for pattern ([2-9])^([1-4]).
    Raise ValueError if un-tokenizable segments exist.
    """
    if separator != '':
        tokens = ciphertext.split(separator)
        for t in tokens:
            if not re.fullmatch(r'[2-9]\^[1-4]', t):
                raise ValueError('Invalid token in separated ciphertext')
        return tokens
    # No separator: scan with regex
    pattern = re.compile(r'([2-9])\^([1-4])')
    tokens = []
    pos = 0
    n = len(ciphertext)
    while pos < n:
        m = pattern.match(ciphertext, pos)
        if not m:
            raise ValueError(f'Invalid ciphertext at position {pos}')
        tokens.append(f'{m.group(1)}^{m.group(2)}')
        pos = m.end()
    return tokens


def encrypt_multitap(plaintext: str, layout: Dict[str, str], separator: str) -> str:
    """
    Encrypt uppercase plaintext using the provided layout and join with separator.
    """
    tokens = []
    for ch in plaintext:
        if ch in layout:
            tokens.append(layout[ch])
        else:
            tokens.append(ch)
    if separator == '':
        return ''.join(tokens)
    return separator.join(tokens)


def gen_ciphertext_from_layout(plaintext: str, layout: Dict[str, str], separator: str) -> str:
    """
    Helper that encrypts plaintext using the given layout.
    """
    return encrypt_multitap(plaintext, layout, separator)


def decrypt_multitap(ciphertext: str, layout: Dict[str, str], separator: str) -> str:
    """
    Decrypt ciphertext to uppercase letters using layout and separator rule.
    """
    code_to_letter = _invert_layout(layout)
    tokens = _tokenize(ciphertext, separator)
    letters = []
    for tk in tokens:
        if tk not in code_to_letter:
            raise ValueError('Token not in layout')
        letters.append(code_to_letter[tk])
    return ''.join(letters)


def decrypt_reverse_groups(ciphertext: str, layout: Dict[str, str], separator: str) -> str:
    """
    Reverse the order of encoding groups, then decrypt using the layout.
    """
    code_to_letter = _invert_layout(layout)
    tokens = _tokenize(ciphertext, separator)
    tokens.reverse()
    letters = []
    for tk in tokens:
        if tk not in code_to_letter:
            raise ValueError('Token not in layout')
        letters.append(code_to_letter[tk])
    return ''.join(letters)


def count_groups(ciphertext: str, separator: str) -> int:
    """
    Count the number of encoding groups under the separator rule.
    Ensures full tokenization with validation.
    """
    return len(_tokenize(ciphertext, separator))


def compute_length(s: str) -> int:
    """
    Return the length of the given string.
    """
    return len(s)


# ---- Advanced helpers for uniqueness, checksum, and mirror-position logic ----

def get_group_lengths(layout: Dict[str, str]) -> Dict[str, int]:
    """
    From layout letter -> 'd^k', compute the group length per digit.
    """
    lens: Dict[str, int] = {}
    for code in layout.values():
        d, k = code.split('^')
        kk = int(k)
        if d not in lens or kk > lens[d]:
            lens[d] = kk
    return lens


def group_lengths_to_desc(layout: Dict[str, str]) -> str:
    """
    Render group lengths in a human-readable compact form like '2组长4 3组长3 4组长3 5组长4 6组长3 7组长3 8组长3 9组长3'
    """
    gl = get_group_lengths(layout)
    # Order by digit 2..9
    parts = []
    for d in _DIGITS:
        parts.append(f'{d}组长{gl[d]}')
    return ' '.join(parts)


def verify_bijective(layout: Dict[str, str]) -> bool:
    """
    Verify that the layout is bijective between 26 letters and 26 codes,
    and all codes are well-formed and consistent with group lengths.
    """
    if len(layout) != 26:
        return False
    codes = list(layout.values())
    if len(set(codes)) != 26:
        return False
    for c in codes:
        if not re.fullmatch(r'[2-9]\^[1-4]', c):
            return False
    gl = get_group_lengths(layout)
    for c in codes:
        d, k = c.split('^')
        kk = int(k)
        if d not in gl or kk < 1 or kk > gl[d]:
            return False
    return True


def unique_tokenization(ciphertext: str, separator: str) -> bool:
    """
    Verify ciphertext is tokenizable in the given rule and reconstructs identically.
    """
    try:
        toks = _tokenize(ciphertext, separator)
        if separator == '':
            reconstructed = ''.join(toks)
        else:
            reconstructed = separator.join(toks)
        return reconstructed == ciphertext
    except Exception:
        return False


def compute_checksum(ciphertext: str, separator: str) -> int:
    """
    Define checksum as sum over tokens of (digit + exponent) mod 10.
    """
    toks = _tokenize(ciphertext, separator)
    s = 0
    for tk in toks:
        d, k = tk.split('^')
        s += int(d) + int(k)
    return s % 10


def groups_and_checksum(ciphertext: str, separator: str) -> List[int]:
    """
    Return [group_count, checksum].
    """
    toks = _tokenize(ciphertext, separator)
    return [len(toks), compute_checksum(ciphertext, separator)]


def decrypt_mirror_positions(ciphertext: str, layout: Dict[str, str], separator: str) -> str:
    """
    Mirror each token's exponent within its digit group, then decode.
    If token is d^k, map to d^(L+1-k) where L is the group length of digit d.
    """
    code_to_letter = _invert_layout(layout)
    gl = get_group_lengths(layout)
    toks = _tokenize(ciphertext, separator)
    out_letters: List[str] = []
    for tk in toks:
        d, k = tk.split('^')
        L = gl[d]
        new_k = L + 1 - int(k)
        new_code = f'{d}^{new_k}'
        if new_code not in code_to_letter:
            raise ValueError('Mirrored token not in layout')
        out_letters.append(code_to_letter[new_code])
    return ''.join(out_letters)


def mirror_plaintext(plaintext: str, layout: Dict[str, str]) -> str:
    """
    For each letter, mirror its position inside its digit group as per the layout.
    """
    code_to_letter = _invert_layout(layout)
    gl = get_group_lengths(layout)
    out: List[str] = []
    for ch in plaintext:
        code = layout[ch]
        d, k = code.split('^')
        L = gl[d]
        new_k = L + 1 - int(k)
        new_code = f'{d}^{new_k}'
        if new_code not in code_to_letter:
            raise ValueError('Mirrored code not in layout')
        out.append(code_to_letter[new_code])
    return ''.join(out)


def is_upper_letters(s: str) -> bool:
    """
    Check s is non-empty and consists only of A-Z.
    """
    if len(s) == 0:
        return False
    for ch in s:
        if ch < 'A' or ch > 'Z':
            return False
    return True


def verify_instance_uniqueness(layout: Dict[str, str], ciphertext: str, separator: str, ciphertext2: str) -> bool:
    """
    Global quick check that the current instance is well-formed and uniquely interpretable:
    - Layout is bijective and consistent.
    - Both ciphertexts are uniquely tokenizable under the separator rule.
    """
    if not verify_bijective(layout):
        return False
    if not unique_tokenization(ciphertext, separator):
        return False
    if not unique_tokenization(ciphertext2, separator):
        return False
    return True


# ---- New composite operations for deeper logic ----

def decrypt_reverse_then_mirror(ciphertext: str, layout: Dict[str, str], separator: str) -> str:
    """
    First reverse the tokens, then mirror positions within each digit group, then decrypt.
    """
    gl = get_group_lengths(layout)
    code_to_letter = _invert_layout(layout)
    toks = _tokenize(ciphertext, separator)
    toks.reverse()
    out_letters: List[str] = []
    for tk in toks:
        d, k = tk.split('^')
        L = gl[d]
        new_k = L + 1 - int(k)
        new_code = f'{d}^{new_k}'
        if new_code not in code_to_letter:
            raise ValueError('Mirrored token not in layout after reverse')
        out_letters.append(code_to_letter[new_code])
    return ''.join(out_letters)


def shift_positions(ciphertext: str, layout: Dict[str, str], separator: str, offset: int) -> List[str]:
    """
    Shift each token's exponent k to ((k-1 + offset) mod L) + 1 within its digit group size L.
    Return the shifted token list (not joined).
    """
    gl = get_group_lengths(layout)
    toks = _tokenize(ciphertext, separator)
    shifted: List[str] = []
    for tk in toks:
        d, k = tk.split('^')
        L = gl[d]
        new_k = ((int(k) - 1 + offset) % L) + 1
        shifted.append(f'{d}^{new_k}')
    return shifted


def decrypt_shift_by_checksum(ciphertext_to_transform: str, layout: Dict[str, str], separator: str, base_ciphertext: str) -> str:
    """
    Compute checksum of base_ciphertext, shift positions of ciphertext_to_transform by this offset, then decrypt.
    """
    offset = compute_checksum(base_ciphertext, separator)
    shifted_tokens = shift_positions(ciphertext_to_transform, layout, separator, offset)
    if separator == '':
        shifted_cipher = ''.join(shifted_tokens)
    else:
        shifted_cipher = separator.join(shifted_tokens)
    return decrypt_multitap(shifted_cipher, layout, separator)


# ---- Bracketed answer helpers (used by YAML as custom_operator) ----

def wrap_brackets(s: str) -> str:
    """
    Return the standardized bracketed answer string: '[[<s>]]'.
    """
    return f'[[{s}]]'


def unwrap_brackets(s: str) -> str:
    """
    Remove the outermost standardized brackets if present.
    """
    if s.startswith('[[') and s.endswith(']]'):
        return s[2:-2]
    return s


def wrap_brackets_pair(g: int, c: int) -> str:
    """
    Return the standardized bracketed pair: '[[g, c]]'.
    """
    return f'[[{g}, {c}]]'