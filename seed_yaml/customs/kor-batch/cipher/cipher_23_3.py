# file: cipher_23_7.py
# 复合规则版简化 RSA 工具与题目构造函数（增强版：规模可控，e∈{3,5,7}；规则文案明确、避免暴露生成逻辑）

import random
from typing import List, Tuple, Dict

# --------- 基础数论工具 ---------
def _is_prime(x: int) -> bool:
    if x < 2:
        return False
    if x % 2 == 0:
        return x == 2
    d = 3
    while d * d <= x:
        if x % d == 0:
            return False
        d += 2
    return True

def _rand_prime_in_range(a: int, b: int) -> int:
    lo, hi = (a, b) if a <= b else (b, a)
    candidates = [n for n in range(lo, hi + 1) if _is_prime(n)]
    if not candidates:
        n = max(2, lo)
        while True:
            if _is_prime(n):
                return n
            n += 1
    return random.choice(candidates)

def _egcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return (a, 1, 0)
    g, x1, y1 = _egcd(b, a % b)
    x, y = y1, x1 - (a // b) * y1
    return g, x, y

def _modinv(a: int, m: int) -> int:
    g, x, _ = _egcd(a % m, m)
    if g != 1:
        raise ValueError("modular inverse does not exist")
    return x % m

def _factor_semiprime(n: int) -> Tuple[int, int]:
    if n <= 3:
        raise ValueError("n must be greater than 3")
    p = 2
    while p * p <= n:
        if n % p == 0:
            return p, n // p
        p += 1
    return 1, n

# --------- RSA 参数生成（规模可控） ---------
def gen_rsa_params(p_min: int, p_max: int) -> Dict[str, int]:
    """
    生成小模数 RSA 参数：
    - 在 [p_min, p_max] 中随机选取不同素数 p, q
    - 计算 n, phi
    - e 从小奇数集合 {3,5,7} 中选取，且与 phi 互素
    - 计算 d（内部校验用）
    - 保证 100 < n ≤ 5000（确保 m' < n 的安全裕度）
    """
    small_e_pool = [3, 5, 7]
    while True:
        p = _rand_prime_in_range(p_min, p_max)
        q = _rand_prime_in_range(p_min, p_max)
        if p == q:
            continue
        n = p * q
        if not (n > 100 and n <= 5000):
            continue
        phi = (p - 1) * (q - 1)
        e_candidates = [k for k in small_e_pool if 1 < k < phi and _egcd(k, phi)[0] == 1]
        if not e_candidates:
            continue
        e = random.choice(e_candidates)
        try:
            d = _modinv(e, phi)
        except Exception:
            continue
        return {'p': p, 'q': q, 'n': n, 'e': e, 'd': d}

# --------- 规则生成与渲染 ---------
def gen_rule_set() -> Dict[str, object]:
    """
    随机生成加解密规则（多维）：
    - ttype_main: 主变换类型
    - ttype_aux: 辅助变换类型
    - pad_policy: 'none' 或 'even' 或 'mult_m'
    - pad_char: 填充字符（大写字母）
    - k: 旋转位数（仅 rotate_k 使用）
    - pad_block_m: 当 pad_policy 为 mult_m 时的分组长度（2、3 或 4），否则为 0
    - aux_block_m: 当 ttype_aux 为 chunk_reverse 时的块长（2、3 或 4），否则为 0
    - pos_scope: 位移应用位置 'all'/'even'/'odd'
    - shift_mode: 位移值计算模式 'sum_digits'/'e_plus_n'/'alpha_index'
    - offset_mode: 位移偏移模式 'none'/'plus_k'/'times_bias'
    - bias_r: 位移偏移系数 r（1..3）
    约束：
    - 若主变换为 pairwise_swap，则强制补位保证长度为偶数：
      * pad_policy 为 even；或
      * pad_policy 为 mult_m 且 pad_block_m ∈ {2,4}
    """
    ttypes = ['swap_halves', 'pairwise_swap', 'reverse', 'rotate_k']
    aux_types = ['none', 'chunk_reverse', 'mirror_edges']
    ttype_main = random.choice(ttypes)
    ttype_aux = random.choice(aux_types)

    # pad_policy 与主变换联动约束
    if ttype_main == 'pairwise_swap':
        pad_policy = random.choice(['even', 'mult_m'])
        pad_block_m = random.choice([2, 4]) if pad_policy == 'mult_m' else 0
    else:
        pad_policy = random.choice(['none', 'even', 'mult_m'])
        pad_block_m = random.choice([2, 3, 4]) if pad_policy == 'mult_m' else 0

    pad_char = random.choice(['X', 'Z', 'Q', 'N', 'P', 'T'])
    k = random.randint(1, 3) if ttype_main == 'rotate_k' else 0

    # 辅助块长与补位块长解耦
    aux_block_m = random.choice([2, 3, 4]) if ttype_aux == 'chunk_reverse' else 0

    pos_scope = random.choice(['all', 'even', 'odd'])
    shift_mode = random.choice(['sum_digits', 'e_plus_n', 'alpha_index'])
    offset_mode = random.choice(['none', 'plus_k', 'times_bias'])
    bias_r = random.randint(1, 3)

    return {
        'ttype_main': ttype_main,
        'ttype_aux': ttype_aux,
        'pad_policy': pad_policy,
        'pad_char': pad_char,
        'k': k,
        'pad_block_m': pad_block_m,
        'aux_block_m': aux_block_m,
        'pos_scope': pos_scope,
        'shift_mode': shift_mode,
        'offset_mode': offset_mode,
        'bias_r': bias_r
    }

def render_rule_text(rule: Dict[str, object]) -> str:
    """
    将规则字典渲染为中文说明，明确所有参数数值、位移计算方式与位移位置判定的时序，避免暴露生成逻辑。
    """
    ttype_main = str(rule.get('ttype_main', 'swap_halves'))
    ttype_aux = str(rule.get('ttype_aux', 'none'))
    pad_policy = str(rule.get('pad_policy', 'none'))
    pad_char = str(rule.get('pad_char', 'X'))
    k = int(rule.get('k', 0))
    pad_block_m = int(rule.get('pad_block_m', 0))
    aux_block_m = int(rule.get('aux_block_m', 0))
    pos_scope = str(rule.get('pos_scope', 'all'))
    shift_mode = str(rule.get('shift_mode', 'sum_digits'))
    offset_mode = str(rule.get('offset_mode', 'none'))
    bias_r = int(rule.get('bias_r', 1))

    # 补位策略说明
    if pad_policy == 'none':
        pad_clause = "无需补位"
    elif pad_policy == 'even':
        pad_clause = f"若长度为奇数在末尾补 {pad_char} 使长度为偶数"
    else:  # mult_m
        pad_clause = f"若长度不是 {pad_block_m} 的倍数在末尾补 {pad_char} 直至长度为 {pad_block_m} 的倍数"

    # 主变换说明
    if ttype_main == 'swap_halves':
        core_main = "将字符串按下取整对半分 长度为 L 时分为 L//2 与 L-L//2 两段 然后交换两段的顺序"
    elif ttype_main == 'pairwise_swap':
        if pad_policy == 'even' or (pad_policy == 'mult_m' and pad_block_m % 2 == 0 and pad_block_m > 0):
            even_note = "已由补位策略保证长度为偶数"
        else:
            even_note = "长度需为偶数"
        core_main = f"按顺序两两交换位置 即第1个与第2个交换 第3个与第4个交换 以此类推 {even_note}"
    elif ttype_main == 'reverse':
        core_main = "将整段文本整体反转"
    elif ttype_main == 'rotate_k':
        core_main = f"将整段文本整体右移 {k} 位 右移产生的尾部字符循环至开头"
    else:
        core_main = "保持原样"

    # 辅助变换说明
    if ttype_aux == 'none':
        core_aux = "无辅助变换"
    elif ttype_aux == 'chunk_reverse':
        core_aux = f"再按块长 {aux_block_m} 将文本分段 并对每一段执行段内反转"
    elif ttype_aux == 'mirror_edges':
        core_aux = "再将首尾字符镜像交换 中间部分保持原样"
    else:
        core_aux = "无辅助变换"

    # 位移说明
    if shift_mode == 'sum_digits':
        shift_desc = "位移值等于 n 的各位数字之和与 e 的各位数字之和相加后对 10 取模"
    elif shift_mode == 'e_plus_n':
        shift_desc = "位移值等于 e 的个位与 n 的个位相加后对 10 取模"
    else:
        shift_desc = "位移值等于填充字符在字母表中的序号对 10 取模 A 为 1 Z 为 26"

    if offset_mode == 'none':
        offset_desc = "该位移值不追加偏移"
    elif offset_mode == 'plus_k':
        offset_desc = f"该位移值再加上主变换中的右移步数 k 此处 k 为 {k}"
    else:  # times_bias
        offset_desc = f"该位移值再乘以偏移系数 r 后对 10 取模 本题 r 为 {bias_r}"

    if pos_scope == 'all':
        scope_desc = "位移应用于所有位置"
    elif pos_scope == 'even':
        scope_desc = "位移仅应用于下标为偶数的位置 下标从 0 开始"
    else:
        scope_desc = "位移仅应用于下标为奇数的位置 下标从 0 开始"

    # 关键信息：位移按变换后文本位置判定
    timing_desc = "位移按完成主变换与辅助变换后的文本下标进行判定 然后再逐字符执行模幂加密"

    encoding_note = "字符编码采用 ASCII 十进制 大写字母 A 为 65 Z 为 90 所有文本均为大写英文字母"
    decrypt_note = "解密时先对小模数 n 进行分解以计算 d 再逐项解密 随后按相反顺序撤销辅助与主变换 最后根据补位策略去除填充字符"
    depad_detail = "去填充细则 even 策略若末位为填充字符则仅去除 1 位 mult_m 策略去除所有连续末尾填充字符"

    txt = (
        f"{encoding_note} 先进行预处理 {pad_clause} 然后执行主变换 {core_main} 接着执行辅助变换 {core_aux} "
        f"加密前对指定位置的字符编码执行位移 位移规则为 {shift_desc} 同时 {offset_desc} 位移范围限制为 0 到 9 "
        f"{scope_desc} {timing_desc} 加密时对每个字符计算 c 等于 m 的 e 次幂模 n {decrypt_note} {depad_detail}"
    )
    return txt

# --------- 文本与列表工具 ---------
def _apply_transform_main(s: str, rule: Dict[str, object]) -> str:
    ttype = str(rule.get('ttype_main', 'swap_halves'))
    if ttype == 'swap_halves':
        mid = len(s) // 2
        return s[mid:] + s[:mid]
    elif ttype == 'pairwise_swap':
        chars = list(s)
        for i in range(0, len(chars), 2):
            if i + 1 < len(chars):
                chars[i], chars[i + 1] = chars[i + 1], chars[i]
        return ''.join(chars)
    elif ttype == 'reverse':
        return s[::-1]
    elif ttype == 'rotate_k':
        k = int(rule.get('k', 0)) % len(s) if len(s) > 0 else 0
        if k == 0:
            return s
        return s[-k:] + s[:-k]
    else:
        return s

def _inverse_transform_main(s: str, rule: Dict[str, object]) -> str:
    ttype = str(rule.get('ttype_main', 'swap_halves'))
    if ttype == 'swap_halves':
        mid = len(s) // 2
        return s[mid:] + s[:mid]
    elif ttype == 'pairwise_swap':
        chars = list(s)
        for i in range(0, len(chars), 2):
            if i + 1 < len(chars):
                chars[i], chars[i + 1] = chars[i + 1], chars[i]
        return ''.join(chars)
    elif ttype == 'reverse':
        return s[::-1]
    elif ttype == 'rotate_k':
        k = int(rule.get('k', 0)) % len(s) if len(s) > 0 else 0
        if k == 0:
            return s
        return s[k:] + s[:k]
    else:
        return s

def _apply_transform_aux(s: str, rule: Dict[str, object]) -> str:
    aux = str(rule.get('ttype_aux', 'none'))
    aux_block_m = int(rule.get('aux_block_m', 0))
    if aux == 'none':
        return s
    elif aux == 'chunk_reverse':
        if aux_block_m <= 1:
            return s
        out = []
        for i in range(0, len(s), aux_block_m):
            chunk = s[i:i+aux_block_m]
            out.append(chunk[::-1])
        return ''.join(out)
    elif aux == 'mirror_edges':
        if len(s) <= 1:
            return s
        return s[-1] + s[1:-1] + s[0]
    else:
        return s

def _inverse_transform_aux(s: str, rule: Dict[str, object]) -> str:
    aux = str(rule.get('ttype_aux', 'none'))
    aux_block_m = int(rule.get('aux_block_m', 0))
    if aux == 'none':
        return s
    elif aux == 'chunk_reverse':
        if aux_block_m <= 1:
            return s
        out = []
        for i in range(0, len(s), aux_block_m):
            chunk = s[i:i+aux_block_m]
            out.append(chunk[::-1])
        return ''.join(out)
    elif aux == 'mirror_edges':
        if len(s) <= 1:
            return s
        return s[-1] + s[1:-1] + s[0]
    else:
        return s

def _text_to_ints_ascii(s: str, n: int) -> List[int]:
    vals = [ord(ch) for ch in s]
    for v in vals:
        if v >= n:
            raise ValueError(f"character code {v} not less than modulus {n}")
    return vals

def _ints_to_text_ascii(vals: List[int]) -> str:
    return ''.join(chr(v) for v in vals)

def ints_to_csv(lst: List[int]) -> str:
    return ', '.join(str(x) for x in lst)

def csv_to_ints(s: str) -> List[int]:
    parts = [p.strip() for p in s.split(',') if p.strip() != '']
    return [int(p) for p in parts]

def csv_normalize(s: str) -> str:
    return ','.join(str(x) for x in csv_to_ints(s))

def format_list(lst: List[int]) -> str:
    return '[[' + ', '.join(str(x) for x in lst) + ']]'

def format_text(s: str) -> str:
    return '[[' + s + ']]'

def strip_brackets(s: str) -> str:
    s = s.strip()
    if s.startswith('[[') and s.endswith(']]'):
        return s[2:-2]
    return s

# --------- 明文生成 ---------
def gen_plaintext_with_pad(length: int, pad_char: str) -> str:
    """
    生成长度为 length 的大写字母串，确保最后一个字符不为 pad_char。
    """
    if length <= 0:
        length = 1
    alphabet = [chr(c) for c in range(ord('A'), ord('Z') + 1)]
    alphabet_no_pad = [ch for ch in alphabet if ch != pad_char]
    if length == 1:
        return random.choice(alphabet_no_pad)
    head = ''.join(random.choice(alphabet) for _ in range(length - 1))
    tail = random.choice(alphabet_no_pad)
    return head + tail

# --------- 位移计算 ---------
def _digit_sum(x: int) -> int:
    return sum(int(c) for c in str(abs(x)))

def compute_shift(e: int, n: int, rule: Dict[str, object]) -> int:
    """
    根据规则计算位移值 s，范围压制在 0..9（ASCII 大写最大 90，s 最大 9，且生成 n>100 保证 m+s<n）。
    """
    shift_mode = str(rule.get('shift_mode', 'sum_digits'))
    offset_mode = str(rule.get('offset_mode', 'none'))
    pad_char = str(rule.get('pad_char', 'X'))
    k = int(rule.get('k', 0))
    bias_r = int(rule.get('bias_r', 1))

    if shift_mode == 'sum_digits':
        base = (_digit_sum(n) + _digit_sum(e)) % 10
    elif shift_mode == 'e_plus_n':
        base = ((e % 10) + (n % 10)) % 10
    else:
        idx = (ord(pad_char) - ord('A') + 1)
        base = idx % 10

    if offset_mode == 'none':
        s = base
    elif offset_mode == 'plus_k':
        s = (base + k) % 10
    else:  # times_bias
        s = (base * max(1, bias_r)) % 10

    return s

# --------- 补位（与辅助块长解耦） ---------
def _apply_padding(s: str, rule: Dict[str, object]) -> str:
    pad_policy = str(rule.get('pad_policy', 'none'))
    pad_char = str(rule.get('pad_char', 'X'))
    pad_block_m = int(rule.get('pad_block_m', 0))
    if pad_policy == 'none':
        return s
    elif pad_policy == 'even':
        return s if (len(s) % 2 == 0) else (s + pad_char)
    else:
        if pad_block_m <= 1:
            return s
        rem = len(s) % pad_block_m
        if rem == 0:
            return s
        need = pad_block_m - rem
        return s + pad_char * need

def _remove_padding(s: str, rule: Dict[str, object]) -> str:
    """
    去填充逻辑：
    - even：若末位为填充字符则去除 1 位
    - mult_m：去除所有连续末尾的填充字符
    """
    pad_policy = str(rule.get('pad_policy', 'none'))
    pad_char = str(rule.get('pad_char', 'X'))
    if pad_policy == 'none':
        return s
    elif pad_policy == 'even':
        return s[:-1] if s.endswith(pad_char) else s
    else:
        t = s
        while len(t) > 0 and t.endswith(pad_char):
            t = t[:-1]
        return t

# --------- 加解密主流程 ---------
def encrypt_with_rule(plaintext: str, e: int, n: int, rule: Dict[str, object]) -> List[int]:
    """
    加密流程：
      1) 根据策略补位
      2) 执行主变换
      3) 执行辅助变换
      4) 逐字符编码并按变换后的位置选择应用位移 s（0..9），得到 m'
      5) 执行 RSA c = (m')^e mod n
    返回密文整数列表
    """
    pos_scope = str(rule.get('pos_scope', 'all'))
    s = compute_shift(e, n, rule)

    s1 = _apply_padding(plaintext, rule)
    s2 = _apply_transform_main(s1, rule)
    s3 = _apply_transform_aux(s2, rule)

    m_list = _text_to_ints_ascii(s3, n)

    c_list = []
    for i, m in enumerate(m_list):
        apply = (pos_scope == 'all') or (pos_scope == 'even' and i % 2 == 0) or (pos_scope == 'odd' and i % 2 == 1)
        m_prime = m + (s if apply else 0)
        # 理论上 n>100 且 m<=90 s<=9 保证 m_prime<n，此处保护性截断不影响正确性
        if m_prime >= n:
            m_prime = n - 1
        c = pow(m_prime, e, n)
        c_list.append(c)

    return c_list

def decrypt_with_rule_csv(ciphertext_str: str, e: int, n: int, rule: Dict[str, object]) -> str:
    """
    解密流程：
      1) 解析密文为整数列表
      2) 由 e,n 反求 d（小模数分解 n）
      3) 逐项解密 m' = c^d mod n 并按变换后的位置选择撤销位移 s 得到 m
      4) 转回文本，按相反顺序撤销辅助与主变换
      5) 根据补位策略去除填充字符
    返回形如 [[明文]] 的双中括号格式字符串
    """
    pos_scope = str(rule.get('pos_scope', 'all'))
    s = compute_shift(e, n, rule)

    c_list = csv_to_ints(ciphertext_str)
    p, q = _factor_semiprime(n)
    if p == 1 or q == 1:
        raise ValueError("failed to factor n")
    phi = (p - 1) * (q - 1)
    d = _modinv(e, phi)

    mprime_list = [pow(c, d, n) for c in c_list]
    m_list = []
    for i, mp in enumerate(mprime_list):
        apply = (pos_scope == 'all') or (pos_scope == 'even' and i % 2 == 0) or (pos_scope == 'odd' and i % 2 == 1)
        m = mp - (s if apply else 0)
        if m < 0:
            m = 0
        m_list.append(m)

    transformed_text = _ints_to_text_ascii(m_list)
    after_aux = _inverse_transform_aux(transformed_text, rule)
    after_main = _inverse_transform_main(after_aux, rule)
    original = _remove_padding(after_main, rule)
    return format_text(original)

# --------- 答案校验 ---------
def _is_all_upper_ascii(s: str) -> bool:
    return all('A' <= ch <= 'Z' for ch in s)

def check_encrypt_answer(c_list: List[int], e: int, n: int, plaintext: str, rule: Dict[str, object]) -> bool:
    """
    校验：将给定明文按规则重加密，密文整数列表需一致
    """
    expected = encrypt_with_rule(plaintext, e, n, rule)
    return list(c_list) == list(expected)

def check_decrypt_answer(ans_formatted: str, ciphertext_str: str, e: int, n: int, rule: Dict[str, object]) -> bool:
    """
    校验：将解出的明文按规则重加密并转 csv，是否与给定密文串一致；并校验明文为全大写字母
    """
    text = strip_brackets(ans_formatted)
    if not _is_all_upper_ascii(text):
        return False
    recsv = csv_normalize(ints_to_csv(encrypt_with_rule(text, e, n, rule)))
    return recsv == csv_normalize(ciphertext_str)

def check_shift_answer(ans_shift: int, e: int, n: int, rule: Dict[str, object]) -> bool:
    """
    校验：位移值唯一且正确
    """
    return int(ans_shift) == int(compute_shift(e, n, rule))

# --------- 兼容旧函数（可不在 YAML 使用） ---------
def encrypt_with_swap_list(plaintext: str, e: int, n: int) -> List[int]:
    rule = {
        'ttype_main': 'swap_halves', 'ttype_aux': 'none',
        'pad_policy': 'even', 'pad_char': 'X',
        'k': 0, 'pad_block_m': 0, 'aux_block_m': 0, 'pos_scope': 'all',
        'shift_mode': 'sum_digits', 'offset_mode': 'none',
        'bias_r': 1
    }
    return encrypt_with_rule(plaintext, e, n, rule)

def decrypt_with_inverse_swap_csv(ciphertext_str: str, e: int, n: int) -> str:
    rule = {
        'ttype_main': 'swap_halves', 'ttype_aux': 'none',
        'pad_policy': 'even', 'pad_char': 'X',
        'k': 0, 'pad_block_m': 0, 'aux_block_m': 0, 'pos_scope': 'all',
        'shift_mode': 'sum_digits', 'offset_mode': 'none',
        'bias_r': 1
    }
    return decrypt_with_rule_csv(ciphertext_str, e, n, rule)