# file: cipher_22_5.py
# -*- coding: utf-8 -*-
import random
import string
from functools import reduce
import operator

# -----------------------------
# Generation helpers
# -----------------------------
def gen_word_pool(n: int):
    """
    生成大写英文单词词库，长度至少为 n。
    优先使用内置常用词，若不足则随机生成由 A-Z 组成的 3-8 字母词补充。
    返回列表，元素皆为大写无空格的单词。
    """
    base = [
        'MEETING','ALERT','SYSTEM','NETWORK','SECURE','CARGO','SUPPLY','ROUTE',
        'ALPHA','BRAVO','CHARLIE','DELTA','ECHO','FOXTROT','GOLF','HOTEL','INDIA',
        'JULIET','KILO','LIMA','MIKE','NOVEMBER','OSCAR','PAPA','QUEBEC','ROMEO',
        'SIERRA','TANGO','UNIFORM','VICTOR','WHISKEY','XRAY','YANKEE','ZULU',
        'STATUS','UPDATE','NOTICE','ENGINE','CONTROL','CENTER','RADIO','SIGNAL',
        'MESSAGE','BROADCAST','EMERGENCY','RESCUE','PATROL','CARRIER','MISSION',
        'TARGET','OBJECTIVE','SECURITY','ACCESS','GRANTED','DENIED','WINDOW',
        'MORNING','EVENING','AFTERNOON','MIDNIGHT','NOON','NORTH','SOUTH','EAST',
        'WEST','ORBIT','DOCK','AIRFIELD','RUNWAY','HARBOR','CAMP','BRIDGE',
        'TUNNEL','BEACON','SHELTER','COMMAND','SQUAD','PLATOON','COMPANY',
        'BATTALION','REGIMENT','DIVISION','HEADQUARTERS','SUPPORT','LOGISTICS',
        'DEPOT','WAREHOUSE','STATION','OUTPOST'
    ]
    pool = list(dict.fromkeys(base))  # 去重保持顺序
    while len(pool) < max(1, int(n)):
        L = random.randint(3, 8)
        word = ''.join(random.choice(string.ascii_uppercase) for _ in range(L))
        pool.append(word)
    return pool

def gen_plaintext(word_pool, min_words: int, max_words: int):
    """
    从词库中随机选择单词构造明文，词数在 [min_words, max_words] 范围内。
    词之间用单个空格连接，统一为大写。
    """
    k = random.randint(int(min_words), int(max_words))
    if k > len(word_pool):
        k = len(word_pool)
    words = random.sample(word_pool, k)
    text = ' '.join(w.upper() for w in words)
    return text

def join_words(words) -> str:
    """
    将词列表以空格连接输出，避免desc中出现英文引号。
    非字符串元素自动跳过。
    """
    if not words:
        return ""
    return ' '.join([w for w in words if isinstance(w, str)]).upper()

# -----------------------------
# Core cipher helpers
# -----------------------------
def caesar_shift_text(plaintext: str, shift: int) -> str:
    """
    对明文进行 Caesar 位移：
    - 仅对 A-Z 进行循环位移
    - 空格保持不变
    - 其他字符（若存在）保持原样
    返回位移后的大写字符串
    """
    if plaintext is None:
        plaintext = ""
    s = []
    for ch in plaintext.upper():
        if 'A' <= ch <= 'Z':
            base = ord('A')
            off = (ord(ch) - base + int(shift)) % 26
            s.append(chr(base + off))
        else:
            s.append(ch)
    return ''.join(s)

def ascii_hex_upper(s: str) -> str:
    """
    将字符串按 ASCII 编码为十六进制表示，返回大写形式，不带 0x 前缀。
    """
    if s is None:
        s = ""
    return s.encode('ascii').hex().upper()

