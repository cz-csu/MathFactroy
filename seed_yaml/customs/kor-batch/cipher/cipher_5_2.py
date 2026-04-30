# filename: cipher_5_1.py
import random
import string
import math
from typing import Dict, Tuple, List

def _build_map(alphabet: str) -> Dict[str, int]:
    """Build character-to-index map for the given alphabet."""
    return {ch: idx for idx, ch in enumerate(alphabet)}

def gen_affine_alphabet() -> str:
    """Generate a random permutation of uppercase letters (length between 12 and 26)."""
    L = random.randint(12, 26)
    letters = list(string.ascii_uppercase[:26])
    random.shuffle(letters)
    return "".join(letters[:L])

def alphabet_len(alphabet: str) -> int:
    """Return length of alphabet."""
    return len(alphabet)

def _egcd(a: int, b: int):
    """Extended Euclid."""
    if b == 0:
        return a, 1, 0
    g, x1, y1 = _egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1

def mod_inverse(a: int, n: int) -> int:
    """Compute modular inverse of a modulo n, raise ValueError if not invertible."""
    g, x, _ = _egcd(a, n)
    if g != 1:
        raise ValueError(f"No modular inverse for a={a} mod n={n}")
    return x % n

def choose_affine_A(n: int) -> int:
    """Choose random A in [2, n-1] with gcd(A, n) == 1 and A != 1."""
    candidates = [a for a in range(2, n) if math.gcd(a, n) == 1]
    if not candidates:
        raise ValueError("No valid A for given n")
    return random.choice(candidates)

def choose_affine_B(n: int) -> int:
    """Choose random B in [0, n-1]."""
    return random.randint(0, n - 1)

def gen_plaintext_from_alphabet(alphabet: str, min_len: int, max_len: int) -> str:
    """Generate random plaintext using given alphabet and length range."""
    if min_len > max_len or min_len <= 0:
        raise ValueError("Invalid length range")
    L = random.randint(min_len, max_len)
    return "".join(random.choice(alphabet) for _ in range(L))

def string_len(s: str) -> int:
    """Return length of string."""
    return len(s)

def encrypt_affine_custom_alphabet(plaintext: str, alphabet: str, A: int, B: int) -> str:
    """
    Encrypt plaintext using affine transformation over a custom alphabet.
    y = (A*x + B) % n, where x is index of plaintext char in alphabet.
    """
    if not plaintext:
        return ""
    m = _build_map(alphabet)
    n = len(alphabet)
    res = []
    for ch in plaintext:
        if ch not in m:
            raise ValueError("Character not in affine alphabet: {}".format(ch))
        x = m[ch]
        y = (A * x + B) % n
        res.append(alphabet[y])
    return "".join(res)

def decrypt_affine_custom_alphabet(ciphertext: str, alphabet: str, A_inv: int, B: int) -> str:
    """
    Decrypt ciphertext using inverse affine transformation over a custom alphabet.
    x = A_inv * (y - B) % n, where y is index of ciphertext char in alphabet.
    """
    if not ciphertext:
        return ""
    m = _build_map(alphabet)
    n = len(alphabet)
    res = []
    for ch in ciphertext:
        if ch not in m:
            raise ValueError("Character not in affine alphabet: {}".format(ch))
        y = m[ch]
        t = (y - B) % n
        x = (A_inv * t) % n
        res.append(alphabet[x])
    return "".join(res)

def check_affine_setup(alphabet: str, n: int, A: int) -> bool:
    """Validate alphabet length and uniqueness, and invertibility of A modulo n."""
    if len(alphabet) != n:
        return False
    if len(set(alphabet)) != len(alphabet):
        return False
    if any(ch not in string.ascii_uppercase for ch in alphabet):
        return False
    if math.gcd(A, n) != 1:
        return False
    try:
        _ = mod_inverse(A, n)
    except ValueError:
        return False
    return True

# -------------------- Expanded helper operators for variability and uniqueness --------------------

def random_int(a: int, b: int) -> int:
    """Return a random integer in [a, b]."""
    return random.randint(a, b)

def choose_char(alphabet: str) -> str:
    """Choose one random character from the alphabet."""
    if not alphabet:
        raise ValueError("Empty alphabet")
    return random.choice(alphabet)

def repeat_encrypt(plaintext: str, alphabet: str, A: int, B: int, k: int) -> str:
    """Apply affine encryption k times."""
    out = plaintext
    for _ in range(k):
        out = encrypt_affine_custom_alphabet(out, alphabet, A, B)
    return out

def repeat_decrypt(ciphertext: str, alphabet: str, A_inv: int, B: int, k: int) -> str:
    """Apply affine decryption k times."""
    out = ciphertext
    for _ in range(k):
        out = decrypt_affine_custom_alphabet(out, alphabet, A_inv, B)
    return out

def compose_affine(A1: int, B1: int, A2: int, B2: int, n: int) -> Tuple[int, int]:
    """
    Compose two affine ciphers:
    First apply (A1, B1): y1 = A1*x + B1
    Then apply (A2, B2): y2 = A2*y1 + B2
    Result: y2 = (A2*A1) * x + (A2*B1 + B2)  (mod n)
    Returns (A_comp, B_comp).
    """
    A_comp = (A2 * A1) % n
    B_comp = (A2 * B1 + B2) % n
    return A_comp, B_comp

