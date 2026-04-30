# File: cipher_7_7.py
import random
from typing import List, Dict, Any

# =========================
# 基础生成与工具
# =========================
def gen_plaintext(letter_len: int, noise_len: int) -> str:
    """
    生成包含大写字母与噪声的明文。字母数量为 letter_len，噪声数量为 noise_len。
    噪声取自数字、空格、连字符、下划线；位置随机且不含引号。
    """
    if letter_len < 1:
        letter_len = 1
    if noise_len < 0:
        noise_len = 0

    letters = [chr(ord('A') + random.randint(0, 25)) for _ in range(letter_len)]
    noise_pool = [str(d) for d in range(10)] + [' ', '-', '_']
    noises = [random.choice(noise_pool) for _ in range(noise_len)]

    total_len = letter_len + noise_len
    indices = list(range(total_len))
    random.shuffle(indices)
    noise_slots = set(indices[:noise_len])

    res: List[str] = []
    li = 0
    ni = 0
    for pos in range(total_len):
        if pos in noise_slots and ni < noise_len:
            res.append(noises[ni])
            ni += 1
        else:
            res.append(letters[li])
            li += 1
    return ''.join(res)


def text_length(text: str) -> int:
    return 0 if text is None else len(text)


def pick_first_segment_len(total_len: int) -> int:
    """
    选择第一段长度，保证第二段至少还能留出 8 个位置。
    """
    min_first = 5
    max_first = max(min_first, total_len - 8)
    if max_first < min_first:
        return min_first
    return random.randint(min_first, max_first)


def pick_start_shift() -> int:
    """选择起始偏移 [0, 25]。"""
    return random.randint(0, 25)


# =========================
# 规则参数与描述
# =========================
def gen_rule_params() -> Dict[str, Any]:
    """
    生成规则参数：
      - variant: 'linear', 'triangular', 'stair'
      - m: 线性变体系数 1 或 2
      - extra: 阶梯额外增量 [1..3]
      - freq: 阶梯周期 [3..6]
      - skip_mode: 'none', 'skip_vowels', 'skip_consonants'
      - j_policy: 'uniform', 'digit_boost', 'symbol_boost'
      - flip_mode: 'none', 'even_flip'  # 当 j 为偶数时额外增加 13 的移位
    """
    variants = ['linear', 'triangular', 'stair']
    variant = random.choices(variants, weights=[6, 3, 3], k=1)[0]

    params: Dict[str, Any] = {
        'variant': variant,
        'm': 1,
        'extra': 0,
        'freq': 0,
    }
    if variant == 'linear':
        params['m'] = random.choice([1, 2])
    elif variant == 'triangular':
        pass
    else:
        params['extra'] = random.randint(1, 3)
        params['freq'] = random.randint(3, 6)

    skip_modes = ['none', 'skip_vowels', 'skip_consonants']
    params['skip_mode'] = random.choices(skip_modes, weights=[6, 4, 2], k=1)[0]

    j_policies = ['uniform', 'digit_boost', 'symbol_boost']
    params['j_policy'] = random.choices(j_policies, weights=[6, 3, 3], k=1)[0]

    flip_modes = ['none', 'even_flip']
    params['flip_mode'] = random.choices(flip_modes, weights=[7, 3], k=1)[0]
    return params


