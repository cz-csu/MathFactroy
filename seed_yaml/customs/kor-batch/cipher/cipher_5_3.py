# file: cipher_5_7.py
import random
from typing import List, Tuple, Dict
from math import gcd

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
MOD = 26
# 允许的 a 值：与 26 互素
COPRIMES = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]


def _char_to_int(ch: str) -> int:
    """Map uppercase letter A..Z to 0..25."""
    return ord(ch) - ord('A')


def _int_to_char(n: int) -> str:
    """Map 0..25 to uppercase letter A..Z."""
    return chr((n % MOD) + ord('A'))


def affine_encrypt(text: str, a: int, b: int) -> str:
    """
    Affine cipher encryption: E(x) = (a*x + b) mod 26
    Only uppercase letters A..Z are processed; non-letters are passed through unchanged.
    """
    if not isinstance(text, str):
        raise ValueError('text must be a string')
    res_chars: List[str] = []
    for ch in text:
        up = ch.upper()
        if 'A' <= up <= 'Z':
            x = _char_to_int(up)
            y = (a * x + b) % MOD
            res_chars.append(_int_to_char(y))
        else:
            res_chars.append(ch)
    return ''.join(res_chars)


def gen_upper_text(n: int) -> str:
    """Generate a random uppercase string of length n. Only A..Z."""
    if not isinstance(n, int) or n <= 0:
        raise ValueError('length n must be a positive integer')
    return ''.join(random.choice(ALPHABET) for _ in range(n))


def compose_params(params_list: List[Tuple[int, int]]) -> List[int]:
    """
    Combine multiple affine rounds into one:
    If pipeline is [(a1, b1), (a2, b2), ..., (ak, bk)],
    Equivalent to E(x) = (A * x + B) mod 26, where:
      A = (a_k * ... * a_2 * a_1) mod 26
      B = ( ... ((b1 * a2 + b2) * a3 + b3) ... ) mod 26
    Returns [A, B].
    """
    A = 1
    B = 0
    for (a, b) in params_list:
        A = (a * A) % MOD
        B = (a * B + b) % MOD
    return [A, B]


def multi_affine_encrypt(text: str, params_list: List[Tuple[int, int]]) -> str:
    """Apply multiple affine rounds in order."""
    res = text
    for (a, b) in params_list:
        res = affine_encrypt(res, a, b)
    return res


def apply_equiv_encrypt(text: str, params_list: List[Tuple[int, int]]) -> str:
    """Compose params and encrypt once by the equivalent single-round affine."""
    A, B = compose_params(params_list)
    return affine_encrypt(text, A, B)


def gen_affine_params(k: int) -> List[Tuple[int, int]]:
    """
    Generate k affine (a, b) parameter pairs with a coprime to 26 and b in [0, 25].
    Ensure the composed mapping is not identity (A=1 and B=0).
    """
    if not isinstance(k, int) or k <= 0:
        raise ValueError('k must be a positive integer')
    attempt = 0
    while True:
        attempt += 1
        params: List[Tuple[int, int]] = []
        for _ in range(k):
            a = random.choice(COPRIMES)
            b = random.randint(0, 25)
            params.append((a, b))
        A, B = compose_params(params)
        if not (A % MOD == 1 and B % MOD == 0):
            return params
        if attempt > 100:
            if len(params) > 0:
                a0, b0 = params[0]
                b0 = (b0 + 1) % MOD
                params[0] = (a0, b0)
            return params


def _cipher_letter_pairs(plaintext: str, params_list: List[Tuple[int, int]]) -> List[Tuple[int, str, str]]:
    """Compute final ciphertext and return list of (index, plain_char, cipher_char)."""
    final = multi_affine_encrypt(plaintext, params_list)
    pairs: List[Tuple[int, str, str]] = []
    for i, (p, c) in enumerate(zip(plaintext, final)):
        pairs.append((i, p, c))
    return pairs


def _is_invertible_diff(x1: int, x2: int) -> bool:
    """Check gcd(x1 - x2, 26) == 1."""
    return gcd((x1 - x2) % MOD, MOD) == 1


def verify_unique_equiv_from_pairs(pairs: List[Tuple[int, str, str]]) -> bool:
    """
    Verify there exists exactly one pair (A, B) with A in COPRIMES, B in [0..25]
    s.t. for all (p_char -> c_char), c_val == (A * p_val + B) mod 26.
    """
    solutions: List[Tuple[int, int]] = []
    vals = [(_char_to_int(p), _char_to_int(c)) for _, p, c in pairs]
    for A in COPRIMES:
        for B in range(26):
            ok = True
            for (x, y) in vals:
                if (A * x + B) % MOD != y:
                    ok = False
                    break
            if ok:
                solutions.append((A, B))
                if len(solutions) > 1:
                    return False
    return len(solutions) == 1


