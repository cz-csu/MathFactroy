# cipher_1_3.py
# -*- coding: utf-8 -*-
"""
高阶复合推理生成器（唯一解验证版，题面包含具体明文与密文，序列约束显式暴露）
提供下列自定义算子：
- function_1(text, k): Caesar位移（支持A-Z与a-z），k可正可负，仅作用于字母。
- compose_encrypt_seq(plain, k, rule_seq): 加密流水线=先Caesar(+k)，再按序应用多规则。
- compose_decrypt_seq(cipher, k, rule_seq): 解密流水线=先逆序应用各规则的逆操作，再Caesar(-k)。
- build_unique_instance(...): 随机生成参数与训练样例，并在规则空间中验证唯一解；若不唯一则增样例或重试；限制耗时≤120秒。
- rule_pool_human_desc(rule_pool): 规则池中文说明（严格匹配代码参数范围）。
- format_pairs(samples_plain, samples_cipher): 将训练样例对格式化为‘Pi:plain->cipher’。
- build_ans_example(case_mode): 根据大小写模式输出示例（upper: 'AAA====BBB'; lower: 'aaa====bbb'）。
- build_ans_constraints(case_mode): 输出答案格式约束说明。
"""

import random
import string
import time
from itertools import product
from typing import List, Dict, Any, Tuple


# --------------------------
# Caesar位移
# --------------------------
def function_1(text: str, k: int) -> str:
    if not isinstance(text, str):
        raise TypeError("function_1 expects 'text' to be str.")
    if not isinstance(k, int):
        raise TypeError("function_1 expects 'k' to be int.")
    k = k % 26

    def shift_char(ch: str, s: int) -> str:
        if 'A' <= ch <= 'Z':
            idx = ord(ch) - ord('A')
            return chr(ord('A') + (idx + s) % 26)
        elif 'a' <= ch <= 'z':
            idx = ord(ch) - ord('a')
            return chr(ord('a') + (idx + s) % 26)
        else:
            return ch

    return ''.join(shift_char(c, k) for c in text)


# --------------------------
# 规则应用与逆应用
# --------------------------
def _apply_rule(text: str, rule: Dict[str, Any]) -> str:
    name = rule['name']
    if name == 'reverse':
        return text[::-1]
    elif name == 'swap_halves':
        n = len(text)
        mid = n // 2  # 奇数时中位归后半
        return text[mid:] + text[:mid]
    elif name == 'pair_swap':
        chars = list(text)
        n = len(chars)
        for i in range(0, n - 1, 2):
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
        return ''.join(chars)
    elif name == 'rotate':
        r = int(rule.get('r', 1)) % max(1, len(text))
        if r == 0 or len(text) == 0:
            return text
        return text[-r:] + text[:-r]
    elif name == 'block_reverse':
        g = max(2, int(rule.get('g', 2)))
        out = []
        for i in range(0, len(text), g):
            out.append(text[i:i + g][::-1])
        return ''.join(out)
    else:
        raise ValueError(f"Unknown rule name: {name}")


def _invert_rule(text: str, rule: Dict[str, Any]) -> str:
    name = rule['name']
    if name in {'reverse', 'swap_halves', 'pair_swap', 'block_reverse'}:
        return _apply_rule(text, rule)  # 自反
    elif name == 'rotate':
        r = int(rule.get('r', 1)) % max(1, len(text))
        if r == 0 or len(text) == 0:
            return text
        # 左移r位
        return text[r:] + text[:r]
    else:
        raise ValueError(f"Unknown rule name: {name}")


def compose_encrypt_seq(plain: str, k: int, rule_seq: List[Dict[str, Any]]) -> str:
    mid = function_1(plain, k)
    out = mid
    for rule in rule_seq:
        out = _apply_rule(out, rule)
    return out


def compose_decrypt_seq(cipher: str, k: int, rule_seq: List[Dict[str, Any]]) -> str:
    out = cipher
    for rule in reversed(rule_seq):
        out = _invert_rule(out, rule)
    out = function_1(out, -k)
    return out


# --------------------------
# 枚举候选规则序列（带参数）
# --------------------------
def _param_options(name: str) -> List[Dict[str, Any]]:
    if name == 'reverse':
        return [{'name': 'reverse'}]
    elif name == 'swap_halves':
        return [{'name': 'swap_halves'}]
    elif name == 'pair_swap':
        return [{'name': 'pair_swap'}]
    elif name == 'rotate':
        # r ∈ {1,2,3}
        return [{'name': 'rotate', 'r': r} for r in (1, 2, 3)]
    elif name == 'block_reverse':
        # g ∈ {2,3}
        return [{'name': 'block_reverse', 'g': g} for g in (2, 3)]
    else:
        return []


