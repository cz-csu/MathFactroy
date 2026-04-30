# filename: cipher_8_6.py
import random
from typing import List

def _is_upper_letter(c: str) -> bool:
    return isinstance(c, str) and len(c) == 1 and 'A' <= c <= 'Z'

def randint_inclusive(lo: int, hi: int) -> int:
    """
    Inclusive randint helper.
    """
    if lo > hi:
        lo, hi = hi, lo
    return random.randint(lo, hi)

def gen_random_key(length: int) -> str:
    """
    Generate an uppercase A-Z key of given length with at least two distinct letters.
    """
    if length < 2:
        length = 2
    letters = [chr(ord('A') + i) for i in range(26)]
    while True:
        k = ''.join(random.choice(letters) for _ in range(length))
        if len(set(k)) >= 2:
            return k

def mars_gen_plaintext(length: int, include_nonletters: bool, separators_pool=None) -> str:
    """
    Generate a plaintext consisting of A-Z uppercase letters and optional non-letter characters.
    Guarantees at least one A-Z letter.
    """
    if length < 1:
        length = 1
    letters = [chr(ord('A') + i) for i in range(26)]
    base = [random.choice(letters) for _ in range(length)]
    if len(set(base)) == 1 and length >= 2:
        base[0] = 'A'
        base[1] = 'B'
    if include_nonletters and length >= 6:
        if separators_pool is None or not isinstance(separators_pool, list) or len(separators_pool) == 0:
            separators_pool = ['-', ' ', ':']
        digits = [str(d) for d in range(10)]
        non_letter_choices = separators_pool + digits
        k = max(1, length // 6)
        positions = random.sample(range(length), k)
        for pos in positions:
            base[pos] = random.choice(non_letter_choices)
        if not any(_is_upper_letter(ch) for ch in base):
            base[random.randrange(length)] = random.choice(letters)
    return ''.join(base)

# -----------------------------
# Legacy basic Vigenère (consume, index_mode = 0)
# -----------------------------
def mars_encrypt_vigenere(plaintext: str, key: str, start_index: int) -> str:
    if not isinstance(plaintext, str) or not isinstance(key, str):
        return ''
    if not plaintext or not key:
        return ''
    pt = plaintext.upper()
    ky = key.upper()
    klen = len(ky)
    pos0 = (int(start_index) - 1) % klen
    res_chars: List[str] = []
    for i, c in enumerate(pt):
        k = ky[(pos0 + i) % klen]
        kval = ord(k) - ord('A')
        if _is_upper_letter(c):
            pval = ord(c) - ord('A')
            cval = (pval + kval) % 26
            res_chars.append(chr(cval + ord('A')))
        else:
            res_chars.append(c)
    return ''.join(res_chars)

def mars_decrypt_vigenere(ciphertext: str, key: str, start_index: int) -> str:
    if not isinstance(ciphertext, str) or not isinstance(key, str):
        return ''
    if not ciphertext or not key:
        return ''
    ct = ciphertext.upper()
    ky = key.upper()
    klen = len(ky)
    pos0 = (int(start_index) - 1) % klen
    res_chars: List[str] = []
    for i, c in enumerate(ct):
        k = ky[(pos0 + i) % klen]
        kval = ord(k) - ord('A')
        if _is_upper_letter(c):
            cval = ord(c) - ord('A')
            pval = (cval - kval) % 26
            res_chars.append(chr(pval + ord('A')))
        else:
            res_chars.append(c)
    return ''.join(res_chars)

# -----------------------------
# Parametric Vigenère: index_mode in {0,1}, nonletter_policy in {'consume','skip'}
# -----------------------------
def _val_from_char(c: str, index_mode: int) -> int:
    if index_mode == 0:
        return ord(c) - ord('A')
    else:
        return ord(c) - ord('A') + 1

def _char_from_val(v: int, index_mode: int) -> str:
    if index_mode == 0:
        v = v % 26
        return chr(v + ord('A'))
    else:
        v = ((v - 1) % 26) + 1
        return chr((v - 1) + ord('A'))

def mars_encrypt_vigenere_param(plaintext: str, key: str, start_index: int, index_mode: int, nonletter_policy: str) -> str:
    if not isinstance(plaintext, str) or not isinstance(key, str):
        return ''
    if not plaintext or not key:
        return ''
    pt = plaintext.upper()
    ky = key.upper()
    klen = len(ky)
    pos = (int(start_index) - 1) % klen
    res: List[str] = []
    for c in pt:
        if _is_upper_letter(c):
            k = ky[pos]
            kval = _val_from_char(k, index_mode)
            pval = _val_from_char(c, index_mode)
            if index_mode == 0:
                cval = (pval + kval) % 26
            else:
                cval = ((pval + kval - 1) % 26) + 1
            res.append(_char_from_val(cval, index_mode))
            pos = (pos + 1) % klen
        else:
            res.append(c)
            if nonletter_policy == 'consume':
                pos = (pos + 1) % klen
    return ''.join(res)

def mars_decrypt_vigenere_param(ciphertext: str, key: str, start_index: int, index_mode: int, nonletter_policy: str) -> str:
    if not isinstance(ciphertext, str) or not isinstance(key, str):
        return ''
    if not ciphertext or not key:
        return ''
    ct = ciphertext.upper()
    ky = key.upper()
    klen = len(ky)
    pos = (int(start_index) - 1) % klen
    res: List[str] = []
    for c in ct:
        if _is_upper_letter(c):
            k = ky[pos]
            kval = _val_from_char(k, index_mode)
            cval = _val_from_char(c, index_mode)
            if index_mode == 0:
                pval = (cval - kval) % 26
            else:
                pval = ((cval - kval - 1) % 26) + 1
            res.append(_char_from_val(pval, index_mode))
            pos = (pos + 1) % klen
        else:
            res.append(c)
            if nonletter_policy == 'consume':
                pos = (pos + 1) % klen
    return ''.join(res)

# -----------------------------
# Advanced scheduling: direction, flip on trigger
# -----------------------------
def gen_schedule_type(include_nonletters: bool) -> str:
    """
    Return 'none' or 'flip'. Flip is only possible if nonletters are included.
    """
    if include_nonletters and randint_inclusive(0, 1) == 1:
        return 'flip'
    return 'none'

def gen_start_dir() -> str:
    """
    Return initial direction: 'forward' or 'backward'
    """
    return 'forward' if randint_inclusive(0, 1) == 1 else 'backward'

def choose_flip_char(schedule_type: str, separators_pool=None) -> str:
    """
    Choose a single trigger char from separators_pool when schedule_type == 'flip'.
    Return '' when no flip is used.
    """
    if schedule_type != 'flip':
        return ''
    if separators_pool is None or not isinstance(separators_pool, list) or len(separators_pool) == 0:
        separators_pool = ['-', ' ', ':']
    # Ensure atomic one-char trigger, prefer separators; digits are not used as triggers here.
    choices = [c for c in separators_pool if isinstance(c, str) and len(c) == 1]
    if not choices:
        choices = ['-']
    return random.choice(choices)

def mars_gen_plaintext_adv(length: int, include_nonletters: bool, separators_pool=None,
                           schedule_type: str = 'none', flip_char: str = '') -> str:
    """
    Advanced plaintext generator. Ensures at least one letter and,
    if schedule_type == 'flip', ensures at least one flip_char appears.
    """
    s = mars_gen_plaintext(length, include_nonletters, separators_pool)
    if schedule_type == 'flip' and flip_char and len(s) > 0:
        if flip_char not in s:
            # Inject flip_char at a random non-letter-friendly position
            idx = random.randrange(len(s))
            s_list = list(s)
            s_list[idx] = flip_char
            # Ensure at least one letter remains
            if not any(_is_upper_letter(ch) for ch in s_list):
                # Force one letter somewhere
                letters = [chr(ord('A') + i) for i in range(26)]
                pos_letter = (idx + 1) % len(s_list)
                s_list[pos_letter] = random.choice(letters)
            s = ''.join(s_list)
    return s

def _advance_pos(pos: int, dir_sign: int, klen: int) -> int:
    return (pos + dir_sign) % klen

def mars_encrypt_vigenere_adv(plaintext: str, key: str, start_index: int,
                              index_mode: int, nonletter_policy: str,
                              schedule_type: str, flip_char: str, start_dir: str) -> str:
    """
    Advanced Vigenère encryption with:
    - index_mode in {0,1}
    - nonletter_policy in {'consume','skip'}
    - key direction forward or backward starting from start_index
    - optional direction flip when encountering flip_char in the stream
    """
    if not isinstance(plaintext, str) or not isinstance(key, str):
        return ''
    if not plaintext or not key:
        return ''
    pt = plaintext.upper()
    ky = key.upper()
    klen = len(ky)
    pos = (int(start_index) - 1) % klen
    dir_sign = 1 if start_dir == 'forward' else -1
    res: List[str] = []
    for c in pt:
        if _is_upper_letter(c):
            k = ky[pos]
            kval = _val_from_char(k, index_mode)
            pval = _val_from_char(c, index_mode)
            if index_mode == 0:
                cval = (pval + kval) % 26
            else:
                cval = ((pval + kval - 1) % 26) + 1
            res.append(_char_from_val(cval, index_mode))
            pos = _advance_pos(pos, dir_sign, klen)
        else:
            res.append(c)
            if nonletter_policy == 'consume':
                pos = _advance_pos(pos, dir_sign, klen)
        if schedule_type == 'flip' and flip_char and c == flip_char:
            dir_sign = -dir_sign
    return ''.join(res)

def mars_decrypt_vigenere_adv(ciphertext: str, key: str, start_index: int,
                              index_mode: int, nonletter_policy: str,
                              schedule_type: str, flip_char: str, start_dir: str) -> str:
    """
    Advanced Vigenère decryption. Mirrors mars_encrypt_vigenere_adv logic.
    """
    if not isinstance(ciphertext, str) or not isinstance(key, str):
        return ''
    if not ciphertext or not key:
        return ''
    ct = ciphertext.upper()
    ky = key.upper()
    klen = len(ky)
    pos = (int(start_index) - 1) % klen
    dir_sign = 1 if start_dir == 'forward' else -1
    res: List[str] = []
    for c in ct:
        if _is_upper_letter(c):
            k = ky[pos]
            kval = _val_from_char(k, index_mode)
            cval = _val_from_char(c, index_mode)
            if index_mode == 0:
                pval = (cval - kval) % 26
            else:
                pval = ((cval - kval - 1) % 26) + 1
            res.append(_char_from_val(pval, index_mode))
            pos = _advance_pos(pos, dir_sign, klen)
        else:
            res.append(c)
            if nonletter_policy == 'consume':
                pos = _advance_pos(pos, dir_sign, klen)
        if schedule_type == 'flip' and flip_char and c == flip_char:
            dir_sign = -dir_sign
    return ''.join(res)

def verify_uniqueness_adv(ciphertext: str, key: str, start_index: int,
                          index_mode: int, nonletter_policy: str,
                          schedule_type: str, flip_char: str, start_dir: str) -> bool:
    """
    Verify uniqueness and correctness by round-trip check.
    """
    dec = mars_decrypt_vigenere_adv(ciphertext, key, start_index, index_mode,
                                    nonletter_policy, schedule_type, flip_char, start_dir)
    if not isinstance(dec, str) or len(dec) != len(ciphertext or ''):
        return False
    enc = mars_encrypt_vigenere_adv(dec, key, start_index, index_mode,
                                    nonletter_policy, schedule_type, flip_char, start_dir)
    return enc == ciphertext