def encrypt_broadcast(plaintext: str, shift: int) -> str:
    """
    复合操作：
    1) Caesar 位移
    2) ASCII 十六进制大写
    返回十六进制字符串（大写）。
    """
    shifted = caesar_shift_text(plaintext, shift)
    return ascii_hex_upper(shifted)

def bracket_wrap(s: str) -> str:
    """
    将字符串用 [[...]] 包裹。
    """
    if s is None:
        s = ""
    return "[[" + s + "]]"

# -----------------------------
# Validators and utilities
# -----------------------------
def check_hex_upper(s: str) -> bool:
    """
    检查是否为大写十六进制字符串且长度为偶数。
    """
    if s is None:
        return False
    allowed = set("0123456789ABCDEF")
    if any(ch not in allowed for ch in s):
        return False
    return len(s) % 2 == 0

def is_upper_alpha_space(s: str) -> bool:
    """
    检查字符串是否仅由大写英文字母 A-Z 和空格组成。
    """
    if s is None:
        return False
    for ch in s:
        if ch != ' ' and not ('A' <= ch <= 'Z'):
            return False
    return True

def string_len(s: str) -> int:
    """
    返回字符串长度，作为 YAML 公式中长度计算的辅助函数。
    """
    if s is None:
        return 0
    return len(s)

def dir_word(dir_right: bool) -> str:
    """
    位移方向的中文描述：True 为向后，False 为向前。
    """
    return "向后" if bool(dir_right) else "向前"

def signed_shift(shift: int, dir_right: bool) -> int:
    """
    根据方向返回带符号的位移步数。
    """
    return int(shift) if bool(dir_right) else -int(shift)

def reverse_if(s: str, flag: bool) -> str:
    """
    若 flag 为 True，则将字符串整体逆序；否则原样返回。
    """
    if s is None:
        s = ""
    return s[::-1] if bool(flag) else s

def repeat_concat(s: str, times: int) -> str:
    """
    将字符串重复 times 次并拼接。
    """
    if s is None:
        s = ""
    t = int(times)
    if t < 1:
        t = 1
    return s * t

def substr_first_n(s: str, n: int) -> str:
    """
    截取字符串前 n 个字符。
    """
    if s is None:
        s = ""
    return s[:int(n)]

def rand_even_in_range(min_v: int, max_v: int) -> int:
    """
    在 [min_v, max_v] 范围内随机返回一个偶数。若边界均为奇数，自动调整到最近的偶数。
    """
    a = int(min_v)
    b = int(max_v)
    if a > b:
        a, b = b, a
    evens = [x for x in range(a, b + 1) if x % 2 == 0]
    if not evens:
        candidate = a if a % 2 == 0 else (a + 1)
        return candidate
    return random.choice(evens)

def rand_even_cap(lo: int, hi: int, cap: int) -> int:
    """
    返回区间 [lo, min(hi, cap)] 内的随机偶数。
    若上界小于下界，则上界回退到下界；若区间内无偶数，返回最接近下界的可行偶数。
    """
    a = int(lo)
    b = int(hi)
    c = int(cap)
    if a > b:
        a, b = b, a
    upper = b
    if c > 0:
        upper = min(b, c)
    if upper < a:
        upper = a
    evens = [x for x in range(a, upper + 1) if x % 2 == 0]
    if not evens:
        v = a if a % 2 == 0 else a + 1
        if v > upper:
            v = upper if upper % 2 == 0 else (upper - 1 if upper - 1 >= a else a)
        return v
    return random.choice(evens)

def bool_cn(flag: bool) -> str:
    """
    布尔量转中文 是/否。
    """
    return "是" if bool(flag) else "否"

# -----------------------------
# New helpers for advanced pipeline
# -----------------------------
def select_key_words(word_pool, count: int):
    """
    从词库中选择 count 个关键词，返回列表。
    若 count 超出范围自动截断。
    """
    c = max(1, int(count))
    if c > len(word_pool):
        c = len(word_pool)
    return random.sample(list(word_pool), c)

