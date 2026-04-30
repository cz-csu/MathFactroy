# File: cipher_25_0.py
import hashlib
import random
import string


def sha256_key(s: str) -> str:
    """
    Compute SHA-256 hex digest (lowercase) of the given string.
    """
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def derive_key2(s: str) -> str:
    """
    Derive a secondary key hex from the input using a composite transform:
    SHA-256 of uppercase(input) concatenated with reversed(input).
    """
    combo = s.upper() + s[::-1]
    return hashlib.sha256(combo.encode('utf-8')).hexdigest()


def _xor_bytes_with_key(data_bytes: bytes, key_hex: str) -> bytes:
    """
    XOR a byte sequence with a repeating key derived from key_hex (hex string).
    """
    key_bytes = bytes.fromhex(key_hex)
    if len(key_bytes) == 0:
        raise ValueError("key_hex must decode to non-empty bytes")
    out = bytearray(len(data_bytes))
    kb_len = len(key_bytes)
    for i, b in enumerate(data_bytes):
        out[i] = b ^ key_bytes[i % kb_len]
    return bytes(out)


def _dual_xor_encrypt(data_bytes: bytes, key_hex: str, key2_hex: str, use_dual_xor: bool) -> bytes:
    """
    Two-stage XOR:
    - First XOR with primary key (key_hex).
    - If use_dual_xor is True, XOR the result again with reversed secondary key bytes.
    """
    out = _xor_bytes_with_key(data_bytes, key_hex)
    if use_dual_xor:
        key2_bytes = bytes.fromhex(key2_hex)
        if len(key2_bytes) == 0:
            raise ValueError("key2_hex must decode to non-empty bytes")
        rev_key2 = key2_bytes[::-1]
        kb_len = len(rev_key2)
        final = bytearray(len(out))
        for i, b in enumerate(out):
            final[i] = b ^ rev_key2[i % kb_len]
        return bytes(final)
    return out


def _dual_xor_decrypt(data_bytes: bytes, key_hex: str, key2_hex: str, use_dual_xor: bool) -> bytes:
    """
    Inverse of _dual_xor_encrypt:
    - If use_dual_xor is True, XOR first with reversed secondary key bytes.
    - Then XOR with primary key.
    """
    out = data_bytes
    if use_dual_xor:
        key2_bytes = bytes.fromhex(key2_hex)
        if len(key2_bytes) == 0:
            raise ValueError("key2_hex must decode to non-empty bytes")
        rev_key2 = key2_bytes[::-1]
        kb_len = len(rev_key2)
        tmp = bytearray(len(out))
        for i, b in enumerate(out):
            tmp[i] = b ^ rev_key2[i % kb_len]
        out = bytes(tmp)
    return _xor_bytes_with_key(out, key_hex)


def xor_hex_encrypt(plaintext: str, key_hex: str) -> str:
    """
    Encrypt plaintext (uppercase letters, ASCII) with repeating XOR using key_hex.
    Return lowercase hex string.
    """
    data_bytes = plaintext.encode('ascii')
    enc_bytes = _xor_bytes_with_key(data_bytes, key_hex)
    return enc_bytes.hex()


def xor_hex_decrypt(cipher_hex: str, key_hex: str) -> str:
    """
    Decrypt cipher_hex (lowercase hex) with repeating XOR using key_hex.
    Return plaintext (ASCII uppercase string).
    """
    data_bytes = bytes.fromhex(cipher_hex)
    dec_bytes = _xor_bytes_with_key(data_bytes, key_hex)
    try:
        plaintext = dec_bytes.decode('ascii')
    except UnicodeDecodeError:
        return 'INVALID'
    return plaintext.upper()


def string_length(s: str) -> int:
    """
    Helper to compute string length for difficulty factor variable.
    """
    return len(s)


def gen_key_input(min_len: int, max_len: int) -> str:
    """
    Generate a random ASCII key input consisting of uppercase letters, lowercase letters, and digits.
    Length is uniformly chosen in [min_len, max_len].
    """
    if min_len <= 0 or max_len < min_len:
        raise ValueError("Invalid length bounds for key input")
    length = random.randint(min_len, max_len)
    alphabet = string.ascii_letters + string.digits
    return ''.join(random.choice(alphabet) for _ in range(length))


