# filename: cipher_6_0.py
from typing import List, Dict, Optional
import random

# -----------------------------
# 常量与基础工具
# -----------------------------
LETTERS_DEFAULT: List[str] = [chr(ord('A') + i) for i in range(26)]

def _move_down(deck: List[int], value: int, steps: int) -> None:
    """将指定牌下移 steps 次；每次若在底部则放到第二位。"""
    for _ in range(steps):
        i = deck.index(value)
        if i == len(deck) - 1:
            card = deck.pop(i)
            deck.insert(1, card)
        else:
            deck[i], deck[i + 1] = deck[i + 1], deck[i]

def _triple_cut(deck: List[int], j1: int, j2: int) -> None:
    """围绕两张王牌进行三重切。"""
    iA = deck.index(j1)
    iB = deck.index(j2)
    a, b = (iA, iB) if iA < iB else (iB, iA)
    deck[:] = deck[b + 1:] + deck[a:b + 1] + deck[:a]

def _count_cut(deck: List[int], bottom_joker_as: int) -> None:
    """计数切：底牌的值决定从顶部分出多少张放到倒数第二张之前；王牌按 bottom_joker_as 处理。"""
    bottom = deck[-1]
    count = bottom if bottom < 53 else bottom_joker_as
    if count <= 0:
        return
    deck[:] = deck[count:-1] + deck[:count] + [deck[-1]]

def _value_to_stream(v: int, map_mode: str) -> int:
    """将输出牌的数值映射为 0..25 的密钥流值。"""
    if map_mode == 'cut26':
        vv = v if v <= 26 else v - 26
        return (vv - 1) % 26
    return v % 26

def _keystream_value(deck: List[int], rules: Dict) -> int:
    """根据可变规则生成一个密钥流值；若输出为王牌则丢弃并重做。返回 0..25。"""
    j1 = rules.get('joker_a', 53)
    j2 = rules.get('joker_b', 54)
    ma = rules.get('move_a', 1)
    mb = rules.get('move_b', 2)
    bottom_as = rules.get('bottom_joker_as', 53)
    out_as = rules.get('out_joker_as', 53)
    map_mode = rules.get('map_mode', 'mod26')

    while True:
        _move_down(deck, j1, ma)
        _move_down(deck, j2, mb)
        _triple_cut(deck, j1, j2)
        _count_cut(deck, bottom_as)
        top = deck[0]
        count = top if top < 53 else out_as
        target = deck[count]
        if target in (j1, j2):
            continue
        y = _value_to_stream(target, map_mode)
        return y

def _letter_to_pos(ch: str, letters: List[str]) -> int:
    return letters.index(ch)

def _pos_to_letter(pos: int, letters: List[str]) -> str:
    return letters[pos % 26]

# -----------------------------
# 基础单阶段加解密（兼容）
# -----------------------------
def cipher_encrypt_with_rules(plaintext: str, cards: List[int], letters: Optional[List[str]] = None, rules: Optional[Dict] = None) -> str:
    if letters is None:
        letters = LETTERS_DEFAULT
    if rules is None:
        rules = default_rules()
    deck = list(cards)
    res: List[str] = []
    for ch in plaintext:
        x = _letter_to_pos(ch, letters)
        y = _keystream_value(deck, rules)
        z = (x + y) % 26
        res.append(_pos_to_letter(z, letters))
    return ''.join(res)

def cipher_decrypt_with_rules(ciphertext: str, cards: List[int], letters: Optional[List[str]] = None, rules: Optional[Dict] = None) -> str:
    if letters is None:
        letters = LETTERS_DEFAULT
    if rules is None:
        rules = default_rules()
    deck = list(cards)
    res: List[str] = []
    for ch in ciphertext:
        z = _letter_to_pos(ch, letters)
        y = _keystream_value(deck, rules)
        x = (z - y) % 26
        res.append(_pos_to_letter(x, letters))
    return ''.join(res)

