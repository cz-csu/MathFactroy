# filename: cipher_21_7.py

import random
from typing import List

# -------------------------
# Validation helpers
# -------------------------
def _validate_key(key: str) -> None:
    if not isinstance(key, str):
        raise ValueError("Key must be a string of 0/1 characters.")
    if len(key) != 8:
        raise ValueError("Key length must be 8 bits.")
    if any(c not in "01" for c in key):
        raise ValueError("Key must contain only 0 and 1.")

def _validate_perm(perm: List[int]) -> None:
    if not isinstance(perm, list):
        raise ValueError("Permutation must be a list of integers.")
    if len(perm) != 8:
        raise ValueError("Permutation length must be 8.")
    if sorted(perm) != list(range(8)):
        raise ValueError("Permutation must be a reordering of [0..7].")

def _validate_bit(val: int, name: str) -> None:
    if not isinstance(val, int) or val not in (0, 1):
        raise ValueError(f"{name} must be 0 or 1.")

def _validate_rotate_bits(r: int) -> None:
    if not isinstance(r, int) or r < 0 or r > 7:
        raise ValueError("rotate_bits must be an integer in [0, 7].")

def _validate_bitstr8(s: str, name: str) -> None:
    if not isinstance(s, str) or len(s) != 8 or any(c not in "01" for c in s):
        raise ValueError(f"{name} must be an 8-bit string of 0/1.")

# -------------------------
# Bit/byte helpers
# -------------------------
def _char_to_bits(ch: str) -> str:
    return format(ord(ch), "08b")

def _xor_bits(a_bits: str, b_bits: str) -> str:
    return "".join("1" if ab != bb else "0" for ab, bb in zip(a_bits, b_bits))

def _apply_perm_out_eq_in_perm(bitstr: str, perm: List[int]) -> str:
    # Rule: out[i] = in[perm[i]]
    inp = list(bitstr)
    out = [inp[perm[i]] for i in range(8)]
    return "".join(out)

def _apply_perm_out_perm_eq_in(bitstr: str, perm: List[int]) -> str:
    # Rule: out[perm[i]] = in[i]
    inp = list(bitstr)
    out = ["0"] * 8
    for i in range(8):
        out[perm[i]] = inp[i]
    return "".join(out)

def _invert_perm(perm: List[int]) -> List[int]:
    inv = [0] * len(perm)
    for i, p in enumerate(perm):
        inv[p] = i
    return inv

def _apply_nibble_swap(bitstr: str) -> str:
    # Swap high nibble and low nibble: [0..3] <-> [4..7]
    return bitstr[4:] + bitstr[:4]

def _rotate_left(bitstr: str, r: int) -> str:
    r = r % 8
    if r == 0:
        return bitstr
    return bitstr[r:] + bitstr[:r]

def _rotate_right(bitstr: str, r: int) -> str:
    r = r % 8
    if r == 0:
        return bitstr
    return bitstr[-r:] + bitstr[:-r]

def _bits8_to_hex(bitstr: str) -> str:
    val = int(bitstr, 2)
    return format(val, "02X")

# -------------------------
# Generators
# -------------------------
def gen_key8() -> str:
    """Generate a random 8-bit key string of 0/1."""
    return "".join(random.choice("01") for _ in range(8))

def gen_perm8() -> List[int]:
    """Generate a random permutation of indices [0..7]."""
    arr = list(range(8))
    random.shuffle(arr)
    return arr

