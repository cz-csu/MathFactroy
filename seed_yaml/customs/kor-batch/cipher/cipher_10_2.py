# file: cipher_10_6.py
from typing import List, Set, Tuple
import random
import string


def _normalize_reel(reel: int, mod: int) -> int:
    return ((reel - 1) % mod) + 1


def gen_reel_sequence(start_reel: int, block_size: int, n: int, reset_reel: int = 1, mod: int = 26) -> List[int]:
    """
    Original simple generator: +1 per letter, reset after each block.
    Kept for backward compatibility.
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a non-negative integer")
    if not isinstance(block_size, int) or block_size <= 0:
        raise ValueError("block_size must be a positive integer")
    if not isinstance(mod, int) or mod <= 0:
        raise ValueError("mod must be a positive integer")
    reel = start_reel
    seq: List[int] = []
    cnt = 0
    for _ in range(n):
        r = _normalize_reel(reel, mod)
        seq.append(r)
        cnt += 1
        reel += 1
        if cnt == block_size:
            reel = reset_reel
            cnt = 0
    return seq


def gen_reel_sequence_adv(start_reel: int, step_inc: int, block_size: int, n: int, reset_reel: int, mod: int = 26) -> List[int]:
    """
    Advanced generator:
    - Start from start_reel (normalized to 1..mod).
    - Increase by step_inc per processed letter.
    - After processing block_size letters, the next letter uses reset_reel, then continues increasing by step_inc.
    - All reel numbers normalized to 1..mod by modulo.
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a non-negative integer")
    if not isinstance(block_size, int) or block_size <= 0:
        raise ValueError("block_size must be a positive integer")
    if not isinstance(step_inc, int) or step_inc <= 0:
        raise ValueError("step_inc must be a positive integer")
    if not isinstance(mod, int) or mod <= 0:
        raise ValueError("mod must be a positive integer")
    reel = start_reel
    seq: List[int] = []
    cnt = 0
    for _ in range(n):
        r = _normalize_reel(reel, mod)
        seq.append(r)
        cnt += 1
        reel += step_inc
        if cnt == block_size:
            reel = reset_reel
            cnt = 0
    return seq


def _apply_shift(c: str, shift: int, backward: bool, mod: int) -> str:
    """Shift single uppercase letter c by `shift` positions on alphabet of size `mod`."""
    idx = ord(c) - ord('A')
    if backward:
        new_idx = (idx - shift) % mod
    else:
        new_idx = (idx + shift) % mod
    return chr(new_idx + ord('A'))


def encode_reel_cipher(plaintext: str, start_reel: int, block_size: int, reset_reel: int, enc_backward: bool, mod: int = 26) -> str:
    """
    Legacy encoder: +1 per letter, block reset, single static direction.
    """
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    s = ''.join([c for c in plaintext.upper() if 'A' <= c <= 'Z'])
    seq = gen_reel_sequence(start_reel, block_size, len(s), reset_reel, mod)
    out = []
    for c, r in zip(s, seq):
        out.append(_apply_shift(c, r % mod, backward=enc_backward, mod=mod))
    return ''.join(out)


def decode_reel_cipher(ciphertext: str, start_reel: int, block_size: int, reset_reel: int, enc_backward: bool, mod: int = 26) -> str:
    """
    Legacy decoder matching encode_reel_cipher.
    """
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    s = ''.join([c for c in ciphertext.upper() if 'A' <= c <= 'Z'])
    seq = gen_reel_sequence(start_reel, block_size, len(s), reset_reel, mod)
    out = []
    dec_backward = not enc_backward
    for c, r in zip(s, seq):
        out.append(_apply_shift(c, r % mod, backward=dec_backward, mod=mod))
    return ''.join(out)