# -----------------------------
# 第二阶段：分组置换
# -----------------------------
def _apply_block_permutation(text: str, perm: List[int], tail_mode: str = 'leave') -> str:
    """对完整分组应用置换：out[j] = in[perm[j]]；末尾不足一组按 tail_mode 处理，leave 表示不重排。"""
    k = len(perm)
    n = len(text)
    out: List[str] = []
    for i in range(0, n, k):
        block = list(text[i:i + k])
        if len(block) == k:
            nb = [''] * k
            for j in range(k):
                nb[j] = block[perm[j]]
            out.extend(nb)
        else:
            if tail_mode == 'leave':
                out.extend(block)
            else:
                # 保底策略：保持不动，保证可逆性
                out.extend(block)
    return ''.join(out)

def _undo_block_permutation(text: str, perm: List[int], tail_mode: str = 'leave') -> str:
    """逆置换：in 是置换后的块，将其还原为原块；末尾不足一组按 tail_mode 处理。"""
    k = len(perm)
    n = len(text)
    out: List[str] = []
    for i in range(0, n, k):
        block = list(text[i:i + k])
        if len(block) == k:
            nb = [''] * k
            for j in range(k):
                nb[perm[j]] = block[j]
            out.extend(nb)
        else:
            if tail_mode == 'leave':
                out.extend(block)
            else:
                out.extend(block)
    return ''.join(out)

# -----------------------------
# 扩展完整加解密（两阶段）
# -----------------------------
def cipher_encrypt_full(plaintext: str, cards: List[int], letters: Optional[List[str]] = None, rules: Optional[Dict] = None) -> str:
    """阶段一：位置依赖的加/减密钥流；阶段二：固定长度分组置换；末尾不足一组不置换。"""
    if letters is None:
        letters = LETTERS_DEFAULT
    if rules is None:
        rules = gen_rules()

    deck = list(cards)
    m = rules.get('invert_mod_m', 3)
    off = rules.get('invert_offset', 0)
    inv_set = set(rules.get('invert_set', []))

    # 阶段一：按位执行加/减
    stage1: List[str] = []
    for i, ch in enumerate(plaintext):
        x = _letter_to_pos(ch, letters)
        y = _keystream_value(deck, rules)
        cond = ((i + off) % m) in inv_set
        z = (x - y) % 26 if cond else (x + y) % 26
        stage1.append(_pos_to_letter(z, letters))
    s1 = ''.join(stage1)

    # 阶段二：分组置换
    perm = rules.get('perm', [0,1,2])
    tail_mode = rules.get('tail_mode', 'leave')
    return _apply_block_permutation(s1, perm, tail_mode)

def cipher_decrypt_full(ciphertext: str, cards: List[int], letters: Optional[List[str]] = None, rules: Optional[Dict] = None) -> str:
    """逆向执行：先逆置换，再按位以相反运算还原。"""
    if letters is None:
        letters = LETTERS_DEFAULT
    if rules is None:
        rules = gen_rules()

    # 先逆置换
    perm = rules.get('perm', [0,1,2])
    tail_mode = rules.get('tail_mode', 'leave')
    after_inv_perm = _undo_block_permutation(ciphertext, perm, tail_mode)

    deck = list(cards)
    m = rules.get('invert_mod_m', 3)
    off = rules.get('invert_offset', 0)
    inv_set = set(rules.get('invert_set', []))

    # 逐位解密：若阶段一用减法，这里用加法；反之亦然
    res: List[str] = []
    for i, ch in enumerate(after_inv_perm):
        z = _letter_to_pos(ch, letters)
        y = _keystream_value(deck, rules)
        cond = ((i + off) % m) in inv_set
        x = (z + y) % 26 if cond else (z - y) % 26
        res.append(_pos_to_letter(x, letters))
    return ''.join(res)

# -----------------------------
# 随机生成与规则文本
# -----------------------------
def gen_deck() -> List[int]:
    """生成 1..54 的随机全排列作为牌堆，53 与 54 为王牌。"""
    deck = list(range(1, 55))
    random.shuffle(deck)
    return deck

