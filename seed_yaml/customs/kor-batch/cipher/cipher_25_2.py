# filename: cipher_25_1.py
import hashlib
import random
import string
from typing import List


def _key_bytes() -> bytes:
    """
    Compute the SHA-256 digest of the fixed key literal SECRET_KEY.
    Returns 32-byte key for XOR stream.
    """
    return hashlib.sha256(b"SECRET_KEY").digest()


def random_uppercase(min_len: int, max_len: int) -> str:
    """
    Generate a random uppercase ASCII letters string with length in [min_len, max_len].
    """
    if not isinstance(min_len, int) or not isinstance(max_len, int):
        raise TypeError("length bounds must be integers")
    if min_len <= 0 or max_len < min_len:
        raise ValueError("invalid length bounds")
    n = random.randint(min_len, max_len)
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(n))


def random_bool_prob(p: float) -> bool:
    """
    Return True with probability p in [0,1].
    """
    if not isinstance(p, (int, float)) or not (0.0 <= p <= 1.0):
        raise ValueError("p must be in [0,1]")
    return random.random() < p


# --------- V1 legacy (kept for compatibility) ---------
def _validate_mask_params(offset: int, stride: int) -> None:
    if not isinstance(offset, int) or not isinstance(stride, int):
        raise TypeError("offset and stride must be integers")
    if stride <= 0:
        raise ValueError("stride must be positive")
    if not (0 <= offset < stride):
        raise ValueError("offset must be in [0, stride-1]")


def encrypt_masked_xor_hex(plaintext: str, offset: int, stride: int) -> str:
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    if not plaintext.isalpha() or plaintext != plaintext.upper():
        raise ValueError("plaintext must be uppercase letters without spaces or punctuation")
    _validate_mask_params(offset, stride)
    key = _key_bytes()
    pt = plaintext.encode("ascii")
    out = bytearray(len(pt))
    for i in range(len(pt)):
        if (i + offset) % stride == 0:
            out[i] = pt[i] ^ key[i % len(key)]
        else:
            out[i] = pt[i]
    return bytes(out).hex()


def decrypt_masked_xor_hex(ciphertext: str, offset: int, stride: int) -> str:
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    _validate_mask_params(offset, stride)
    try:
        ct = bytes.fromhex(ciphertext)
    except ValueError as e:
        raise ValueError("ciphertext must be a valid lowercase hexadecimal string") from e
    key = _key_bytes()
    out = bytearray(len(ct))
    for i in range(len(ct)):
        if (i + offset) % stride == 0:
            out[i] = ct[i] ^ key[i % len(key)]
        else:
            out[i] = ct[i]
    try:
        s = bytes(out).decode("ascii")
    except UnicodeDecodeError as e:
        raise ValueError("decrypted bytes are not valid ASCII") from e
    if not s.isalpha() or s != s.upper():
        raise ValueError("decrypted plaintext is not uppercase letters without punctuation/spaces")
    return s


# --------- V2 generalized rule set (kept for compatibility) ---------
def _validate_mod(offset: int, stride: int) -> None:
    if not isinstance(offset, int) or not isinstance(stride, int):
        raise TypeError("offset and stride must be integers")
    if stride <= 0:
        raise ValueError("stride must be positive")
    if not (0 <= offset < stride):
        raise ValueError("offset must satisfy 0 <= offset < stride")


def _validate_window(offset: int, window: int, active_len: int) -> None:
    if not all(isinstance(x, int) for x in (offset, window, active_len)):
        raise TypeError("offset, window, active_len must be integers")
    if window <= 1:
        raise ValueError("window must be at least 2")
    if not (0 <= offset < window):
        raise ValueError("offset must satisfy 0 <= offset < window")
    if not (1 <= active_len < window):
        raise ValueError("active_len must be in [1, window-1]")


def _validate_parity(offset: int, parity_even: bool) -> None:
    if not isinstance(offset, int):
        raise TypeError("offset must be integer")
    if not isinstance(parity_even, bool):
        raise TypeError("parity_even must be boolean")


def choose_rule_type() -> str:
    """
    Randomly choose a rule type from ['mod', 'window', 'parity'].
    """
    return random.choice(['mod', 'window', 'parity'])


