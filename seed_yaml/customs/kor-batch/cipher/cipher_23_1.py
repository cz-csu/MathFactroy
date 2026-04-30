# file: cipher_23_5.py
import random
import re
from typing import List, Tuple, Dict, Any

# -------------------------
# 基础数论与映射工具
# -------------------------
def _egcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return (a, 1, 0)
    g, x1, y1 = _egcd(b, a % b)
    return (g, y1, x1 - (a // b) * y1)

def _modinv(a: int, n: int) -> int:
    a = a % n
    g, x, _ = _egcd(a, n)
    if g != 1:
        raise ValueError("No modular inverse exists")
    return x % n

def _alpha_to_num_A1_26(ch: str) -> int:
    code = ord(ch)
    if 65 <= code <= 90:
        return code - 64  # A->1 ... Z->26
    raise ValueError("Only uppercase A..Z supported")

def _alpha_to_num_A0_25(ch: str) -> int:
    code = ord(ch)
    if 65 <= code <= 90:
        return code - 65  # A->0 ... Z->25
    raise ValueError("Only uppercase A..Z supported")

def _num_to_alpha_A1_26(v: int) -> str:
    if not (1 <= v <= 26):
        raise ValueError("Value out of range for alphabet mapping A1_26")
    return chr(64 + v)

def _num_to_alpha_A0_25(v: int) -> str:
    if not (0 <= v <= 25):
        raise ValueError("Value out of range for alphabet mapping A0_25")
    return chr(65 + v)

# -------------------------
# 参数生成器（高随机化）
# -------------------------
def gen_modulus_n(min_n: int = 300, max_n: int = 700) -> int:
    """
    生成模数 n，保证 n > 26 且区间有效。
    """
    if min_n < 27:
        min_n = 27
    if max_n <= min_n:
        max_n = min_n + 50
    return random.randint(min_n, max_n)

def gen_coprime_e(n: int, min_e: int = 2) -> int:
    """
    生成与 n 互素的 e，范围 [min_e, n-1]。
    """
    if n <= 3:
        n = 4
    low = max(2, int(min_e))
    high = max(low + 1, n - 1)
    while True:
        e = random.randint(low, high)
        g, _, _ = _egcd(e, n)
        if g == 1:
            return e

def gen_plaintext_mixed(length: int, noise_rate: float = 0.0) -> str:
    """
    生成含噪明文：以 1 - noise_rate 的概率选取大写字母，以 noise_rate 的概率插入噪声字符。
    噪声字符会在加密流程中被忽略。
    保证最终字符串中至少存在一个字母。
    """
    length = max(1, int(length))
    noise_rate = max(0.0, min(0.9, float(noise_rate)))
    alphabet = [chr(65 + i) for i in range(26)]
    noises = list("0123456789-_=+*/,.!?;:@#&() ")
    out = []
    letter_count = 0
    for _ in range(length):
        if random.random() < noise_rate:
            ch = random.choice(noises)
        else:
            ch = random.choice(alphabet)
            letter_count += 1
        out.append(ch)
    if letter_count == 0:
        idx = random.randrange(length)
        out[idx] = random.choice(alphabet)
    return ''.join(out)

def gen_cipher_list(length: int, n: int, in_ratio: float = 0.7, out_extra_max: int = 200) -> List[int]:
    """
    生成混合密文列表：按 in_ratio 生成不超过 n 的有效值，其余生成大于 n 的越界值。
    保证至少存在一个有效值以便可解。
    """
    length = max(1, int(length))
    in_ratio = max(0.0, min(1.0, float(in_ratio)))
    out_extra_max = max(10, int(out_extra_max))
    need_in = max(1, int(round(in_ratio * length)))
    in_cnt = 0
    lst: List[int] = []
    for i in range(length):
        must_in = (length - i) == (need_in - in_cnt)
        choose_in = must_in or (random.random() < in_ratio)
        if choose_in:
            lst.append(random.randint(0, max(0, n)))
            in_cnt += 1
        else:
            lst.append(n + random.randint(1, out_extra_max))
    if in_cnt == 0:
        idx = random.randrange(length)
        lst[idx] = random.randint(0, max(0, n))
    return lst

def format_cipher_list_text(lst: List[int]) -> str:
    """
    以中文逗号拼接用于题面展示。
    """
    return '，'.join(str(x) for x in lst)

def gen_shift(n: int) -> int:
    """
    生成加性偏移量 shift ∈ [0, n-1]
    """
    n = int(n)
    if n <= 0:
        n = 27
    return random.randint(0, n - 1)

def select_map_mode() -> str:
    """
    随机选择映射模式，用于 YAML 调用，避免在 YAML 中直接使用 random.choice。
    """
    return random.choice(['A1_26', 'A0_25'])

# -------------------------
# 规则画像与规则文本
# -------------------------
def gen_rule_profile(
    map_mode: str,
    use_shift: bool,
    shift: int,
    reverse_before: bool,
    ignore_out: bool,
    use_alt_shift: bool = False,
    shift_even: int = 0,
    shift_odd: int = 0
) -> Dict[str, Any]:
    """
    组装规则画像字典，供加解密函数使用。
    """
    profile = {
        'map_mode': map_mode,           # 'A1_26' 或 'A0_25'
        'use_shift': bool(use_shift),
        'shift': int(shift) if use_shift else 0,
        'reverse': bool(reverse_before),
        'ignore_out': bool(ignore_out),
        'use_alt_shift': bool(use_alt_shift),
        'shift_even': int(shift_even) if use_alt_shift else 0,
        'shift_odd': int(shift_odd) if use_alt_shift else 0
    }
    return profile

def format_rule_text(rule_profile: Dict[str, Any]) -> str:
    """
    将规则画像转为自然语言文本，确保与计算逻辑一致。
    不使用英文引号，避免题面渲染冲突。
    """
    mp = rule_profile.get('map_mode', 'A1_26')
    use_shift = rule_profile.get('use_shift', False)
    shift = rule_profile.get('shift', 0)
    reverse = rule_profile.get('reverse', True)
    ignore_out = rule_profile.get('ignore_out', True)
    use_alt_shift = rule_profile.get('use_alt_shift', False)
    shift_even = rule_profile.get('shift_even', 0)
    shift_odd = rule_profile.get('shift_odd', 0)

    parts = []
    parts.append('明文统一转为大写')
    parts.append('位序仅对保留的字母计数')
    parts.append('先整体逆序' if reverse else '不进行整体逆序')
    if mp == 'A1_26':
        parts.append('仅保留字母并按顺序映射为一到二十六')
    else:
        parts.append('仅保留字母并按顺序映射为零到二十五')
    parts.append('对每个数乘以 e 并在模 n 下取值')
    if use_alt_shift:
        parts.append('按位序加入奇偶位差异化偏移 位序从左至右以零为起点 偶数位加上偏移量 {} 奇数位加上偏移量 {} 并在模 n 下取值'.format(shift_even, shift_odd))
        parts.append('启用奇偶位差异化偏移时不再使用统一加性偏移')
    else:
        parts.append('不使用奇偶位差异化偏移')
        if use_shift:
            parts.append('随后对每个数统一加上固定偏移量 {} 并在模 n 下取值'.format(shift))
        else:
            parts.append('不使用统一加性偏移')
    parts.append('解码时对于密文中的大于 n 的数字 ' + ('忽略' if ignore_out else '先在模 n 下归约后参与解码'))
    parts.append('解密位序仅对实际参与解码的元素计数')
    parts.append('解密计算关于模 n 的乘法逆元 并逐一还原到二十六的模空间')
    if use_alt_shift:
        parts.append('解密按相同位序先去除对应的奇偶位偏移量')
    elif use_shift:
        parts.append('解密先去除统一偏移量')
    else:
        parts.append('解密无偏移可去除')
    if mp == 'A1_26':
        parts.append('若结果为零则按二十六处理并映射回大写字母')
    else:
        parts.append('直接按零到二十五映射回大写字母')
    return '；'.join(parts)

# -------------------------
# 通用加解密核心（含多步规则）
# -------------------------
def encrypt_general_list(plaintext: str, e: int, n: int, rule_profile: Dict[str, Any]) -> List[int]:
    """
    返回密文整数列表（不包装为字符串），按规则画像执行。
    位序从左至右以零为起点，仅对预处理后保留的字母计数。
    """
    if not isinstance(plaintext, str):
        plaintext = str(plaintext)
    s = plaintext.upper()
    if rule_profile.get('reverse', True):
        s = s[::-1]
    mp = rule_profile.get('map_mode', 'A1_26')

    use_shift = rule_profile.get('use_shift', False)
    shift = rule_profile.get('shift', 0)
    use_alt_shift = rule_profile.get('use_alt_shift', False)
    shift_even = rule_profile.get('shift_even', 0)
    shift_odd = rule_profile.get('shift_odd', 0)

    emod = e % n
    out: List[int] = []
    idx = 0  # 仅统计保留字母的位序
    for ch in s:
        if 'A' <= ch <= 'Z':
            if mp == 'A1_26':
                m = _alpha_to_num_A1_26(ch)
            else:
                m = _alpha_to_num_A0_25(ch)
            c = (m * emod) % n
            if use_alt_shift:
                if idx % 2 == 0:
                    c = (c + shift_even) % n
                else:
                    c = (c + shift_odd) % n
            elif use_shift:
                c = (c + shift) % n
            out.append(c)
            idx += 1
    return out

def encrypt_general(plaintext: str, e: int, n: int, rule_profile: Dict[str, Any]) -> str:
    """
    输出 [[a1, a2, ..., ak]] 字符串，按规则画像执行。
    """
    nums = encrypt_general_list(plaintext, e, n, rule_profile)
    return '[[' + ', '.join(str(x) for x in nums) + ']]'

def decrypt_general_core(cipher_list: List[int], e: int, n: int, rule_profile: Dict[str, Any]) -> str:
    """
    核心解密，返回字母串。
    位序从左至右以零为起点，仅对实际参与解码的元素计数。
    """
    if not isinstance(cipher_list, list):
        raise ValueError("cipher_list must be a list of integers")
    mp = rule_profile.get('map_mode', 'A1_26')
    use_shift = rule_profile.get('use_shift', False)
    shift = rule_profile.get('shift', 0)
    ignore_out = rule_profile.get('ignore_out', True)
    use_alt_shift = rule_profile.get('use_alt_shift', False)
    shift_even = rule_profile.get('shift_even', 0)
    shift_odd = rule_profile.get('shift_odd', 0)

    e_inv = _modinv(e, n)
    chars: List[str] = []
    idx = 0  # 仅统计参与解码的位序
    for c in cipher_list:
        try:
            c_int = int(c)
        except Exception:
            continue
        if c_int > n:
            if ignore_out:
                continue
            else:
                c_int = c_int % n
        # 去偏移
        if use_alt_shift:
            if idx % 2 == 0:
                c_int = (c_int - (shift_even % n)) % n
            else:
                c_int = (c_int - (shift_odd % n)) % n
        elif use_shift:
            c_int = (c_int - (shift % n)) % n
        # 逆乘
        m0 = (c_int * e_inv) % n
        # 映射到 26 的模空间
        r = m0 % 26
        if mp == 'A1_26':
            if r == 0:
                r = 26
            ch = _num_to_alpha_A1_26(r)
        else:
            ch = _num_to_alpha_A0_25(r)
        chars.append(ch)
        idx += 1
    return ''.join(chars)

def decrypt_general(cipher_list: List[int], e: int, n: int, rule_profile: Dict[str, Any]) -> str:
    """
    包装为 [[LETTERS]]。
    """
    letters = decrypt_general_core(cipher_list, e, n, rule_profile)
    return '[[' + letters + ']]'

# -------------------------
# 答案格式与一致性校验
# -------------------------
def verify_roundtrip_general(plaintext: str, e: int, n: int, rule_profile: Dict[str, Any]) -> bool:
    """
    加密明文，再用解密流程还原，应与 题面规则处理过的明文结果一致。
    题面规则处理包括：统一大写，是否逆序，仅保留字母，映射模式对应的数域与偏移策略。
    """
    enc_list = encrypt_general_list(plaintext, e, n, rule_profile)
    got = decrypt_general_core(enc_list, e, n, rule_profile)
    s = plaintext.upper()
    if rule_profile.get('reverse', True):
        s = s[::-1]
    expected = ''.join([ch for ch in s if 'A' <= ch <= 'Z'])
    return got == expected and len(got) >= 1

def check_decrypt_format(ans_str: str) -> bool:
    """
    校验解密答案格式为 [[A..Z]] 且至少一个字母。
    """
    if not isinstance(ans_str, str):
        return False
    m = re.fullmatch(r"\[\[([A-Z]+)\]\]", ans_str)
    return m is not None and len(m.group(1)) >= 1

def check_encrypt_format(ans_str: str) -> bool:
    """
    校验加密答案格式为 [[非负整数, ...]] 且至少一个整数。
    允许逗号左右存在可选空格。
    """
    if not isinstance(ans_str, str):
        return False
    m = re.fullmatch(r"\[\[\s*\d+\s*(?:,\s*\d+\s*)*\]\]", ans_str)
    return m is not None

def uniqueness_guard(plaintext: str, e: int, n: int, rule_profile: Dict[str, Any], cipher_list: List[int]) -> bool:
    """
    唯一性与非平凡性护栏：
    1 回路一致性：同一规则画像下加密后再解密应还原预处理后字母序列
    2 非平凡性：至少启用逆序或任一偏移；保留字母数量至少为 2；若使用奇偶位偏移则两者在模 n 下不相同
    3 解密任务答案应可得且长度不少于 2
    """
    # 1 回路一致性
    if not verify_roundtrip_general(plaintext, e, n, rule_profile):
        return False

    # 2 非平凡性
    s = plaintext.upper()
    if rule_profile.get('reverse', True):
        s = s[::-1]
    letters = [ch for ch in s if 'A' <= ch <= 'Z']
    if len(letters) < 2:
        return False
    nontrivial = rule_profile.get('reverse', False) or rule_profile.get('use_shift', False) or rule_profile.get('use_alt_shift', False)
    if not nontrivial:
        return False
    if rule_profile.get('use_alt_shift', False):
        if (rule_profile.get('shift_even', 0) - rule_profile.get('shift_odd', 0)) % n == 0:
            return False

    # 3 解密任务可行且长度不少于 2
    dec = decrypt_general_core(cipher_list, e, n, rule_profile)
    if not isinstance(dec, str) or len(dec) < 2:
        return False

    return True