def gen_alphabet() -> List[str]:
    """生成 26 个大写字母的随机全排列作为字母表。"""
    letters = [chr(ord('A') + i) for i in range(26)]
    random.shuffle(letters)
    return letters

def gen_int(a: int, b: int) -> int:
    """生成区间 [a, b] 内的随机整数。"""
    return random.randint(a, b)

def gen_plaintext(n: int, letters: List[str]) -> str:
    """从给定字母表随机生成长度为 n 的明文，尽量包含两种以上不同字符。"""
    if n <= 0:
        return ''
    while True:
        s = ''.join(random.choice(letters) for _ in range(n))
        if n < 2 or len(set(s)) >= 2:
            return s

def default_rules() -> Dict:
    """给出一个固定默认规则。"""
    return {
        'joker_a': 53,
        'joker_b': 54,
        'move_a': 1,
        'move_b': 2,
        'bottom_joker_as': 53,
        'out_joker_as': 53,
        'map_mode': 'mod26',
        'invert_mod_m': 3,
        'invert_offset': 0,
        'invert_set': [1],
        'perm': [1,0,2],
        'tail_mode': 'leave'
    }

def gen_perm(k: int) -> List[int]:
    """生成长度为 k 的随机置换。"""
    p = list(range(k))
    random.shuffle(p)
    return p

def gen_rules() -> Dict:
    """随机生成扩展规则。"""
    move_a = random.choice([1, 2])
    move_b = random.choice([2, 3])
    bottom_as = random.choice([53, 54])
    out_as = random.choice([53, 54])
    map_mode = random.choice(['mod26', 'cut26'])

    # 位置依赖运算调度
    m = random.randint(3, 6)
    r = random.randint(1, m - 1)
    inv_set = sorted(random.sample(list(range(m)), r))
    offset = random.randint(0, m - 1)

    # 分组置换
    perm_len = random.randint(3, 6)
    perm = gen_perm(perm_len)
    tail_mode = 'leave'  # 不足一组不置换，确保可逆性

    return {
        'joker_a': 53,
        'joker_b': 54,
        'move_a': move_a,
        'move_b': move_b,
        'bottom_joker_as': bottom_as,
        'out_joker_as': out_as,
        'map_mode': map_mode,
        'invert_mod_m': m,
        'invert_offset': offset,
        'invert_set': inv_set,
        'perm': perm,
        'tail_mode': tail_mode
    }