def _mask_positions(length: int,
                    rule_type: str,
                    offset: int,
                    stride: int,
                    window: int,
                    active_len: int,
                    parity_even: bool) -> List[bool]:
    if not isinstance(length, int) or length < 0:
        raise ValueError("length must be non-negative integer")
    mask = [False] * length
    if rule_type == 'mod':
        _validate_mod(offset, stride)
        for i in range(length):
            if (i + offset) % stride == 0:
                mask[i] = True
    elif rule_type == 'window':
        _validate_window(offset, window, active_len)
        for i in range(length):
            pos = (i + offset) % window
            if 0 <= pos < active_len:
                mask[i] = True
    elif rule_type == 'parity':
        _validate_parity(offset, parity_even)
        for i in range(length):
            parity = (i + offset) % 2
            mask[i] = (parity == 0) if parity_even else (parity == 1)
    else:
        raise ValueError("unknown rule_type")
    return mask


def encrypt_masked_xor_hex_v2(plaintext: str,
                              rule_type: str,
                              offset: int,
                              stride: int,
                              window: int,
                              active_len: int,
                              parity_even: bool) -> str:
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    if not plaintext.isalpha() or plaintext != plaintext.upper():
        raise ValueError("plaintext must be uppercase letters without punctuation or spaces")
    key = _key_bytes()
    pt = plaintext.encode("ascii")
    mask = _mask_positions(len(pt), rule_type, offset, stride, window, active_len, parity_even)
    out = bytearray(len(pt))
    for i in range(len(pt)):
        if mask[i]:
            out[i] = pt[i] ^ key[i % len(key)]
        else:
            out[i] = pt[i]
    return bytes(out).hex()


def decrypt_masked_xor_hex_v2(ciphertext: str,
                              rule_type: str,
                              offset: int,
                              stride: int,
                              window: int,
                              active_len: int,
                              parity_even: bool) -> str:
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    try:
        ct = bytes.fromhex(ciphertext)
    except ValueError as e:
        raise ValueError("ciphertext must be a valid lowercase hexadecimal string") from e
    key = _key_bytes()
    mask = _mask_positions(len(ct), rule_type, offset, stride, window, active_len, parity_even)
    out = bytearray(len(ct))
    for i in range(len(ct)):
        if mask[i]:
            out[i] = ct[i] ^ key[i % len(key)]
        else:
            out[i] = ct[i]
    try:
        s = bytes(out).decode("ascii")
    except UnicodeDecodeError as e:
        raise ValueError("decrypted bytes are not valid ASCII") from e
    if not s.isalpha() or s != s.upper():
        raise ValueError("decrypted plaintext is not uppercase letters without punctuation or spaces")
    return s


def rule_desc(rule_type: str,
              offset: int,
              stride: int,
              window: int,
              active_len: int,
              parity_even: bool) -> str:
    if rule_type == 'mod':
        return f"掩码位置为所有字符索引 i 满足 i 加 {offset} 再对 {stride} 取模等于零的那些位置"
    elif rule_type == 'window':
        return f"掩码位置以周期 {window} 重复计算 从偏移 {offset} 开始的连续 {active_len} 个位置为掩码位置"
    elif rule_type == 'parity':
        return f"掩码位置为索引 i 加 {offset} 后的{'偶数' if parity_even else '奇数'}位置"
    else:
        return "未知规则"


# --------- V3 composite rule and post-processing ---------
def choose_combine_mode() -> str:
    """
    Randomly choose a mask combination mode from ['union', 'intersect', 'xor'].
    """
    return random.choice(['union', 'intersect', 'xor'])


def _combine_masks(m1: List[bool], m2: List[bool], mode: str) -> List[bool]:
    if len(m1) != len(m2):
        raise ValueError("mask lengths must match")
    if mode == 'union':
        return [a or b for a, b in zip(m1, m2)]
    elif mode == 'intersect':
        return [a and b for a, b in zip(m1, m2)]
    elif mode == 'xor':
        return [bool(a) ^ bool(b) for a, b in zip(m1, m2)]
    else:
        raise ValueError("unknown combine mode")


def _swap_nibbles_byte(b: int) -> int:
    return ((b & 0x0F) << 4) | ((b & 0xF0) >> 4)


def _rot_bytes_right(buf: bytes, r: int) -> bytes:
    n = len(buf)
    if n == 0:
        return buf
    r_mod = r % n
    if r_mod == 0:
        return buf
    return buf[-r_mod:] + buf[:-r_mod]