def gen_upper_text(min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase ASCII text (A-Z only), no spaces or punctuation.
    Length is uniformly chosen in [min_len, max_len].
    """
    if min_len <= 0 or max_len < min_len:
        raise ValueError("Invalid length bounds for uppercase text")
    length = random.randint(min_len, max_len)
    alphabet = string.ascii_uppercase
    return ''.join(random.choice(alphabet) for _ in range(length))


def gen_upper_text_not_equal(ref: str, min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase ASCII text distinct from 'ref', using the same constraints as gen_upper_text.
    """
    for _ in range(1000):
        candidate = gen_upper_text(min_len, max_len)
        if candidate != ref:
            return candidate
    # Fallback: force a change by flipping one random position
    alphabet = string.ascii_uppercase
    if len(ref) == 0:
        return "A"
    idx = random.randrange(len(ref))
    new_char_choices = [ch for ch in alphabet if ch != ref[idx]]
    new_char = random.choice(new_char_choices)
    return ref[:idx] + new_char + ref[idx+1:]


def get_hex_prefix(hex_str: str, n: int) -> str:
    """
    Return the first n characters of a lowercase hex string.
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    return hex_str[:n]


def caesar_shift_upper(s: str, shift: int) -> str:
    """
    Caesar shift over uppercase A-Z. Positive shift moves forward, negative backward. Wraps modulo 26.
    """
    res = []
    shift_mod = shift % 26
    for ch in s:
        base = ord('A')
        idx = ord(ch) - base
        res.append(chr(base + ((idx + shift_mod) % 26)))
    return ''.join(res)


def hex_reverse(h: str) -> str:
    """
    Reverse entire hex string.
    """
    return h[::-1]


def hex_rotate(h: str, k: int) -> str:
    """
    Left-rotate hex string by k positions (character-level). k is taken modulo len(h).
    """
    if not h:
        return h
    k_mod = k % len(h)
    if k_mod == 0:
        return h
    return h[k_mod:] + h[:k_mod]


def hex_nibble_swap(h: str) -> str:
    """
    Swap high-low nibbles for every byte in the hex string. Requires even length.
    Example: 'ab' -> 'ba' for each byte.
    """
    if len(h) % 2 != 0:
        raise ValueError("Hex length must be even for nibble swap")
    out = []
    for i in range(0, len(h), 2):
        a = h[i]
        b = h[i + 1]
        out.append(b)
        out.append(a)
    return ''.join(out)


def hex_chunk_reverse(h: str, size: int) -> str:
    """
    Split hex string into chunks of given size and reverse the chunk order, keeping chunk contents intact.
    """
    if size <= 0:
        return h
    chunks = [h[i:i + size] for i in range(0, len(h), size)]
    chunks.reverse()
    return ''.join(chunks)


def _build_hex_permutation(key_hex: str) -> (dict, dict):
    """
    Build a deterministic permutation of '0123456789abcdef' based on key_hex.
    Rule consistent with puzzle text:
    - Take the first 16 hex chars of key_hex, interpret as base-16 integer as random seed.
    - Shuffle the list of characters once to form a permutation.
    Return (perm_map, inv_map).
    """
    base = list("0123456789abcdef")
    seed_int = int(key_hex[:16], 16)
    rnd = random.Random(seed_int)
    shuffled = base[:]
    rnd.shuffle(shuffled)
    perm = {a: b for a, b in zip(base, shuffled)}
    inv = {b: a for a, b in zip(base, shuffled)}
    return perm, inv


def hex_substitute(h: str, perm: dict) -> str:
    """
    Substitute hex chars using provided permutation map.
    """
    return ''.join(perm.get(ch, ch) for ch in h)


def hex_desubstitute(h: str, inv: dict) -> str:
    """
    Inverse substitution using inverse map.
    """
    return ''.join(inv.get(ch, ch) for ch in h)


def hex_interleave(h: str, stride: int) -> str:
    """
    Interleave characters with given stride:
    Split into 'stride' lanes: lane i takes positions i, i+stride, ...
    Then output by concatenating lane 0, lane 1, ..., lane stride-1.
    """
    if stride <= 1 or stride >= len(h):
        return h
    lanes = [''] * stride
    for i, ch in enumerate(h):
        lanes[i % stride] += ch
    return ''.join(lanes)


def hex_deinterleave(h: str, stride: int) -> str:
    """
    Inverse of hex_interleave:
    Given concatenated lanes, reconstruct original by distributing characters back by modulo positions.
    Lane lengths are:
    - n = len(h)
    - base_len = n // stride
    - extra = n % stride
    - lens[i] = base_len + 1 for i < extra, else base_len
    """
    if stride <= 1 or stride >= len(h):
        return h
    n = len(h)
    base_len = n // stride
    extra = n % stride
    lens = [base_len + 1 if i < extra else base_len for i in range(stride)]
    parts = []
    pos = 0
    for ln in lens:
        parts.append(h[pos:pos + ln])
        pos += ln
    indices = [0] * stride
    out_chars = []
    for i in range(n):
        lane = i % stride
        out_chars.append(parts[lane][indices[lane]])
        indices[lane] += 1
    return ''.join(out_chars)


def count_true(*flags: bool) -> int:
    """
    Count how many booleans are True across variable number of flags.
    """
    return sum(1 for f in flags if bool(f))


def count_effective(plaintext: str,
                    use_shift: bool,
                    shift_n: int,
                    use_reverse_hex: bool,
                    use_rotation: bool,
                    rotation_k: int,
                    use_nibble_swap: bool,
                    use_chunk_reverse: bool,
                    chunk_size: int,
                    use_dual_xor: bool,
                    use_substitute: bool,
                    use_interleave: bool,
                    interleave_stride: int) -> int:
    """
    Count how many optional transforms are actually effective for a given plaintext:
    Effect is determined by hex length n = len(plaintext) * 2 and parameters.
    """
    n = len(plaintext) * 2  # hex length before hex-domain transforms
    eff = 0
    if use_shift and (shift_n % 26 != 0):
        eff += 1
    if use_reverse_hex and n > 1:
        eff += 1
    if use_rotation and (n > 0) and (rotation_k % n != 0):
        eff += 1
    if use_nibble_swap and n >= 2:
        eff += 1
    if use_chunk_reverse and (chunk_size > 0) and (chunk_size < n):
        eff += 1
    if use_dual_xor:
        eff += 1
    if use_substitute:
        eff += 1
    if use_interleave and (interleave_stride > 1) and (interleave_stride < n):
        eff += 1
    return eff


def encrypt_pipeline(plaintext: str,
                     key_hex: str,
                     use_shift: bool,
                     shift_n: int,
                     use_reverse_hex: bool,
                     use_rotation: bool,
                     rotation_k: int,
                     use_nibble_swap: bool,
                     use_chunk_reverse: bool,
                     chunk_size: int) -> str:
    """
    Legacy pipeline for backward compatibility.
    """
    if use_shift:
        pt = caesar_shift_upper(plaintext, shift_n)
    else:
        pt = plaintext
    data_bytes = pt.encode('ascii')
    enc_bytes = _xor_bytes_with_key(data_bytes, key_hex)
    h = enc_bytes.hex()
    if use_reverse_hex:
        h = hex_reverse(h)
    if use_rotation:
        h = hex_rotate(h, rotation_k)
    if use_nibble_swap:
        h = hex_nibble_swap(h)
    if use_chunk_reverse and chunk_size > 0:
        h = hex_chunk_reverse(h, chunk_size)
    return h


def decrypt_pipeline(cipher_hex: str,
                     key_hex: str,
                     use_shift: bool,
                     shift_n: int,
                     use_reverse_hex: bool,
                     use_rotation: bool,
                     rotation_k: int,
                     use_nibble_swap: bool,
                     use_chunk_reverse: bool,
                     chunk_size: int) -> str:
    """
    Inverse of legacy pipeline, with robust ASCII decode guard.
    """
    h = cipher_hex
    if use_chunk_reverse and chunk_size > 0:
        h = hex_chunk_reverse(h, chunk_size)
    if use_nibble_swap:
        h = hex_nibble_swap(h)
    if use_rotation:
        k_mod = rotation_k % (len(h) if len(h) > 0 else 1)
        h = hex_rotate(h, (len(h) - k_mod) if len(h) > 0 else 0)
    if use_reverse_hex:
        h = hex_reverse(h)
    data_bytes = bytes.fromhex(h)
    dec_bytes = _xor_bytes_with_key(data_bytes, key_hex)
    try:
        pt = dec_bytes.decode('ascii')
    except UnicodeDecodeError:
        return 'INVALID'
    if use_shift:
        pt = caesar_shift_upper(pt, -shift_n)
    return pt.upper()


def encrypt_pipeline2(plaintext: str,
                      key_hex: str,
                      key2_hex: str,
                      use_shift: bool,
                      shift_n: int,
                      use_reverse_hex: bool,
                      use_rotation: bool,
                      rotation_k: int,
                      use_nibble_swap: bool,
                      use_chunk_reverse: bool,
                      chunk_size: int,
                      use_dual_xor: bool,
                      use_substitute: bool,
                      use_interleave: bool,
                      interleave_stride: int) -> str:
    """
    Advanced pipeline consistent with puzzle text.
    """
    if use_shift:
        pt = caesar_shift_upper(plaintext, shift_n)
    else:
        pt = plaintext
    data_bytes = pt.encode('ascii')
    enc_bytes = _dual_xor_encrypt(data_bytes, key_hex, key2_hex, use_dual_xor)
    h = enc_bytes.hex()
    if use_reverse_hex:
        h = hex_reverse(h)
    if use_rotation:
        h = hex_rotate(h, rotation_k)  # left-rotate
    if use_nibble_swap:
        h = hex_nibble_swap(h)
    if use_chunk_reverse and chunk_size > 0:
        h = hex_chunk_reverse(h, chunk_size)
    if use_substitute:
        perm, _inv = _build_hex_permutation(key_hex)
        h = hex_substitute(h, perm)
    if use_interleave:
        h = hex_interleave(h, interleave_stride)
    return h


def decrypt_pipeline2(cipher_hex: str,
                      key_hex: str,
                      key2_hex: str,
                      use_shift: bool,
                      shift_n: int,
                      use_reverse_hex: bool,
                      use_rotation: bool,
                      rotation_k: int,
                      use_nibble_swap: bool,
                      use_chunk_reverse: bool,
                      chunk_size: int,
                      use_dual_xor: bool,
                      use_substitute: bool,
                      use_interleave: bool,
                      interleave_stride: int) -> str:
    """
    Inverse of advanced pipeline consistent with puzzle text.
    Robust against ASCII decode failures to avoid generation-time crashes.
    """
    h = cipher_hex
    # Inverse order of hex-domain operations
    if use_interleave:
        h = hex_deinterleave(h, interleave_stride)
    if use_substitute:
        _perm, inv = _build_hex_permutation(key_hex)
        h = hex_desubstitute(h, inv)
    if use_chunk_reverse and chunk_size > 0:
        h = hex_chunk_reverse(h, chunk_size)
    if use_nibble_swap:
        h = hex_nibble_swap(h)
    if use_rotation:
        k_mod = rotation_k % (len(h) if len(h) > 0 else 1)
        h = hex_rotate(h, (len(h) - k_mod) if len(h) > 0 else 0)
    if use_reverse_hex:
        h = hex_reverse(h)
    data_bytes = bytes.fromhex(h)
    dec_bytes = _dual_xor_decrypt(data_bytes, key_hex, key2_hex, use_dual_xor)
    try:
        pt = dec_bytes.decode('ascii')
    except UnicodeDecodeError:
        # Return a placeholder to let the validator safely fail this instance.
        return 'INVALID'
    if use_shift:
        pt = caesar_shift_upper(pt, -shift_n)
    return pt.upper()


def _is_lower_hex(s: str) -> bool:
    """
    Check if string is composed only of lowercase hex chars 0-9a-f.
    """
    if not s:
        return False
    for ch in s:
        if ch not in "0123456789abcdef":
            return False
    return True


def _is_upper_alpha(s: str) -> bool:
    """
    Check if string is composed only of uppercase A-Z letters.
    """
    if not s:
        return False
    for ch in s:
        if ch < 'A' or ch > 'Z':
            return False
    return True


def unique_solution_check(plaintext1: str,
                          plaintext2: str,
                          ciphertext1: str,
                          ciphertext2: str,
                          key_hex: str,
                          key2_hex: str,
                          use_shift: bool,
                          shift_n: int,
                          use_reverse_hex: bool,
                          use_rotation: bool,
                          rotation_k: int,
                          use_nibble_swap: bool,
                          use_chunk_reverse: bool,
                          chunk_size: int,
                          use_dual_xor: bool,
                          use_substitute: bool,
                          use_interleave: bool,
                          interleave_stride: int) -> bool:
    """
    Validate puzzle uniqueness and consistency efficiently:
    - Require at least two effective optional transforms (besides mandatory primary XOR),
      where 'effective' is judged against the current plaintext length (hex length n = len(plaintext)*2).
      The requirement must hold for BOTH plaintext1 and plaintext2 (min effective count >= 2).
    - Decrypt ciphertexts to ensure they match their plaintexts.
    - Encrypt plaintexts and verify they match their ciphertexts.
    - Ensure ciphertexts are nontrivially distinct and lengths are valid.
    - Enforce output character set constraints consistent with puzzle text:
      * ciphertext must be lowercase hex and even length;
      * plaintext must be uppercase A-Z only.
    Returns True if all checks pass, otherwise False.
    """
    if not plaintext1 or not plaintext2:
        return False
    if len(plaintext1) < 8 or len(plaintext2) < 8:
        return False

    # Effective optional transforms count based on current lengths
    eff1 = count_effective(plaintext1, use_shift, shift_n, use_reverse_hex, use_rotation,
                           rotation_k, use_nibble_swap, use_chunk_reverse, chunk_size,
                           use_dual_xor, use_substitute, use_interleave, interleave_stride)
    eff2 = count_effective(plaintext2, use_shift, shift_n, use_reverse_hex, use_rotation,
                           rotation_k, use_nibble_swap, use_chunk_reverse, chunk_size,
                           use_dual_xor, use_substitute, use_interleave, interleave_stride)
    if min(eff1, eff2) < 2:
        return False

    # Encrypt and compare
    c1 = encrypt_pipeline2(plaintext1, key_hex, key2_hex, use_shift, shift_n,
                           use_reverse_hex, use_rotation, rotation_k,
                           use_nibble_swap, use_chunk_reverse, chunk_size,
                           use_dual_xor, use_substitute, use_interleave, interleave_stride)
    c2 = encrypt_pipeline2(plaintext2, key_hex, key2_hex, use_shift, shift_n,
                           use_reverse_hex, use_rotation, rotation_k,
                           use_nibble_swap, use_chunk_reverse, chunk_size,
                           use_dual_xor, use_substitute, use_interleave, interleave_stride)
    if c1 != ciphertext1 or c2 != ciphertext2:
        return False

    # Basic distinctions
    if ciphertext1 == ciphertext2:
        return False
    if plaintext1 == plaintext2:
        return False

    # Hex formatting constraints
    if len(ciphertext1) % 2 != 0 or len(ciphertext2) % 2 != 0:
        return False
    if not _is_lower_hex(ciphertext1) or not _is_lower_hex(ciphertext2):
        return False

    # Decrypt and compare
    p1 = decrypt_pipeline2(ciphertext1, key_hex, key2_hex, use_shift, shift_n,
                           use_reverse_hex, use_rotation, rotation_k,
                           use_nibble_swap, use_chunk_reverse, chunk_size,
                           use_dual_xor, use_substitute, use_interleave, interleave_stride)
    p2 = decrypt_pipeline2(ciphertext2, key_hex, key2_hex, use_shift, shift_n,
                           use_reverse_hex, use_rotation, rotation_k,
                           use_nibble_swap, use_chunk_reverse, chunk_size,
                           use_dual_xor, use_substitute, use_interleave, interleave_stride)
    if p1 != plaintext1 or p2 != plaintext2:
        return False

    # Uppercase-only plaintext constraint
    if not _is_upper_alpha(p1) or not _is_upper_alpha(p2):
        return False

    return True