# cipher_12_5.py
# 自定义操作函数文件，供 YAML 通过 custom_operator 引用

from typing import Dict, Tuple, List, Any
import random
import string

# 国际莫尔斯码表（A-Z）
MORSE_CODE: Dict[str, str] = {
    'A': '.-',   'B': '-...', 'C': '-.-.', 'D': '-..',  'E': '.',
    'F': '..-.', 'G': '--.',  'H': '....', 'I': '..',   'J': '.---',
    'K': '-.-',  'L': '.-..', 'M': '--',   'N': '-.',   'O': '---',
    'P': '.--.', 'Q': '--.-', 'R': '.-.',  'S': '...',  'T': '-',
    'U': '..-',  'V': '...-', 'W': '.--',  'X': '-..-', 'Y': '-.--',
    'Z': '--..'
}

# —— 基础随机与工具 —— #
def rand_choice(seq: List[Any]) -> Any:
    """从给定列表中随机选取一个元素。"""
    if not seq:
        raise ValueError("rand_choice: empty sequence")
    return random.choice(seq)

def str_len(s: str) -> int:
    """返回字符串长度。"""
    return len(s)

def str_of(x: Any) -> str:
    """将任意对象转为字符串。"""
    return str(x)

# —— 明文与莫尔斯 —— #
def gen_plaintext_custom(min_len: int = 8, max_len: int = 14) -> str:
    """
    生成仅包含A-Z的大写随机明文，长度范围[min_len, max_len]。
    """
    if min_len < 1:
        min_len = 1
    if max_len < min_len:
        max_len = min_len
    L = random.randint(min_len, max_len)
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(L))

def _text_to_morse(plaintext: str) -> str:
    """
    将明文转为莫尔斯码，字母之间用'|'分隔，仅统计A-Z，其它字符忽略。
    """
    text = plaintext.upper()
    parts = []
    for ch in text:
        if ch in MORSE_CODE:
            parts.append(MORSE_CODE[ch])
        else:
            continue
    return '|'.join(parts)

def _morse_count_by_mode(morse: str, mode: str) -> int:
    """
    按模式统计莫尔斯中点划数量：
    - mode == 'both'：统计点与划总数
    - mode == 'dot'：仅统计点
    - mode == 'dash'：仅统计划
    """
    if mode not in ('both', 'dot', 'dash'):
        raise ValueError("invalid parity mode")
    if mode == 'both':
        return sum(1 for c in morse if c == '.' or c == '-')
    if mode == 'dot':
        return sum(1 for c in morse if c == '.')
    return sum(1 for c in morse if c == '-')

def _morse_to_digits_map(morse: str, dot_digit: str, dash_digit: str, sep_digit: str) -> str:
    """
    将莫尔斯串映射为数字串，'.'→dot_digit，'-'→dash_digit，'|'→sep_digit。
    """
    res_chars: List[str] = []
    for c in morse:
        if c == '.':
            res_chars.append(dot_digit)
        elif c == '-':
            res_chars.append(dash_digit)
        elif c == '|':
            res_chars.append(sep_digit)
        else:
            continue
    return ''.join(res_chars)

# —— 映射与标签 —— #
def pick_mapping() -> Tuple[str, str, str, str, str]:
    """
    随机选择3个互不相同的数字字符作为点、划、分隔符的映射；
    再随机选择2个互不相同的大写字母作为奇偶校验标签。
    返回：(dot_digit, dash_digit, sep_digit, label_odd, label_even)
    """
    digits = list('123456789')  # 避免0带来的特殊前导零语义
    rd = random.sample(digits, 3)
    dot_digit, dash_digit, sep_digit = rd[0], rd[1], rd[2]
    letters = list(string.ascii_uppercase)
    rl = random.sample(letters, 2)
    label_odd, label_even = rl[0], rl[1]
    return dot_digit, dash_digit, sep_digit, label_odd, label_even

def make_cipher_map(plaintext: str,
                    dot_digit: str,
                    dash_digit: str,
                    sep_digit: str,
                    label_odd: str,
                    label_even: str) -> str:
    """
    兼容旧接口：默认按both模式统计奇偶。
    """
    return make_cipher_map_mode(plaintext, dot_digit, dash_digit, sep_digit, label_odd, label_even, 'both')

