# cipher_25_6.py
import hashlib
import random
from typing import Dict, Any

# -------------------------
# Low-level helpers
# -------------------------
def _xor_bytes(data: bytes, keystream: bytes) -> bytes:
    if not keystream:
        raise ValueError('keystream must not be empty')
    out = bytearray(len(data))
    klen = len(keystream)
    for i, b in enumerate(data):
        out[i] = b ^ keystream[i % klen]
    return bytes(out)

def _to_be4(i: int) -> bytes:
    i = i & 0xFFFFFFFF
    return bytes([(i >> 24) & 0xFF, (i >> 16) & 0xFF, (i >> 8) & 0xFF, i & 0xFF])

def _rot_left_bytes(block: bytes, r: int) -> bytes:
    if not block:
        return block
    r = r % len(block)
    return block[r:] + block[:r]

def _rot_right_bytes(block: bytes, r: int) -> bytes:
    if not block:
        return block
    r = r % len(block)
    return block[-r:] + block[:-r]

def _nibble_swap(b: int) -> int:
    return ((b & 0x0F) << 4) | ((b & 0xF0) >> 4)

def _apply_postproc_encrypt(ct: bytes, postproc: str, r: int) -> bytes:
    if postproc == 'none':
        return ct
    if postproc == 'rotate_bytes':
        return _rot_left_bytes(ct, r)
    if postproc == 'reverse':
        return ct[::-1]
    if postproc == 'nibble_swap':
        return bytes(_nibble_swap(x) for x in ct)
    return ct

def _apply_postproc_decrypt(ct: bytes, postproc: str, r: int) -> bytes:
    if postproc == 'none':
        return ct
    if postproc == 'rotate_bytes':
        return _rot_right_bytes(ct, r)
    if postproc == 'reverse':
        return ct[::-1]
    if postproc == 'nibble_swap':
        return bytes(_nibble_swap(x) for x in ct)
    return ct

def _safe_utf8_decode(b: bytes) -> str:
    try:
        return b.decode('utf-8')
    except UnicodeDecodeError:
        try:
            return b.decode('latin-1')
        except Exception:
            return b.hex()

# -------------------------
# Public operators: choice
# -------------------------
def choose_prefix() -> str:
    choices = [
        'GROUND', 'CONTROL', 'AUTH', 'VERIFY', 'TELEM', 'PAYLOAD', 'LINK',
        'ROUTER', 'BEACON', 'SECURE', 'TRUST', 'MISSION', 'TRACK', 'SYNC'
    ]
    return random.choice(choices)

def choose_suffix(prefix: str) -> str:
    choices = [
        'OPS', 'NODE', 'CHANNEL', 'CTRL', 'CHECK', 'CENTER', 'UPLINK',
        'DOWNLINK', 'GATE', 'COMMS', 'KEY', 'TOKEN', 'HANDSHAKE', 'SESSION'
    ]
    cand = random.choice(choices)
    if cand == prefix:
        pool = [x for x in choices if x != prefix]
        cand = random.choice(pool)
    return cand

def choose_delim() -> str:
    return random.choice(['_', '-', ':'])

