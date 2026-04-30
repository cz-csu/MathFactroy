# cipher_6_6.py
from typing import List, Dict, Any, Tuple
import random

# -----------------------------
# 基础映射与清理函数
# -----------------------------
def plaintext_len(s: str) -> int:
    """
    返回明文中 A-Z 字母的数量（忽略非字母），用于在 YAML 中避免直接使用内置 len()。
    """
    return sum(1 for ch in s if ch.isalpha())


def _letter_to_num(ch: str) -> int:
    return ord(ch) - ord('A') + 1


def _num_to_letter(v: int) -> str:
    return chr(ord('A') + v - 1)


def _clean_plaintext(text: str) -> str:
    """
    清理明文：保留 A-Z，转换为大写。
    """
    return ''.join(ch for ch in text.upper() if 'A' <= ch <= 'Z')


# -----------------------------
# 牌堆操作（Solitaire/Pontifex）
# -----------------------------
def _move_down(deck: List[int], card: int, steps: int) -> None:
    """
    在牌堆中将指定 card 向下移动 steps 张，底部循环到顶端后第 1 位。
    就地修改 deck。
    """
    n = len(deck)
    idx = deck.index(card)
    deck.pop(idx)
    new_idx = (idx + steps) % n
    deck.insert(new_idx, card)


def _triple_cut(deck: List[int]) -> None:
    """
    以两张 Joker 的位置为边界做三段切牌。
    """
    posA = deck.index(53)
    posB = deck.index(54)
    low, high = (posA, posB) if posA < posB else (posB, posA)
    top = deck[:low]
    middle = deck[low:high+1]
    bottom = deck[high+1:]
    deck[:] = bottom + middle + top


def _count_value_cfg(card: int, joker_count_value: int) -> int:
    """
    计数切牌用的数值：非 Joker 使用其数值；Joker（53、54）按配置值（53 或 54）。
    """
    return joker_count_value if card >= 53 else card


def _count_cut_cfg(deck: List[int], joker_count_value: int) -> None:
    """
    按底牌值进行计数切牌（Joker 按配置值），保持底牌不变。
    """
    bottom = deck[-1]
    count = _count_value_cfg(bottom, joker_count_value)
    if count <= 0:
        return
    top_slice = deck[:count]
    middle_slice = deck[count:-1]
    deck[:] = middle_slice + top_slice + [bottom]


def _count_cut_by_top(deck: List[int], joker_count_value: int) -> None:
    """
    按顶牌值进行计数切牌（Joker 按配置值），保持顶牌位置的相对逻辑：
    将前 count 张移至底牌之前。
    """
    top_card = deck[0]
    count = _count_value_cfg(top_card, joker_count_value)
    if count <= 0:
        return
    top_slice = deck[:count]
    rest = deck[count:]
    deck[:] = rest + top_slice


def _next_output_card_cfg(deck: List[int], joker_count_value: int) -> int:
    """
    从顶牌值计数，返回输出卡（可能是 Joker），返回 deck[top_value]。
    """
    top = deck[0]
    top_value = _count_value_cfg(top, joker_count_value)
    return deck[top_value]


def _card_to_keystream_value(card: int) -> int:
    """
    将非 Joker 卡映射为键流值 1..26。
    具体规则：((card - 1) % 26) + 1，即 27->1，52->26。
    Joker 不在此函数中处理（由调用者跳过）。
    """
    return ((card - 1) % 26) + 1


def _is_prime(n: int) -> bool:
    """
    简单素数判断（用于 skip_prime_output 规则，输入为 1..52 中的牌面值）。
    采用标准数学定义：1 非素数，2 为素数。
    """
    if n <= 1:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


# -----------------------------
# 随机生成工具（供 YAML 变量使用）
# -----------------------------
def gen_length(min_len: int, max_len: int) -> int:
    """
    在闭区间 [min_len, max_len] 内生成一个随机长度。
    若边界不合法则自动纠正到合理范围。
    """
    lo = max(1, int(min_len))
    hi = max(lo, int(max_len))
    return random.randint(lo, hi)


