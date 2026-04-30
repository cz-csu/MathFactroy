# cipher_12_0.py
# 多层复合加解密：预处理(恺撒位移、点划互换) → 摩斯编码与分隔 → 分组映射 → 分块重排 → 可选整体反转
# 同时提供一致性与唯一性验证，确保题目有唯一可解且过程高效

import random
import string
from typing import Dict, Tuple, List

def get_morse_table() -> Dict[str, str]:
    return {
        'A': '.-',     'B': '-...',   'C': '-.-.',   'D': '-..',
        'E': '.',      'F': '..-.',   'G': '--.',    'H': '....',
        'I': '..',     'J': '.---',   'K': '-.-',    'L': '.-..',
        'M': '--',     'N': '-.',     'O': '---',    'P': '.--.',
        'Q': '--.-',   'R': '.-.',    'S': '...',    'T': '-',
        'U': '..-',    'V': '...-',   'W': '.--',    'X': '-..-',
        'Y': '-.--',   'Z': '--..',
    }

def choose_separator() -> str:
    # 选择用于分隔字母摩斯码的分隔符
    candidates = ['/', '|', ':', '*', '=', '+', '_']
    return random.choice(candidates)

def choose_chunk_len() -> int:
    # 分组长度，仅支持 2 或 3（对应 3^L 为 9 或 27）
    return random.choice([2, 3])

def choose_alphabet_type(chunk_len: int) -> str:
    """
    映射字母表类型：
    - chunk_len == 2 → 9 种组合：
        - 'digits1_9'      使用字符 1..9
        - 'letters_A_I'    使用字符 A..I
    - chunk_len == 3 → 27 种组合：
        - 'alpha27'        使用字符 A..Z 与 0 共27枚
        - 'alnum27'        使用字符 0..9 与 A..Q 共27枚
    """
    if chunk_len == 2:
        return random.choice(['digits1_9', 'letters_A_I'])
    else:
        return random.choice(['alpha27', 'alnum27'])

def alphabet_chars(alphabet_type: str) -> List[str]:
    if alphabet_type == 'digits1_9':
        return [str(i) for i in range(1, 10)]
    if alphabet_type == 'letters_A_I':
        return [chr(ord('A') + i) for i in range(9)]
    if alphabet_type == 'alpha27':
        return [chr(ord('A') + i) for i in range(26)] + ['0']
    if alphabet_type == 'alnum27':
        return [str(i) for i in range(10)] + [chr(ord('A') + i) for i in range(17)]  # 0..9 + A..Q
    return [str(i) for i in range(1, 10)]

def choose_post_rule() -> Dict[str, object]:
    # 后处理：是否整体反转
    flag = random.choice([True, False])
    return {
        'reverse': flag
    }

def choose_pre_rule() -> Dict[str, object]:
    # 预处理：恺撒位移与点划互换
    # 恺撒位移范围 0..5，包含 0 以保证多样性
    k = random.randint(0, 5)
    swap = random.choice([True, False])
    return {
        'caesar_k': int(k),
        'swap': bool(swap)
    }

def choose_block_rule() -> Dict[str, object]:
    # 分块重排：随机块大小与块内置换
    block_size = random.choice([2, 3, 4])
    perm = list(range(block_size))
    random.shuffle(perm)
    return {
        'block_size': int(block_size),
        'perm': perm[:]  # 0-based 置换
    }

def build_ngram_list(sep: str, L: int) -> List[str]:
    # 构造由 '.', '-', sep 三字符组成的所有长度为 L 的串，共 3^L 种
    tokens = ['.', '-', sep]
    result = ['']
    for _ in range(L):
        new_res = []
        for prefix in result:
            for t in tokens:
                new_res.append(prefix + t)
        result = new_res
    return result