def compose_k_times(A: int, B: int, n: int, k: int) -> Tuple[int, int]:
    """
    Compose the same affine cipher (A, B) with itself k times.
    Iteratively compute:
      A_{t+1} = A * A_t
      B_{t+1} = A * B_t + B
    starting from A_1 = A, B_1 = B.
    """
    if k <= 0:
        return 1 % n, 0
    A_k = A % n
    B_k = B % n
    for _ in range(1, k):
        A_k = (A * A_k) % n
        B_k = (A * B_k + B) % n
    return A_k, B_k

def solve_B_from_pair(plain_char: str, cipher_char: str, alphabet: str, A: int, n: int) -> int:
    """
    Given one plaintext character and its ciphertext under parameters (A, B),
    solve for B: B ≡ y - A*x (mod n), where x, y are indices of the two chars.
    """
    m = _build_map(alphabet)
    if plain_char not in m or cipher_char not in m:
        raise ValueError("Characters must be in alphabet")
    x = m[plain_char]
    y = m[cipher_char]
    return (y - (A * x) % n) % n

def solve_AB_from_two_pairs(alphabet: str, n: int, p1: str, c1: str, p2: str, c2: str) -> Tuple[int, int]:
    """
    Given two single-character pairs (p1 -> c1), (p2 -> c2) from the same affine cipher,
    solve for A and B modulo n. Requires gcd(idx(p2) - idx(p1), n) == 1.
    """
    m = _build_map(alphabet)
    x1, y1 = m[p1], m[c1]
    x2, y2 = m[p2], m[c2]
    dx = (x2 - x1) % n
    dy = (y2 - y1) % n
    inv_dx = mod_inverse(dx, n)
    A = (dy * inv_dx) % n
    B = (y1 - (A * x1) % n) % n
    return A, B

def check_uniqueness_from_clues(n: int, alphabet: str, pairs: List[str], hint_char: str, hint_res: str, k: int) -> bool:
    """
    Verify that the clues (two pairs and a k-iteration hint) uniquely determine (A, B).
    pairs = [p1, c1, p2, c2];
    hint: repeat encryption k times maps hint_char to hint_res.
    """
    m = _build_map(alphabet)
    p1, c1, p2, c2 = pairs[0], pairs[1], pairs[2], pairs[3]
    x1, y1 = m[p1], m[c1]
    x2, y2 = m[p2], m[c2]
    t = m[hint_char]
    r = m[hint_res]
    candidates = 0
    # Enumerate all invertible A modulo n and all B
    for A in range(n):
        if math.gcd(A, n) != 1:
            continue
        for B in range(n):
            # Check pair constraints
            if (A * x1 + B) % n != y1:
                continue
            if (A * x2 + B) % n != y2:
                continue
            # Check k-iteration hint on single char
            y = t
            for _ in range(k):
                y = (A * y + B) % n
            if y != r:
                continue
            candidates += 1
            if candidates > 1:
                return False
    return candidates == 1

def pick_hint_for_uniqueness(alphabet: str, n: int, A: int, B: int, pairs: List[str], k_min: int, k_max: int) -> Tuple[int, str, str]:
    """
    Try to pick k in [k_min, k_max] and a hint_char so that together with `pairs`
    the affine parameters (A, B) are uniquely determined.
    Returns (k, hint_char, hint_result). Uses exhaustive search first, then random fallback.
    """
    if k_min > k_max:
        k_min, k_max = k_max, k_min
    # Exhaustive search over k and all characters
    for k in range(k_min, k_max + 1):
        for ch in alphabet:
            res = repeat_encrypt(ch, alphabet, A, B, k)
            if check_uniqueness_from_clues(n, alphabet, pairs, ch, res, k):
                return k, ch, res
    # Random fallback attempts to avoid rare pathological cases
    for _ in range(5000):
        k = random.randint(k_min, k_max)
        ch = choose_char(alphabet)
        res = repeat_encrypt(ch, alphabet, A, B, k)
        if check_uniqueness_from_clues(n, alphabet, pairs, ch, res, k):
            return k, ch, res
    # Final fallback: return any triple (downstream unique_ok will guard)
    k = random.randint(k_min, k_max)
    ch = choose_char(alphabet)
    res = repeat_encrypt(ch, alphabet, A, B, k)
    return k, ch, res

def pick_two_pairs_unique(alphabet: str, A: int, B: int) -> List[str]:
    """
    Pick two distinct plaintext characters p1, p2 from the alphabet such that
    gcd(idx(p2) - idx(p1), n) == 1, and compute their ciphertexts c1, c2 under (A, B).
    Returns [p1, c1, p2, c2]. Falls back to any two distinct pairs if necessary.
    """
    n = len(alphabet)
    m = _build_map(alphabet)
    chars = list(alphabet)
    if n < 2:
        raise ValueError("Alphabet too short")
    # Try to find invertible index difference
    for _ in range(5000):
        p1 = random.choice(chars)
        p2 = random.choice(chars)
        if p1 == p2:
            continue
        x1 = m[p1]
        x2 = m[p2]
        dx = (x2 - x1) % n
        if math.gcd(dx, n) == 1:
            c1 = encrypt_affine_custom_alphabet(p1, alphabet, A, B)
            c2 = encrypt_affine_custom_alphabet(p2, alphabet, A, B)
            return [p1, c1, p2, c2]
    # Fallback: pick any two distinct and return their pairs (unique_ok will decide)
    p1 = chars[0]
    p2 = chars[1]
    c1 = encrypt_affine_custom_alphabet(p1, alphabet, A, B)
    c2 = encrypt_affine_custom_alphabet(p2, alphabet, A, B)
    return [p1, c1, p2, c2]