# -------------------------
# Parameter generator
# -------------------------
def gen_params() -> Dict[str, Any]:
    """
    Returns a dictionary containing:
    - n_mode: 'axpb', 'modlin', 'sqplus', 'ab_plus_cd'
    - a, b, c, d, m: ints (some modes may ignore some fields)
    - w: zero pad width
    - key_pattern: one of ['P-N-S', 'S-N-P', 'P-S-N']
    - stream_mode: limited to 'repeat' or 'rotate' (to keep puzzles computable by hand with provided digest)
    - digest_mode:
        if stream_mode in {'repeat','rotate'} then one of
          ['sha256', 'sha512_trunc', 'sha256_iter', 'sha256_salted']
    - rounds: int for sha256_iter (2..5)
    - salt: str for salted mode
    - salt_pos: 'prefix' or 'suffix' for salted mode
    - postproc: 'none', 'rotate_bytes', 'reverse', 'nibble_swap'
    - mac_len: one of [0, 4, 8]
    - mac_mode: 'sha256_plain' or 'sha256_keyed'
    """
    n_mode = random.choice(['axpb', 'modlin', 'sqplus', 'ab_plus_cd'])
    a = random.randint(10, 999)
    b = random.randint(2, 99)
    c = random.randint(0, 999)
    d = random.randint(2, 99)
    m = random.randint(50, 10000)
    w = random.randint(2, 6)
    key_pattern = random.choice(['P-N-S', 'S-N-P', 'P-S-N'])

    # Restrict to repeat/rotate for human-computable puzzles with provided digest
    stream_mode = random.choice(['repeat', 'rotate'])
    digest_mode = random.choice(['sha256', 'sha512_trunc', 'sha256_iter', 'sha256_salted'])

    rounds = random.randint(2, 5)
    salt_len = random.randint(4, 8)
    salt_chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    salt = ''.join(random.choice(salt_chars) for _ in range(salt_len))
    salt_pos = random.choice(['prefix', 'suffix'])

    postproc = random.choice(['none', 'rotate_bytes', 'reverse', 'nibble_swap'])
    mac_len = random.choice([0, 4, 8])
    mac_mode = random.choice(['sha256_plain', 'sha256_keyed'])

    return {
        'n_mode': n_mode,
        'a': a, 'b': b, 'c': c, 'd': d, 'm': m, 'w': w,
        'key_pattern': key_pattern,
        'stream_mode': stream_mode,
        'digest_mode': digest_mode,
        'rounds': rounds,
        'salt': salt,
        'salt_pos': salt_pos,
        'postproc': postproc,
        'mac_len': mac_len,
        'mac_mode': mac_mode
    }

# -------------------------
# Key construction and n
# -------------------------
def _compute_n(p: Dict[str, Any]) -> int:
    mode = p.get('n_mode')
    a, b, c, d, m = p['a'], p['b'], p['c'], p['d'], p['m']
    if mode == 'axpb':
        return a * b + c
    if mode == 'modlin':
        return (a * b + c) % max(1, m)
    if mode == 'sqplus':
        return a * a + c
    if mode == 'ab_plus_cd':
        return a * b + c * d
    return a * b + c

def build_key(prefix: str, suffix: str, a: int, b: int, c: int, w: int, delim: str) -> str:
    n = a * b + c
    s = str(n).zfill(w)
    return f'{prefix}{delim}{s}{delim}{suffix}'

def build_key2(prefix: str, suffix: str, params: Dict[str, Any], delim: str) -> str:
    """
    Build key according to params['key_pattern']:
      - 'P-N-S' -> prefix delim n delim suffix
      - 'S-N-P' -> suffix delim n delim prefix
      - 'P-S-N' -> prefix delim suffix delim n
    """
    n = _compute_n(params)
    w = params['w']
    s = str(n).zfill(w)
    pat = params['key_pattern']
    if pat == 'P-N-S':
        parts = [prefix, s, suffix]
    elif pat == 'S-N-P':
        parts = [suffix, s, prefix]
    else:  # 'P-S-N'
        parts = [prefix, suffix, s]
    return delim.join(parts)

# -------------------------
# Keystream and encryption
# -------------------------
def _base_material_for_digest(key_str: str, params: Dict[str, Any]) -> bytes:
    dm = params['digest_mode']
    if dm == 'sha256_salted':
        salt = params.get('salt', '')
        if params.get('salt_pos', 'prefix') == 'prefix':
            material = (salt + key_str).encode('ascii')
        else:
            material = (key_str + salt).encode('ascii')
    else:
        material = key_str.encode('ascii')
    return material

def _single_digest(material: bytes, params: Dict[str, Any]) -> bytes:
    dm = params['digest_mode']
    if dm == 'sha256':
        return hashlib.sha256(material).digest()
    if dm == 'sha512_trunc':
        return hashlib.sha512(material).digest()[:32]
    if dm == 'sha256_iter':
        rounds = max(1, int(params.get('rounds', 2)))
        h = hashlib.sha256(material).digest()
        for _ in range(rounds - 1):
            h = hashlib.sha256(h).digest()
        return h
    if dm == 'sha256_salted':
        return hashlib.sha256(material).digest()
    return hashlib.sha256(material).digest()

