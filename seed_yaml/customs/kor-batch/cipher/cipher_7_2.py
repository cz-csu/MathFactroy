# file: cipher_7_6.py
import random
from typing import List, Dict, Any

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ALPHABET_NO_J = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'  # 去除J的25字母环
VOWELS = set('AEIOU')
FIRST_HALF = set('ABCDEFGHIJKLM')  # A-M
SECOND_HALF = set('NOPQRSTUVWXYZ')  # N-Z

# ---------- 基础工具 ----------
def _norm_shift(s: int) -> int:
    try:
        s = int(s)
    except Exception:
        s = 0
    return s % 26

def alpha_index(ch: str) -> int:
    """A->1, B->2, ..., Z->26；非字母返回0"""
    if 'A' <= ch <= 'Z':
        return ord(ch) - ord('A') + 1
    return 0

def is_prime(n: int) -> bool:
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    f = 5
    while f * f <= n:
        if n % f == 0 or n % (f + 2) == 0:
            return False
        f += 6
    return True

def is_upper_alpha_string(text: str) -> bool:
    """检查是否为仅由大写英文字母组成的非空字符串"""
    if not isinstance(text, str) or len(text) == 0:
        return False
    for ch in text:
        if not ('A' <= ch <= 'Z'):
            return False
    return True

# ---------- 编解码 ----------
def encode_cipher(text: str, s: int = 0, keep_J: bool = True) -> str:
    """
    编码：移位右移s。若keep_J为True，采用不含J的25字母环进行位移，J保持不变，其他字母在该25字母表中位移。
    若keep_J为False，采用标准26字母环。
    """
    if text is None:
        return ''
    s = _norm_shift(s)
    out = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            if keep_J:
                if ch == 'J':
                    out.append('J')
                else:
                    idx = ALPHABET_NO_J.find(ch)
                    if idx == -1:
                        idx26 = ord(ch) - ord('A')
                        enc_idx26 = (idx26 + s) % 26
                        out.append(chr(enc_idx26 + ord('A')))
                    else:
                        enc_idx = (idx + (s % 25)) % 25
                        out.append(ALPHABET_NO_J[enc_idx])
            else:
                idx = ord(ch) - ord('A')
                enc_idx = (idx + s) % 26
                out.append(chr(enc_idx + ord('A')))
        else:
            out.append(ch)
    return ''.join(out)

def decode_cipher(text: str, s: int = 0, keep_J: bool = True) -> str:
    """
    解码：移位左移s。若keep_J为True，采用不含J的25字母环进行位移，J保持不变；否则标准26字母环。
    """
    if text is None:
        return ''
    s = _norm_shift(s)
    out = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            if keep_J:
                if ch == 'J':
                    out.append('J')
                else:
                    idx = ALPHABET_NO_J.find(ch)
                    if idx == -1:
                        idx26 = ord(ch) - ord('A')
                        dec_idx26 = (idx26 - s) % 26
                        out.append(chr(dec_idx26 + ord('A')))
                    else:
                        dec_idx = (idx - (s % 25)) % 25
                        out.append(ALPHABET_NO_J[dec_idx])
            else:
                idx = ord(ch) - ord('A')
                dec_idx = (idx - s) % 26
                out.append(chr(dec_idx + ord('A')))
        else:
            out.append(ch)
    return ''.join(out)

def random_uppercase_string(n: int) -> str:
    """
    生成长度为n的随机大写字符串
    """
    if n is None or n <= 0:
        return ''
    return ''.join(random.choice(ALPHABET) for _ in range(n))

# ---------- 统计函数 ----------
def count_vowels(text: str) -> int:
    if not text:
        return 0
    return sum(1 for ch in text if ch in VOWELS)

def count_consonants(text: str) -> int:
    if not text:
        return 0
    return sum(1 for ch in text if ('A' <= ch <= 'Z') and ch not in VOWELS)

def count_bigram(text: str, bi: str) -> int:
    if not text or len(text) < 2 or not bi or len(bi) != 2:
        return 0
    bi = bi.upper()
    cnt = 0
    for i in range(len(text) - 1):
        if text[i:i+2] == bi:
            cnt += 1
    return cnt

def count_double_letters(text: str) -> int:
    if not text or len(text) < 2:
        return 0
    cnt = 0
    for i in range(len(text) - 1):
        a, b = text[i], text[i+1]
        if ('A' <= a <= 'Z') and a == b:
            cnt += 1
    return cnt