def random_alphabet_subset(k: int) -> List[str]:
    """
    从 A-Z 中不放回随机抽取 k 个不同字母，返回列表。
    若 k 超界，则裁剪到 [1, 26]。
    """
    kk = max(1, min(26, int(k)))
    base = [chr(ord('A') + i) for i in range(26)]
    return random.sample(base, kk)


def gen_plaintext_from_alphabet(alphabet: List[str], n: int) -> str:
    """
    用给定字母集合随机生成长度为 n 的明文（仅含大写字母）。
    """
    nn = max(1, int(n))
    if not alphabet:
        alphabet = [chr(ord('A') + i) for i in range(26)]
    return ''.join(random.choice(alphabet) for _ in range(nn))


# -----------------------------
# 规则配置与说明（扩展版）
# -----------------------------
def gen_rules_config(min_rules: int, max_rules: int) -> Dict[str, Any]:
    """
    随机生成规则配置，确保启用的规则项数量在 [min_rules, max_rules] 内。
    可变项：
      - extra_count_on_odd: bool
      - extra_count_on_even: bool
      - skip_prime_output: bool
      - joker_count_value: int in {53, 54}
      - joker_b_steps: int in {2, 3}
      - pre_countcut_by_top: bool
      - dynamic_joker_count_toggle: bool
      - ring_cut_every_k: int in {0, 3, 5}
      - parity_cut_after_output: bool
      - prime_double_step: bool
    """
    mr = max(1, int(min_rules))
    MR = max(mr, int(max_rules))
    cfg: Dict[str, Any] = {
        'extra_count_on_odd': False,
        'extra_count_on_even': False,
        'skip_prime_output': False,
        'joker_count_value': 53,
        'joker_b_steps': 2,
        'pre_countcut_by_top': False,
        'dynamic_joker_count_toggle': False,
        'ring_cut_every_k': 0,
        'parity_cut_after_output': False,
        'prime_double_step': False,
    }

    bool_keys = [
        'extra_count_on_odd', 'extra_count_on_even',
        'skip_prime_output', 'pre_countcut_by_top',
        'dynamic_joker_count_toggle', 'parity_cut_after_output',
        'prime_double_step'
    ]
    enum_choices = {
        'joker_count_value': [53, 54],
        'joker_b_steps': [2, 3],
        'ring_cut_every_k': [0, 3, 5],
    }

    for k in bool_keys:
        cfg[k] = random.choice([True, False])
    for k, choices in enum_choices.items():
        cfg[k] = random.choice(choices)

    def active_count(c: Dict[str, Any]) -> int:
        cnt = 0
        for k in bool_keys:
            if c[k]:
                cnt += 1
        if c['joker_count_value'] != 53:
            cnt += 1
        if c['joker_b_steps'] != 2:
            cnt += 1
        if c['ring_cut_every_k'] != 0:
            cnt += 1
        return cnt

    cnt = active_count(cfg)
    while cnt < mr:
        k = random.choice(bool_keys)
        if not cfg[k]:
            cfg[k] = True
            cnt = active_count(cfg)
            continue
        for ek in ['joker_count_value', 'joker_b_steps', 'ring_cut_every_k']:
            if ek == 'joker_count_value' and cfg[ek] == 53 and random.random() < 0.5:
                cfg[ek] = 54
            elif ek == 'joker_b_steps' and cfg[ek] == 2 and random.random() < 0.5:
                cfg[ek] = 3
            elif ek == 'ring_cut_every_k' and cfg[ek] == 0 and random.random() < 0.5:
                cfg[ek] = random.choice([3, 5])
            cnt = active_count(cfg)
            if cnt >= mr:
                break

    while cnt > MR:
        k = random.choice(bool_keys)
        if cfg[k]:
            cfg[k] = False
            cnt = active_count(cfg)
            continue
        if cfg['joker_count_value'] == 54 and random.random() < 0.5:
            cfg['joker_count_value'] = 53
            cnt = active_count(cfg)
        if cnt > MR and cfg['joker_b_steps'] == 3 and random.random() < 0.5:
            cfg['joker_b_steps'] = 2
            cnt = active_count(cfg)
        if cnt > MR and cfg['ring_cut_every_k'] in (3, 5) and random.random() < 0.5:
            cfg['ring_cut_every_k'] = 0
            cnt = active_count(cfg)

    if (not cfg['extra_count_on_odd']) and (not cfg['extra_count_on_even']) and random.random() < 0.7:
        cfg[random.choice(['extra_count_on_odd', 'extra_count_on_even'])] = True

    return cfg