def is_prime(n: int) -> bool:
    """Check if n is a prime number (n>=2)."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def encode_reel_cipher_adv(
    plaintext: str,
    start_reel: int,
    step_inc: int,
    block_size: int,
    reset_reel: int,
    enc_backward: bool,
    dir_toggle_every_enabled: bool,
    dir_toggle_period: int,
    dir_toggle_on_reel_parity: bool,
    extra_shift_enabled: bool,
    extra_mult: int,
    extra_offset: int,
    mod: int = 26
) -> str:
    """
    Advanced encoder (旧版保留，不含镜像/素数/余数集合触发)。
    """
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    s = ''.join([c for c in plaintext.upper() if 'A' <= c <= 'Z'])
    n = len(s)
    seq = gen_reel_sequence_adv(start_reel, step_inc, block_size, n, reset_reel, mod)
    out = []
    for i, (c, r) in enumerate(zip(s, seq)):
        i1 = i + 1  # 1-based index
        flips = (i1 - 1) // dir_toggle_period if (dir_toggle_every_enabled and dir_toggle_period > 0) else 0
        current_backward = enc_backward
        if dir_toggle_every_enabled and (flips % 2 == 1):
            current_backward = not current_backward
        if dir_toggle_on_reel_parity and (r % 2 == 0):
            current_backward = not current_backward
        shift_amt = r % mod
        if extra_shift_enabled and (r % extra_mult == 0):
            shift_amt = (shift_amt + extra_offset) % mod
        out.append(_apply_shift(c, shift_amt, backward=current_backward, mod=mod))
    return ''.join(out)


def decode_reel_cipher_adv(
    ciphertext: str,
    start_reel: int,
    step_inc: int,
    block_size: int,
    reset_reel: int,
    enc_backward: bool,
    dir_toggle_every_enabled: bool,
    dir_toggle_period: int,
    dir_toggle_on_reel_parity: bool,
    extra_shift_enabled: bool,
    extra_mult: int,
    extra_offset: int,
    mod: int = 26
) -> str:
    """
    Advanced decoder (旧版保留，不含镜像/素数/余数集合触发)。
    """
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    s = ''.join([c for c in ciphertext.upper() if 'A' <= c <= 'Z'])
    n = len(s)
    seq = gen_reel_sequence_adv(start_reel, step_inc, block_size, n, reset_reel, mod)
    out = []
    for i, (c, r) in enumerate(zip(s, seq)):
        i1 = i + 1  # 1-based index
        flips = (i1 - 1) // dir_toggle_period if (dir_toggle_every_enabled and dir_toggle_period > 0) else 0
        current_backward = enc_backward
        if dir_toggle_every_enabled and (flips % 2 == 1):
            current_backward = not current_backward
        if dir_toggle_on_reel_parity and (r % 2 == 0):
            current_backward = not current_backward
        shift_amt = r % mod
        if extra_shift_enabled and (r % extra_mult == 0):
            shift_amt = (shift_amt + extra_offset) % mod
        out.append(_apply_shift(c, shift_amt, backward=not current_backward, mod=mod))
    return ''.join(out)


def gen_random_plain(n: int) -> str:
    """
    Generate a random uppercase-only plaintext of length n.
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(n))


def insert_noise(s: str, noise_rate: float, mode: int) -> str:
    """
    Insert noise characters into string s according to noise_rate and mode.
    - noise_rate: probability to insert a noise char after each letter.
    - mode:
        0 -> digits and spaces
        1 -> digits and punctuation
        2 -> spaces only
    Non-letters are meant to be ignored by the decoder.
    """
    if not isinstance(s, str):
        raise TypeError("s must be a string")
    if not (0.0 <= noise_rate <= 1.0):
        raise ValueError("noise_rate must be in [0.0, 1.0]")
    if mode == 0:
        pool = string.digits + ' '
    elif mode == 1:
        pool = string.digits + ' ' + '.,;:-_!?#@'
    else:
        pool = ' '
    out = []
    # Optional leading noise
    if random.random() < noise_rate:
        out.append(random.choice(pool))
    for ch in s:
        out.append(ch)
        if random.random() < noise_rate:
            out.append(random.choice(pool))
    # Optional trailing noise
    if random.random() < noise_rate:
        out.append(random.choice(pool))
    return ''.join(out)


def build_ciphertext(plaintext: str,
                     start_reel: int,
                     block_size: int,
                     reset_reel: int,
                     enc_backward: bool,
                     mod: int,
                     add_noise: bool,
                     noise_rate: float,
                     noise_mode: int) -> str:
    """
    Legacy builder: encode then optional noise.
    """
    raw = encode_reel_cipher(plaintext, start_reel, block_size, reset_reel, enc_backward, mod)
    if add_noise:
        return insert_noise(raw, noise_rate, noise_mode)
    return raw