def gen_mapping_bundle(sep: str, chunk_len: int, alphabet_type: str,
                       pre_rule: Dict[str, object],
                       post_rule: Dict[str, object],
                       block_rule: Dict[str, object]) -> Dict[str, object]:
    """
    生成对照包：
    - unit_to_char / char_to_unit：长度为 chunk_len 的单位字符串 ↔ 单字符
    - sep, chunk_len, alphabet_type：基础参数
    - pre_rule：{'caesar_k': int, 'swap': bool}
    - post_rule：{'reverse': bool}
    - block_rule：{'block_size': int, 'perm': List[int]}
    - mapping_desc：人类可读映射表
    """
    units = build_ngram_list(sep, chunk_len)  # 3^chunk_len 个
    targets = alphabet_chars(alphabet_type)
    # 防御性修正
    if len(targets) != len(units):
        if len(targets) > len(units):
            targets = targets[:len(units)]
        else:
            extra = (len(units) - len(targets))
            targets = targets + targets[:extra]
    shuffled = random.sample(targets, k=len(targets))
    unit_to_char = {u: c for u, c in zip(units, shuffled)}
    char_to_unit = {c: u for u, c in unit_to_char.items()}
    lines = [f'{u}→{unit_to_char[u]}' for u in units]
    mapping_desc = ' '.join(lines)
    return {
        'unit_to_char': unit_to_char,
        'char_to_unit': char_to_unit,
        'mapping_desc': mapping_desc,
        'sep': sep,
        'chunk_len': int(chunk_len),
        'alphabet_type': alphabet_type,
        'pre_rule': {
            'caesar_k': int(pre_rule.get('caesar_k', 0)),
            'swap': bool(pre_rule.get('swap', False))
        },
        'post_rule': {
            'reverse': bool(post_rule.get('reverse', False))
        },
        'block_rule': {
            'block_size': int(block_rule.get('block_size', 2)),
            'perm': list(block_rule.get('perm', [1, 0]))
        }
    }

def get_mapping_desc(bundle: Dict[str, object]) -> str:
    return str(bundle.get('mapping_desc', ''))

def _alphabet_desc(alphabet_type: str) -> str:
    if alphabet_type == 'digits1_9':
        return '密文字母表为数字一到九共九个字符'
    if alphabet_type == 'letters_A_I':
        return '密文字母表为大写字母A到I共九个字符'
    if alphabet_type == 'alpha27':
        return '密文字母表为大写字母A到Z与数字0共二十七个字符'
    return '密文字母表为数字零到九与大写字母A到Q共二十七个字符'

def _format_perm_1based(perm: List[int]) -> str:
    # 将置换用 1 基下标写出，如 [2,1,3] 表示原第1位去第2位，原第2位去第1位，原第3位去第3位
    return '[' + ','.join(str(i + 1) for i in perm) + ']'

def get_rule_desc(bundle: Dict[str, object]) -> str:
    # 生成面向玩家的规则文字说明（不含英文引号与花括号）
    sep = bundle['sep']
    L = int(bundle['chunk_len'])
    alpha_desc = _alphabet_desc(bundle['alphabet_type'])
    pre = bundle.get('pre_rule', {})
    post = bundle.get('post_rule', {})
    blk = bundle.get('block_rule', {})
    k = int(pre.get('caesar_k', 0))
    swap = bool(pre.get('swap', False))
    rev = bool(post.get('reverse', False))
    bsize = int(blk.get('block_size', 2))
    perm = list(blk.get('perm', [1, 0]))
    parts = [
        f'步骤一 预处理 将明文按恺撒位移右移 {k} 位 字母仅在大写英文字母范围循环',
        f'步骤二 将预处理后的明文转为摩斯码并用分隔符连接 分隔符为 {sep}',
        f'步骤三 若启用点划互换则将摩斯串中的点与划互换 本题' + ('已启用' if swap else '未启用'),
        f'步骤四 将得到的整串摩斯码按 {L} 个字符为一组 对照映射表逐组替换 {alpha_desc}',
        f'步骤五 分块重排 将替换后的单位序列每 {bsize} 个单位作为一块 在每一块内按置换顺序 { _format_perm_1based(perm) } 重排',
        '步骤六 若启用反转则在上述操作后将密文整体反转 本题' + ('已启用' if rev else '未启用')
    ]
    return ' '.join(parts)