def derive_mask_from_words(words) -> str:
    """
    取每个词的首字母拼接成字符串，按ASCII转为大写十六进制，作为掩码 MASK。
    """
    if words is None or len(words) == 0:
        base = "X"
    else:
        base = ''.join(w[0] for w in words if isinstance(w, str) and len(w) > 0)
        if base == "":
            base = "X"
    return ascii_hex_upper(base.upper())

def _hex_to_bytes(hex_str: str):
    if hex_str is None or len(hex_str) == 0:
        return []
    if len(hex_str) % 2 != 0:
        raise ValueError("hex length must be even")
    return [int(hex_str[i:i+2], 16) for i in range(0, len(hex_str), 2)]

def _bytes_to_hex(bs) -> str:
    return ''.join(f"{b:02X}" for b in bs)

def xor_hex_repeat(hex_str: str, mask_hex: str) -> str:
    """
    对 hex_str 与 mask_hex 按字节循环异或，返回十六进制大写。
    """
    if not check_hex_upper(hex_str):
        return ""
    if not check_hex_upper(mask_hex):
        return hex_str  # 掩码不合法则直接返回原文
    data = _hex_to_bytes(hex_str)
    mask = _hex_to_bytes(mask_hex)
    if len(mask) == 0:
        return hex_str
    out = [(data[i] ^ mask[i % len(mask)]) for i in range(len(data))]
    return _bytes_to_hex(out)

def cond_xor(hex_str: str, mask_hex: str, flag: bool) -> str:
    """
    若 flag 为 True，执行异或；否则原样返回。
    """
    return xor_hex_repeat(hex_str, mask_hex) if bool(flag) else hex_str

def block_rotate(hex_str: str, block_bytes: int, rotate_right: bool) -> str:
    """
    将 hex_str 按字节划分为大小为 block_bytes 的块，
    在每个块内做一步循环位移：
      - rotate_right=True: 右移一步
      - rotate_right=False: 左移一步
    若某块字节数不足 2，则该块不变。
    """
    if not check_hex_upper(hex_str):
        return ""
    bs = _hex_to_bytes(hex_str)
    b = max(1, int(block_bytes))
    out = []
    for i in range(0, len(bs), b):
        block = bs[i:i+b]
        if len(block) <= 1:
            out.extend(block)
        else:
            if bool(rotate_right):
                block = [block[-1]] + block[:-1]
            else:
                block = block[1:] + [block[0]]
            out.extend(block)
    return _bytes_to_hex(out)

def choose_checksum_method() -> str:
    """
    随机选择校验策略：SUM 或 XOR。
    """
    return random.choice(['SUM', 'XOR'])

def _checksum_byte(bs, method: str) -> int:
    m = (method or 'SUM').upper()
    if m == 'XOR':
        return reduce(operator.xor, bs, 0) & 0xFF
    return sum(bs) & 0xFF

def append_checksum(hex_str: str, method: str) -> str:
    """
    按 method 对字节序列计算单字节校验并追加到末尾，返回新的十六进制大写。
    method in {'SUM','XOR'}
    """
    if not check_hex_upper(hex_str):
        return ""
    bs = _hex_to_bytes(hex_str)
    c = _checksum_byte(bs, method)
    bs2 = bs + [c]
    return _bytes_to_hex(bs2)

def append_checksum_cond(hex_str: str, flag: bool, method: str) -> str:
    """
    若 flag 为 True 则追加校验字节，否则原样返回。
    """
    return append_checksum(hex_str, method) if bool(flag) else hex_str

def compute_checksum_byte(hex_str: str, method: str) -> str:
    """
    仅计算在 hex_str 上按 method 的校验字节，返回两位大写十六进制。
    """
    if not check_hex_upper(hex_str):
        return "00"
    bs = _hex_to_bytes(hex_str)
    c = _checksum_byte(bs, method)
    return f"{c:02X}"