def build_ciphertext_adv(plaintext: str,
                         start_reel: int,
                         step_inc: int,
                         block_size: int,
                         reset_reel: int,
                         enc_backward: bool,
                         dir_toggle_every_enabled: bool,
                         dir_toggle_period: int,
                         dir_toggle_on_reel_parity: bool,
                         extra_shift_enabled: bool,
                         extra_mult: int,
                         extra_offset: int,
                         mod: int,
                         add_noise: bool,
                         noise_rate: float,
                         noise_mode: int) -> str:
    """
    Advanced builder: encode with advanced rules then optional noise (旧版保留)。
    """
    raw = encode_reel_cipher_adv(
        plaintext,
        start_reel,
        step_inc,
        block_size,
        reset_reel,
        enc_backward,
        dir_toggle_every_enabled,
        dir_toggle_period,
        dir_toggle_on_reel_parity,
        extra_shift_enabled,
        extra_mult,
        extra_offset,
        mod
    )
    if add_noise:
        return insert_noise(raw, noise_rate, noise_mode)
    return raw


def str_len(s: str) -> int:
    """Return length of a string."""
    return len(s)


def is_upper_letters(s: str) -> bool:
    """Check if s is a non-empty string of only A..Z."""
    if not isinstance(s, str) or len(s) == 0:
        return False
    return all('A' <= c <= 'Z' for c in s)


# ----------- Text helpers for YAML (custom_operator) -----------

def make_dir_text(enc_backward: bool) -> str:
    """Return '向后' if True else '向前'."""
    return '向后' if enc_backward else '向前'


def make_toggle_every_text(flag: bool, period: int) -> str:
    """
    Return a description for flipping direction every `period` letters, or empty if disabled.
    """
    if flag and period > 0:
        return '每处理' + str(period) + '个字母后翻转一次加密方向'
    return ''


def make_parity_text(flag: bool) -> str:
    """
    Return a description for parity-based direction flip, or empty if disabled.
    """
    if flag:
        return '当当前转盘号为偶数时本字符方向取相反值'
    return ''


def make_mirror_text(flag: bool, block_size: int) -> str:
    """
    Return a clearer description for per-block mirror shift source, including last-block fallback.
    """
    if flag and block_size > 1:
        return ('在每一段内启用镜像位移：段长为' + str(block_size) +
                '，位置编号从1到' + str(block_size) +
                '，位置i的位移号取该段内位置' + str(block_size) + '加一减i的转盘号；' +
                '若镜像位置越过字母序列末尾则改用当前转盘号')
    return ''


def make_prime_toggle_text(flag: bool) -> str:
    """
    Return a description for prime-index direction flip with prime explanation.
    """
    if flag:
        return '当全局位置编号为素数时翻转一次加密方向'
    return ''


def make_extra_shift_text(flag: bool, mult: int, offset: int) -> str:
    """
    Legacy extra shift text (旧版保留)。
    """
    if flag and mult > 0 and offset > 0:
        return '当当前转盘号为' + str(mult) + '的倍数时，本字符位移额外增加' + str(offset)
    return ''


def make_extra_shift_text2(flag: bool, mult: int, offset: int, residues: List[int]) -> str:
    """
    Return description for extra shift triggered when (reel % mult) ∈ residues, explicitly using current reel.
    """
    if flag and mult > 0 and offset > 0 and isinstance(residues, list) and len(residues) > 0:
        rs = '、'.join(str(x) for x in residues)
        return ('当当前转盘号除以' + str(mult) + '的余数属于' + rs +
                '时，本字符位移额外增加' + str(offset) + '；余数判定使用当前转盘号')
    return ''