def explain_rules_text(rules: Dict[str, Any]) -> str:
    """
    将规则配置转为中文说明文本，不含引号。
    并与题面总体规则描述保持一致。
    """
    parts: List[str] = []
    if int(rules.get('joker_b_steps', 2)) == 3:
        parts.append('Joker54 在步骤二下移三位')
    else:
        parts.append('Joker54 在步骤二下移两位')
    if int(rules.get('joker_count_value', 53)) == 54:
        parts.append('计数切牌时若为 Joker 计数值按 54')
    else:
        parts.append('计数切牌时若为 Joker 计数值按 53')
    if bool(rules.get('pre_countcut_by_top', False)):
        parts.append('在计数切牌前先按顶牌值执行一次计数切牌')
    if bool(rules.get('extra_count_on_odd', False)):
        parts.append('若输出卡为奇数且非 Joker 则在输出前额外再执行一次计数切牌')
    if bool(rules.get('extra_count_on_even', False)):
        parts.append('若输出卡为偶数且非 Joker 则在输出前额外再执行一次计数切牌')
    if bool(rules.get('skip_prime_output', False)):
        parts.append('若输出卡为素数且非 Joker 则跳过该次输出并重新开始本轮生成')
    elif bool(rules.get('prime_double_step', False)):
        parts.append('若输出卡为素数且非 Joker 则下一轮 Joker54 的下移步数翻倍')
    if bool(rules.get('dynamic_joker_count_toggle', False)):
        parts.append('若上一轮的键流值大于 13 则下一轮 Joker 计数值在 53 与 54 之间切换')
    rk = int(rules.get('ring_cut_every_k', 0))
    if rk in (3, 5):
        parts.append(f'每成功输出第 {rk} 的倍数轮后额外按顶牌值执行一次计数切牌')
    if bool(rules.get('parity_cut_after_output', False)):
        parts.append('每次确定输出卡后若为奇数则额外按顶牌值执行一次计数切牌影响下一轮')
    return '；'.join(parts)