def _enumerate_rule_sequences(rule_pool: List[str], length: int) -> List[List[Dict[str, Any]]]:
    name_choices = list(product(rule_pool, repeat=length))
    seqs: List[List[Dict[str, Any]]] = []
    for names in name_choices:
        per_pos_options = [tuple(_param_options(n)) for n in names]
        for combo in product(*per_pos_options):
            seqs.append(list(combo))
    return seqs


# --------------------------
# 文本生成与格式化
# --------------------------
def _alphabet(case_mode: str) -> str:
    if case_mode == 'upper':
        return string.ascii_uppercase
    elif case_mode == 'lower':
        return string.ascii_lowercase
    else:
        raise ValueError("case_mode must be 'upper' or 'lower'.")


def _gen_text(length: int, case_mode: str) -> str:
    alphabet = _alphabet(case_mode)
    return ''.join(random.choice(alphabet) for _ in range(length))


def format_pairs(samples_plain: List[str], samples_cipher: List[str]) -> str:
    # 输出 'P1:plain->cipher; P2:plain->cipher; ...'
    return '; '.join([f"P{i}:{samples_plain[i-1]}->{samples_cipher[i-1]}" for i in range(1, len(samples_plain)+1)])


def rule_pool_human_desc(rule_pool: List[str]) -> str:
    """
    规则池中文说明（严格匹配代码参数范围）：
      - reverse: 将字符串整体反转
      - swap_halves: 将后半部分移到前面(奇数长度中位归后半)
      - pair_swap: 将相邻字符两两交换(奇数末尾保留)
      - rotate: 将字符串整体向右循环位移r位(r∈[1,3])
      - block_reverse: 以每组g位对各组内部反转(g∈[2,3])
    """
    parts = []
    for name in rule_pool:
        if name == 'reverse':
            parts.append('reverse: 将字符串整体反转')
        elif name == 'swap_halves':
            parts.append('swap_halves: 将后半部分移到前面(奇数长度中位归后半)')
        elif name == 'pair_swap':
            parts.append('pair_swap: 将相邻字符两两交换(奇数末尾保留)')
        elif name == 'rotate':
            parts.append('rotate: 将字符串整体向右循环位移r位(r∈[1,3])')
        elif name == 'block_reverse':
            parts.append('block_reverse: 以每组g位对各组内部反转(g∈[2,3])')
        else:
            parts.append(f"{name}: 未知规则")
    return '; '.join(parts)


def build_ans_example(case_mode: str) -> str:
    return 'AAA====BBB' if case_mode == 'upper' else 'aaa====bbb'


def build_ans_constraints(case_mode: str) -> str:
    mode_cn = '大写' if case_mode == 'upper' else '小写'
    return f"两个{mode_cn}英文字母串，用四个等号'===='连接，不含空格或其它分隔符，严格大小写匹配"


# --------------------------
# 唯一解验证辅助与约束
# --------------------------
def _derive_k_from_pair(plain: str, shifted: str) -> int:
    """
    shifted 应当等于 Caesar(plain, k)。据首个位置的差值推断k，并全串验证一致性。
    失败返回 -1。
    """
    if len(plain) != len(shifted):
        return -1

    def idx(ch: str) -> int:
        if 'A' <= ch <= 'Z':
            return ord(ch) - ord('A')
        elif 'a' <= ch <= 'z':
            return ord(ch) - ord('a')
        else:
            return -1

    # 找第一个有效差值
    k = None
    for i in range(len(plain)):
        ip = idx(plain[i]); is_ = idx(shifted[i])
        if ip == -1 or is_ == -1:
            return -1
        k = (is_ - ip) % 26
        break
    if k is None:
        return -1
    if function_1(plain, k) != shifted:
        return -1
    return k


def _is_valid_seq(seq: List[Dict[str, Any]]) -> bool:
    """
    规则序列约束：
    - 不出现相邻相同规则；
    - 序列中至少包含一条旋转规则 rotate（非自反，r∈[1,3]）。
    """
    names = [r.get('name', '') for r in seq]
    # 相邻不同
    for i in range(1, len(names)):
        if names[i] == names[i - 1]:
            return False
    # 至少包含一条 rotate
    has_rotate = any(n == 'rotate' for n in names)
    return has_rotate