def _rot_bytes_left(buf: bytes, r: int) -> bytes:
    n = len(buf)
    if n == 0:
        return buf
    r_mod = r % n
    if r_mod == 0:
        return buf
    return buf[r_mod:] + buf[:r_mod]


def _final_mask(length: int,
                rule_type_a: str,
                offset: int,
                stride: int,
                window: int,
                active_len: int,
                parity_even: bool,
                use_second_rule: bool,
                rule_type_b: str,
                offset2: int,
                stride2: int,
                window2: int,
                active_len2: int,
                parity_even2: bool,
                combine_mode: str) -> List[bool]:
    """
    Build the final mask by combining rule A and optional rule B with given mode.
    """
    m1 = _mask_positions(length, rule_type_a, offset, stride, window, active_len, parity_even)
    if not use_second_rule:
        return m1
    m2 = _mask_positions(length, rule_type_b, offset2, stride2, window2, active_len2, parity_even2)
    return _combine_masks(m1, m2, combine_mode)


def encrypt_masked_xor_hex_v3(plaintext: str,
                              rule_type_a: str,
                              use_second_rule: bool,
                              rule_type_b: str,
                              combine_mode: str,
                              offset: int,
                              stride: int,
                              window: int,
                              active_len: int,
                              parity_even: bool,
                              offset2: int,
                              stride2: int,
                              window2: int,
                              active_len2: int,
                              parity_even2: bool,
                              nibble_swap: bool,
                              rot: int) -> str:
    """
    Composite encrypt:
    1) compute final mask by combining rule A and optional rule B;
    2) on masked positions: XOR with key, optional nibble swap; on unmasked positions: keep original;
    3) rotate bytes to the right by rot;
    4) output lowercase hex string.
    """
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    if not plaintext.isalpha() or plaintext != plaintext.upper():
        raise ValueError("plaintext must be uppercase letters without punctuation or spaces")
    if not isinstance(nibble_swap, bool):
        raise TypeError("nibble_swap must be boolean")
    if not isinstance(rot, int) or rot < 0:
        raise ValueError("rot must be non-negative integer")
    key = _key_bytes()
    pt = plaintext.encode("ascii")
    mask = _final_mask(len(pt),
                       rule_type_a, offset, stride, window, active_len, parity_even,
                       use_second_rule, rule_type_b, offset2, stride2, window2, active_len2, parity_even2,
                       combine_mode)
    out = bytearray(len(pt))
    for i in range(len(pt)):
        if mask[i]:
            b = pt[i] ^ key[i % len(key)]
            if nibble_swap:
                b = _swap_nibbles_byte(b)
            out[i] = b
        else:
            out[i] = pt[i]
    rotated = _rot_bytes_right(bytes(out), rot)
    return rotated.hex()


def decrypt_masked_xor_hex_v3(ciphertext: str,
                              rule_type_a: str,
                              use_second_rule: bool,
                              rule_type_b: str,
                              combine_mode: str,
                              offset: int,
                              stride: int,
                              window: int,
                              active_len: int,
                              parity_even: bool,
                              offset2: int,
                              stride2: int,
                              window2: int,
                              active_len2: int,
                              parity_even2: bool,
                              nibble_swap: bool,
                              rot: int) -> str:
    """
    Composite decrypt (inverse of encrypt):
    1) parse hex to bytes;
    2) rotate bytes to the left by rot;
    3) on masked positions: inverse of post-processing then XOR with key; unmasked positions: keep original;
    4) decode ASCII and require uppercase letters only.
    """
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    if not isinstance(nibble_swap, bool):
        raise TypeError("nibble_swap must be boolean")
    if not isinstance(rot, int) or rot < 0:
        raise ValueError("rot must be non-negative integer")
    try:
        ct = bytes.fromhex(ciphertext)
    except ValueError as e:
        raise ValueError("ciphertext must be a valid lowercase hexadecimal string") from e
    key = _key_bytes()
    unrot = _rot_bytes_left(ct, rot)
    mask = _final_mask(len(unrot),
                       rule_type_a, offset, stride, window, active_len, parity_even,
                       use_second_rule, rule_type_b, offset2, stride2, window2, active_len2, parity_even2,
                       combine_mode)
    out = bytearray(len(unrot))
    for i in range(len(unrot)):
        if mask[i]:
            b = unrot[i]
            if nibble_swap:
                b = _swap_nibbles_byte(b)  # self-inverse
            b = b ^ key[i % len(key)]
            out[i] = b
        else:
            out[i] = unrot[i]
    try:
        s = bytes(out).decode("ascii")
    except UnicodeDecodeError as e:
        raise ValueError("decrypted bytes are not valid ASCII") from e
    if not s.isalpha() or s != s.upper():
        raise ValueError("decrypted plaintext is not uppercase letters without punctuation or spaces")
    return s


