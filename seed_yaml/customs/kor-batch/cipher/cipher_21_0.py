# filename: cipher_21_0.py
import random
from typing import List, Sequence


# ---------- Basic 8-bit helpers ----------
def _xor_bits(bits: str, key: str) -> str:
    if len(bits) != 8 or len(key) != 8:
        raise ValueError("bits and key must be length 8")
    if any(c not in "01" for c in bits) or any(c not in "01" for c in key):
        raise ValueError("bits/key must be binary strings")
    return "".join("1" if bits[i] != key[i] else "0" for i in range(8))


def _permute(bits: str, table: Sequence[int]) -> str:
    if len(bits) != 8 or len(table) != 8:
        raise ValueError("bits and table must be length 8")
    if sorted(table) != list(range(8)):
        raise ValueError("table must be a permutation of 0..7")
    return "".join(bits[table[i]] for i in range(8))


def _inv_permute(bits: str, inv_table: Sequence[int]) -> str:
    if len(bits) != 8 or len(inv_table) != 8:
        raise ValueError("bits and inv_table must be length 8")
    if sorted(inv_table) != list(range(8)):
        raise ValueError("inv_table must be a permutation of 0..7")
    return "".join(bits[inv_table[i]] for i in range(8))


def _char_to_bin8(ch: str) -> str:
    return format(ord(ch), "08b")


def _bin8_to_char(bits: str) -> str:
    if len(bits) != 8 or any(c not in "01" for c in bits):
        raise ValueError("bits must be an 8-bit binary string")
    return chr(int(bits, 2))


def _rot_left(bits: str, k: int) -> str:
    k = k % 8
    if k == 0:
        return bits
    return bits[k:] + bits[:k]


def _rot_right(bits: str, k: int) -> str:
    k = k % 8
    if k == 0:
        return bits
    return bits[-k:] + bits[:-k]


def _bit_not(bits: str) -> str:
    return "".join("1" if c == "0" else "0" for c in bits)


# ---------- Legacy single-round API for compatibility ----------
def encrypt_text(plaintext: str, key: str, perm_table: List[int]) -> str:
    if len(key) != 8 or any(c not in "01" for c in key):
        raise ValueError("key must be an 8-bit binary string")
    if len(perm_table) != 8 or sorted(perm_table) != list(range(8)):
        raise ValueError("perm_table must be a permutation of 0..7")

    out_chunks: List[str] = []
    for ch in plaintext:
        if not ("A" <= ch <= "Z"):
            raise ValueError("plaintext must be uppercase A-Z letters only")
        b = _char_to_bin8(ch)
        x = _xor_bits(b, key)
        p = _permute(x, perm_table)
        out_chunks.append(p)
    return "".join(out_chunks)


def decrypt_text(ciphertext: str, key: str, inv_perm_table: List[int]) -> str:
    if len(key) != 8 or any(c not in "01" for c in key):
        raise ValueError("key must be an 8-bit binary string")
    if len(inv_perm_table) != 8 or sorted(inv_perm_table) != list(range(8)):
        raise ValueError("inv_perm_table must be a permutation of 0..7")
    if len(ciphertext) % 8 != 0:
        raise ValueError("ciphertext length must be a multiple of 8")
    if any(c not in "01" for c in ciphertext):
        raise ValueError("ciphertext must be a binary string")

    chars: List[str] = []
    for i in range(0, len(ciphertext), 8):
        block = ciphertext[i : i + 8]
        x = _inv_permute(block, inv_perm_table)
        b = _xor_bits(x, key)
        ch = _bin8_to_char(b)
        if not ("A" <= ch <= "Z"):
            raise ValueError("decrypted character not uppercase A-Z")
        chars.append(ch)
    return "".join(chars)


# ---------- Helper generators for variables ----------
def gen_random_bin8() -> str:
    return "".join(random.choice("01") for _ in range(8))


def gen_random_perm8() -> List[int]:
    arr = list(range(8))
    random.shuffle(arr)
    return arr