def make_cipher_map_mode(plaintext: str,
                         dot_digit: str,
                         dash_digit: str,
                         sep_digit: str,
                         label_odd: str,
                         label_even: str,
                         parity_mode: str) -> str:
    """
    生成标准密文（支持可变奇偶统计模式）：
    1) 明文转莫尔斯（字母间以'|'分隔）
    2) 映射到数字串
    3) 在末尾追加奇偶校验字母：按parity_mode统计的数量奇数→label_odd，偶数→label_even
    """
    morse = _text_to_morse(plaintext)
    digits = _morse_to_digits_map(morse, dot_digit, dash_digit, sep_digit)
    count = _morse_count_by_mode(morse, parity_mode)
    tail = label_odd if (count % 2 == 1) else label_even
    return digits + tail

# —— 旋转 —— #
def _rotate_str(s: str, k: int, direction: str) -> str:
    """
    对字符串s做循环移动：
    - direction == 'L'：左移
    - direction == 'R'：右移
    """
    n = len(s)
    if n == 0:
        return s
    k = k % n
    if k == 0:
        return s
    if direction == 'L':
        return s[k:] + s[:k]
    if direction == 'R':
        return s[-k:] + s[:-k]
    raise ValueError("invalid direction")

def rotate_digits_mode(cipher: str, k: int, direction: str, scope: str, sep_digit: str) -> str:
    """
    对密文的数字前缀进行循环移动，支持：
    - direction: 'L'左, 'R'右
    - scope: 'whole' 整体旋转；'per_group' 按分隔符sep_digit切分的各组分别旋转后用分隔符拼接
    尾随非数字校验字母保持末尾不动。
    """
    # 分离数字前缀和尾随校验/其他后缀
    prefix_chars: List[str] = []
    suffix = ''
    for i, ch in enumerate(cipher):
        if ch.isdigit():
            prefix_chars.append(ch)
        else:
            suffix = cipher[i:]
            break
    prefix = ''.join(prefix_chars)
    if scope not in ('whole', 'per_group'):
        raise ValueError("invalid rotation scope")
    if direction not in ('L', 'R'):
        raise ValueError("invalid rotation direction")
    if prefix == '':
        return cipher

    if scope == 'whole':
        rotated = _rotate_str(prefix, k, direction)
        return rotated + suffix

    # per_group：按分隔符digit切分，但保留分隔符
    tokens: List[str] = []
    cur = []
    for ch in prefix:
        if ch == sep_digit:
            tokens.append(''.join(cur))
            tokens.append(sep_digit)  # 分隔符作为独立token
            cur = []
        else:
            cur.append(ch)
    tokens.append(''.join(cur))

    for idx in range(0, len(tokens), 2):
        seg = tokens[idx]
        tokens[idx] = _rotate_str(seg, k, direction) if seg else seg

    return ''.join(tokens) + suffix

# —— 掩码置换 —— #
def _apply_mask_on_prefix(prefix: str,
                          label_char: str,
                          mask_rule: str,
                          dot_digit: str,
                          dash_digit: str,
                          sep_digit: str,
                          label_odd: str,
                          label_even: str) -> str:
    """
    仅对数字前缀执行掩码置换，不改变非数字尾随字符。
    - mask_rule == 'swap':
        若label_char为奇标签，点<->划互换，分隔符不变；若为偶标签，不变。
    - mask_rule == 'cycle':
        若label_char为奇标签：点->划，划->分隔，分隔->点
        若label_char为偶标签：点->分隔，分隔->划，划->点
    """
    if mask_rule not in ('swap', 'cycle'):
        raise ValueError("invalid mask_rule")
    is_odd = (label_char == label_odd)
    mapping: Dict[str, str] = {dot_digit: dot_digit, dash_digit: dash_digit, sep_digit: sep_digit}
    if mask_rule == 'swap':
        if is_odd:
            mapping[dot_digit], mapping[dash_digit] = mapping[dash_digit], mapping[dot_digit]
    else:
        if is_odd:
            # dot->dash, dash->sep, sep->dot
            mapping = {
                dot_digit: dash_digit,
                dash_digit: sep_digit,
                sep_digit: dot_digit
            }
        else:
            # dot->sep, sep->dash, dash->dot
            mapping = {
                dot_digit: sep_digit,
                sep_digit: dash_digit,
                dash_digit: dot_digit
            }
    return ''.join(mapping.get(ch, ch) for ch in prefix)