def gen_plaintext(n: int, alpha_id: int) -> str:
    """
    Generate a random ASCII string of length n based on alphabet category.
    alpha_id:
        0 -> 'A'-'Z' + '0'-'9'
        1 -> 'A'-'Z'
        2 -> '0'-'9'
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be positive int.")
    if alpha_id not in (0, 1, 2):
        raise ValueError("alpha_id must be 0, 1, or 2.")
    if alpha_id == 0:
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    elif alpha_id == 1:
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    else:
        alphabet = "0123456789"
    return "".join(random.choice(alphabet) for _ in range(n))

def gen_pipeline_order(use_nibble: int, use_rotate: int, use_chain: int) -> List[str]:
    """
    Generate a pipeline order in canonical execution sequence:
      xor -> perm -> nib?(if enabled) -> rot?(if enabled) -> chain?(if enabled)
    No random shuffling to ensure description matches actual execution.
    """
    _validate_bit(use_nibble, "use_nibble")
    _validate_bit(use_rotate, "use_rotate")
    _validate_bit(use_chain, "use_chain")
    base = ["xor", "perm"]
    if use_nibble == 1:
        base.append("nib")
    if use_rotate == 1:
        base.append("rot")
    if use_chain == 1:
        base.append("chain")
    return base

def bits_to_hex2(bitstr8: str) -> str:
    """Convert an 8-bit string to uppercase 2-hex-digit string."""
    _validate_bitstr8(bitstr8, "bitstr8")
    return _bits8_to_hex(bitstr8)

def derive_chain_mask(k_even: str, k_odd: str, rotate_bits: int) -> str:
    """
    Derive an 8-bit chain mask from keys and rotation count:
      mask_bits = rot_left( k_even XOR (rot_right(k_odd, 1)), rotate_bits )
    """
    _validate_key(k_even)
    _validate_key(k_odd)
    _validate_rotate_bits(rotate_bits)
    xor_bits = _xor_bits(k_even, _rotate_right(k_odd, 1))
    mask = _rotate_left(xor_bits, rotate_bits)
    return mask

# -------------------------
# Core per-byte transformer
# -------------------------
def _per_byte_transform(
    bits: str,
    idx: int,
    k_even: str,
    k_odd: str,
    perm: List[int],
    parity_offset: int,
    perm_mode: int,
    use_nibble: int,
    rotate_bits: int,
    rotate_dir: int,
    perm_parity_flip: int,
    use_rotate: int
) -> str:
    """Apply the per-byte pipeline without cross-byte chaining."""
    _validate_key(k_even)
    _validate_key(k_odd)
    _validate_perm(perm)
    _validate_bit(parity_offset, "parity_offset")
    _validate_bit(perm_mode, "perm_mode")
    _validate_bit(use_nibble, "use_nibble")
    _validate_bit(rotate_dir, "rotate_dir")
    _validate_bit(perm_parity_flip, "perm_parity_flip")
    _validate_bit(use_rotate, "use_rotate")
    _validate_rotate_bits(rotate_bits)

    cur = bits
    # XOR step based on parity
    key = k_even if ((idx + parity_offset) % 2 == 0) else k_odd
    cur = _xor_bits(cur, key)

    # Permutation step, possibly using inverse on odd positions when flip enabled
    use_inv = (perm_parity_flip == 1 and ((idx + parity_offset) % 2 == 1))
    active_perm = _invert_perm(perm) if use_inv else perm
    if perm_mode == 0:
        cur = _apply_perm_out_eq_in_perm(cur, active_perm)
    else:
        cur = _apply_perm_out_perm_eq_in(cur, active_perm)

    # Optional nibble swap
    if use_nibble == 1:
        cur = _apply_nibble_swap(cur)

    # Optional rotate (only when enabled and rotate_bits > 0)
    if use_rotate == 1 and rotate_bits > 0:
        cur = _rotate_left(cur, rotate_bits) if rotate_dir == 0 else _rotate_right(cur, rotate_bits)

    return cur

# -------------------------
# Core cipher with pipeline + optional chain
# -------------------------
def alt_perm_xor_cipher(
    plaintext: str,
    k_even: str,
    k_odd: str,
    perm: List[int],
    parity_offset: int = 0,
    perm_mode: int = 0,
    outfmt: str = "hex",
    pipeline: List[str] = None,
    use_nibble: int = 0,
    rotate_bits: int = 0,
    rotate_dir: int = 0,
    perm_parity_flip: int = 0,
    use_chain: int = 0,
    chain_mode: int = 0,
    chain_mask_bits: str = "00000000",
    use_rotate: int = 0
) -> str:
    """
    Alternating-key XOR + per-byte configurable pipeline + optional cross-byte chain.

    Per-byte tokens are executed in canonical order:
      xor -> perm -> nib? -> rot?  (if enabled)
    'chain' token, if present, is applied after all per-byte operations across the byte sequence:
      mode 0: out[0] = in[0] XOR mask; out[i] = in[i] XOR out[i-1] for i >= 1
      mode 1: out[0] = in[0]; out[i] = in[i] XOR in[i-1] XOR mask for i >= 1
    """
    if not isinstance(plaintext, str):
        raise ValueError("Plaintext must be a string.")
    _validate_key(k_even)
    _validate_key(k_odd)
    _validate_perm(perm)
    _validate_bit(parity_offset, "parity_offset")
    _validate_bit(perm_mode, "perm_mode")
    _validate_bit(use_nibble, "use_nibble")
    _validate_bit(rotate_dir, "rotate_dir")
    _validate_bit(perm_parity_flip, "perm_parity_flip")
    _validate_bit(use_chain, "use_chain")
    _validate_bit(chain_mode, "chain_mode")
    _validate_bit(use_rotate, "use_rotate")
    _validate_rotate_bits(rotate_bits)
    _validate_bitstr8(chain_mask_bits, "chain_mask_bits")

    # Validate pipeline tokens if provided
    want_chain = False
    if pipeline is not None:
        allowed = {"xor", "perm", "nib", "rot", "chain"}
        for t in pipeline:
            if t not in allowed:
                raise ValueError("Invalid pipeline token: " + str(t))
        if "xor" not in pipeline or "perm" not in pipeline:
            raise ValueError("Pipeline must include both 'xor' and 'perm'.")
        want_chain = ("chain" in pipeline)
    else:
        # default want_chain according to use_chain
        want_chain = (use_chain == 1)

    # Per-byte transform
    per_byte_bits = []
    for i, ch in enumerate(plaintext):
        bits = _char_to_bits(ch)
        cur = _per_byte_transform(bits, i, k_even, k_odd, perm, parity_offset,
                                  perm_mode, use_nibble, rotate_bits, rotate_dir,
                                  perm_parity_flip, use_rotate)
        per_byte_bits.append(cur)

    # Apply chain if requested
    out_bits = list(per_byte_bits)
    if use_chain == 1 or want_chain:
        mask = chain_mask_bits
        if chain_mode == 0:
            for i in range(len(out_bits)):
                if i == 0:
                    out_bits[i] = _xor_bits(out_bits[i], mask)
                else:
                    out_bits[i] = _xor_bits(out_bits[i], out_bits[i - 1])
        else:
            for i in range(len(out_bits)):
                if i == 0:
                    # no mask on first byte for mode 1
                    out_bits[i] = out_bits[i]
                else:
                    out_bits[i] = _xor_bits(_xor_bits(out_bits[i], per_byte_bits[i - 1]), mask)

    if outfmt.lower() == "hex":
        return "".join(_bits8_to_hex(b) for b in out_bits)
    else:
        raise ValueError("Unsupported output format: " + str(outfmt))

def cipher_per_byte_only_hex(
    plaintext: str,
    k_even: str,
    k_odd: str,
    perm: List[int],
    parity_offset: int = 0,
    perm_mode: int = 0,
    outfmt: str = "hex",
    pipeline: List[str] = None,
    use_nibble: int = 0,
    rotate_bits: int = 0,
    rotate_dir: int = 0,
    perm_parity_flip: int = 0,
    use_rotate: int = 0
) -> str:
    """
    Compute the hex output after the per-byte pipeline only (no chain).
    """
    if not isinstance(plaintext, str):
        raise ValueError("Plaintext must be a string.")
    _validate_key(k_even)
    _validate_key(k_odd)
    _validate_perm(perm)
    _validate_bit(parity_offset, "parity_offset")
    _validate_bit(perm_mode, "perm_mode")
    _validate_bit(use_nibble, "use_nibble")
    _validate_bit(rotate_dir, "rotate_dir")
    _validate_bit(perm_parity_flip, "perm_parity_flip")
    _validate_bit(use_rotate, "use_rotate")
    _validate_rotate_bits(rotate_bits)

    # Validate tokens if provided
    if pipeline is not None:
        allowed = {"xor", "perm", "nib", "rot", "chain"}
        for t in pipeline:
            if t not in allowed:
                raise ValueError("Invalid pipeline token: " + str(t))
        if "xor" not in pipeline or "perm" not in pipeline:
            raise ValueError("Pipeline must include both 'xor' and 'perm'.")

    out_bits = []
    for i, ch in enumerate(plaintext):
        bits = _char_to_bits(ch)
        cur = _per_byte_transform(bits, i, k_even, k_odd, perm, parity_offset,
                                  perm_mode, use_nibble, rotate_bits, rotate_dir,
                                  perm_parity_flip, use_rotate)
        out_bits.append(cur)

    if outfmt.lower() == "hex":
        return "".join(_bits8_to_hex(b) for b in out_bits)
    else:
        raise ValueError("Unsupported output format: " + str(outfmt))

def xor_only_hex(plaintext: str, k_even: str, k_odd: str, parity_offset: int = 0) -> str:
    """
    Perform only the XOR step per character and output uppercase hex bytes.
    """
    if not isinstance(plaintext, str):
        raise ValueError("Plaintext must be a string.")
    _validate_key(k_even)
    _validate_key(k_odd)
    _validate_bit(parity_offset, "parity_offset")

    blocks_hex = []
    for i, ch in enumerate(plaintext):
        bits = _char_to_bits(ch)
        key = k_even if ((i + parity_offset) % 2 == 0) else k_odd
        xored = _xor_bits(bits, key)
        blocks_hex.append(_bits8_to_hex(xored))
    return "".join(blocks_hex)

# -------------------------
# Rendering helpers
# -------------------------
def render_pipeline_desc(tokens: List[str], perm_mode: int, rotate_dir: int, rotate_bits: int,
                         use_rotate: int, use_chain: int, chain_mode: int, perm_parity_flip: int) -> str:
    """
    Render a human-friendly Chinese description of the pipeline tokens and modes.
    """
    name_map = {
        "xor": "按位异或",
        "perm": "比特置换",
        "nib": "半字节交换",
        "rot": "循环位移",
        "chain": "连锁异或"
    }
    steps = " -> ".join(name_map[t] for t in tokens)
    perm_text = "位置 i 输出取自输入下标 perm[i]" if perm_mode == 0 else "输出下标 perm[i]处取自输入位置 i"
    flip_text = "置换按偶奇交替使用 P 的逆" if perm_parity_flip == 1 else "置换不使用交替逆"
    if use_rotate == 0 or rotate_bits == 0:
        rot_text = "未启用循环位移"
    else:
        rot_text = ("左移" if rotate_dir == 0 else "右移") + str(rotate_bits) + "位"
    chain_text = "启用连锁异或，模式 " + str(chain_mode) if use_chain == 1 else "未启用连锁异或"
    return f"处理流水线顺序为 {steps}；置换规则为：{perm_text}；{flip_text}；位移规则为：{rot_text}；{chain_text}。"

# -------------------------
# Uniqueness and sanity verification
# -------------------------
def verify_cipher_instance(
    plaintext: str,
    k_even: str,
    k_odd: str,
    perm: List[int],
    parity_offset: int,
    perm_mode: int,
    pipeline: List[str],
    use_nibble: int,
    rotate_bits: int,
    rotate_dir: int,
    perm_parity_flip: int,
    use_chain: int,
    chain_mode: int,
    chain_mask_bits: str,
    use_rotate: int
) -> bool:
    """
    Verify:
      1) Parameters are valid.
      2) Per-byte mapping is bijective for both parity classes by exhaustive check over 256 inputs.
      3) Pipeline includes required steps and matches enable flags.
      4) Final output length and format are consistent.
    """
    # Basic validation
    if not isinstance(plaintext, str) or len(plaintext) <= 0:
        return False
    _validate_key(k_even)
    _validate_key(k_odd)
    _validate_perm(perm)
    _validate_bit(parity_offset, "parity_offset")
    _validate_bit(perm_mode, "perm_mode")
    _validate_bit(use_nibble, "use_nibble")
    _validate_bit(rotate_dir, "rotate_dir")
    _validate_bit(perm_parity_flip, "perm_parity_flip")
    _validate_bit(use_chain, "use_chain")
    _validate_bit(chain_mode, "chain_mode")
    _validate_bit(use_rotate, "use_rotate")
    _validate_rotate_bits(rotate_bits)
    _validate_bitstr8(chain_mask_bits, "chain_mask_bits")

    # Pipeline checks
    if pipeline is None:
        return False
    if "xor" not in pipeline or "perm" not in pipeline:
        return False
    for t in pipeline:
        if t not in {"xor", "perm", "nib", "rot", "chain"}:
            return False
    # Consistency: rot token presence must align with use_rotate flag
    has_rot_token = "rot" in pipeline
    if has_rot_token and use_rotate == 0:
        return False
    if (use_rotate == 1) and (rotate_bits > 0) and (not has_rot_token):
        return False

    # Per-byte bijection for parity classes 0 and 1
    def map_all(parity_bit: int) -> List[int]:
        seen = set()
        out = []
        for v in range(256):
            bits = format(v, "08b")
            cur = _per_byte_transform(bits,
                                      idx=0 if parity_bit == 0 else 1,  # force parity class
                                      k_even=k_even,
                                      k_odd=k_odd,
                                      perm=perm,
                                      parity_offset=parity_offset,
                                      perm_mode=perm_mode,
                                      use_nibble=use_nibble,
                                      rotate_bits=rotate_bits,
                                      rotate_dir=rotate_dir,
                                      perm_parity_flip=perm_parity_flip,
                                      use_rotate=use_rotate)
            val = int(cur, 2)
            out.append(val)
            seen.add(val)
        assert len(seen) == 256, "Per-byte map is not bijective"
        return out

    try:
        map_all(0)
        map_all(1)
    except AssertionError:
        return False

    # Basic consistency on final hex
    try:
        ciph = alt_perm_xor_cipher(plaintext, k_even, k_odd, perm, parity_offset, perm_mode,
                                   "hex", pipeline, use_nibble, rotate_bits, rotate_dir,
                                   perm_parity_flip, use_chain, chain_mode, chain_mask_bits, use_rotate)
        if len(ciph) != len(plaintext) * 2:
            return False
        if any(ch not in "0123456789ABCDEF" for ch in ciph):
            return False
    except Exception:
        return False

    return True

# -------------------------
# Ordered wrappers to match YAML call order
# -------------------------
def alt_perm_xor_cipher_ordered(
    plaintext: str,
    k_even: str,
    k_odd: str,
    perm: List[int],
    parity_offset: int,
    perm_mode: int,
    pipeline_order: List[str],
    use_nibble: int,
    rotate_bits: int,
    rotate_dir: int,
    perm_parity_flip: int,
    use_chain: int,
    chain_mode: int,
    chain_mask: str,
    use_rotate: int
) -> str:
    """
    Wrapper that matches the YAML call order and delegates to alt_perm_xor_cipher.
    """
    return alt_perm_xor_cipher(
        plaintext=plaintext,
        k_even=k_even,
        k_odd=k_odd,
        perm=perm,
        parity_offset=parity_offset,
        perm_mode=perm_mode,
        outfmt="hex",
        pipeline=pipeline_order,
        use_nibble=use_nibble,
        rotate_bits=rotate_bits,
        rotate_dir=rotate_dir,
        perm_parity_flip=perm_parity_flip,
        use_chain=use_chain,
        chain_mode=chain_mode,
        chain_mask_bits=chain_mask,
        use_rotate=use_rotate
    )

def cipher_per_byte_only_hex_ordered(
    plaintext: str,
    k_even: str,
    k_odd: str,
    perm: List[int],
    parity_offset: int,
    perm_mode: int,
    pipeline_order: List[str],
    use_nibble: int,
    rotate_bits: int,
    rotate_dir: int,
    perm_parity_flip: int,
    use_rotate: int
) -> str:
    """
    Wrapper that matches the YAML call order and delegates to cipher_per_byte_only_hex.
    """
    return cipher_per_byte_only_hex(
        plaintext=plaintext,
        k_even=k_even,
        k_odd=k_odd,
        perm=perm,
        parity_offset=parity_offset,
        perm_mode=perm_mode,
        outfmt="hex",
        pipeline=pipeline_order,
        use_nibble=use_nibble,
        rotate_bits=rotate_bits,
        rotate_dir=rotate_dir,
        perm_parity_flip=perm_parity_flip,
        use_rotate=use_rotate
    )