def validate_plaintext(s: str) -> None:
    if not s or not s.isalpha() or not s.isupper():
        raise ValueError('Plaintext must be uppercase letters without spaces or punctuation')

def caesar_shift(s: str, k: int) -> str:
    # k 可为负值，按 26 循环
    k = int(k) % 26
    res = []
    for ch in s:
        if 'A' <= ch <= 'Z':
            t = ord('A') + (ord(ch) - ord('A') + k) % 26
            res.append(chr(t))
        else:
            # 理论不会发生
            res.append(ch)
    return ''.join(res)

def swap_dot_dash(morse: str) -> str:
    # 将 '.' 与 '-' 互换，其余字符保持
    trans = morse.maketrans({'.': '-', '-': '.', })
    return morse.translate(trans)

def text_to_morse(s: str, sep: str) -> str:
    morse = get_morse_table()
    return sep.join(morse[ch] for ch in s)

def _apply_block_perm(chars: List[str], block_size: int, perm: List[int]) -> List[str]:
    n = len(chars)
    if block_size <= 1:
        return chars[:]
    if n % block_size != 0:
        raise ValueError('block_size does not divide unit count')
    res = []
    for i in range(0, n, block_size):
        block = chars[i:i+block_size]
        if len(perm) != block_size:
            raise ValueError('perm size mismatch with block_size')
        new_block = [None] * block_size
        # perm[j] = 目标位置（1-based 描述中已转换为 0-based 存储）
        for j in range(block_size):
            dst = perm[j]
            if not (0 <= dst < block_size):
                raise ValueError('perm index out of range')
            new_block[dst] = block[j]
        if any(x is None for x in new_block):
            raise ValueError('invalid perm mapping')
        res.extend(new_block)
    return res

def _apply_block_perm_inverse(chars: List[str], block_size: int, perm: List[int]) -> List[str]:
    n = len(chars)
    if block_size <= 1:
        return chars[:]
    if n % block_size != 0:
        raise ValueError('block_size does not divide unit count')
    # 求逆置换 p_inv 使 p_inv[perm[j]] = j
    p_inv = [0] * block_size
    for j, dst in enumerate(perm):
        p_inv[dst] = j
    res = []
    for i in range(0, n, block_size):
        block = chars[i:i+block_size]
        orig_block = [None] * block_size
        for dst in range(block_size):
            src = p_inv[dst]
            orig_block[src] = block[dst]
        if any(x is None for x in orig_block):
            raise ValueError('invalid inverse perm mapping')
        res.extend(orig_block)
    return res

def encrypt_general(plaintext: str, bundle: Dict[str, object]) -> str:
    validate_plaintext(plaintext)
    sep = bundle['sep']
    L = int(bundle['chunk_len'])
    unit_to_char = bundle['unit_to_char']
    pre = bundle.get('pre_rule', {})
    post = bundle.get('post_rule', {})
    blk = bundle.get('block_rule', {})
    k = int(pre.get('caesar_k', 0))
    swap = bool(pre.get('swap', False))
    reverse_flag = bool(post.get('reverse', False))
    block_size = int(blk.get('block_size', 2))
    perm = list(blk.get('perm', [1, 0]))

    # 预处理：恺撒位移
    s1 = caesar_shift(plaintext, k)
    # 摩斯编码与分隔
    morse_str = text_to_morse(s1, sep)
    # 点划互换
    if swap:
        morse_str = swap_dot_dash(morse_str)
    # 分组映射
    n = len(morse_str)
    if n % L != 0:
        # 生成阶段会保证整除，这里防御性检查
        raise ValueError('Morse length is not divisible by chunk length')
    units = []
    for i in range(0, n, L):
        unit = morse_str[i:i+L]
        c = unit_to_char.get(unit)
        if c is None:
            raise ValueError(f'Unmapped unit encountered: {unit}')
        units.append(c)
    # 分块重排
    units = _apply_block_perm(units, block_size, perm)
    cipher = ''.join(units)
    # 整体反转
    if reverse_flag:
        cipher = cipher[::-1]
    return cipher