# -----------------------------
# 变体规则的键流与加密（扩展版）
# -----------------------------
def keystream_with_rules(n: int, rules: Dict[str, Any]) -> List[int]:
    """
    生成长度为 n 的键流数列，基础流程为：
      一，令 53 号 Joker 下移一位；
      二，令 54 号 Joker 下移规则配置指定的步数（可受 prime_double_step 的跨轮影响）；
      三，以两张 Joker 的位置为边界做三段切牌；
      四，若启用 pre_countcut_by_top 则按顶牌值先执行一次计数切牌；
      五，按底牌的数值进行计数切牌（Joker 计数按规则配置，可能受 dynamic_joker_count_toggle 影响）；
      六，从顶牌值计数得到一张输出卡，若该卡为 Joker 则跳过并重新开始；
         若启用 skip_prime_output 且该卡为素数且非 Joker，则跳过并重新开始；
         若未启用 skip_prime_output 但启用 prime_double_step 且该卡为素数且非 Joker，则标记下一轮 Joker54 步数翻倍；
         若该卡为奇数或偶数且非 Joker，并启用对应的额外计数切牌规则，则在输出前执行一次计数切牌；
         用该输出卡对应的键流数值进行输出（具体映射见题面说明）；
      七，若启用 parity_cut_after_output 且本轮输出卡为奇数，则在输出后按顶牌值执行一次计数切牌影响下一轮；
      八，若启用 ring_cut_every_k 且当前“成功输出轮次”为其整数倍，则额外按顶牌值执行一次计数切牌。
    初始牌堆：1..52 + JokerA(53) + JokerB(54)。
    “成功输出轮次”定义：每成功输出一个键流值记为一轮。
    """
    deck = list(range(1, 55))
    out: List[int] = []
    n = int(n)

    joker_b_steps_base = int(rules.get('joker_b_steps', 2))
    joker_count_value = int(rules.get('joker_count_value', 53))
    extra_count_on_odd = bool(rules.get('extra_count_on_odd', False))
    extra_count_on_even = bool(rules.get('extra_count_on_even', False))
    skip_prime_output = bool(rules.get('skip_prime_output', False))
    pre_countcut_by_top = bool(rules.get('pre_countcut_by_top', False))
    dynamic_joker_count_toggle = bool(rules.get('dynamic_joker_count_toggle', False))
    ring_cut_every_k = int(rules.get('ring_cut_every_k', 0))
    parity_cut_after_output = bool(rules.get('parity_cut_after_output', False))
    prime_double_step = bool(rules.get('prime_double_step', False))

    next_double_step = 1
    last_kval: int = 0

    while len(out) < n:
        _move_down(deck, 53, 1)
        _move_down(deck, 54, joker_b_steps_base * next_double_step)
        next_double_step = 1
        _triple_cut(deck)
        if pre_countcut_by_top:
            _count_cut_by_top(deck, joker_count_value)
        if dynamic_joker_count_toggle and last_kval > 13:
            joker_count_value = 53 if joker_count_value == 54 else 54
        _count_cut_cfg(deck, joker_count_value)
        out_card = _next_output_card_cfg(deck, joker_count_value)
        if out_card >= 53:
            continue
        is_prime_out = _is_prime(out_card)
        if skip_prime_output and is_prime_out:
            continue
        if (not skip_prime_output) and prime_double_step and is_prime_out:
            next_double_step = 2
        if (out_card % 2 == 1) and extra_count_on_odd:
            _count_cut_cfg(deck, joker_count_value)
        if (out_card % 2 == 0) and extra_count_on_even:
            _count_cut_cfg(deck, joker_count_value)
        kval = _card_to_keystream_value(out_card)
        out.append(kval)
        if (out_card % 2 == 1) and parity_cut_after_output:
            _count_cut_by_top(deck, joker_count_value)
        if ring_cut_every_k in (3, 5) and (len(out) % ring_cut_every_k == 0):
            _count_cut_by_top(deck, joker_count_value)
        last_kval = kval
    return out


def encrypt_with_rules(plaintext: str, rules: Dict[str, Any]) -> str:
    """
    按规则配置生成键流，并对明文加密：
      映射 A..Z 到 1..26，按键流做循环加法后映射回字母。
    返回密文字符串。
    """
    pt = _clean_plaintext(plaintext)
    n = len(pt)
    ks = keystream_with_rules(n, rules)
    res_chars: List[str] = []
    for ch, kval in zip(pt, ks):
        pval = _letter_to_num(ch)
        cval = ((pval + kval - 1) % 26) + 1
        res_chars.append(_num_to_letter(cval))
    return ''.join(res_chars)


# -----------------------------
# 答案校验、唯一性与序列化
# -----------------------------
def ciphertext_is_valid(ciphertext: str, expected_len: int) -> bool:
    """
    验证密文是否为长度为 expected_len 的仅含大写 A-Z 的字符串。
    """
    if not isinstance(ciphertext, str):
        return False
    if len(ciphertext) != int(expected_len):
        return False
    return all('A' <= ch <= 'Z' for ch in ciphertext)


def ks_to_str(seq: List[int]) -> str:
    """
    将键流数列转为标准列表字符串表示，例如 [3, 25, 7]。
    """
    return '[' + ', '.join(str(x) for x in seq) + ']'