def _make_keystream(key_str: str, params: Dict[str, Any], length: int) -> bytes:
    stream_mode = params['stream_mode']
    material = _base_material_for_digest(key_str, params)
    base = _single_digest(material, params)  # 32 bytes
    if stream_mode == 'repeat':
        out = (base * ((length + 31) // 32))[:length]
        return out
    if stream_mode == 'rotate':
        out = bytearray()
        i = 0
        while len(out) < length:
            blk = _rot_left_bytes(base, i)
            need = min(32, length - len(out))
            out += blk[:need]
            i += 1
        return bytes(out)
    # Fallback (should not occur due to gen_params restriction)
    out = (base * ((length + 31) // 32))[:length]
    return out

def _mac_bytes(plaintext: bytes, key_str: str, params: Dict[str, Any]) -> bytes:
    ml = int(params.get('mac_len', 0))
    if ml <= 0:
        return b''
    mode = params.get('mac_mode', 'sha256_plain')
    if mode == 'sha256_keyed':
        h = hashlib.sha256(key_str.encode('ascii') + plaintext).digest()
    else:
        h = hashlib.sha256(plaintext).digest()
    return h[:ml]

def encrypt_stream(key_str: str, plaintext: str, params: Dict[str, Any]) -> str:
    pt = plaintext.encode('utf-8')
    # Append MAC (if any) before XOR
    mac = _mac_bytes(pt, key_str, params)
    pt2 = pt + mac
    ks = _make_keystream(key_str, params, len(pt2))
    ct0 = _xor_bytes(pt2, ks)
    # Apply post-processing
    n = _compute_n(params)
    r = (n % 7) + 1
    ct = _apply_postproc_encrypt(ct0, params.get('postproc', 'none'), r)
    return ct.hex()

def decrypt_stream(key_str: str, hex_str: str, params: Dict[str, Any]) -> str:
    if hex_str is None:
        raise ValueError('hex_str is None')
    hs = hex_str.strip()
    if len(hs) % 2 != 0:
        raise ValueError('hex_str length must be even')
    try:
        ct = bytes.fromhex(hs)
    except Exception as e:
        raise ValueError(f'Invalid hex_str: {e}')
    # Undo post-processing
    n = _compute_n(params)
    r = (n % 7) + 1
    ct0 = _apply_postproc_decrypt(ct, params.get('postproc', 'none'), r)
    # XOR with keystream
    ks = _make_keystream(key_str, params, len(ct0))
    pt2 = _xor_bytes(ct0, ks)
    # Split and verify MAC if present
    ml = int(params.get('mac_len', 0))
    if ml > 0:
        if len(pt2) < ml:
            raise ValueError('decrypted length shorter than mac length')
        pt = pt2[:-ml]
        tag = pt2[-ml:]
        expect = _mac_bytes(pt, key_str, params)
        if tag != expect:
            raise ValueError('MAC verification failed')
    else:
        pt = pt2
    return _safe_utf8_decode(pt)

# -------------------------
# Answer helpers
# -------------------------
def rand_plaintext(min_words: int = 3, max_words: int = 10) -> str:
    base_words = [
        'STATUS', 'REPORT', 'VECTOR', 'ORBIT', 'CHECK', 'SYSTEM', 'PAYLOAD',
        'ROUTER', 'CHANNEL', 'SECURE', 'HANDSHAKE', 'LINK', 'UPLINK', 'DOWNLINK',
        'BEACON', 'MISSION', 'VERIFY', 'CONTROL', 'GROUND', 'TRACK', 'TARGET',
        'SYNC', 'SESSION', 'AUTH', 'TOKEN', 'WINDOW', 'TIMING', 'VECTOR'
    ]
    num_words = random.randint(min_words, max_words)
    words = []
    for _ in range(num_words):
        if random.random() < 0.25:
            token = str(random.randint(0, 9999))
        else:
            token = random.choice(base_words)
        punct = random.choice(['', '', '', '.', ',', ':', '-', ''])
        words.append(token + punct)
    text = ' '.join(words).strip()
    if len(text) < 12:
        text += ' OK'
    return text

def format_answer(s: str) -> str:
    return f'[[{s}]]'

def verify_decryption(prefix: str, suffix: str, a: int, b: int, c: int, w: int, delim: str, ciphertext_hex: str, ans: str) -> bool:
    key_str = build_key(prefix, suffix, a, b, c, w, delim)
    try:
        params = {
            'n_mode': 'axpb', 'a': a, 'b': b, 'c': c, 'd': 0, 'm': 1, 'w': w,
            'key_pattern': 'P-N-S', 'stream_mode': 'repeat', 'digest_mode': 'sha256',
            'rounds': 2, 'salt': '', 'salt_pos': 'prefix',
            'postproc': 'none', 'mac_len': 0, 'mac_mode': 'sha256_plain'
        }
        dec = decrypt_stream(key_str, ciphertext_hex, params)
    except Exception:
        return False
    return dec == ans

def verify_decryption2(prefix: str, suffix: str, params: Dict[str, Any], delim: str, ciphertext_hex: str, ans: str) -> bool:
    key_str = build_key2(prefix, suffix, params, delim)
    try:
        dec = decrypt_stream(key_str, ciphertext_hex, params)
    except Exception:
        return False
    return dec == ans

def verify_unique_and_correct(prefix: str, suffix: str, params: Dict[str, Any], delim: str, ciphertext_hex: str, ans: str) -> bool:
    """
    Ensures the given answer is correct and unique by:
    - Decrypting with the specified parameters and checking equality to ans
    - Re-encrypting ans and comparing to the supplied ciphertext
    """
    key_str = build_key2(prefix, suffix, params, delim)
    try:
        dec = decrypt_stream(key_str, ciphertext_hex, params)
        if dec != ans:
            return False
        # Re-encrypt and check exact match (confirms uniqueness and correctness)
        recomputed = encrypt_stream(key_str, ans, params)
        return recomputed == ciphertext_hex
    except Exception:
        return False

def hex_len(hex_str: str) -> int:
    if hex_str is None:
        return 0
    s = hex_str.strip()
    if len(s) % 2 != 0:
        return len(s) // 2
    return len(s) // 2

# -------------------------
# Rule text renderer
# -------------------------
def _n_rule_text(p: Dict[str, Any]) -> str:
    a, b, c, d, m = p['a'], p['b'], p['c'], p['d'], p['m']
    mode = p['n_mode']
    if mode == 'axpb':
        return f'n 等于 {a} 乘以 {b} 加 {c}'
    if mode == 'modlin':
        return f'n 等于 {a} 乘以 {b} 加 {c} 再对 {m} 取模'
    if mode == 'sqplus':
        return f'n 等于 {a} 的平方 加 {c}'
    if mode == 'ab_plus_cd':
        return f'n 等于 {a} 乘以 {b} 加 {c} 乘以 {d}'
    return f'n 等于 {a} 乘以 {b} 加 {c}'

def _pattern_text(pattern: str, delim: str, prefix: str, suffix: str) -> str:
    if pattern == 'P-N-S':
        return f'前缀{prefix} 分隔符{delim} 编号 分隔符{delim} 后缀{suffix}'
    if pattern == 'S-N-P':
        return f'后缀{suffix} 分隔符{delim} 编号 分隔符{delim} 前缀{prefix}'
    return f'前缀{prefix} 分隔符{delim} 后缀{suffix} 分隔符{delim} 编号'

def _stream_text(p: Dict[str, Any]) -> str:
    sm = p['stream_mode']
    dm = p['digest_mode']
    if sm == 'repeat':
        if dm == 'sha256':
            return '对ASCII密钥字符串计算SHA-256得到32字节摘要 将该摘要循环作为异或密钥流'
        if dm == 'sha512_trunc':
            return '对ASCII密钥字符串计算SHA-512取前32字节 将该32字节循环作为异或密钥流'
        if dm == 'sha256_iter':
            r = p.get('rounds', 2)
            return f'对ASCII密钥字符串连续迭代计算SHA-256共{r}次 取最终32字节摘要 循环作为异或密钥流'
        if dm == 'sha256_salted':
            salt = p.get('salt', '')
            pos = p.get('salt_pos', 'prefix')
            pos_text = '前置' if pos == 'prefix' else '后置'
            return f'将盐{salt}{pos_text}到ASCII密钥字符串后计算SHA-256得到32字节摘要 将该摘要循环作为异或密钥流'
        return '对ASCII密钥字符串计算SHA-256得到32字节摘要 将该摘要循环作为异或密钥流'
    if sm == 'rotate':
        base = _stream_text({**p, 'stream_mode': 'repeat'})
        return base + ' 并按块序号对每个32字节块循环左移相应位数后使用'
    return '对摘要生成的密钥流进行使用'

def _postproc_text(p: Dict[str, Any]) -> str:
    pp = p.get('postproc', 'none')
    n = _compute_n(p)
    r = (n % 7) + 1
    if pp == 'none':
        return '无后处理'
    if pp == 'rotate_bytes':
        return f'在输出前将密文字节序列整体循环左移{r}个字节 解密时整体循环右移{r}个字节'
    if pp == 'reverse':
        return '在输出前将密文字节序列整体反转 解密时执行相反操作'
    if pp == 'nibble_swap':
        return '在输出前对每个字节的高四位与低四位交换 解密时执行相同交换'
    return '无后处理'

def _mac_text(p: Dict[str, Any]) -> str:
    ml = int(p.get('mac_len', 0))
    if ml <= 0:
        return '不添加校验段'
    mode = p.get('mac_mode', 'sha256_plain')
    if mode == 'sha256_keyed':
        return f'在异或前将SHA-256键控校验值的前{ml}字节附加到明文末尾 其中校验等于对ASCII密钥字符串与明文拼接计算SHA-256 再取前{ml}字节 解密后请去除末尾{ml}字节校验值'
    return f'在异或前将SHA-256校验值的前{ml}字节附加到明文末尾 其中校验等于对明文计算SHA-256 再取前{ml}字节 解密后请去除末尾{ml}字节校验值'

def render_rule_text(prefix: str, suffix: str, params: Dict[str, Any], delim: str) -> str:
    pat_text = _pattern_text(params['key_pattern'], delim, prefix, suffix)
    n_text = _n_rule_text(params)
    w = params['w']
    stream_text = _stream_text(params)
    postproc_text = _postproc_text(params)
    mac_text = _mac_text(params)
    return (
        f'密钥字符串由三段组成 次序为 {pat_text} 数字编号n按公式 {n_text} 计算 '
        f'并将其左侧补零至{w}位 各段之间用分隔符{delim}连接 '
        f'{stream_text} 再将密钥流与数据逐字节异或 '
        f'{postproc_text} {mac_text}'
    )

# -------------------------
# Digest preview for puzzle text
# -------------------------
def digest_preview_hex(key_str: str, params: Dict[str, Any]) -> str:
    """
    Return the 32-byte digest hex used as keystream base for repeat/rotate modes.
    For rotate模式 玩家可据此对每个块做循环左移生成后续块。
    """
    material = _base_material_for_digest(key_str, params)
    base = _single_digest(material, params)
    return base.hex()

# -------------------------
# Legacy encryption names (compatibility)
# -------------------------
def encrypt_xor_sha256(key_str: str, plaintext: str) -> str:
    params = {
        'n_mode': 'axpb', 'a': 1, 'b': 0, 'c': 0, 'd': 0, 'm': 1, 'w': 1,
        'key_pattern': 'P-N-S', 'stream_mode': 'repeat', 'digest_mode': 'sha256',
        'rounds': 2, 'salt': '', 'salt_pos': 'prefix',
        'postproc': 'none', 'mac_len': 0, 'mac_mode': 'sha256_plain'
    }
    return encrypt_stream(key_str, plaintext, params)

def decrypt_xor_sha256(key_str: str, hex_str: str) -> str:
    params = {
        'n_mode': 'axpb', 'a': 1, 'b': 0, 'c': 0, 'd': 0, 'm': 1, 'w': 1,
        'key_pattern': 'P-N-S', 'stream_mode': 'repeat', 'digest_mode': 'sha256',
        'rounds': 2, 'salt': '', 'salt_pos': 'prefix',
        'postproc': 'none', 'mac_len': 0, 'mac_mode': 'sha256_plain'
    }
    return decrypt_stream(key_str, hex_str, params)