def rotate_and_mask(cipher: str,
                    k: int,
                    direction: str,
                    scope: str,
                    sep_digit: str,
                    mask_rule: str,
                    dot_digit: str,
                    dash_digit: str,
                    sep_digit_map: str,
                    label_odd: str,
                    label_even: str) -> str:
    """
    在已生成的标准密文基础上：
    1) 对数字前缀按给定方向与范围旋转k位；
    2) 依据尾随标签与mask_rule对数字前缀执行掩码置换；
    返回最终传输串。
    注意：sep_digit用于切分分组；sep_digit_map与切分符相同，此处显式给出以匹配函数签名。
    """
    rotated = rotate_digits_mode(cipher, k, direction, scope, sep_digit)
    # 分离前缀与尾随标签
    prefix_chars: List[str] = []
    label_char = ''
    for i, ch in enumerate(rotated):
        if ch.isdigit():
            prefix_chars.append(ch)
        else:
            label_char = rotated[i:]
            break
    prefix = ''.join(prefix_chars)
    if not label_char:
        # 若不存在非数字尾随，则无需掩码
        return rotated
    mapped_prefix = _apply_mask_on_prefix(prefix, label_char[0], mask_rule, dot_digit, dash_digit, sep_digit_map, label_odd, label_even)
    return mapped_prefix + label_char

# —— 奇偶标签 —— #
def morse_parity_label(plaintext: str) -> str:
    """
    兼容旧接口：默认按both模式统计奇偶，返回'奇'或'偶'。
    """
    return morse_parity_label_mode(plaintext, 'both')

def morse_parity_label_mode(plaintext: str, parity_mode: str) -> str:
    """
    返回莫尔斯序列长度奇偶标签：'奇'或'偶'，统计口径由parity_mode指定。
    """
    morse = _text_to_morse(plaintext)
    count = _morse_count_by_mode(morse, parity_mode)
    return '奇' if (count % 2 == 1) else '偶'

# —— 统计 —— #
def count_digit_prefix(cipher: str) -> int:
    """
    返回标准密文中数字前缀的长度（不含末尾校验字母）。
    """
    cnt = 0
    for ch in cipher:
        if ch.isdigit():
            cnt += 1
        else:
            break
    return cnt

# —— 示例（用于题面展示，不影响正式答案） —— #
def sample_demo_std_mode(dot_digit: str,
                         dash_digit: str,
                         sep_digit: str,
                         label_odd: str,
                         label_even: str,
                         parity_mode: str) -> str:
    """
    示例标准密文（带parity_mode），示例明文SOS。
    """
    demo_plain = 'SOS'
    return make_cipher_map_mode(demo_plain, dot_digit, dash_digit, sep_digit, label_odd, label_even, parity_mode)

# —— 唯一实例生成 —— #
def _enumerate_unique(h1: str,
                      h2: str,
                      obs1: str,
                      obs2: str,
                      label_odd: str,
                      label_even: str,
                      rotate_k: int,
                      rotate_dir: str,
                      rotate_scope: str,
                      mask_rule: str) -> List[Tuple[str, str, str, str]]:
    """
    穷举映射与统计口径，固定旋转与掩码规则，找到能同时复现两条校准传输串的候选。
    返回候选列表，每个元素为 (dot, dash, sep, parity_mode)。
    """
    candidates: List[Tuple[str, str, str, str]] = []
    digits = list('123456789')
    for dot_digit in digits:
        for dash_digit in digits:
            if dash_digit == dot_digit:
                continue
            for sep_digit in digits:
                if sep_digit == dot_digit or sep_digit == dash_digit:
                    continue
                for parity_mode in ('both', 'dot', 'dash'):
                    std1 = make_cipher_map_mode(h1, dot_digit, dash_digit, sep_digit, label_odd, label_even, parity_mode)
                    std2 = make_cipher_map_mode(h2, dot_digit, dash_digit, sep_digit, label_odd, label_even, parity_mode)
                    trans1 = rotate_and_mask(std1, rotate_k, rotate_dir, rotate_scope, sep_digit, mask_rule,
                                             dot_digit, dash_digit, sep_digit, label_odd, label_even)
                    trans2 = rotate_and_mask(std2, rotate_k, rotate_dir, rotate_scope, sep_digit, mask_rule,
                                             dot_digit, dash_digit, sep_digit, label_odd, label_even)
                    if trans1 == obs1 and trans2 == obs2:
                        candidates.append((dot_digit, dash_digit, sep_digit, parity_mode))
                        if len(candidates) > 1:
                            return candidates
    return candidates