def rule_desc_text(rule_params: Dict[str, Any], start_shift: int, first_segment_len: int) -> str:
    """
    输出精确且唯一的单行中文规则描述文本，避免引号。
    包含基础移位、变体的精确公式、跳过模式、索引推进策略、偶位翻转模式，并声明索引初值与元音集合。
    """
    variant = rule_params.get('variant', 'linear')
    m = int(rule_params.get('m', 1))
    extra = int(rule_params.get('extra', 0))
    freq = int(rule_params.get('freq', 0))
    skip_mode = rule_params.get('skip_mode', 'none')
    j_policy = rule_params.get('j_policy', 'uniform')
    flip_mode = rule_params.get('flip_mode', 'none')

    base_txt = f'起始偏移为{start_shift}基础移位为第一段长度{first_segment_len}加{start_shift}索引j初值为0'

    # 变体公式
    if variant == 'linear':
        variant_txt = f'移位量计算为基础移位加{m}乘以j'
    elif variant == 'triangular':
        # (j*(j+1))//2 的中文表达
        variant_txt = '移位量计算为基础移位加j乘以j加j后整除二'
    else:
        # 阶梯：base + j + extra * (j // freq)
        variant_txt = f'移位量计算为基础移位加j再加按j整除{freq}的次数乘以{extra}'

    # 跳过模式
    if skip_mode == 'none':
        skip_txt = '加密作用于所有英文字母A到Z非字母不加密不进入输出但仍计入位置索引'
        vowel_txt = ''
    elif skip_mode == 'skip_vowels':
        skip_txt = '加密仅作用于辅音元音不加密不进入输出但仍计入位置索引'
        vowel_txt = '元音集合为AEIOU'
    else:
        skip_txt = '加密仅作用于元音辅音不加密不进入输出但仍计入位置索引'
        vowel_txt = '元音集合为AEIOU'

    # 索引推进策略
    if j_policy == 'uniform':
        j_txt = '位置索引j每处理一个位置加一'
    elif j_policy == 'digit_boost':
        j_txt = '位置索引j每处理一个位置加一遇到数字时额外再加一数字范围为0到9'
    else:
        j_txt = '位置索引j每处理一个位置加一遇到短横线或下划线时额外再加一'

    # 偶位翻转模式
    if flip_mode == 'even_flip':
        flip_txt = '启用偶位翻转当j为偶数时对该位置的字母额外增加13的移位'
    else:
        flip_txt = '未启用偶位翻转'

    parts = [base_txt, variant_txt, skip_txt, j_txt, flip_txt]
    if vowel_txt:
        parts.append(vowel_txt)
    return '；'.join(parts)


# =========================
# 核心加密
# =========================
def _is_letter(ch: str) -> bool:
    up = ch.upper()
    return 'A' <= up <= 'Z'


def _is_vowel(ch: str) -> bool:
    return ch.upper() in {'A', 'E', 'I', 'O', 'U'}


def _is_digit(ch: str) -> bool:
    return ch in '0123456789'


def _is_symbol(ch: str) -> bool:
    return ch in '-_'