def _count_fitting_pipelines(samples: List[Tuple[str, str]],
                             rule_pool: List[str], L: int,
                             k_min: int, k_max: int) -> List[Tuple[List[Dict[str, Any]], int]]:
    """
    返回满足所有样例的候选(规则序列, k)列表。
    优化：先用第一条样例逆序去除规则，得到中间串，再快速推导k，随后验证剩余样例。
    仅考虑满足显式约束的规则序列。
    """
    candidates: List[Tuple[List[Dict[str, Any]], int]] = []
    seqs = _enumerate_rule_sequences(rule_pool, L)

    for seq in seqs:
        if not _is_valid_seq(seq):
            continue
        p0, c0 = samples[0]
        # 逆序应用每条规则的逆操作
        mid0 = c0
        for rule in reversed(seq):
            mid0 = _invert_rule(mid0, rule)
        k0 = _derive_k_from_pair(p0, mid0)
        if k0 == -1 or not (k_min <= k0 <= k_max):
            continue

        ok = True
        for p, c in samples[1:]:
            mid = c
            for rule in reversed(seq):
                mid = _invert_rule(mid, rule)
            if function_1(p, k0) != mid:
                ok = False
                break
        if ok:
            candidates.append((seq, k0))

    return candidates


# --------------------------
# 构建唯一解实例（对外暴露）
# --------------------------
def build_unique_instance(case_mode: str,
                          k_min: int, k_max: int,
                          rule_pool: List[str],
                          L_min: int, L_max: int,
                          enc_len_min: int, enc_len_max: int,
                          dec_len_min: int, dec_len_max: int) -> Dict[str, Any]:
    """
    随机构造唯一解实例：
    - 随机选择L、满足约束的规则序列(含参数)、k；
    - 随机生成3个训练样例(长度在enc_len范围内)；
    - 在规则空间中验证唯一解；若不唯一则增样例至最多5个或重试；
    - 构造题干的加密与解密目标并返回所有字段。
    耗时限制：<= 120秒。
    """
    start = time.time()
    time_limit = 120.0

    def random_rule_seq(L: int) -> List[Dict[str, Any]]:
        # 生成满足约束的序列：不相邻相同，且至少包含一条 rotate
        while True:
            seq: List[Dict[str, Any]] = []
            for pos in range(L):
                name = random.choice(rule_pool)
                # 避免相邻相同
                if pos > 0 and name == seq[-1]['name']:
                    choices = [n for n in rule_pool if n != seq[-1]['name']]
                    name = random.choice(choices)
                if name == 'rotate':
                    seq.append({'name': 'rotate', 'r': random.choice((1, 2, 3))})
                elif name == 'block_reverse':
                    seq.append({'name': 'block_reverse', 'g': random.choice((2, 3))})
                else:
                    seq.append({'name': name})
            if _is_valid_seq(seq):
                return seq

    while True:
        if time.time() - start > time_limit:
            raise RuntimeError("Unique instance generation exceeded time limit.")

        L = random.randint(L_min, L_max)
        rule_seq = random_rule_seq(L)
        k = random.randint(k_min, k_max)

        # 生成训练样例（初始3个）
        sample_count = 3
        samples_plain: List[str] = []
        samples_cipher: List[str] = []
        for _ in range(sample_count):
            length = random.randint(enc_len_min, enc_len_max)
            p = _gen_text(length, case_mode)
            c = compose_encrypt_seq(p, k, rule_seq)
            samples_plain.append(p)
            samples_cipher.append(c)
        samples = list(zip(samples_plain, samples_cipher))

        # 唯一性验证
        candidates = _count_fitting_pipelines(samples, rule_pool, L, k_min, k_max)

        # 若不唯一则增加样例至最多5个后再验证
        extra_tries = 0
        while len(candidates) != 1 and sample_count < 5 and extra_tries < 2:
            if time.time() - start > time_limit:
                raise RuntimeError("Unique instance generation exceeded time limit.")
            sample_count += 1
            length = random.randint(enc_len_min, enc_len_max)
            p = _gen_text(length, case_mode)
            c = compose_encrypt_seq(p, k, rule_seq)
            samples_plain.append(p)
            samples_cipher.append(c)
            samples = list(zip(samples_plain, samples_cipher))
            candidates = _count_fitting_pipelines(samples, rule_pool, L, k_min, k_max)
            extra_tries += 1

        if len(candidates) == 1:
            # 构造题干的加密与解密目标
            enc_len = random.randint(enc_len_min, enc_len_max)
            dec_len = random.randint(dec_len_min, dec_len_max)
            plain_enc = _gen_text(enc_len, case_mode)
            cipher_enc = compose_encrypt_seq(plain_enc, k, rule_seq)

            dec_original = _gen_text(dec_len, case_mode)
            cipher_dec = compose_encrypt_seq(dec_original, k, rule_seq)
            recovered_plain = compose_decrypt_seq(cipher_dec, k, rule_seq)

            # 一致性校验
            assert recovered_plain == dec_original

            return {
                'k': k,
                'rule_seq': rule_seq,
                'samples_plain': samples_plain,
                'samples_cipher': samples_cipher,
                'plain_enc': plain_enc,
                'cipher_enc': cipher_enc,
                'dec_original': dec_original,
                'cipher_dec': cipher_dec,
                'recovered_plain': recovered_plain
            }

        # 重试生成新的规则序列或参数
        continue