def compose_rule_desc(dir_text: str, toggle_every_text: str, parity_text: str, extra_text: str) -> str:
    """
    Compose the full rule description segment used in the problem statement (旧版保留)。
    """
    parts = []
    if toggle_every_text:
        parts.append(toggle_every_text)
    if parity_text:
        parts.append(parity_text)
    if extra_text:
        parts.append(extra_text)
    extra_segment = '；'.join(parts) if parts else ''
    base = '共有26个转盘，编号为1到26；从指定转盘开始，按字符逐个处理，并在超过26时按取模回绕；每个字母在字母表上按当前转盘号进行' + dir_text + '位移'
    post = '；规则的冲突处理与回落：若同一位置同时满足多条方向翻转条件，则依次执行所有翻转，偶数次翻转最终方向不变，奇数次翻转最终方向取相反'
    if extra_segment:
        return base + '；' + extra_segment + '；每处理完一段后按规则重置转盘并继续' + post
    else:
        return base + '；每处理完一段后按规则重置转盘并继续' + post


def compose_rule_desc2(dir_text: str,
                       toggle_every_text: str,
                       parity_text: str,
                       mirror_text: str,
                       prime_text: str,
                       extra_text: str,
                       mod: int,
                       start_reel: int,
                       step_inc: int,
                       block_size: int,
                       reset_reel: int) -> str:
    """
    Compose rule description with parameter values in bullet-like lines:
    - 基础参数
    - 方向翻转规则（仅列出启用项）
    - 位移来源规则（镜像）
    - 额外位移规则（余数集合触发）
    - 计数与忽略规则
    - 冲突处理与回落
    """
    rule_lines: List[str] = []
    # 基础参数
    rule_lines.append('基础参数：字母表大小为' + str(mod) +
                      '；从转盘' + str(start_reel) +
                      '开始，每处理一个字母当前转盘号加' + str(step_inc) +
                      '，超过' + str(mod) + '则回绕；每处理完' + str(block_size) +
                      '个字母后，下一个字母从转盘' + str(reset_reel) + '继续递进')
    # 基础位移方向
    rule_lines.append('基础位移：每个字母按当前转盘号进行' + dir_text + '位移')
    # 方向翻转（启用项）
    flips: List[str] = []
    if toggle_every_text:
        flips.append(toggle_every_text)
    if parity_text:
        flips.append(parity_text)
    if prime_text:
        flips.append(prime_text)
    if flips:
        rule_lines.append('方向翻转：' + '；'.join(flips))
    # 镜像位移来源
    if mirror_text:
        rule_lines.append('位移来源：' + mirror_text)
    # 额外位移
    if extra_text:
        rule_lines.append('额外位移：' + extra_text)
    # 计数与忽略规则
    rule_lines.append('计数与忽略：全局位置编号从1开始且仅按字母序列计数；非字母在处理时忽略并且不计入位置编号')
    # 冲突处理
    rule_lines.append('冲突处理与回落：若同一位置满足多条翻转条件，则依次执行所有翻转，偶数次翻转最终方向不变，奇数次翻转最终方向取相反；镜像位移在最后一段不足时按越界回落规则处理')
    return '\n'.join('- ' + line for line in rule_lines)


def gen_extra_residues(mult: int) -> List[int]:
    """
    Generate a random non-empty subset of residues from 0..mult-1.
    """
    if not isinstance(mult, int) or mult <= 0:
        raise ValueError("mult must be a positive integer")
    residues = list(range(mult))
    k = random.randint(1, mult)
    return sorted(random.sample(residues, k))