def count_distinct_letters(text: str) -> int:
    return len(set(ch for ch in text if 'A' <= ch <= 'Z'))

def count_first_half(text: str) -> int:
    if not text:
        return 0
    return sum(1 for ch in text if ch in FIRST_HALF)

def count_second_half(text: str) -> int:
    if not text:
        return 0
    return sum(1 for ch in text if ch in SECOND_HALF)

def count_pos_sum_mod(text: str) -> int:
    """所有字母的字母序号和对26取模，返回0..25"""
    if not text:
        return 0
    s = sum(alpha_index(ch) for ch in text if 'A' <= ch <= 'Z')
    return s % 26

def count_prime_vowel(text: str) -> int:
    """质数位置上是元音的个数，位置从1起"""
    if not text:
        return 0
    cnt = 0
    for i, ch in enumerate(text, start=1):
        if is_prime(i) and ch in VOWELS:
            cnt += 1
    return cnt

def count_alt_parity_pairs(text: str) -> int:
    """相邻两字母的字母序号奇偶性交替次数"""
    if not text or len(text) < 2:
        return 0
    cnt = 0
    for i in range(len(text) - 1):
        a, b = text[i], text[i+1]
        if not ('A' <= a <= 'Z' and 'A' <= b <= 'Z'):
            continue
        pa = alpha_index(a) % 2
        pb = alpha_index(b) % 2
        if pa != pb:
            cnt += 1
    return cnt

# ---------- 转子型隐式修正 ----------
def rotor_seed_value(ciphertext: str) -> int:
    """
    Rseed = (count_bigram('JK') + 2*double_letters + count_second_half) % 26
    返回0..25
    """
    return (count_bigram(ciphertext, 'JK') + 2 * count_double_letters(ciphertext) + count_second_half(ciphertext)) % 26

def rotor_hint_value(letter_index: int) -> int:
    """
    Rhint 计算：
      若L为质数，加2
      若L为偶数，再加1
      再加上L按3取模的余数
    """
    L = int(letter_index)
    val = 0
    if is_prime(L):
        val += 2
    if L % 2 == 0:
        val += 1
    val += (L % 3)
    return val

# ---------- 规则系统 ----------
# 每条规则为字典：
# {
#   'type': 'add' 或 'sub',   # 对s执行加或减
#   'coef': 正整数系数 (1或2),
#   'key':  指标键，例如 'vowels','consonants','bigram:AZ','double','distinct',
#           'first_half','second_half','pos_sum_mod','prime_vowel','alt_parity_pairs',
#           'rotor_seed','rotor_hint'
#   'text': 人类可读规则描述（不含花括号）完全对应本条规则
# }

def _measure_lookup(ciphertext: str, key: str, letter_index: int = None) -> int:
    if key == 'vowels':
        return count_vowels(ciphertext)
    if key == 'consonants':
        return count_consonants(ciphertext)
    if key == 'double':
        return count_double_letters(ciphertext)
    if key == 'distinct':
        return count_distinct_letters(ciphertext)
    if key == 'first_half':
        return count_first_half(ciphertext)
    if key == 'second_half':
        return count_second_half(ciphertext)
    if key == 'pos_sum_mod':
        return count_pos_sum_mod(ciphertext)
    if key == 'prime_vowel':
        return count_prime_vowel(ciphertext)
    if key == 'alt_parity_pairs':
        return count_alt_parity_pairs(ciphertext)
    if key == 'rotor_seed':
        return rotor_seed_value(ciphertext)
    if key == 'rotor_hint':
        # 依赖提示字母L
        return rotor_hint_value(int(letter_index) if letter_index is not None else 0)
    if key.startswith('bigram:'):
        bi = key.split(':', 1)[1]
        return count_bigram(ciphertext, bi)
    return 0

def _sum_adjustment(ciphertext: str, rules_spec: List[Dict[str, Any]], letter_index: int = None) -> int:
    adj = 0
    for r in rules_spec:
        val = _measure_lookup(ciphertext, r['key'], letter_index=letter_index)
        if r['type'] == 'add':
            adj += r['coef'] * val
        else:
            adj -= r['coef'] * val
    return adj

def apply_rules_from_hint(letter_index: int, ciphertext: str, rules_spec: List[Dict[str, Any]]) -> int:
    """
    前向应用规则：由L与密文得到s
      s = ((L + sum_adjustment(L)) - 1) % 26 + 1
    sum_adjustment 允许依赖L
    """
    sum_adj = _sum_adjustment(ciphertext, rules_spec, letter_index=letter_index)
    s = ((int(letter_index) + int(sum_adj) - 1) % 26) + 1
    return s