def checksum_or_none(hex_rotated: str, use_checksum: bool, method: str) -> str:
    """
    若启用校验，返回基于旋转后十六进制计算得到的校验字节值（两位大写十六进制）；
    否则返回字符串 NONE。
    """
    return compute_checksum_byte(hex_rotated, method) if bool(use_checksum) else "NONE"

def is_hex_byte_or_none(s: str, flag: bool) -> bool:
    """
    校验答案在启用校验时应为两位十六进制，否则应为 NONE。
    """
    if bool(flag):
        if s is None or len(s) != 2:
            return False
        return check_hex_upper(s)
    else:
        return s == "NONE"

def rotate_word(rotate_right: bool) -> str:
    """
    旋转方向中文描述：True 为右移，False 为左移。
    """
    return "右移" if bool(rotate_right) else "左移"

def checksum_word(method: str) -> str:
    """
    校验方法中文解释关键字。
    """
    m = (method or 'SUM').upper()
    if m == 'XOR':
        return "按字节异或"
    return "按字节求和再模256"

def compute_final_cipher(plaintext: str, shift: int, dir_right: bool, rev_hex: bool, broadcast_times: int) -> str:
    """
    旧版简化流程：位移->HEX->逆序可选->重复
    """
    signed = signed_shift(shift, dir_right)
    shifted = caesar_shift_text(plaintext, signed)
    hexed = ascii_hex_upper(shifted)
    hex2 = reverse_if(hexed, rev_hex)
    return repeat_concat(hex2, broadcast_times)

def compute_pipeline_final(plaintext: str,
                           shift: int,
                           dir_right: bool,
                           use_mask: bool,
                           mask_hex: str,
                           block_bytes: int,
                           rotate_right: bool,
                           use_checksum: bool,
                           checksum_method: str,
                           rev_hex: bool,
                           broadcast_times: int) -> str:
    """
    新版完整流程：
      1) 位移（按方向与步数）
      2) ASCII 十六进制大写
      3) 若 use_mask 则与 mask_hex 按字节循环异或
      4) 按 block_bytes 分块，在块内按 rotate_right 方向循环位移一步（若某块不足 2 字节则不变）
      5) 若 use_checksum 则按 checksum_method 追加单字节校验
      6) 若 rev_hex 为 True 则整体逆序
      7) 重复拼接 broadcast_times 次
    返回最终十六进制大写字符串
    """
    signed = signed_shift(shift, dir_right)
    shifted = caesar_shift_text(plaintext, signed)
    hex1 = ascii_hex_upper(shifted)
    hex2 = cond_xor(hex1, mask_hex, use_mask)
    hex3 = block_rotate(hex2, int(block_bytes), rotate_right)
    hex4 = append_checksum_cond(hex3, use_checksum, checksum_method)
    hex5 = reverse_if(hex4, rev_hex)
    final_hex = repeat_concat(hex5, broadcast_times)
    return final_hex

def unique_verify(final_hex: str,
                  plaintext: str,
                  shift: int,
                  dir_right: bool,
                  use_mask: bool,
                  mask_hex: str,
                  block_bytes: int,
                  rotate_right: bool,
                  rev_hex: bool,
                  broadcast_times: int,
                  use_checksum: bool,
                  checksum_method: str) -> bool:
    """
    唯一性与一致性快速验证：
      - 以参数重建一次全流程，并与 final_hex 比对
      - 校验十六进制合法性与长度为偶数
    """
    if not check_hex_upper(final_hex):
        return False
    rebuilt = compute_pipeline_final(
        plaintext=plaintext,
        shift=shift,
        dir_right=dir_right,
        use_mask=use_mask,
        mask_hex=mask_hex,
        block_bytes=block_bytes,
        rotate_right=rotate_right,
        use_checksum=use_checksum,
        checksum_method=checksum_method,
        rev_hex=rev_hex,
        broadcast_times=broadcast_times
    )
    if rebuilt != final_hex:
        return False
    return True