def encode_reel_cipher_pro(
    plaintext: str,
    start_reel: int,
    step_inc: int,
    block_size: int,
    reset_reel: int,
    enc_backward: bool,
    dir_toggle_every_enabled: bool,
    dir_toggle_period: int,
    dir_toggle_on_reel_parity: bool,
    mirror_shift_enabled: bool,
    prime_toggle_enabled: bool,
    extra_shift_enabled: bool,
    extra_mult: int,
    extra_offset: int,
    extra_residues: List[int],
    mod: int = 26
) -> str:
    """
    Pro encoder:
    - Base sequence from gen_reel_sequence_adv.
    - Direction toggles: periodic / parity / prime
    - Shift source: mirror-within-block or current
    - Extra shift triggered by current reel residue
    Non-letters ignored and not counted.
    """
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    s = ''.join([c for c in plaintext.upper() if 'A' <= c <= 'Z'])
    n = len(s)
    seq = gen_reel_sequence_adv(start_reel, step_inc, block_size, n, reset_reel, mod)
    out = []
    for i, (c, r_curr) in enumerate(zip(s, seq)):
        i1 = i + 1
        # Direction toggles
        current_backward = enc_backward
        if dir_toggle_every_enabled and dir_toggle_period > 0:
            flips = (i1 - 1) // dir_toggle_period
            if (flips % 2 == 1):
                current_backward = not current_backward
        if dir_toggle_on_reel_parity and (r_curr % 2 == 0):
            current_backward = not current_backward
        if prime_toggle_enabled and is_prime(i1):
            current_backward = not current_backward
        # Mirror shift source within block, with last-block fallback
        if mirror_shift_enabled and block_size > 1:
            pos_in_block = (i % block_size)  # 0-based
            block_start = i - pos_in_block
            mirror_pos = block_start + (block_size - 1 - pos_in_block)
            if mirror_pos < n:
                r_source = seq[mirror_pos]
            else:
                r_source = r_curr
        else:
            r_source = r_curr
        # Base shift
        shift_amt = r_source % mod
        # Extra shift trigger based on current reel residue
        if extra_shift_enabled and extra_mult > 0:
            residue = r_curr % extra_mult
            if residue in set(extra_residues):
                shift_amt = (shift_amt + extra_offset) % mod
        out.append(_apply_shift(c, shift_amt, backward=current_backward, mod=mod))
    return ''.join(out)


def decode_reel_cipher_pro(
    ciphertext: str,
    start_reel: int,
    step_inc: int,
    block_size: int,
    reset_reel: int,
    enc_backward: bool,
    dir_toggle_every_enabled: bool,
    dir_toggle_period: int,
    dir_toggle_on_reel_parity: bool,
    mirror_shift_enabled: bool,
    prime_toggle_enabled: bool,
    extra_shift_enabled: bool,
    extra_mult: int,
    extra_offset: int,
    extra_residues: List[int],
    mod: int = 26
) -> str:
    """
    Pro decoder: reconstruct the same per-position rules and invert the direction.
    Non-letters ignored and not counted; mirror and residue fallback same as encoder.
    """
    if not isinstance(ciphertext, str):
        raise TypeError("ciphertext must be a string")
    s = ''.join([c for c in ciphertext.upper() if 'A' <= c <= 'Z'])
    n = len(s)
    seq = gen_reel_sequence_adv(start_reel, step_inc, block_size, n, reset_reel, mod)
    out = []
    for i, (c, r_curr) in enumerate(zip(s, seq)):
        i1 = i + 1
        current_backward = enc_backward
        if dir_toggle_every_enabled and dir_toggle_period > 0:
            flips = (i1 - 1) // dir_toggle_period
            if (flips % 2 == 1):
                current_backward = not current_backward
        if dir_toggle_on_reel_parity and (r_curr % 2 == 0):
            current_backward = not current_backward
        if prime_toggle_enabled and is_prime(i1):
            current_backward = not current_backward
        if mirror_shift_enabled and block_size > 1:
            pos_in_block = (i % block_size)  # 0-based
            block_start = i - pos_in_block
            mirror_pos = block_start + (block_size - 1 - pos_in_block)
            if mirror_pos < n:
                r_source = seq[mirror_pos]
            else:
                r_source = r_curr
        else:
            r_source = r_curr
        shift_amt = r_source % mod
        if extra_shift_enabled and extra_mult > 0:
            residue = r_curr % extra_mult
            if residue in set(extra_residues):
                shift_amt = (shift_amt + extra_offset) % mod
        out.append(_apply_shift(c, shift_amt, backward=not current_backward, mod=mod))
    return ''.join(out)