def inv_perm(table: List[int]) -> List[int]:
    if len(table) != 8 or sorted(table) != list(range(8)):
        raise ValueError("table must be a permutation of 0..7")
    inv = [0] * 8
    for j, i in enumerate(table):
        inv[i] = j
    return inv


def gen_upper_text(n: int) -> str:
    if n <= 0:
        raise ValueError("n must be positive")
    return "".join(chr(random.randint(65, 90)) for _ in range(n))


# ---------- Generalized multi-round cipher ----------
def gen_round_keys(rounds: int) -> List[str]:
    return [gen_random_bin8() for _ in range(rounds)]


def gen_perm_tables(rounds: int) -> List[List[int]]:
    return [gen_random_perm8() for _ in range(rounds)]


def inv_perm_list(tables: List[List[int]]) -> List[List[int]]:
    return [inv_perm(t) for t in tables]


def gen_rotate_steps(rounds: int) -> List[int]:
    # rotation step per round in [0, 7]
    return [random.randint(0, 7) for _ in range(rounds)]


def gen_op_seq(rounds: int) -> List[List[str]]:
    """
    Generate an operator sequence per round.
    Ops chosen from: XOR, PERM, ROT_L, ROT_R, NOT.
    Each round has a random subset and order with invertible ops;
    ensure at least XOR and PERM appear globally.
    Also ensure no duplicated op within a round for unique stage targeting.
    """
    candidates = ["XOR", "PERM", "ROT_L", "ROT_R", "NOT"]
    seq: List[List[str]] = []
    used = set()

    for _ in range(rounds):
        round_ops: List[str] = []
        # Always include at least one of XOR or PERM in each round
        if random.random() < 0.5:
            round_ops.append("XOR")
        else:
            round_ops.append("PERM")
        # Add 1-2 additional operations randomly, no duplicates within round
        extras = [op for op in candidates if op not in round_ops]
        random.shuffle(extras)
        extra_count = random.randint(1, 2)
        for op in extras[:extra_count]:
            if op not in round_ops:
                round_ops.append(op)
        random.shuffle(round_ops)
        seq.append(round_ops)
        used.update(round_ops)

    # If globally missing XOR or PERM, enforce addition in the last round
    if "XOR" not in used:
        if "XOR" not in seq[-1]:
            seq[-1].append("XOR")
    if "PERM" not in used:
        if "PERM" not in seq[-1]:
            seq[-1].append("PERM")
    # Deduplicate while preserving order in last round
    seen = set()
    fixed_last = []
    for op in seq[-1]:
        if op not in seen:
            fixed_last.append(op)
            seen.add(op)
    seq[-1] = fixed_last
    return seq


def encrypt_text_general(
    plaintext: str,
    round_keys: List[str],
    perm_tables: List[List[int]],
    op_seq: List[List[str]],
    rotate_steps: List[int],
) -> str:
    rounds = len(round_keys)
    if not (rounds == len(perm_tables) == len(op_seq) == len(rotate_steps)):
        raise ValueError("round parameters must have the same length")
    out_chunks: List[str] = []
    for ch in plaintext:
        if not ("A" <= ch <= "Z"):
            raise ValueError("plaintext must be uppercase A-Z letters only")
        b = _char_to_bin8(ch)
        for r in range(rounds):
            for op in op_seq[r]:
                if op == "XOR":
                    b = _xor_bits(b, round_keys[r])
                elif op == "PERM":
                    b = _permute(b, perm_tables[r])
                elif op == "ROT_L":
                    b = _rot_left(b, rotate_steps[r])
                elif op == "ROT_R":
                    b = _rot_right(b, rotate_steps[r])
                elif op == "NOT":
                    b = _bit_not(b)
                else:
                    raise ValueError(f"unknown op {op}")
        out_chunks.append(b)
    return "".join(out_chunks)