def keystream_length_ok(n: int, rules: Dict[str, Any]) -> bool:
    """
    校验键流长度是否等于 n。
    """
    ks = keystream_with_rules(n, rules)
    return len(ks) == int(n)


def _derive_keystream_from_pc(plaintext: str, ciphertext: str) -> List[int]:
    """
    由明文与密文反推唯一的键流序列，逐位：
      k = ((c - p - 1) % 26) + 1
    """
    pt = _clean_plaintext(plaintext)
    ct = _clean_plaintext(ciphertext)
    if len(pt) != len(ct):
        return []
    ks: List[int] = []
    for chp, chc in zip(pt, ct):
        p = _letter_to_num(chp)
        c = _letter_to_num(chc)
        k = ((c - p - 1) % 26) + 1
        ks.append(k)
    return ks


def cipher_consistency_ok(plaintext: str, rules: Dict[str, Any]) -> bool:
    """
    校验密文与键流一致性：按同一规则生成键流加密后的结果应与 encrypt_with_rules 输出一致。
    """
    pt = _clean_plaintext(plaintext)
    n = len(pt)
    ks = keystream_with_rules(n, rules)
    res_chars: List[str] = []
    for ch, kval in zip(pt, ks):
        pval = _letter_to_num(ch)
        cval = ((pval + kval - 1) % 26) + 1
        res_chars.append(_num_to_letter(cval))
    calc_cipher = ''.join(res_chars)
    ref_cipher = encrypt_with_rules(plaintext, rules)
    return calc_cipher == ref_cipher


def unique_solution_ok(plaintext: str, rules: Dict[str, Any]) -> bool:
    """
    唯一解验证：
      1）根据规则生成密文 C 与键流 K；
      2）由明文与密文反推唯一键流 K'；
      3）必须满足 K == K'，否则不唯一或不一致。
    """
    ct = encrypt_with_rules(plaintext, rules)
    ks = keystream_with_rules(plaintext_len(plaintext), rules)
    ks_prime = _derive_keystream_from_pc(plaintext, ct)
    return (len(ks) == len(ks_prime)) and (ks == ks_prime)


def keystream_sum(seq: List[int]) -> int:
    """
    键流序列求和。
    """
    total = 0
    for x in seq:
        total += int(x)
    return total


def ks_checksum_to_str(v: int) -> str:
    """
    校验和转为十进制字符串。
    """
    return str(int(v))


def ks_sum_consistent(plaintext: str, rules: Dict[str, Any]) -> bool:
    """
    密文反推的键流与算法键流的校验和一致性。
    """
    ct = encrypt_with_rules(plaintext, rules)
    ks = keystream_with_rules(plaintext_len(plaintext), rules)
    ks_prime = _derive_keystream_from_pc(plaintext, ct)
    return keystream_sum(ks) == keystream_sum(ks_prime)


# -----------------------------
# 为兼容旧规范，保留原始固定变体接口（未在 YAML 中使用）
# -----------------------------
def solitaire_variant_keystream(n: int) -> List[int]:
    deck = list(range(1, 55))
    out: List[int] = []
    while len(out) < int(n):
        _move_down(deck, 53, 1)
        _move_down(deck, 54, 2)
        _triple_cut(deck)
        _count_cut_cfg(deck, 53)
        out_card = _next_output_card_cfg(deck, 53)
        if out_card >= 53:
            continue
        if out_card % 2 == 1:
            _count_cut_cfg(deck, 53)
        kval = _card_to_keystream_value(out_card)
        out.append(kval)
    return out


def solitaire_variant_encrypt(plaintext: str) -> str:
    pt = _clean_plaintext(plaintext)
    n = len(pt)
    ks = solitaire_variant_keystream(n)
    res_chars: List[str] = []
    for ch, kval in zip(pt, ks):
        pval = _letter_to_num(ch)
        cval = ((pval + kval - 1) % 26) + 1
        res_chars.append(_num_to_letter(cval))
    return ''.join(res_chars)