def build_ciphertext_pro(plaintext: str,
                         start_reel: int,
                         step_inc: int,
                         block_size: int,
                         reset_reel: int,
                         enc_backward: bool,
                         dir_toggle_every_enabled: bool,
                         dir_toggle_period: int,
                         dir_toggle_on_reel_parity: bool,
                         mirror_shift_enabled: bool,
                         prime_toggle_enabled: bool,
                         extra_shift_enabled: bool,
                         extra_mult: int,
                         extra_offset: int,
                         extra_residues: List[int],
                         mod: int,
                         add_noise: bool,
                         noise_rate: float,
                         noise_mode: int) -> str:
    """
    Pro builder: encode with full pro rules then optional noise.
    """
    raw = encode_reel_cipher_pro(
        plaintext,
        start_reel,
        step_inc,
        block_size,
        reset_reel,
        enc_backward,
        dir_toggle_every_enabled,
        dir_toggle_period,
        dir_toggle_on_reel_parity,
        mirror_shift_enabled,
        prime_toggle_enabled,
        extra_shift_enabled,
        extra_mult,
        extra_offset,
        extra_residues,
        mod
    )
    if add_noise:
        return insert_noise(raw, noise_rate, noise_mode)
    return raw


def check_unique_decoding(ciphertext: str,
                          start_reel: int,
                          step_inc: int,
                          block_size: int,
                          reset_reel: int,
                          enc_backward: bool,
                          dir_toggle_every_enabled: bool,
                          dir_toggle_period: int,
                          dir_toggle_on_reel_parity: bool,
                          mirror_shift_enabled: bool,
                          prime_toggle_enabled: bool,
                          extra_shift_enabled: bool,
                          extra_mult: int,
                          extra_offset: int,
                          extra_residues: List[int],
                          mod: int = 26) -> bool:
    """
    Verify per-position letter mapping is a bijection (permutation of A..Z),
    which guarantees unique decoding for the whole string.
    Complexity: O(26 * N), safe within typical lengths.
    """
    if not isinstance(ciphertext, str):
        return False
    s = ''.join([c for c in ciphertext.upper() if 'A' <= c <= 'Z'])
    n = len(s)
    seq = gen_reel_sequence_adv(start_reel, step_inc, block_size, n, reset_reel, mod)
    alphabet = [chr(ord('A') + i) for i in range(mod)]
    for i in range(n):
        i1 = i + 1
        r_curr = seq[i]
        # compute direction for position i
        current_backward = enc_backward
        if dir_toggle_every_enabled and dir_toggle_period > 0:
            flips = (i1 - 1) // dir_toggle_period
            if (flips % 2 == 1):
                current_backward = not current_backward
        if dir_toggle_on_reel_parity and (r_curr % 2 == 0):
            current_backward = not current_backward
        if prime_toggle_enabled and is_prime(i1):
            current_backward = not current_backward
        # mirror source for shift with fallback
        if mirror_shift_enabled and block_size > 1:
            pos_in_block = (i % block_size)
            block_start = i - pos_in_block
            mirror_pos = block_start + (block_size - 1 - pos_in_block)
            if mirror_pos < n:
                r_source = seq[mirror_pos]
            else:
                r_source = r_curr
        else:
            r_source = r_curr
        shift_amt = r_source % mod
        if extra_shift_enabled and extra_mult > 0:
            residue = r_curr % extra_mult
            if residue in set(extra_residues):
                shift_amt = (shift_amt + extra_offset) % mod
        # build mapping for this position
        images = set()
        for ch in alphabet:
            images.add(_apply_shift(ch, shift_amt, backward=current_backward, mod=mod))
        if len(images) != mod:
            return False
    return True


def pick_flags() -> List[bool]:
    """
    Randomly pick a set of rule flags ensuring at least one advanced rule is enabled.
    Returns a list of booleans in order:
    [enc_backward, dir_toggle_every_enabled, dir_toggle_on_reel_parity,
     mirror_shift_enabled, prime_toggle_enabled, extra_shift_enabled]
    """
    enc_backward = random.choice([True, False])
    # Advanced flags with independent probabilities
    dir_toggle_every_enabled = random.random() < 0.5
    dir_toggle_on_reel_parity = random.random() < 0.5
    mirror_shift_enabled = random.random() < 0.5
    prime_toggle_enabled = random.random() < 0.5
    extra_shift_enabled = random.random() < 0.5
    advanced = [dir_toggle_every_enabled, dir_toggle_on_reel_parity,
                mirror_shift_enabled, prime_toggle_enabled, extra_shift_enabled]
    if not any(advanced):
        # Force at least one advanced rule if none was chosen
        forced_idx = random.randint(0, len(advanced) - 1)
        advanced[forced_idx] = True
    return [enc_backward] + advanced