def decrypt_text_general(
    ciphertext: str,
    round_keys: List[str],
    inv_perm_tables: List[List[int]],
    op_seq: List[List[str]],
    rotate_steps: List[int],
) -> str:
    rounds = len(round_keys)
    if not (rounds == len(inv_perm_tables) == len(op_seq) == len(rotate_steps)):
        raise ValueError("round parameters must have the same length")
    if len(ciphertext) % 8 != 0:
        raise ValueError("ciphertext length must be a multiple of 8")
    if any(c not in "01" for c in ciphertext):
        raise ValueError("ciphertext must be a binary string")

    chars: List[str] = []
    for i in range(0, len(ciphertext), 8):
        b = ciphertext[i : i + 8]
        # reverse rounds
        for r in range(rounds - 1, -1, -1):
            # reverse ops in the round
            for op in reversed(op_seq[r]):
                if op == "XOR":
                    b = _xor_bits(b, round_keys[r])  # XOR is its own inverse
                elif op == "PERM":
                    b = _inv_permute(b, inv_perm_tables[r])
                elif op == "ROT_L":
                    b = _rot_right(b, rotate_steps[r])  # inverse of ROT_L
                elif op == "ROT_R":
                    b = _rot_left(b, rotate_steps[r])  # inverse of ROT_R
                elif op == "NOT":
                    b = _bit_not(b)  # NOT is its own inverse
                else:
                    raise ValueError(f"unknown op {op}")
        ch = _bin8_to_char(b)
        if not ("A" <= ch <= "Z"):
            raise ValueError("decrypted character not uppercase A-Z")
        chars.append(ch)
    return "".join(chars)


# ---------- Formatting helpers for desc-safe strings ----------
def format_keys(round_keys: List[str]) -> str:
    parts = []
    for i, k in enumerate(round_keys, 1):
        parts.append(f"第{i}轮密钥 {k}")
    return " ".join(parts)


def format_perms(tables: List[List[int]]) -> str:
    parts = []
    for i, t in enumerate(tables, 1):
        parts.append("第" + str(i) + "轮置换表 " + " ".join(str(x) for x in t))
    return " ".join(parts)


def format_inv_perms(inv_tables: List[List[int]]) -> str:
    parts = []
    for i, t in enumerate(inv_tables, 1):
        parts.append("第" + str(i) + "轮逆置换表 " + " ".join(str(x) for x in t))
    return " ".join(parts)


def format_rotates(steps: List[int]) -> str:
    parts = []
    for i, s in enumerate(steps, 1):
        parts.append(f"第{i}轮旋转步数 {s}")
    return " ".join(parts)


def ops_to_str(op_seq: List[List[str]]) -> str:
    parts = []
    for i, ops in enumerate(op_seq, 1):
        parts.append("第" + str(i) + "轮操作顺序 " + " ".join(ops))
    return " ".join(parts)


# ---------- Intermediate stage selection ----------
def pick_stage_round(op_seq: List[List[str]]) -> int:
    return random.randint(0, len(op_seq) - 1)


def pick_stage_kind(op_seq: List[List[str]], round_idx: int) -> str:
    ops = op_seq[round_idx]
    if not ops:
        return "XOR"
    return random.choice(ops)


def pick_char_index(n_chars: int) -> int:
    return random.randint(0, n_chars - 1)


def get_stage_output(
    plaintext: str,
    round_keys: List[str],
    perm_tables: List[List[int]],
    op_seq: List[List[str]],
    rotate_steps: List[int],
    round_idx: int,
    stage_kind: str,
    char_index: int,
) -> str:
    """
    Compute the 8-bit state of plaintext[char_index] immediately after applying
    'stage_kind' in round 'round_idx' during encryption.
    """
    if not (0 <= char_index < len(plaintext)):
        raise ValueError("char_index out of range")
    b = _char_to_bin8(plaintext[char_index])
    for r in range(round_idx + 1):
        for op in op_seq[r]:
            if op == "XOR":
                b = _xor_bits(b, round_keys[r])
            elif op == "PERM":
                b = _permute(b, perm_tables[r])
            elif op == "ROT_L":
                b = _rot_left(b, rotate_steps[r])
            elif op == "ROT_R":
                b = _rot_right(b, rotate_steps[r])
            elif op == "NOT":
                b = _bit_not(b)
            else:
                raise ValueError(f"unknown op {op}")
            if r == round_idx and op == stage_kind:
                return b
    raise ValueError("stage_kind not present in the selected round")


