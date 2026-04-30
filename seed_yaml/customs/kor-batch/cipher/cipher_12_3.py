# filename: cipher_12_1.py
from typing import Dict, List, Tuple
import random
import string

# 摩斯码表
MORSE_CODE: Dict[str, str] = {
    'A': '.-',     'B': '-...',   'C': '-.-.',   'D': '-..',
    'E': '.',      'F': '..-.',   'G': '--.',    'H': '....',
    'I': '..',     'J': '.---',   'K': '-.-',    'L': '.-..',
    'M': '--',     'N': '-.',     'O': '---',    'P': '.--.',
    'Q': '--.-',   'R': '.-.',    'S': '...',    'T': '-',
    'U': '..-',    'V': '...-',   'W': '.--',    'X': '-..-',
    'Y': '-.--',   'Z': '--..',
}
MORSE_TO_LETTER: Dict[str, str] = {v: k for k, v in MORSE_CODE.items()}


def choose_separator() -> str:
    """随机选择分隔符字符，用于字母摩斯段之间的分隔。"""
    return random.choice(['/', '|', ':'])


def choose_digit_set() -> List[str]:
    """随机选择9个不同的数字字符作为编码使用的数字集合。"""
    digits = list('0123456789')
    random.shuffle(digits)
    return digits[:9]


def choose_decoy_digit(digit_set: List[str]) -> str:
    """选择一个不在映射用数字集合中的诱饵数字。"""
    all_digits = list('0123456789')
    candidates = [d for d in all_digits if d not in digit_set]
    if not candidates:
        # 退化兜底（理论上不会发生，因为digit_set长度为9）
        return random.choice(all_digits)
    return random.choice(candidates)


def choose_group_dir() -> str:
    """选择分组方向：'LTR' 从左向右；'RTL' 从右向左。"""
    return random.choice(['LTR', 'RTL'])


def choose_noise_mode() -> str:
    """选择噪声注入模式：insert, surround, mix。"""
    return random.choice(['insert', 'surround', 'mix'])


def dir_phrase(group_dir: str) -> str:
    """返回中文分组方向短语，不含引号。"""
    return '从左向右两两分组' if group_dir == 'LTR' else '从右向左两两分组'


def pad_phrase(group_dir: str, sep: str) -> str:
    """返回中文补位说明短语，不含引号。"""
    if group_dir == 'LTR':
        return f'若总长度为奇数则在末尾补一个分隔符 {sep} 以便成对编码'
    else:
        return f'若总长度为奇数则在开头补一个分隔符 {sep} 以便成对编码'


def noise_phrase(mode: str) -> str:
    """返回中文噪声模式说明短语，不含引号。"""
    if mode == 'insert':
        return '在任意位置插入若干非数字字符'
    if mode == 'surround':
        return '在首尾各插入至少一个非数字字符 其余可能随机分布'
    return '在随机位置插入并可能在首尾同时出现非数字字符的混合方式'


def _canonical_pair_order(sep: str) -> List[str]:
    """固定顺序返回9个双字符对，便于描述输出有序稳定。"""
    return ['..', '.-', f'.{sep}', '-.', '--', f'-{sep}', f'{sep}.', f'{sep}-', f'{sep}{sep}']


def canonical_pairs_desc(sep: str) -> str:
    """返回规范顺序的人类可读描述串。"""
    return ' '.join(_canonical_pair_order(sep))


def mapping_to_desc(pair_to_digit: Dict[str, str], sep: str) -> str:
    """将映射表格式化为易读的一行描述，顺序为规范顺序。"""
    ordered_pairs = _canonical_pair_order(sep)
    items = [f'{p}→{pair_to_digit[p]}' for p in ordered_pairs]
    return ' '.join(items)


def digit_mapping_desc(digit_to_pair: Dict[str, str]) -> str:
    """将数字到双字符对的映射格式化为一行描述，按数字字符升序。"""
    keys = sorted(digit_to_pair.keys())
    items = [f'{k}→{digit_to_pair[k]}' for k in keys]
    return ' '.join(items)