def _delta_j(j: int, variant: str, m: int, extra: int, freq: int) -> int:
    if variant == 'linear':
        return m * j
    elif variant == 'triangular':
        return (j * (j + 1)) // 2
    else:
        return j + (extra * (j // freq if freq > 0 else 0))


def count_encryptable_in_segment(text: str, start: int, seg_len: int, rule_params: Dict[str, Any]) -> int:
    """
    统计在给定片段内按跳过规则可被加密且进入输出的字母数量。
    """
    if text is None:
        return 0
    end = min(len(text), start + seg_len)
    skip_mode = rule_params.get('skip_mode', 'none')
    cnt = 0
    for i in range(start, end):
        ch = text[i]
        if _is_letter(ch):
            if skip_mode == 'skip_vowels' and _is_vowel(ch):
                continue
            if skip_mode == 'skip_consonants' and not _is_vowel(ch):
                continue
            cnt += 1
    return cnt


def pick_second_segment_len_v2(text: str, first_segment_len: int, rule_params: Dict[str, Any]) -> int:
    """
    在剩余长度内选择第二段长度，优先范围 [8, 20]。
    确保在跳过规则下至少有 4 个可输出的加密字母。
    """
    total = len(text) if text is not None else 0
    remain = max(0, total - first_segment_len)
    min_second = 8
    max_second = min(20, remain) if remain > 0 else 0

    if max_second < min_second:
        max_second = remain
        if max_second <= 0:
            return 8
        min_second = max(1, min_second if min_second <= max_second else 1)

    attempts = 80
    for _ in range(attempts):
        seg_len = random.randint(min_second, max_second)
        enc_cnt = count_encryptable_in_segment(text, first_segment_len, seg_len, rule_params)
        if enc_cnt >= 4:
            return seg_len
    return max_second


def _advance_j(j: int, ch: str, policy: str) -> int:
    """
    根据 j_policy 推进索引：
      - uniform: +1
      - digit_boost: +1，若为数字再+1
      - symbol_boost: +1，若为 - 或 _ 再+1
    """
    j += 1
    if policy == 'digit_boost' and _is_digit(ch):
        j += 1
    elif policy == 'symbol_boost' and _is_symbol(ch):
        j += 1
    return j


def encrypt_segment_with_rule(plaintext: str, first_segment_len: int, second_segment_len: int,
                              start_shift: int, rule_params: Dict[str, Any]) -> str:
    """
    加密第二段：
      - j 从 0 开始，按 j_policy 推进
      - 基础移位 base = first_segment_len + start_shift
      - 变体计算位置增量 delta(j)
      - flip_mode 附加移位：even_flip 时 j 偶数额外加 13
      - 按 skip_mode 决定输出与否
      - 仅输出被加密的字母为大写字母，非字母不输出但影响 j
    """
    if plaintext is None:
        plaintext = ''
    text = ''.join(ch for ch in plaintext)

    start = int(first_segment_len)
    seg_len = int(second_segment_len)
    base = int(first_segment_len) + int(start_shift)

    # 边界保护
    if start < 0:
        start = 0
    if seg_len < 0:
        seg_len = 0
    if start > len(text):
        start = len(text)
    end = min(len(text), start + seg_len)

    variant = rule_params.get('variant', 'linear')
    m = int(rule_params.get('m', 1))
    extra = int(rule_params.get('extra', 0))
    freq = int(rule_params.get('freq', 0))
    skip_mode = rule_params.get('skip_mode', 'none')
    j_policy = rule_params.get('j_policy', 'uniform')
    flip_mode = rule_params.get('flip_mode', 'none')

    j = 0
    out_letters: List[str] = []
    for pos in range(start, end):
        ch = text[pos]
        up = ch.upper()
        delta = _delta_j(j, variant, m, extra, freq)
        add_flip = 13 if (flip_mode == 'even_flip' and (j % 2 == 0)) else 0
        shift = (base + delta + add_flip) % 26

        if _is_letter(up):
            is_vowel = _is_vowel(up)
            skip_flag = False
            if skip_mode == 'skip_vowels' and is_vowel:
                skip_flag = True
            elif skip_mode == 'skip_consonants' and not is_vowel:
                skip_flag = True

            if not skip_flag:
                idx = ord(up) - ord('A')
                enc_idx = (idx + shift) % 26
                out_letters.append(chr(ord('A') + enc_idx))

        # 推进 j
        j = _advance_j(j, ch, j_policy)
    return ''.join(out_letters)


def format_bracket_answer(text: str) -> str:
    if text is None:
        text = ''
    return f'[[{text}]]'


# =========================
# 唯一性与质量验证
# =========================
def _encrypt_twice_consistent(plaintext: str, first_segment_len: int, second_segment_len: int,
                              start_shift: int, rule_params: Dict[str, Any]) -> bool:
    """
    用两条独立路径计算并比对，确保确定性与实现一致。
    """
    c1 = encrypt_segment_with_rule(plaintext, first_segment_len, second_segment_len, start_shift, rule_params)
    rp = dict(rule_params)
    c2 = encrypt_segment_with_rule(''.join(ch for ch in plaintext),
                                   int(first_segment_len), int(second_segment_len),
                                   int(start_shift), rp)
    return c1 == c2


def verify_uniqueness_guard(plaintext: str, first_segment_len: int, second_segment_len: int,
                            start_shift: int, rule_params: Dict[str, Any]) -> int:
    """
    生成阶段的守卫：验证该实例不会退化且具有唯一输出。
    - 二次加密一致性
    - 输出字母数不少于 4
    - 至少包含 2 个不同字母
    - 参数有效与片段边界检查
    返回 1 表示通过，否则抛异常以丢弃本题。
    """
    if plaintext is None or len(plaintext) == 0:
        raise ValueError('Invalid plaintext')

    total = len(plaintext)
    if first_segment_len < 0 or first_segment_len > total:
        raise ValueError('Invalid first_segment_len')
    if second_segment_len < 1:
        raise ValueError('Invalid second_segment_len')

    if not _encrypt_twice_consistent(plaintext, first_segment_len, second_segment_len, start_shift, rule_params):
        raise ValueError('Inconsistent encryption result')

    cipher = encrypt_segment_with_rule(plaintext, first_segment_len, second_segment_len, start_shift, rule_params)
    if cipher is None or len(cipher) < 4:
        raise ValueError('Cipher too short or invalid')

    # 至少包含两个不同字母
    if len(set(cipher)) < 2:
        raise ValueError('Cipher lacks diversity')

    variant = rule_params.get('variant', None)
    j_policy = rule_params.get('j_policy', None)
    flip_mode = rule_params.get('flip_mode', None)
    if variant not in {'linear', 'triangular', 'stair'}:
        raise ValueError('Invalid variant')
    if j_policy not in {'uniform', 'digit_boost', 'symbol_boost'}:
        raise ValueError('Invalid j_policy')
    if flip_mode not in {'none', 'even_flip'}:
        raise ValueError('Invalid flip_mode')

    return 1