def _mode_cn(mode: str) -> str:
    if mode == 'union':
        return '并集'
    if mode == 'intersect':
        return '交集'
    if mode == 'xor':
        return '对称差'
    return '未知组合'


def _rule_cn(rule_type: str,
             offset: int, stride: int,
             window: int, active_len: int,
             parity_even: bool) -> str:
    if rule_type == 'mod':
        return f"以取模为准 位置 i 满足 i 加 {offset} 对 {stride} 取模等于零"
    if rule_type == 'window':
        return f"以窗口为准 周期 {window} 从偏移 {offset} 起的连续 {active_len} 个位置"
    if rule_type == 'parity':
        return f"以奇偶为准 位置 i 加 {offset} 后的{'偶数' if parity_even else '奇数'}位置"
    return "未知规则"


def rule_desc_v3(rule_type_a: str,
                 use_second_rule: bool,
                 rule_type_b: str,
                 combine_mode: str,
                 offset: int,
                 stride: int,
                 window: int,
                 active_len: int,
                 parity_even: bool,
                 offset2: int,
                 stride2: int,
                 window2: int,
                 active_len2: int,
                 parity_even2: bool,
                 nibble_swap: bool,
                 rot: int) -> str:
    """
    Return a full Chinese description for composite mask and post-processing.
    """
    part_a = _rule_cn(rule_type_a, offset, stride, window, active_len, parity_even)
    if use_second_rule:
        part_b = _rule_cn(rule_type_b, offset2, stride2, window2, active_len2, parity_even2)
        comb = _mode_cn(combine_mode)
        mask_text = f"最终掩码由两条规则合成 第一条为 {part_a} 第二条为 {part_b} 两条规则按 {comb} 合并得到掩码位置"
    else:
        mask_text = f"最终掩码由单条规则确定 规则为 {part_a}"
    post1 = "启用半字节交换 仅对掩码位置的字节在异或后交换高四位与低四位" if nibble_swap else "不启用半字节交换"
    post2 = f"随后将整个字节序列整体右旋 {rot} 个位置"
    return f"{mask_text} 后处理为 {post1} 并且 {post2}"


def _rtype_cn(rt: str) -> str:
    if rt == 'mod':
        return '取模'
    if rt == 'window':
        return '窗口'
    if rt == 'parity':
        return '奇偶'
    return '未知'


def rule_param_summary(rule_type_a: str,
                       use_second_rule: bool,
                       rule_type_b: str,
                       combine_mode: str,
                       offset: int,
                       stride: int,
                       window: int,
                       active_len: int,
                       parity_even: bool,
                       offset2: int,
                       stride2: int,
                       window2: int,
                       active_len2: int,
                       parity_even2: bool,
                       nibble_swap: bool,
                       rot: int) -> str:
    """
    Summarize all key parameters into a concise single-line Chinese text.
    """
    def a_summary():
        if rule_type_a == 'mod':
            return f"规则A 类型 {_rtype_cn(rule_type_a)} 偏移 {offset} 步长 {stride}"
        if rule_type_a == 'window':
            return f"规则A 类型 {_rtype_cn(rule_type_a)} 周期 {window} 偏移 {offset} 有效 {active_len}"
        if rule_type_a == 'parity':
            return f"规则A 类型 {_rtype_cn(rule_type_a)} 偏移 {offset} 取 {'偶' if parity_even else '奇'}"
        return "规则A 未知"
    def b_summary():
        if not use_second_rule:
            return "规则B 未启用"
        if rule_type_b == 'mod':
            return f"规则B 类型 {_rtype_cn(rule_type_b)} 偏移 {offset2} 步长 {stride2}"
        if rule_type_b == 'window':
            return f"规则B 类型 {_rtype_cn(rule_type_b)} 周期 {window2} 偏移 {offset2} 有效 {active_len2}"
        if rule_type_b == 'parity':
            return f"规则B 类型 {_rtype_cn(rule_type_b)} 偏移 {offset2} 取 {'偶' if parity_even2 else '奇'}"
        return "规则B 未知"
    mode_cn = _mode_cn(combine_mode)
    swap_cn = "启用" if nibble_swap else "禁用"
    return f"{a_summary()}  {b_summary()}  合并 {mode_cn}  半字节交换 {swap_cn}  旋转 {rot}"