def rules_to_text(rules: Dict) -> str:
    """将规则渲染为可读中文文本，不含英文引号。"""
    j1 = rules.get('joker_a', 53)
    j2 = rules.get('joker_b', 54)
    ma = rules.get('move_a', 1)
    mb = rules.get('move_b', 2)
    bottom_as = rules.get('bottom_joker_as', 53)
    out_as = rules.get('out_joker_as', 53)
    map_mode = rules.get('map_mode', 'mod26')

    m = rules.get('invert_mod_m', 3)
    off = rules.get('invert_offset', 0)
    inv_set = rules.get('invert_set', [1])
    perm = rules.get('perm', [1,0,2])
    tail_mode = rules.get('tail_mode', 'leave')

    map_desc = (
        '密钥流映射使用 mod26 即对输出牌数值取模26 得到0到25'
        if map_mode == 'mod26'
        else '密钥流映射使用 cut26 即若数值在1到26则减一得到0到25 否则先减去26再减一得到0到25'
    )

    inv_set_text = '[' + ' '.join(str(x) for x in inv_set) + ']'
    perm_text = '[' + ' '.join(str(x) for x in perm) + ']'
    tail_desc = '末尾不足一组保持原顺序不置换' if tail_mode == 'leave' else '末尾不足一组按指定方式置换'

    lines = [
        f'一 生成密钥流的步骤',
        f'1 将数值为 {j1} 的王牌下移 {ma} 位 若位于最底则移到第二位',
        f'2 将数值为 {j2} 的王牌连续下移 {mb} 位 若位于最底则移到第二位',
        '3 以两张王牌为分界执行三重切',
        f'4 执行计数切 以底牌的数值为计数 若底牌为王牌则按 {bottom_as} 处理 将顶端的该数量的牌移动到倒数第一张牌之前',
        f'5 取顶牌数值 若为王牌则按 {out_as} 代替 从顶端起向下数该数值张牌取到的下一张作为输出牌 若此牌为任一王牌则丢弃本次输出并从步骤1开始',
        f'6 {map_desc}',
        '二 明文到密文的第一阶段按位运算',
        f'7 设明文字母索引为x 当前密钥流值为y 对位置索引i 从0开始计数',
        f'8 若 (i 加 {off}) 对 {m} 取模的结果属于集合 {inv_set_text} 则用减法 即计算 x 减 y 再对26取模 否则用加法 即计算 x 加 y 再对26取模',
        '三 第二阶段分组置换',
        f'9 将第一阶段得到的字符串按每组长度为 {len(perm)} 分组 对每个完整分组应用置换规则 输出位置 j 取原分组中第 perm[j] 个字符 其中置换密钥 perm 为 {perm_text}',
        f'10 {tail_desc}',
        '四 解密按相反顺序执行 即先逆置换 再按位将加法与减法互换'
    ]
    return '；'.join(lines)

def rules_complexity(rules: Dict) -> int:
    """根据规则的变化给出简单难度估计。"""
    score = 0
    score += rules.get('move_a', 1)
    score += rules.get('move_b', 2)
    score += 1 if rules.get('bottom_joker_as', 53) != 53 else 0
    score += 1 if rules.get('out_joker_as', 53) != 53 else 0
    score += 1 if rules.get('map_mode', 'mod26') == 'cut26' else 0
    # 调度与置换的复杂度
    m = max(3, rules.get('invert_mod_m', 3))
    inv_set = rules.get('invert_set', [])
    score += max(1, len(inv_set))
    score += max(1, len(rules.get('perm', [0,1,2])) - 2)
    return score

# -----------------------------
# 额外的自定义操作符（供 YAML 调用）
# -----------------------------
def list_to_spaced(lst: List[str]) -> str:
    """将字符串列表用空格拼接为可读文本。"""
    return ' '.join(str(x) for x in lst)

def deck_to_spaced(deck: List[int]) -> str:
    """将整数牌堆列表用空格拼接为可读文本。"""
    return ' '.join(str(x) for x in deck)

def rules_perm_len(rules: Dict) -> int:
    """返回置换密钥 perm 的长度。"""
    return len(rules.get('perm', []))

def check_letters_in_alphabet(text: str, letters: List[str]) -> bool:
    """校验 text 的每个字符均来自指定字母表。"""
    if not isinstance(text, str):
        return False
    if len(text) == 0:
        return False
    s = set(letters)
    for ch in text:
        if ch not in s:
            return False
    return True

def check_length(text: str, n: int) -> bool:
    """校验文本长度等于 n。"""
    try:
        return len(text) == int(n)
    except Exception:
        return False

# -----------------------------
# 验证模块
# -----------------------------
def verify_uniqueness(cards: List[int], letters: List[str], rules: Dict, plaintext: str, ciphertext: str) -> bool:
    """快速一致性与唯一性校验：可逆性与长度匹配。"""
    try:
        enc = cipher_encrypt_full(plaintext, cards, letters, rules)
        dec = cipher_decrypt_full(ciphertext, cards, letters, rules)
        ok1 = (cipher_decrypt_full(enc, cards, letters, rules) == plaintext)
        ok2 = (cipher_encrypt_full(dec, cards, letters, rules) == ciphertext)
        return ok1 and ok2 and (len(enc) == len(plaintext)) and (len(dec) == len(ciphertext))
    except Exception:
        return False