def compute_letter_index_from_rules(shift_s: int, ciphertext: str, rules_spec: List[Dict[str, Any]]) -> int:
    """
    由于规则中包含依赖L的项，反求L采用枚举：
      找到唯一使 apply_rules_from_hint(L) == shift_s 的L
    若存在多个，返回第一项（后续由唯一性断言筛掉）
    """
    shift_s = int(shift_s)
    candidates = []
    for L in range(1, 27):
        if apply_rules_from_hint(L, ciphertext, rules_spec) == shift_s:
            candidates.append(L)
    return candidates[0] if candidates else 1

def count_valid_L_for_s(ciphertext: str, rules_spec: List[Dict[str, Any]], target_s: int) -> int:
    """
    统计满足 apply_rules_from_hint(L) == target_s 的L的个数，用于唯一性验证
    """
    target = int(target_s)
    cnt = 0
    for L in range(1, 27):
        if apply_rules_from_hint(L, ciphertext, rules_spec) == target:
            cnt += 1
    return cnt

def _gen_base_and_bigram_rules(ciphertext: str) -> List[Dict[str, Any]]:
    """
    生成随机基础规则与一个bigram规则（不含转子规则）
    """
    base_rules = [
        ('vowels',           '统计密文中元音字母A E I O U的数量 将其记为值'),
        ('consonants',       '统计密文中辅音字母的数量 将其记为值'),
        ('double',           '统计密文中相同相邻字母对的数量 将其记为值'),
        ('distinct',         '统计密文中不同字母的种类数 将其记为值'),
        ('first_half',       '统计密文中属于A到M这一区间的字母数量 将其记为值'),
        ('second_half',      '统计密文中属于N到Z这一区间的字母数量 将其记为值'),
        ('pos_sum_mod',      '计算所有字母的字母序号和对26取模的结果 将其记为值'),
        ('prime_vowel',      '统计质数位置上为元音的个数 将其记为值'),
        ('alt_parity_pairs', '统计相邻两字母的奇偶性交替的次数 将其记为值'),
    ]
    bigrams = ['AZ', 'ZA', 'AA', 'ZZ', 'JK', 'QK', 'XY']
    choose_bi = random.choice(bigrams)
    bi_rule = (f'bigram:{choose_bi}', f'统计密文中连续序列{choose_bi}的出现次数 将其记为值')

    pool = base_rules + [bi_rule]
    random.shuffle(pool)
    k = random.randint(3, 5)
    picked = pool[:k]

    rules: List[Dict[str, Any]] = []
    for key, desc in picked:
        op = random.choice(['add', 'sub'])
        coef = random.choice([1, 1, 2])  # 偏向系数1，偶尔出现2
        if coef == 1:
            action_text = '将其加入s' if op == 'add' else '将其从s中扣除'
        else:
            action_text = f'先乘以{coef}再' + ('加入s' if op == 'add' else '从s中扣除')
        rules.append({
            'type': op,
            'coef': int(coef),
            'key': key,
            'text': f'{desc} 然后{action_text}'
        })
    return rules

def _attach_rotor_rules(rules: List[Dict[str, Any]], op1: str, coef1: int, op2: str, coef2: int) -> List[Dict[str, Any]]:
    """
    将给定的转子规则组合附加到规则列表（不改变原列表）
    """
    out = list(rules)
    # 转子种子
    if coef1 == 1:
        action_text1 = '将其加入s' if op1 == 'add' else '将其从s中扣除'
    else:
        action_text1 = f'先乘以{coef1}再' + ('加入s' if op1 == 'add' else '从s中扣除')
    out.append({
        'type': op1,
        'coef': int(coef1),
        'key': 'rotor_seed',
        'text': '计算转子种子值 定义为 序列JK的出现次数 加上两倍相同相邻字母对的数量 再加上属于N到Z的字母数量 然后对26取模 记为Rseed 随后' + action_text1
    })
    # 转子校正
    if coef2 == 1:
        action_text2 = '将其加入s' if op2 == 'add' else '将其从s中扣除'
    else:
        action_text2 = f'先乘以{coef2}再' + ('加入s' if op2 == 'add' else '从s中扣除')
    out.append({
        'type': op2,
        'coef': int(coef2),
        'key': 'rotor_hint',
        'text': '计算转子校正值 与提示字母有关 记提示字母的字母序号为L 若L为质数加2 若L为偶数再加1 再加上L按3取模的余数 记为Rhint 随后' + action_text2
    })
    return out