def gen_pair_digit_map(sep: str, digit_set: List[str]) -> Dict[str, object]:
    """
    生成双字符对到数字的随机双射映射及其逆映射和可读描述。
    返回字典：
    {
      'pair_to_digit': Dict[str, str],
      'digit_to_pair': Dict[str, str],
      'desc': str
    }
    """
    pairs = _canonical_pair_order(sep)
    shuffled_pairs = pairs[:]
    shuffled_digits = digit_set[:]
    random.shuffle(shuffled_pairs)
    random.shuffle(shuffled_digits)
    shuffled_digits = shuffled_digits[:9]
    p2d = {p: d for p, d in zip(shuffled_pairs, shuffled_digits)}
    d2p = {d: p for d, p in zip(shuffled_digits, shuffled_pairs)}
    desc = mapping_to_desc(p2d, sep)
    return {'pair_to_digit': p2d, 'digit_to_pair': d2p, 'desc': desc}


def gen_plaintext(n: int) -> str:
    """生成长度为 n 的随机大写英文字母明文。"""
    if n is None or n <= 0:
        return ''
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(n))


def encrypt_generic(plaintext: str, sep: str, pair_to_digit: Dict[str, str], group_dir: str = 'LTR') -> str:
    """
    加密流程：
    1) 明文转摩斯码，字母之间用 sep 分隔
    2) 若总长度为奇数，根据 group_dir 在末尾(LTR)或开头(RTL)补一个 sep
    3) 自左向右按两个字符分片（注意 RTL 通过头部补位改变分片边界），映射为数字并连接
    """
    if not plaintext:
        return ''
    for ch in plaintext:
        if ch < 'A' or ch > 'Z':
            raise ValueError('plaintext must be uppercase A Z only')
    morse_parts = [MORSE_CODE[ch] for ch in plaintext]
    morse_all = sep.join(morse_parts)  # 仅包含 '.', '-', sep
    if len(morse_all) % 2 == 1:
        if group_dir == 'LTR':
            morse_all = morse_all + sep
        else:
            morse_all = sep + morse_all
    res_digits: List[str] = []
    for i in range(0, len(morse_all), 2):
        pair = morse_all[i:i+2]
        if pair not in pair_to_digit:
            raise ValueError(f'invalid pair {pair} during encryption')
        res_digits.append(pair_to_digit[pair])
    return ''.join(res_digits)


def decrypt_generic(ciphertext: str, sep: str, digit_to_pair: Dict[str, str]) -> str:
    """
    解密流程：
    1) 忽略所有非数字字符，且对不在映射表中的数字也视为噪声并忽略
    2) 数字逐个还原为双字符对并拼接得到总摩斯串
    3) 用 sep 切分得到各字母摩斯段，空段跳过
    4) 用摩斯码表逆映射为大写字母并连接
    """
    if ciphertext is None:
        return ''
    digits = [c for c in ciphertext if c.isdigit()]
    morse_chars: List[str] = []
    for d in digits:
        p = digit_to_pair.get(d)
        if p is None:
            # 诱饵数字，忽略
            continue
        morse_chars.append(p)
    morse_all = ''.join(morse_chars)
    segments = morse_all.split(sep)
    letters: List[str] = []
    for seg in segments:
        if seg == '':
            continue
        if seg not in MORSE_TO_LETTER:
            raise ValueError(f'invalid morse segment {seg} during decryption')
        letters.append(MORSE_TO_LETTER[seg])
    return ''.join(letters)


def build_noise_set(sep: str) -> List[str]:
    """构造可注入的非数字噪声字符集合。"""
    base = ['.', '-', sep, '#', '*', '@', '!', '~']
    seen = set()
    out: List[str] = []
    for c in base:
        if c not in seen and not c.isdigit():
            seen.add(c)
            out.append(c)
    return out


def _rand_noise_char(noise_chars: List[str]) -> str:
    ch = random.choice(noise_chars)
    while ch.isdigit():
        ch = random.choice(noise_chars)
    return ch