def gen_equiv_clues(plaintext: str, params_list: List[Tuple[int, int]], clue_num: int) -> List[Tuple[int, str, str]]:
    """
    Generate 'clue_num' distinct clues as (index, plain_char, cipher_char),
    ensuring at least two clues have plain letter indices with invertible difference modulo 26,
    and the set of clues yields a unique (A, B).
    """
    if clue_num < 2:
        clue_num = 2
    pairs_all = _cipher_letter_pairs(plaintext, params_list)
    n = len(pairs_all)
    idx_list = list(range(n))

    def choose_once() -> List[Tuple[int, str, str]]:
        random.shuffle(idx_list)
        # find a base pair with invertible index difference
        base = None
        for i in range(len(idx_list)):
            for j in range(i + 1, len(idx_list)):
                ii = idx_list[i]
                jj = idx_list[j]
                x1 = _char_to_int(pairs_all[ii][1])
                x2 = _char_to_int(pairs_all[jj][1])
                if _is_invertible_diff(x1, x2):
                    base = [ii, jj]
                    break
            if base is not None:
                break
        if base is None:
            base = [0, 1]
        remain = [k for k in idx_list if k not in base]
        random.shuffle(remain)
        extras_count = max(0, clue_num - 2)
        extras = remain[:extras_count]
        chosen = base + extras
        return [pairs_all[k] for k in chosen]

    # Try multiple times to ensure uniqueness
    for _ in range(300):
        clues = choose_once()
        if len(clues) == clue_num and verify_unique_equiv_from_pairs(clues):
            return clues

    # Fallback: deterministic attempt walking through all pairs
    for i in range(n):
        for j in range(i + 1, n):
            x1 = _char_to_int(pairs_all[i][1])
            x2 = _char_to_int(pairs_all[j][1])
            if _is_invertible_diff(x1, x2):
                base = [i, j]
                remain = [k for k in range(n) if k not in base]
                extras_count = max(0, clue_num - 2)
                extras = remain[:extras_count]
                chosen = base + extras
                clues = [pairs_all[k] for k in chosen]
                if verify_unique_equiv_from_pairs(clues):
                    return clues

    # Last resort: return the first feasible selection of the requested size
    base = [0, 1]
    remain = [k for k in range(n) if k not in base]
    extras_count = max(0, clue_num - 2)
    extras = remain[:extras_count]
    chosen = base + extras
    return [pairs_all[k] for k in chosen]


def clues_human_readable(clues: List[Tuple[int, str, str]]) -> List[str]:
    """Format clues to human-readable Chinese lines without quotes."""
    lines: List[str] = []
    for idx, (pos, p, c) in enumerate(clues, start=1):
        lines.append(f'线索{idx} 位置 {pos} 明文为 {p} 最终密文为 {c}')
    return lines


def fixed_points_count(A: int, B: int) -> int:
    """
    Return number of letters x in {0..25} such that (A*x + B) % 26 == x.
    Solve (A-1)*x ≡ -B (mod 26). If gcd divides -B, there are gcd solutions; else 0.
    """
    d = gcd((A - 1) % MOD, MOD)
    if (-B) % d != 0:
        return 0
    return d


def fixed_positions_in_text(plaintext: str, A: int, B: int) -> List[int]:
    """Return indices i where the i-th character remains unchanged after E(x)=(A*x+B) mod 26."""
    res: List[int] = []
    for i, ch in enumerate(plaintext):
        x = _char_to_int(ch)
        y = (A * x + B) % MOD
        if _int_to_char(y) == ch:
            res.append(i)
    return res


def verify_clues_consistency(plaintext: str, params_list: List[Tuple[int, int]], clues: List[Tuple[int, str, str]]) -> bool:
    """Check that given clues match the actual final ciphertext of plaintext under params_list."""
    pairs_all = _cipher_letter_pairs(plaintext, params_list)
    mapping: Dict[int, Tuple[str, str]] = {pos: (p, c) for (pos, p, c) in pairs_all}
    for pos, p, c in clues:
        if pos not in mapping:
            return False
        if mapping[pos] != (p, c):
            return False
    return True


def is_coprime_26(a: int) -> bool:
    """Return True iff gcd(a, 26) == 1."""
    return gcd(a % MOD, MOD) == 1


def _egcd(a: int, b: int) -> Tuple[int, int, int]:
    """Extended Euclid: returns (g, x, y) with ax + by = g = gcd(a, b)."""
    if b == 0:
        return (a, 1, 0)
    g, x1, y1 = _egcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return (g, x, y)


def mod_inverse(a: int, m: int = MOD) -> int:
    """Return modular inverse of a mod m; raises ValueError if not invertible."""
    a %= m
    g, x, _ = _egcd(a, m)
    if g != 1:
        raise ValueError('a has no inverse modulo m')
    return x % m


def invert_params(A: int, B: int) -> List[int]:
    """Return inverse affine parameters [A_inv, B_inv] such that E_inv(y)=A_inv*y+B_inv and E_inv(E(x))=x."""
    invA = mod_inverse(A, MOD)
    invB = (-invA * B) % MOD
    return [invA, invB]