def generate_rule_spec(ciphertext: str, keep_J: bool, target_s: int) -> List[Dict[str, Any]]:
    """
    随机生成规则列表，并确保对于给定的 target_s 存在唯一的提示字母L使得
    apply_rules_from_hint(L, ciphertext, rules_spec) == target_s。

    策略：
      1) 随机生成3~5条基础/统计规则（不含转子规则）。
      2) 穷举转子规则的type与coef的少量组合，尝试附加后检测唯一性。
      3) 若全部组合不满足唯一性，则重新采样基础规则并重复尝试，限次。
    """
    max_outer_attempts = 80
    for _ in range(max_outer_attempts):
        base_rules = _gen_base_and_bigram_rules(ciphertext)
        # 穷举转子规则组合（优先简单组合，扩大成功概率）
        rotor_types = ['add', 'sub']
        rotor_coefs = [1, 2]
        combos = []
        # 随机打乱组合顺序
        for t1 in rotor_types:
            for c1 in rotor_coefs:
                for t2 in rotor_types:
                    for c2 in rotor_coefs:
                        combos.append((t1, c1, t2, c2))
        random.shuffle(combos)

        for (op1, coef1, op2, coef2) in combos:
            candidate = _attach_rotor_rules(base_rules, op1, coef1, op2, coef2)
            cnt = count_valid_L_for_s(ciphertext, candidate, target_s)
            if cnt == 1:
                return candidate

    # 若仍未找到唯一性组合，退回到一个降级方案：固定转子规则为 add, coef=1
    # 在极端情况下至少尽量减少多解概率
    base_rules = _gen_base_and_bigram_rules(ciphertext)
    candidate = _attach_rotor_rules(base_rules, 'add', 1, 'add', 1)
    return candidate

def render_rules_text(rules_spec: List[Dict[str, Any]], letter_hint: str, keep_J: bool) -> str:
    """
    将规则渲染为人类可读的多行文本，不包含花括号。
    固定包含：
      术语定义
      明确统计对象
      规则一：初始s等于提示字母序号
      若干条动态规则与转子规则
      取模规则
      加解密约定（环类型）
      加解密方向（加密右移s 解密左移s）
    """
    lines = []
    # 术语定义
    lines.append('术语定义')
    lines.append('零 统计说明 所有统计均基于密文')
    lines.append('一 字母序号 A等于1 Z等于26')
    lines.append('二 位置编号 从1开始 按密文顺序递增')
    lines.append('三 质数位置 指位置编号是质数的那些位置 例如2 3 5 7 11等')
    lines.append('四 相邻对 指密文中相邻的两个字母构成的一对')
    lines.append('五 余数 指按3取模得到的结果 它的取值为0到2')
    lines.append('六 连续序列XY 指密文中相邻的两个字母恰好是X和Y')
    lines.append('')
    # 规则
    lines.append(f'规则一 初始s等于提示字母的字母序号 本次提示为 {letter_hint}')
    for i, r in enumerate(rules_spec, start=2):
        lines.append(f'规则{i} {r["text"]}')
    lines.append(f'规则{len(rules_spec) + 2} 将结果按26取模 若为0则视为26')
    if keep_J:
        lines.append(f'规则{len(rules_spec) + 3} 加解密约定 字母J具备直通特性 在加解密时采用不含J的25字母环进行位移 J保持不变')
    else:
        lines.append(f'规则{len(rules_spec) + 3} 加解密约定 所有字母均按完整26字母环进行位移')
    lines.append(f'规则{len(rules_spec) + 4} 加解密方向 加密时将每个字母向右移动s位 解密时将每个字母向左移动s位')
    return '\n'.join(lines)

# ===== 与旧版兼容的保留函数（当前未在YAML直接使用）=====
def count_pair_az(text: str) -> int:
    return count_bigram(text, 'AZ')

def compute_letter_index_from_params(shift_s: int, vowels_count: int, pair_count: int) -> int:
    # 旧版专用：L = ((shift_s + vowels_count - pair_count - 1) % 26) + 1
    return ((int(shift_s) + int(vowels_count) - int(pair_count) - 1) % 26) + 1