def add_noise(s: str, noise_chars: List[str], count: int, mode: str = 'insert') -> str:
    """
    在字符串中按给定模式插入 count 个非数字噪声字符。
    mode:
      - insert: 均匀随机地在缝隙与两端插入
      - surround: 首尾各插入至少一个 其余随机分布
      - mix: 综合策略 随机选择在首尾或内部插入
    """
    if count is None or count <= 0 or not noise_chars:
        return s
    res = list(s)
    if mode == 'surround':
        # 首尾优先
        left = _rand_noise_char(noise_chars)
        right = _rand_noise_char(noise_chars)
        res.insert(0, left)
        res.append(right)
        remaining = max(0, count - 2)
        for _ in range(remaining):
            pos = random.randint(0, len(res))
            res.insert(pos, _rand_noise_char(noise_chars))
        return ''.join(res)
    elif mode == 'mix':
        for _ in range(count):
            choice = random.random()
            if choice < 0.33:
                res.insert(0, _rand_noise_char(noise_chars))
            elif choice < 0.66:
                res.append(_rand_noise_char(noise_chars))
            else:
                pos = random.randint(0, len(res))
                res.insert(pos, _rand_noise_char(noise_chars))
        return ''.join(res)
    else:
        # 默认 insert
        for _ in range(count):
            pos = random.randint(0, len(res))
            res.insert(pos, _rand_noise_char(noise_chars))
        return ''.join(res)


def add_mixed_noise(s: str, noise_chars: List[str], count_non_digit: int, mode: str,
                    decoy_digit: str, digit_noise_count: int) -> str:
    """
    同时注入非数字噪声和诱饵数字。
    - count_non_digit: 非数字噪声数量
    - digit_noise_count: 诱饵数字数量
    - mode: 插入策略（insert/surround/mix）
    """
    # 先注入非数字噪声
    base = add_noise(s, noise_chars, count_non_digit, mode)
    res = list(base)
    if digit_noise_count is None or digit_noise_count <= 0:
        return ''.join(res)
    if mode == 'surround':
        # 尽量让诱饵数字也出现在首尾
        if digit_noise_count >= 1:
            res.insert(0, decoy_digit)
        if digit_noise_count >= 2:
            res.append(decoy_digit)
        remaining = max(0, digit_noise_count - 2)
        for _ in range(remaining):
            pos = random.randint(0, len(res))
            res.insert(pos, decoy_digit)
    elif mode == 'mix':
        for _ in range(digit_noise_count):
            choice = random.random()
            if choice < 0.33:
                res.insert(0, decoy_digit)
            elif choice < 0.66:
                res.append(decoy_digit)
            else:
                pos = random.randint(0, len(res))
                res.insert(pos, decoy_digit)
    else:
        for _ in range(digit_noise_count):
            pos = random.randint(0, len(res))
            res.insert(pos, decoy_digit)
    return ''.join(res)


def filter_valid_digits(s: str, digit_to_pair: Dict[str, str]) -> str:
    """仅保留属于映射表的数字，其他数字与非数字均忽略。"""
    return ''.join([c for c in s if c in digit_to_pair])


def verify_unique(ciphertext: str, sep: str, digit_to_pair: Dict[str, str],
                  pair_to_digit: Dict[str, str], group_dir: str, target_len: int) -> bool:
    """
    验证唯一性：
    - 清洗出合法数字序列
    - 解密得到候选明文
    - 校验长度、并再次加密与清洗后的数字序列完全匹配
    该过程为线性时间，可在极短时间内完成。
    """
    try:
        cleaned = filter_valid_digits(ciphertext, digit_to_pair)
        plaintext = decrypt_generic(ciphertext, sep, digit_to_pair)
        if len(plaintext) != target_len:
            return False
        reenc = encrypt_generic(plaintext, sep, pair_to_digit, group_dir)
        return reenc == cleaned
    except Exception:
        return False


def digits_desc(pair_to_digit: Dict[str, str]) -> str:
    """返回按字符升序排列的有效数字集合拼接串，用于在题面提示有效数字全集。"""
    return ''.join(sorted(set(pair_to_digit.values())))


def is_digit_str(s: str) -> bool:
    """判断字符串是否为纯ASCII数字串。"""
    return isinstance(s, str) and len(s) > 0 and all(ch in string.digits for ch in s)


def is_upper_str(s: str) -> bool:
    """判断字符串是否为纯ASCII大写英文字母串。"""
    return isinstance(s, str) and len(s) > 0 and all(ch in string.ascii_uppercase for ch in s)


def is_composed_of(s: str, alphabet: str) -> bool:
    """判断字符串是否完全由给定字符集组成。"""
    if not isinstance(s, str) or len(s) == 0:
        return False
    allowed = set(alphabet)
    for ch in s:
        if ch not in allowed:
            return False
    return True