def gen_unique_scenario() -> Dict[str, Any]:
    """
    生成一个满足唯一性的场景：
    - 随机选择映射、标签、旋转参数、掩码规则与两条校准明文；
    - 计算其最终传输串；
    - 穷举验证仅有唯一的 (dot,dash,sep,parity_mode) 能解释两条校准传输；
    - 若不唯一，重试。
    返回字典，键包括：
      dot_digit, dash_digit, sep_digit, label_odd, label_even, parity_mode,
      rotate_k, rotate_dir, rotate_scope, mask_rule,
      hint1, hint2, obs1, obs2
    """
    hint_pool = [
        'SOS', 'MOM', 'TNT', 'LEVEL', 'DATA', 'CODE', 'NINE', 'SEVEN', 'ALPHA',
        'OMEGA', 'KILO', 'ECHO', 'BRAVO', 'DELTA', 'GAMMA', 'SIGMA', 'VECTOR',
        'BETA', 'ZETA', 'THETA', 'ION', 'RING', 'STACK', 'QUEUE', 'GRAPH'
    ]
    while True:
        # 标签字母
        labels = random.sample(list(string.ascii_uppercase), 2)
        label_odd, label_even = labels[0], labels[1]
        # 旋转参数与掩码规则
        rotate_k = random.randint(1, 6)
        rotate_dir = random.choice(['L', 'R'])
        rotate_scope = random.choice(['whole', 'per_group'])
        mask_rule = random.choice(['swap', 'cycle'])
        # 三位映射
        digits = random.sample(list('123456789'), 3)
        dot_digit, dash_digit, sep_digit = digits[0], digits[1], digits[2]
        # 统计口径
        parity_mode = random.choice(['both', 'dot', 'dash'])
        # 校准明文
        h1, h2 = random.sample(hint_pool, 2)
        # 构造观测传输串
        std1 = make_cipher_map_mode(h1, dot_digit, dash_digit, sep_digit, label_odd, label_even, parity_mode)
        std2 = make_cipher_map_mode(h2, dot_digit, dash_digit, sep_digit, label_odd, label_even, parity_mode)
        obs1 = rotate_and_mask(std1, rotate_k, rotate_dir, rotate_scope, sep_digit, mask_rule,
                               dot_digit, dash_digit, sep_digit, label_odd, label_even)
        obs2 = rotate_and_mask(std2, rotate_k, rotate_dir, rotate_scope, sep_digit, mask_rule,
                               dot_digit, dash_digit, sep_digit, label_odd, label_even)
        # 唯一性验证：仅枚举 (dot,dash,sep,parity_mode)，固定旋转与掩码与标签
        cands = _enumerate_unique(h1, h2, obs1, obs2, label_odd, label_even, rotate_k, rotate_dir, rotate_scope, mask_rule)
        if len(cands) == 1:
            return {
                'dot_digit': dot_digit,
                'dash_digit': dash_digit,
                'sep_digit': sep_digit,
                'label_odd': label_odd,
                'label_even': label_even,
                'parity_mode': parity_mode,
                'rotate_k': rotate_k,
                'rotate_dir': rotate_dir,
                'rotate_scope': rotate_scope,
                'mask_rule': mask_rule,
                'hint1': h1,
                'hint2': h2,
                'obs1': obs1,
                'obs2': obs2
            }
        # 否则继续重试，期望很快命中唯一配置