def compose_answer(enc_hex: str, dec_text: str) -> str:
    """
    Compose the final fixed-format answer string.
    """
    return f"[[{enc_hex}]]====[[{dec_text}]]"


def validate_consistency_v3(enc_plaintext: str,
                            dec_plaintext: str,
                            ciphertext: str,
                            rule_type_a: str,
                            use_second_rule: bool,
                            rule_type_b: str,
                            combine_mode: str,
                            offset: int,
                            stride: int,
                            window: int,
                            active_len: int,
                            parity_even: bool,
                            offset2: int,
                            stride2: int,
                            window2: int,
                            active_len2: int,
                            parity_even2: bool,
                            nibble_swap: bool,
                            rot: int) -> bool:
    """
    Validate data coherence for the composite pipeline.
    Additional checks:
    - ciphertext hex length must equal 2 * len(dec_plaintext)
    - ciphertext must be lowercase hex
    - on dec_plaintext length, final mask must select at least one position
    - on enc_plaintext length, final mask must select at least one position
    - rotation must be non-negative; recommended to be positive (YAML enforces >0)
    """
    try:
        # basic types
        if (not isinstance(enc_plaintext, str) or
                not isinstance(dec_plaintext, str) or
                not isinstance(ciphertext, str) or
                not isinstance(rule_type_a, str) or
                not isinstance(rule_type_b, str) or
                not isinstance(combine_mode, str) or
                not isinstance(use_second_rule, bool) or
                not isinstance(nibble_swap, bool) or
                not isinstance(rot, int) or rot < 0):
            return False
        if not enc_plaintext.isalpha() or enc_plaintext != enc_plaintext.upper():
            return False
        if not dec_plaintext.isalpha() or dec_plaintext != dec_plaintext.upper():
            return False

        # ciphertext length and lowercase hex check
        if len(ciphertext) != len(dec_plaintext.encode("ascii")) * 2:
            return False
        if ciphertext != ciphertext.lower():
            return False

        # ensure mask selects at least one position on dec_plaintext length
        dec_len = len(dec_plaintext.encode("ascii"))
        mask_dec = _final_mask(dec_len,
                               rule_type_a, offset, stride, window, active_len, parity_even,
                               use_second_rule, rule_type_b, offset2, stride2, window2, active_len2, parity_even2,
                               combine_mode)
        if not any(mask_dec):
            return False

        # ensure mask selects at least one position on enc_plaintext length
        enc_len = len(enc_plaintext.encode("ascii"))
        mask_enc = _final_mask(enc_len,
                               rule_type_a, offset, stride, window, active_len, parity_even,
                               use_second_rule, rule_type_b, offset2, stride2, window2, active_len2, parity_even2,
                               combine_mode)
        if not any(mask_enc):
            return False

        # verify ciphertext corresponds to dec_plaintext and parameters
        expected_ct = encrypt_masked_xor_hex_v3(
            dec_plaintext,
            rule_type_a, use_second_rule, rule_type_b, combine_mode,
            offset, stride, window, active_len, parity_even,
            offset2, stride2, window2, active_len2, parity_even2,
            nibble_swap, rot
        )
        if expected_ct != ciphertext:
            return False

        # verify decryption recovers dec_plaintext
        recovered = decrypt_masked_xor_hex_v3(
            ciphertext,
            rule_type_a, use_second_rule, rule_type_b, combine_mode,
            offset, stride, window, active_len, parity_even,
            offset2, stride2, window2, active_len2, parity_even2,
            nibble_swap, rot
        )
        if recovered != dec_plaintext:
            return False

        # ensure encryption on enc_plaintext succeeds and returns non-empty hex
        enc_hex = encrypt_masked_xor_hex_v3(
            enc_plaintext,
            rule_type_a, use_second_rule, rule_type_b, combine_mode,
            offset, stride, window, active_len, parity_even,
            offset2, stride2, window2, active_len2, parity_even2,
            nibble_swap, rot
        )
        if not isinstance(enc_hex, str) or len(enc_hex) == 0:
            return False

        return True
    except Exception:
        return False