def decrypt_general(ciphertext: str, bundle: Dict[str, object]) -> str:
    char_to_unit = bundle['char_to_unit']
    sep = bundle['sep']
    pre = bundle.get('pre_rule', {})
    post = bundle.get('post_rule', {})
    blk = bundle.get('block_rule', {})
    k = int(pre.get('caesar_k', 0))
    swap = bool(pre.get('swap', False))
    reverse_flag = bool(post.get('reverse', False))
    block_size = int(blk.get('block_size', 2))
    perm = list(blk.get('perm', [1, 0]))

    # 反向整体反转
    s = ciphertext[::-1] if reverse_flag else ciphertext
    # 分块逆置换
    chars = list(s)
    chars = _apply_block_perm_inverse(chars, block_size, perm)
    # 反向映射得到单位串
    units = []
    for ch in chars:
        u = char_to_unit.get(ch)
        if u is None:
            raise ValueError(f'Unmapped cipher character encountered: {ch}')
        units.append(u)
    morse_str = ''.join(units)
    # 点划逆互换
    if swap:
        morse_str = swap_dot_dash(morse_str)
    # 摩斯拆分回移位后的明文
    morse_table = get_morse_table()
    rev_morse = {v: k for k, v in morse_table.items()}
    # 注意：分隔符不会出现在点划互换之外
    tokens = morse_str.split(sep)
    shifted_chars = []
    for token in tokens:
        if token == '':
            continue
        letter = rev_morse.get(token)
        if letter is None:
            raise ValueError(f'Unmapped morse token: {token}')
        shifted_chars.append(letter)
    shifted = ''.join(shifted_chars)
    # 恺撒逆移位
    plaintext = caesar_shift(shifted, -k)
    return plaintext

def str_len(s: str) -> int:
    return len(s)

def gen_plaintext(sep: str, chunk_len: int,
                  block_rule: Dict[str, object],
                  pre_rule: Dict[str, object]) -> str:
    """
    生成仅包含大写字母的明文，使摩斯串总长度在预处理与分隔后对 chunk_len 与 block_size 同时整除：
    即 len(morse(pre_shift(s))) % (chunk_len * block_size) == 0
    """
    morse = get_morse_table()
    k = int(pre_rule.get('caesar_k', 0))
    block_size = int(block_rule.get('block_size', 2))

    def ok(s: str) -> bool:
        s1 = caesar_shift(s, k)
        ms = sep.join(morse[ch] for ch in s1)
        return (len(ms) % (chunk_len * block_size) == 0)

    # 快速随机搜索
    for _ in range(3000):
        n = random.randint(6, 12)
        s = ''.join(random.choice(string.ascii_uppercase) for _ in range(n))
        if ok(s):
            return s

    # 调整策略：从一个基串出发，尝试追加若干字母使总长度满足整除
    s = 'MORSE'
    for _ in range(4000):
        s1 = caesar_shift(s, k)
        ms = sep.join(morse[ch] for ch in s1)
        rem = len(ms) % (chunk_len * block_size)
        if rem == 0:
            return s
        # 单字母修正：追加 ch → 实际增加为一个分隔符 + 该字母位移后的摩斯长度
        inc_list = []
        for ch in string.ascii_uppercase:
            ch_shift = caesar_shift(ch, k)
            inc = (1 + len(morse[ch_shift])) % (chunk_len * block_size)
            inc_list.append((ch, inc))
        need = (-rem) % (chunk_len * block_size)
        candidates = [ch for ch, inc in inc_list if inc == need]
        if candidates:
            s += random.choice(candidates)
            continue
        # 双字母修正
        found_pair = False
        for _ in range(300):
            ch1, inc1 = random.choice(inc_list)
            ch2, inc2 = random.choice(inc_list)
            if (inc1 + inc2) % (chunk_len * block_size) == need:
                s += ch1 + ch2
                found_pair = True
                break
        if found_pair:
            continue
        # 随机追加重试
        s += random.choice(string.ascii_uppercase)

    # 兜底返回当前 s（极少触发）
    return s