# ---------- New utilities for expansion ----------
def sample_every_k(bits: str, step: int, offset: int) -> str:
    """
    From binary string 'bits', take every 'step' bits starting at 'offset'.
    Example: bits='abcdef', step=2, offset=1 -> b d f (in indices 1,3,5).
    """
    if any(c not in "01" for c in bits):
        raise ValueError("bits must be a binary string")
    if step <= 0:
        raise ValueError("step must be positive")
    if not (0 <= offset < step):
        offset = offset % step
    return "".join(bits[i] for i in range(offset, len(bits), step))


def ensure_unique_recovery(
    ciphertext: str,
    round_keys: List[str],
    perm_tables: List[List[int]],
    inv_perm_tables: List[List[int]],
    op_seq: List[List[str]],
    rotate_steps: List[int],
) -> bool:
    """
    Strong consistency check:
    1) Decrypt ciphertext to plaintext and ensure it is uppercase A-Z.
    2) Re-encrypt plaintext using forward perm_tables and ensure round-trip equals original ciphertext.
    """
    try:
        pt = decrypt_text_general(ciphertext, round_keys, inv_perm_tables, op_seq, rotate_steps)
        if not (isinstance(pt, str) and len(pt) > 0 and all("A" <= ch <= "Z" for ch in pt)):
            return False
        ct = encrypt_text_general(pt, round_keys, perm_tables, op_seq, rotate_steps)
        return ct == ciphertext
    except Exception:
        return False


def is_bin_str(s: str) -> bool:
    """Return True iff s consists only of '0' and '1'."""
    return isinstance(s, str) and all(c in "01" for c in s)


def is_upper_text(s: str) -> bool:
    """Return True iff s is non-empty and consists only of uppercase A-Z letters."""
    return isinstance(s, str) and len(s) > 0 and all("A" <= ch <= "Z" for ch in s)


def trace_round_ends(
    plaintext: str,
    round_keys: List[str],
    perm_tables: List[List[int]],
    op_seq: List[List[str]],
    rotate_steps: List[int],
) -> str:
    """
    Return a long binary string by concatenating, for each character in plaintext
    and for each round r, the 8-bit state at the end of round r (i.e., after all ops in round r).
    Order: for char_index in [0..len(plaintext)-1], for round r in [0..rounds-1], append state_end_round_r.
    """
    rounds = len(round_keys)
    if not (rounds == len(perm_tables) == len(op_seq) == len(rotate_steps)):
        raise ValueError("round parameters must have the same length")
    long_bits: List[str] = []
    for ch in plaintext:
        if not ("A" <= ch <= "Z"):
            raise ValueError("plaintext must be uppercase A-Z letters only")
        b = _char_to_bin8(ch)
        for r in range(rounds):
            for op in op_seq[r]:
                if op == "XOR":
                    b = _xor_bits(b, round_keys[r])
                elif op == "PERM":
                    b = _permute(b, perm_tables[r])
                elif op == "ROT_L":
                    b = _rot_left(b, rotate_steps[r])
                elif op == "ROT_R":
                    b = _rot_right(b, rotate_steps[r])
                elif op == "NOT":
                    b = _bit_not(b)
                else:
                    raise ValueError(f"unknown op {op}")
            # end of round r
            long_bits.append(b)
    return "".join(long_bits)


# ---------- New helper operators for YAML ----------
def bin_len(s: str) -> int:
    """Return the length of a string (used for binary strings length in YAML)."""
    return len(s)


def ops_alias_str() -> str:
    """Return mapping description for operation labels without redundant prefix."""
    return "XOR 按位异或 PERM 固定置换 ROT_L 左旋 ROT_R 右旋 NOT 按位取反"