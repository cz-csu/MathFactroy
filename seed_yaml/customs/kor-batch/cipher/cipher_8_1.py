# filename: cipher_8_5.py
import random
from typing import List, Sequence, Any, Set

ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
A_CODE = ord('A')


def normalize_upper(s: str) -> str:
    """
    Normalize input to uppercase A-Z. Non A-Z characters are kept as-is.
    Encryption/decryption only shifts A-Z letters.
    """
    if s is None:
        return ""
    return s.upper()


def random_upper_string_between(min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase A-Z string with length uniformly chosen
    between [min_len, max_len], inclusive. Ensure the key contains at least
    two distinct letters to avoid degeneracy.
    """
    if not isinstance(min_len, int) or not isinstance(max_len, int):
        raise ValueError("min_len and max_len must be integers")
    if min_len <= 0 or max_len < min_len:
        raise ValueError("Invalid length range")
    while True:
        L = random.randint(min_len, max_len)
        s = "".join(random.choice(ALPHA) for _ in range(L))
        if len(set(s)) >= 2:
            return s
        # else retry to avoid all-same-letter keys


def random_mixed_string_between(min_len: int, max_len: int, non_letter_ratio: float = 0.2) -> str:
    """
    Generate a mixed string with uppercase letters and some non-letter characters.
    non_letter_ratio controls the probability of choosing a non-letter at each position.
    Non-letter pool includes digits and a small set of safe symbols.
    """
    if not isinstance(min_len, int) or not isinstance(max_len, int):
        raise ValueError("min_len and max_len must be integers")
    if min_len <= 0 or max_len < min_len:
        raise ValueError("Invalid length range")
    if not isinstance(non_letter_ratio, (int, float)):
        raise ValueError("non_letter_ratio must be a number")
    if non_letter_ratio < 0.0 or non_letter_ratio > 0.9:
        raise ValueError("non_letter_ratio must be in [0.0, 0.9]")

    L = random.randint(min_len, max_len)
    non_letters = "0123456789 -_/."
    out = []
    for _ in range(L):
        if random.random() < non_letter_ratio:
            out.append(random.choice(non_letters))
        else:
            out.append(random.choice(ALPHA))
    return "".join(out)


def generate_plaintext(min_len: int, max_len: int, include_non_letters: bool, non_letter_ratio: float = 0.2) -> str:
    """
    Generate a plaintext string according to configuration:
    - if include_non_letters is True: mix letters and non-letters using ratio; ensure it contains
      at least one letter and one non-letter (to make counting policy differences meaningful).
    - else: uppercase letters only.
    """
    if include_non_letters:
        # enforce both letter and non-letter presence if ratio > 0
        tries = 0
        while tries < 50:
            s = random_mixed_string_between(min_len, max_len, non_letter_ratio)
            has_letter = any('A' <= ch <= 'Z' for ch in s)
            has_non = any(not ('A' <= ch <= 'Z') for ch in s)
            if has_letter and has_non:
                return s
            tries += 1
        # fallback: force at least one non-letter and one letter
        s = random_upper_string_between(min_len, max_len)
        if len(s) == 0:
            return s
        # insert a random non-letter at a random position
        non_letters = "0123456789 -_/."
        pos = random.randint(0, len(s) - 1)
        s = s[:pos] + random.choice(non_letters) + s[pos + 1:]
        return s
    return random_upper_string_between(min_len, max_len)


def choose_from(seq: Sequence[Any]) -> Any:
    """
    Choose a random element from a non-empty sequence.
    """
    if not isinstance(seq, (list, tuple)) or len(seq) == 0:
        raise ValueError("seq must be a non-empty list or tuple")
    return random.choice(seq)


def _key_value(ch: str) -> int:
    """Return the key letter's 0..25 value; assumes A..Z."""
    return ord(ch) - A_CODE


def _is_letter(ch: str) -> bool:
    return 'A' <= ch <= 'Z'


def flex_vigenere_encrypt(
    plaintext: str,
    key: str,
    group_size: int,
    restart_policy: str,
    shift_direction: str,
    count_policy: str
) -> str:
    """
    Generalized Vigenere-like encryption with configurable policies.
    """
    if not isinstance(group_size, int) or group_size <= 0:
        raise ValueError("group_size must be a positive integer")
    p = normalize_upper(plaintext)
    k = normalize_upper(key)
    if len(k) == 0:
        raise ValueError("key must be non-empty")
    if restart_policy not in ("per_group", "continuous"):
        raise ValueError("restart_policy must be 'per_group' or 'continuous'")
    if shift_direction not in ("forward", "backward"):
        raise ValueError("shift_direction must be 'forward' or 'backward'")
    if count_policy not in ("all_chars", "letters_only"):
        raise ValueError("count_policy must be 'all_chars' or 'letters_only'")

    res_chars: List[str] = []
    pos_counter = 0  # advances based on count_policy
    for ch in p:
        is_letter = _is_letter(ch)
        # current position for key alignment
        current_pos = pos_counter

        # compute key index
        if restart_policy == "per_group":
            group_pos = current_pos % group_size
            key_idx = group_pos % len(k)
        else:
            key_idx = current_pos % len(k)

        if is_letter:
            p_val = ord(ch) - A_CODE
            k_val = _key_value(k[key_idx])
            if shift_direction == "forward":
                c_val = (p_val + k_val) % 26
            else:
                c_val = (p_val - k_val) % 26
            res_chars.append(chr(A_CODE + c_val))
        else:
            res_chars.append(ch)

        # advance position counter
        if count_policy == "all_chars":
            pos_counter += 1
        else:
            if is_letter:
                pos_counter += 1

    return "".join(res_chars)


def flex_vigenere_decrypt(
    ciphertext: str,
    key: str,
    group_size: int,
    restart_policy: str,
    shift_direction: str,
    count_policy: str
) -> str:
    """
    Inverse of flex_vigenere_encrypt under the same policies.
    """
    if not isinstance(group_size, int) or group_size <= 0:
        raise ValueError("group_size must be a positive integer")
    c = normalize_upper(ciphertext)
    k = normalize_upper(key)
    if len(k) == 0:
        raise ValueError("key must be non-empty")
    if restart_policy not in ("per_group", "continuous"):
        raise ValueError("restart_policy must be 'per_group' or 'continuous'")
    if shift_direction not in ("forward", "backward"):
        raise ValueError("shift_direction must be 'forward' or 'backward'")
    if count_policy not in ("all_chars", "letters_only"):
        raise ValueError("count_policy must be 'all_chars' or 'letters_only'")

    res_chars: List[str] = []
    pos_counter = 0
    for ch in c:
        is_letter = _is_letter(ch)
        current_pos = pos_counter

        if restart_policy == "per_group":
            group_pos = current_pos % group_size
            key_idx = group_pos % len(k)
        else:
            key_idx = current_pos % len(k)

        if is_letter:
            c_val = ord(ch) - A_CODE
            k_val = _key_value(k[key_idx])
            if shift_direction == "forward":
                p_val = (c_val - k_val) % 26
            else:
                p_val = (c_val + k_val) % 26
            res_chars.append(chr(A_CODE + p_val))
        else:
            res_chars.append(ch)

        if count_policy == "all_chars":
            pos_counter += 1
        else:
            if is_letter:
                pos_counter += 1

    return "".join(res_chars)


def chunk_vigenere_encrypt(plaintext: str, key: str, group_size: int) -> str:
    """
    Backward-compatible wrapper:
    per_group restart, forward shift, all_chars counting.
    """
    return flex_vigenere_encrypt(
        plaintext=plaintext,
        key=key,
        group_size=group_size,
        restart_policy="per_group",
        shift_direction="forward",
        count_policy="all_chars"
    )


def chunk_vigenere_decrypt(ciphertext: str, key: str, group_size: int) -> str:
    """
    Backward-compatible wrapper for decryption under the same default policies.
    """
    return flex_vigenere_decrypt(
        ciphertext=ciphertext,
        key=key,
        group_size=group_size,
        restart_policy="per_group",
        shift_direction="forward",
        count_policy="all_chars"
    )


# -------------------- Advanced helpers for two-stage pipeline --------------------

def choose_group_size_different(base_group_size: int) -> int:
    """
    Choose a group size in [3, 9] that differs from base_group_size.
    """
    candidates = [g for g in range(3, 10) if g != base_group_size]
    if not candidates:
        return base_group_size  # fallback
    return random.choice(candidates)


def choose_restart_policy_different(base: str) -> str:
    """
    Choose restart policy different from base.
    """
    opts = ["per_group", "continuous"]
    return opts[1] if base == opts[0] else opts[0]


def choose_shift_direction_different(base: str) -> str:
    """
    Choose shift direction different from base.
    """
    opts = ["forward", "backward"]
    return opts[1] if base == opts[0] else opts[0]


def choose_count_policy_different(base: str) -> str:
    """
    Choose counting policy different from base.
    """
    opts = ["all_chars", "letters_only"]
    return opts[1] if base == opts[0] else opts[0]


def derive_secondary_key(key: str, scheme: str) -> str:
    """
    Derive stage-2 key from stage-1 key with a specified scheme:
    - 'reverse'       : reverse the key
    - 'rotate_by_sum' : rotate left by (sum(letter values) mod len(key) + 1)
    - 'even_odd_merge': take even-index letters followed by odd-index letters
    """
    k = normalize_upper(key)
    if len(k) == 0:
        raise ValueError("key must be non-empty")
    if scheme == "reverse":
        return k[::-1]
    elif scheme == "rotate_by_sum":
        shift = sum(_key_value(ch) for ch in k) % len(k)
        shift = (shift + 1) % len(k)
        return k[shift:] + k[:shift]
    elif scheme == "even_odd_merge":
        evens = k[0::2]
        odds = k[1::2]
        return evens + odds
    else:
        # default fallback to reverse to be safe
        return k[::-1]


def key2_scheme_text(scheme: str) -> str:
    """
    Chinese explanation text for the chosen secondary key scheme.
    """
    mapping = {
        "reverse": "将第一阶段密钥整体反转",
        "rotate_by_sum": "将第一阶段密钥按各字母数值之和对密钥长度取模再加1得到的位数向左循环移动",
        "even_odd_merge": "将第一阶段密钥偶数索引位置字母排在前面奇数索引位置字母排在后面"
    }
    return mapping.get(scheme, "将第一阶段密钥整体反转")


def _counted_positions(text: str, policy: str) -> int:
    """Return how many positions advance the key alignment under the given policy."""
    if policy == "all_chars":
        return len(text)
    return sum(1 for ch in text if _is_letter(ch))


def _used_key_values(text: str,
                     key: str,
                     group_size: int,
                     restart_policy: str,
                     count_policy: str) -> Set[int]:
    """
    Compute the set of key letter values actually used for shifting on letter positions
    under the given alignment and counting policies.
    """
    k = normalize_upper(key)
    p = normalize_upper(text)
    vals: Set[int] = set()
    pos_counter = 0
    for ch in p:
        is_letter = _is_letter(ch)
        current_pos = pos_counter
        if restart_policy == "per_group":
            group_pos = current_pos % group_size
            key_idx = group_pos % len(k)
        else:
            key_idx = current_pos % len(k)
        if is_letter:
            vals.add(_key_value(k[key_idx]))
        if count_policy == "all_chars":
            pos_counter += 1
        else:
            if is_letter:
                pos_counter += 1
    return vals


def _key_idx_sequence_for_letters(text: str,
                                  key: str,
                                  group_size: int,
                                  restart_policy: str,
                                  count_policy: str) -> List[int]:
    """
    Compute the sequence of key indices (0..len(key)-1) used at each LETTER position
    under the given alignment and counting policies. Non-letters do not contribute to
    the returned sequence; they only affect the pos_counter if count_policy == 'all_chars'.
    """
    k = normalize_upper(key)
    p = normalize_upper(text)
    seq: List[int] = []
    pos_counter = 0
    for ch in p:
        is_letter = _is_letter(ch)
        current_pos = pos_counter
        if restart_policy == "per_group":
            group_pos = current_pos % group_size
            key_idx = group_pos % len(k)
        else:
            key_idx = current_pos % len(k)
        if is_letter:
            seq.append(key_idx)
        if count_policy == "all_chars":
            pos_counter += 1
        else:
            if is_letter:
                pos_counter += 1
    return seq


def ensure_unique_cipher(ciphertext: str,
                         plaintext: str,
                         key: str,
                         group_size: int,
                         restart_policy: str,
                         shift_direction: str,
                         count_policy: str) -> bool:
    """
    Robust uniqueness check for single-stage encryption.
    - Verify decrypt( ciphertext ) == normalize_upper( plaintext )
    - Only when a policy flip actually changes the LETTER key-index sequence, check whether
      the ciphertext stays identical; if it does, uniqueness fails.
    """
    c = normalize_upper(ciphertext)
    p = normalize_upper(plaintext)
    # must invert correctly
    dec = flex_vigenere_decrypt(c, key, group_size, restart_policy, shift_direction, count_policy)
    if dec != p:
        return False

    # baseline recompute
    base = flex_vigenere_encrypt(p, key, group_size, restart_policy, shift_direction, count_policy)
    if base != c:
        return False

    # Base sequence for comparison
    base_seq = _key_idx_sequence_for_letters(p, key, group_size, restart_policy, count_policy)
    counted = _counted_positions(p, count_policy)

    # flip restart_policy only if at least one group boundary exists
    if counted > group_size and group_size != len(key):
        alt_restart = choose_restart_policy_different(restart_policy)
        alt_seq = _key_idx_sequence_for_letters(p, key, group_size, alt_restart, count_policy)
        if alt_seq != base_seq:
            if flex_vigenere_encrypt(p, key, group_size, alt_restart, shift_direction, count_policy) == c:
                return False

    # flip shift_direction only if used key values are not all in {0,13}
    used_vals = _used_key_values(p, key, group_size, restart_policy, count_policy)
    if not used_vals.issubset({0, 13}):
        alt_shift = choose_shift_direction_different(shift_direction)
        if flex_vigenere_encrypt(p, key, group_size, restart_policy, alt_shift, count_policy) == c:
            return False

    # flip count_policy only if plaintext contains non-letters and sequence changes
    if any(not _is_letter(ch) for ch in p):
        alt_count = choose_count_policy_different(count_policy)
        alt_seq = _key_idx_sequence_for_letters(p, key, group_size, restart_policy, alt_count)
        if alt_seq != base_seq:
            if flex_vigenere_encrypt(p, key, group_size, restart_policy, shift_direction, alt_count) == c:
                return False

    # group size tweak within [3, 9], only if boundary will occur and sequence changes
    for dg in [-2, -1, 1, 2]:
        g2 = group_size + dg
        if 3 <= g2 <= 9 and g2 != group_size:
            if counted > min(group_size, g2):
                alt_seq = _key_idx_sequence_for_letters(p, key, g2, restart_policy, count_policy)
                if alt_seq != base_seq:
                    if flex_vigenere_encrypt(p, key, g2, restart_policy, shift_direction, count_policy) == c:
                        return False

    return True


def ensure_unique_cipher_two_stage(ciphertext2: str,
                                   plaintext: str,
                                   key1: str,
                                   g1: int, r1: str, d1: str, c1: str,
                                   key2: str,
                                   g2: int, r2: str, d2: str, c2: str) -> bool:
    """
    Robust uniqueness check for two-stage encryption.
    - Verify full decryption gives back plaintext
    - For each policy flip or small perturbation, only when the LETTER key-index sequence changes
      (at the corresponding stage), check whether the final ciphertext remains identical.
    """
    final_c = normalize_upper(ciphertext2)
    p = normalize_upper(plaintext)

    # must fully invert
    after_stage2 = flex_vigenere_decrypt(final_c, key2, g2, r2, d2, c2)
    recovered_p = flex_vigenere_decrypt(after_stage2, key1, g1, r1, d1, c1)
    if recovered_p != p:
        return False

    # baseline recompute
    c1_txt = flex_vigenere_encrypt(p, key1, g1, r1, d1, c1)
    base_final = flex_vigenere_encrypt(c1_txt, key2, g2, r2, d2, c2)
    if base_final != final_c:
        return False

    # Base sequences at both stages
    base_seq_s1 = _key_idx_sequence_for_letters(p, key1, g1, r1, c1)
    base_seq_s2 = _key_idx_sequence_for_letters(c1_txt, key2, g2, r2, c2)

    counted1 = _counted_positions(p, c1)
    counted2 = _counted_positions(c1_txt, c2)

    # perturb stage-1 restart policy: requires boundary and sequence change
    if counted1 > g1 and g1 != len(key1):
        alt_r1 = choose_restart_policy_different(r1)
        alt_seq_s1 = _key_idx_sequence_for_letters(p, key1, g1, alt_r1, c1)
        if alt_seq_s1 != base_seq_s1:
            if flex_vigenere_encrypt(flex_vigenere_encrypt(p, key1, g1, alt_r1, d1, c1), key2, g2, r2, d2, c2) == final_c:
                return False

    # flip stage-1 shift only if used key values not all in {0,13}
    used_vals_stage1 = _used_key_values(p, key1, g1, r1, c1)
    if not used_vals_stage1.issubset({0, 13}):
        alt_d1 = choose_shift_direction_different(d1)
        if flex_vigenere_encrypt(flex_vigenere_encrypt(p, key1, g1, r1, alt_d1, c1), key2, g2, r2, d2, c2) == final_c:
            return False

    # count policy flip only if plaintext has non-letters and sequence changes
    if any(not _is_letter(ch) for ch in p):
        alt_c1 = choose_count_policy_different(c1)
        alt_seq_s1 = _key_idx_sequence_for_letters(p, key1, g1, r1, alt_c1)
        if alt_seq_s1 != base_seq_s1:
            if flex_vigenere_encrypt(flex_vigenere_encrypt(p, key1, g1, r1, d1, alt_c1), key2, g2, r2, d2, c2) == final_c:
                return False

    # group size tweak at stage-1: requires boundary and sequence changes
    for dg in [-1, 1]:
        g1b = g1 + dg
        if 3 <= g1b <= 9 and g1b != g1:
            if counted1 > min(g1, g1b):
                alt_seq_s1 = _key_idx_sequence_for_letters(p, key1, g1b, r1, c1)
                if alt_seq_s1 != base_seq_s1:
                    if flex_vigenere_encrypt(flex_vigenere_encrypt(p, key1, g1b, r1, d1, c1), key2, g2, r2, d2, c2) == final_c:
                        return False

    # perturb stage-2 restart policy: requires boundary and sequence change
    if counted2 > g2 and g2 != len(key2):
        alt_r2 = choose_restart_policy_different(r2)
        alt_seq_s2 = _key_idx_sequence_for_letters(c1_txt, key2, g2, alt_r2, c2)
        if alt_seq_s2 != base_seq_s2:
            if flex_vigenere_encrypt(c1_txt, key2, g2, alt_r2, d2, c2) == final_c:
                return False

    # flip stage-2 shift only if used key values not all in {0,13}
    used_vals_stage2 = _used_key_values(c1_txt, key2, g2, r2, c2)
    if not used_vals_stage2.issubset({0, 13}):
        alt_d2 = choose_shift_direction_different(d2)
        if flex_vigenere_encrypt(c1_txt, key2, g2, r2, alt_d2, c2) == final_c:
            return False

    # count policy flip only if stage-1 output has non-letters and sequence changes
    if any(not _is_letter(ch) for ch in c1_txt):
        alt_c2 = choose_count_policy_different(c2)
        alt_seq_s2 = _key_idx_sequence_for_letters(c1_txt, key2, g2, r2, alt_c2)
        if alt_seq_s2 != base_seq_s2:
            if flex_vigenere_encrypt(c1_txt, key2, g2, r2, d2, alt_c2) == final_c:
                return False

    # group size tweak at stage-2: requires boundary and sequence changes
    for dg in [-1, 1]:
        g2b = g2 + dg
        if 3 <= g2b <= 9 and g2b != g2:
            if counted2 > min(g2, g2b):
                alt_seq_s2 = _key_idx_sequence_for_letters(c1_txt, key2, g2b, r2, c2)
                if alt_seq_s2 != base_seq_s2:
                    if flex_vigenere_encrypt(c1_txt, key2, g2b, r2, d2, c2) == final_c:
                        return False

    return True