def gen_plaintext_b(sep: str, chunk_len: int,
                    block_rule: Dict[str, object],
                    pre_rule: Dict[str, object],
                    avoid: str) -> str:
    """
    生成第二段明文，满足同样的整除条件，且与 avoid 不同
    """
    for _ in range(5000):
        s = gen_plaintext(sep, chunk_len, block_rule, pre_rule)
        if s != avoid:
            return s
    # 兜底：在 avoid 基础上微调一个字母，直至不同且可用
    base = avoid
    letters = string.ascii_uppercase
    for _ in range(2000):
        pos = random.randrange(len(base))
        ch = random.choice(letters)
        cand = base[:pos] + ch + base[pos+1:]
        if cand != avoid:
            return cand
    return avoid + 'A'

def verify_setup(plaintext: str, ciphertext: str, bundle: Dict[str, object]) -> bool:
    """
    高效一致性与唯一性校验：
    - unit_to_char 与 char_to_unit 互为双射
    - 置换合法（为 0..block_size-1 的排列）
    - 分块与分组长度整除性满足
    - 加解密互逆且匹配提供的明密文
    """
    try:
        # 双射检查
        unit_to_char = bundle['unit_to_char']
        char_to_unit = bundle['char_to_unit']
        if len(unit_to_char) != len(char_to_unit):
            return False
        for u, c in unit_to_char.items():
            if char_to_unit.get(c) != u:
                return False
        if len(set(unit_to_char.keys())) != len(unit_to_char):
            return False
        if len(set(unit_to_char.values())) != len(unit_to_char):
            return False

        # 置换合法
        blk = bundle.get('block_rule', {})
        block_size = int(blk.get('block_size', 2))
        perm = list(blk.get('perm', [1, 0]))
        if sorted(perm) != list(range(block_size)):
            return False

        # 分组与分块整除性
        sep = bundle['sep']
        L = int(bundle['chunk_len'])
        pre = bundle.get('pre_rule', {})
        k = int(pre.get('caesar_k', 0))
        s1 = caesar_shift(plaintext, k)
        morse = get_morse_table()
        ms = sep.join(morse[ch] for ch in s1)
        if len(ms) % L != 0:
            return False
        unit_count = len(ms) // L
        if unit_count % block_size != 0:
            return False

        # 互逆性与一致性
        c1 = encrypt_general(plaintext, bundle)
        if c1 != ciphertext:
            return False
        p1 = decrypt_general(ciphertext, bundle)
        if p1 != plaintext:
            return False
        if encrypt_general(p1, bundle) != ciphertext:
            return False

        return True
    except Exception:
        return False

# 输出合法性校验（用于 YAML 的 ans_assertion）
def is_valid_plaintext(s: str) -> bool:
    return isinstance(s, str) and len(s) > 0 and s.isalpha() and s.isupper()

def is_valid_cipher(s: str, bundle: Dict[str, object]) -> bool:
    if not isinstance(s, str) or len(s) == 0:
        return False
    allowed = set(bundle['unit_to_char'].values())
    return all(ch in allowed for ch in s)

# 解析器入口函数：function_1 与 function_2
def function_1(plaintext: str, mapping_bundle: Dict[str, object]) -> str:
    return encrypt_general(plaintext, mapping_bundle)

def function_2(ciphertext: str, mapping_bundle: Dict[str, object]) -> str:
    return decrypt_general(ciphertext, mapping_bundle)