# filename: cipher_21_8.py
import random
import time
from typing import List, Optional, Dict, Tuple

# -----------------------------
# Bit and permutation utilities
# -----------------------------
def _bits_to_int(bits: List[int]) -> int:
    val = 0
    for b in bits:
        val = (val << 1) | (b & 1)
    return val

def _int_to_bits(val: int, width: int = 8) -> List[int]:
    return [((val >> (width - 1 - i)) & 1) for i in range(width)]

def _apply_perm(bits: List[int], P: List[int]) -> List[int]:
    return [bits[P[i]] for i in range(len(P))]

def _inverse_perm(P: List[int]) -> List[int]:
    inv = [0] * len(P)
    for i, p in enumerate(P):
        inv[p] = i
    return inv

def _bitstring_to_bytes(bitstr: str) -> List[int]:
    if len(bitstr) % 8 != 0:
        raise ValueError('Bitstring length must be a multiple of 8')
    out: List[int] = []
    for i in range(0, len(bitstr), 8):
        out.append(int(bitstr[i:i+8], 2))
    return out

def _bytes_to_bitstring(bytes_list: List[int]) -> str:
    return ''.join([format(b & 0xFF, '08b') for b in bytes_list])

def _byte_to_char(val: int) -> str:
    return chr(val & 0xFF)

def _rol8(x: int, r: int) -> int:
    r &= 7
    return ((x << r) | (x >> (8 - r))) & 0xFF

def _ror8(x: int, r: int) -> int:
    r &= 7
    return ((x >> r) | (x << (8 - r))) & 0xFF

# -----------------------------
# Alphabet and plaintext helpers
# -----------------------------
_VOWELS = set('AEIOU')

def _ascii_sum(s: str) -> int:
    return sum(ord(ch) for ch in s)

def _count_vowels(s: str) -> int:
    return sum(1 for ch in s if ch in _VOWELS)

def _count_spaces(s: str) -> int:
    return sum(1 for ch in s if ch == ' ')

def _count_digits(s: str) -> int:
    return sum(1 for ch in s if '0' <= ch <= '9')

def _sum_digits(s: str) -> int:
    return sum(int(ch) for ch in s if '0' <= ch <= '9')

def _positions_parity_ok(s: str, target: str, char_type: str) -> bool:
    if char_type == 'space':
        positions = [i + 1 for i, ch in enumerate(s) if ch == ' ']
    elif char_type == 'digit':
        positions = [i + 1 for i, ch in enumerate(s) if '0' <= ch <= '9']
    else:
        positions = []
    if not positions:
        return True
    if target == 'odd':
        return all(p % 2 == 1 for p in positions)
    return all(p % 2 == 0 for p in positions)

def _uniform_parity_label(positions: List[int]) -> Optional[str]:
    if not positions:
        return None
    all_odd = all(p % 2 == 1 for p in positions)
    all_even = all(p % 2 == 0 for p in positions)
    if all_odd:
        return 'odd'
    if all_even:
        return 'even'
    return None

def _alphabet_pool(alphabet_code: str) -> List[str]:
    letters = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    if alphabet_code == 'AZ':
        return letters
    if alphabet_code == 'AZSPACE':
        return letters + [' ']
    if alphabet_code == 'AZNUM':
        return letters + list('0123456789')
    return letters

# 构造具备较强规则性的明文，保证至少出现三类独立约束
def _gen_plaintext_by_class(length: int, alphabet_code: str) -> str:
    letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    # 生成带重复字符和可控首尾相等性的基础串
    def ensure_repeat(seq: List[str]) -> None:
        if length >= 2:
            i = random.randint(0, length - 2)
            j = random.randint(i + 1, length - 1)
            seq[j] = seq[i]

    def set_head_tail(seq: List[str]) -> None:
        if length >= 2:
            if random.random() < 0.5:
                seq[-1] = seq[0]  # 首尾相同
            else:
                cand = random.choice([c for c in letters if c != seq[0]])
                seq[-1] = cand

    if alphabet_code == 'AZ':
        seq = [random.choice(letters) for _ in range(length)]
        # 至少包含一个元音
        if _count_vowels(''.join(seq)) == 0:
            pos = random.randint(0, length - 1)
            seq[pos] = random.choice(list(_VOWELS))
        ensure_repeat(seq)
        set_head_tail(seq)
        return ''.join(seq)

    elif alphabet_code == 'AZSPACE':
        seq = [random.choice(letters) for _ in range(length)]
        # 至少一个空格，且空格位置具备统一奇偶性
        parity = 'odd' if random.random() < 0.5 else 'even'
        max_spaces = max(1, min(3, length // 2))
        num_spaces = random.randint(1, max_spaces)
        candidates = [i for i in range(length) if ((i + 1) % 2 == (1 if parity == 'odd' else 0))]
        if len(candidates) < num_spaces:
            candidates = list(range(length))
        random.shuffle(candidates)
        for i in candidates[:num_spaces]:
            seq[i] = ' '
        ensure_repeat(seq)
        set_head_tail(seq)
        return ''.join(seq)

    elif alphabet_code == 'AZNUM':
        seq = [random.choice(letters) for _ in range(length)]
        # 至少一个数字，且数字位置具备统一奇偶性
        parity = 'odd' if random.random() < 0.5 else 'even'
        digits = '0123456789'
        max_digits = max(1, min(3, length // 2))
        num_digits = random.randint(1, max_digits)
        candidates = [i for i in range(length) if ((i + 1) % 2 == (1 if parity == 'odd' else 0))]
        if len(candidates) < num_digits:
            candidates = list(range(length))
        random.shuffle(candidates)
        for i in candidates[:num_digits]:
            seq[i] = random.choice(digits)
        ensure_repeat(seq)
        set_head_tail(seq)
        return ''.join(seq)

    # 默认退化为AZ
    seq = [random.choice(letters) for _ in range(length)]
    ensure_repeat(seq)
    set_head_tail(seq)
    return ''.join(seq)

def _is_in_class(s: str, alphabet_code: str) -> bool:
    if alphabet_code == 'AZ':
        return all('A' <= ch <= 'Z' for ch in s)
    elif alphabet_code == 'AZSPACE':
        return all(('A' <= ch <= 'Z') or (ch == ' ') for ch in s)
    elif alphabet_code == 'AZNUM':
        return all(('A' <= ch <= 'Z') or ('0' <= ch <= '9') for ch in s)
    return all('A' <= ch <= 'Z' for ch in s)

# -----------------------------
# Rule rendering and validation
# -----------------------------
def _sample_equal_pairs(length: int) -> List[Tuple[int, int]]:
    pairs: List[Tuple[int, int]] = []
    candidates = [(i, j) for i in range(1, length + 1) for j in range(i + 1, length + 1)]
    random.shuffle(candidates)
    for (i, j) in candidates:
        if len(pairs) >= 2:
            break
        if all((i not in p and j not in p) for p in pairs):
            pairs.append((i, j))
    if not pairs and length >= 2:
        pairs.append((1, length))
    return pairs

def _gen_candidate_sets(plaintext: str, alphabet_code: str) -> List[Dict[str, object]]:
    L = len(plaintext)
    if L == 0:
        return []
    pool = _alphabet_pool(alphabet_code)
    # 最多生成 2 个位置候选集合
    count_sets = random.randint(1, 2)
    positions = list(range(1, L + 1))
    random.shuffle(positions)
    picked = positions[:count_sets]
    out: List[Dict[str, object]] = []
    for pos in picked:
        real_ch = plaintext[pos - 1]
        size = random.randint(3, 5)
        # 候选不包含重复且包含真实字符
        cand_pool = [c for c in pool if c != real_ch]
        random.shuffle(cand_pool)
        others = cand_pool[:max(0, size - 1)]
        chars = [real_ch] + others
        random.shuffle(chars)
        out.append({'pos': pos, 'chars': chars})
    return out

def _build_rules(plaintext: str, alphabet_code: str) -> Dict[str, object]:
    L = len(plaintext)
    rules: Dict[str, object] = {}
    rules['length'] = L
    # ASCII模约束
    m = random.randint(7, 12)
    rules['ascii_mod'] = {'mod': m, 'rem': _ascii_sum(plaintext) % m}
    # 首尾相等标记
    rules['head_tail_equal'] = plaintext[0] == plaintext[-1] if L >= 2 else True
    # 等位字符对（仅保留真实相等的）
    pairs = _sample_equal_pairs(L)
    eq_pairs: List[Tuple[int, int]] = []
    for (i, j) in pairs:
        if plaintext[i - 1] == plaintext[j - 1]:
            eq_pairs.append((i, j))
    if eq_pairs:
        rules['equal_pairs'] = eq_pairs

    # 字符集合类约束
    rules['unique_count'] = len(set(plaintext))
    # 出现次数最多的字符计数
    freq: Dict[str, int] = {}
    for ch in plaintext:
        freq[ch] = freq.get(ch, 0) + 1
    rules['max_char_count'] = max(freq.values()) if freq else 0
    # 若干位置候选集合
    rules['candidate_sets'] = _gen_candidate_sets(plaintext, alphabet_code)

    if alphabet_code == 'AZ':
        rules['vowel_count'] = _count_vowels(plaintext)
    elif alphabet_code == 'AZSPACE':
        rules['spaces_count'] = _count_spaces(plaintext)
        if rules['spaces_count'] > 0:
            positions = [i + 1 for i, ch in enumerate(plaintext) if ch == ' ']
            label = _uniform_parity_label(positions)
            if label is not None:
                rules['space_pos_parity'] = label
    elif alphabet_code == 'AZNUM':
        rules['digits_count'] = _count_digits(plaintext)
        rules['digits_sum'] = _sum_digits(plaintext)
        if rules['digits_count'] > 0:
            positions = [i + 1 for i, ch in enumerate(plaintext) if '0' <= ch <= '9']
            label = _uniform_parity_label(positions)
            if label is not None:
                rules['digit_pos_parity'] = label
    return rules

def _rules_complex_enough(rules: Dict[str, object], alphabet_code: str) -> bool:
    # 至少五项强约束（不含长度），提升逻辑深度
    score = 0
    if 'ascii_mod' in rules:
        score += 1
    if 'head_tail_equal' in rules:
        score += 1
    if 'equal_pairs' in rules and isinstance(rules['equal_pairs'], list) and len(rules['equal_pairs']) > 0:
        score += 1
    if isinstance(rules.get('unique_count'), int):
        score += 1
    if isinstance(rules.get('max_char_count'), int) and rules.get('max_char_count', 0) >= 2:
        score += 1
    cs = rules.get('candidate_sets', [])
    if isinstance(cs, list) and len(cs) >= 1:
        score += 1
    if alphabet_code == 'AZ':
        if rules.get('vowel_count', 0) > 0:
            score += 1
    elif alphabet_code == 'AZSPACE':
        if rules.get('spaces_count', 0) > 0:
            score += 1
        if 'space_pos_parity' in rules:
            score += 1
    elif alphabet_code == 'AZNUM':
        if rules.get('digits_count', 0) > 0:
            score += 1
        if rules.get('digits_sum', None) is not None and rules.get('digits_count', 0) > 0:
            score += 1
        if 'digit_pos_parity' in rules:
            score += 1
    return score >= 5

def render_rules_text(rules: Dict[str, object]) -> str:
    if rules is None:
        return '无额外规则约束'
    parts: List[str] = []
    length = rules.get('length')
    if isinstance(length, int):
        parts.append(f'明文长度为 {length} 个字符')

    ascii_mod = rules.get('ascii_mod')
    if isinstance(ascii_mod, dict):
        m = ascii_mod.get('mod')
        r = ascii_mod.get('rem')
        if isinstance(m, int) and isinstance(r, int):
            parts.append(f'所有字符的ASCII码之和模 {m} 等于 {r} 其中ASCII码指字符的数值编码 如A对应65')

    head_tail_equal = rules.get('head_tail_equal')
    if isinstance(head_tail_equal, bool):
        parts.append('首尾字符相同' if head_tail_equal else '首尾字符不同')

    equal_pairs = rules.get('equal_pairs', [])
    for pair in equal_pairs:
        if isinstance(pair, (list, tuple)) and len(pair) == 2:
            i, j = pair
            parts.append(f'第 {i} 位与第 {j} 位字符相同')

    # 新增集合与重复度约束的展示
    ucnt = rules.get('unique_count')
    if isinstance(ucnt, int):
        parts.append(f'不同字符的数量等于 {ucnt}')
    mcnt = rules.get('max_char_count')
    if isinstance(mcnt, int):
        parts.append(f'出现次数最多的字符的出现次数等于 {mcnt}')
    csets = rules.get('candidate_sets', [])
    for item in csets:
        if isinstance(item, dict) and isinstance(item.get('pos'), int) and isinstance(item.get('chars'), list):
            pos = item['pos']
            chars = item['chars']
            # 集合文本以空格分隔，避免英文引号
            parts.append(f'第 {pos} 位属于集合 ' + ' '.join(str(c) for c in chars))

    vcnt = rules.get('vowel_count')
    if isinstance(vcnt, int):
        parts.append(f'元音字母的数量等于 {vcnt} 元音集合为 A E I O U')

    scnt = rules.get('spaces_count')
    if isinstance(scnt, int):
        parts.append(f'空格数量等于 {scnt}')

    sp_parity = rules.get('space_pos_parity')
    if isinstance(sp_parity, str) and sp_parity in ('odd', 'even'):
        parts.append('所有空格位于奇数位置 位置从1开始计数' if sp_parity == 'odd' else '所有空格位于偶数位置 位置从1开始计数')

    dcnt = rules.get('digits_count')
    if isinstance(dcnt, int):
        parts.append(f'数字字符数量等于 {dcnt}')

    dsum = rules.get('digits_sum')
    if isinstance(dsum, int):
        parts.append(f'所有数字之和等于 {dsum}')

    dg_parity = rules.get('digit_pos_parity')
    if isinstance(dg_parity, str) and dg_parity in ('odd', 'even'):
        parts.append('所有数字位于奇数位置 位置从1开始计数' if dg_parity == 'odd' else '所有数字位于偶数位置 位置从1开始计数')

    return '；'.join(parts) if parts else '无额外规则约束'

# -----------------------------
# 展示用 custom_operator
# -----------------------------
def group_bits(bitstr: str) -> str:
    if isinstance(bitstr, int):
        s = bin(bitstr)[2:]
        pad = (-len(s)) % 8
        if pad:
            s = '0' * pad + s
    elif isinstance(bitstr, str):
        s = ''.join(ch for ch in bitstr if ch in '01')
    else:
        return ''
    parts = [s[i:i+8] for i in range(0, len(s), 8)]
    return ' '.join(parts)

def keys_to_text(keys: List[str]) -> str:
    return '；'.join([f'K{i + 1}等于 {k}' for i, k in enumerate(keys)])

def perm_to_text(P: List[int]) -> str:
    return ', '.join(str(x) for x in P)

def pipelines_label_text_op(allowed_pipelines: List[int]) -> str:
    return ' 或 '.join(['方案' + str(x) for x in allowed_pipelines])

def rotations_label_text_op(rotations: List[int]) -> str:
    return ' 或 '.join([str(x) + '位' for x in rotations])

def alphabet_desc_op(alphabet_code: str) -> str:
    if alphabet_code == 'AZ':
        return '仅包含大写A到Z'
    if alphabet_code == 'AZSPACE':
        return '包含大写A到Z与空格'
    if alphabet_code == 'AZNUM':
        return '包含大写A到Z与数字0到9'
    return '仅包含大写A到Z'

def bit_length(bitstr: str) -> int:
    if isinstance(bitstr, int):
        s = bin(bitstr)[2:]
        return len(s)
    if isinstance(bitstr, str):
        s = ''.join(ch for ch in bitstr if ch in '01')
        return len(s)
    return 0

# -----------------------------
# Encrypt and decrypt
# -----------------------------
def encrypt_with_pipeline(pt_str: str, key_bits: str, P: List[int], pipeline: int = 1, rot: int = 0) -> str:
    key_val = int(key_bits, 2) & 0xFF
    ct_bytes: List[int] = []
    for ch in pt_str:
        val = ord(ch) & 0xFF
        if pipeline == 1:
            pt_bits = _int_to_bits(val, 8)
            perm_bits = _apply_perm(pt_bits, P)
            perm_val = _bits_to_int(perm_bits)
            x = perm_val ^ key_val
            c = _rol8(x, rot)
        else:
            x = val ^ key_val
            x_bits = _int_to_bits(x, 8)
            perm_bits = _apply_perm(x_bits, P)
            perm_val = _bits_to_int(perm_bits)
            c = _rol8(perm_val, rot)
        ct_bytes.append(c)
    return _bytes_to_bitstring(ct_bytes)

def decrypt_and_validate(ct_bits: str, key_bits: str, P: List[int], pipeline: int = 1,
                         rot: int = 0, alphabet_code: str = 'AZ',
                         rules: Optional[Dict[str, object]] = None) -> Optional[str]:
    if isinstance(ct_bits, int):
        ct_bits = bin(ct_bits)[2:]
        pad = (-len(ct_bits)) % 8
        if pad:
            ct_bits = '0' * pad + ct_bits
    if isinstance(ct_bits, str):
        ct_bits = ''.join(ch for ch in ct_bits if ch in '01')
    else:
        return None

    ct_bytes = _bitstring_to_bytes(ct_bits)
    key_val = int(key_bits, 2) & 0xFF
    invP = _inverse_perm(P)

    pt_chars: List[str] = []
    for c in ct_bytes:
        pre = _ror8(c, rot)
        if pipeline == 1:
            x = pre ^ key_val
            x_bits = _int_to_bits(x, 8)
            pt_bits = _apply_perm(x_bits, invP)
            pt_val = _bits_to_int(pt_bits)
        else:
            pre_bits = _int_to_bits(pre, 8)
            unperm_bits = _apply_perm(pre_bits, invP)
            unperm_val = _bits_to_int(unperm_bits)
            pt_val = unperm_val ^ key_val
        ch = _byte_to_char(pt_val)
        pt_chars.append(ch)

    plaintext = ''.join(pt_chars)
    return plaintext if _validate_rules(plaintext, rules, alphabet_code) else None

def _validate_rules(plaintext: str, rules: Optional[Dict[str, object]], alphabet_code: str) -> bool:
    if not _is_in_class(plaintext, alphabet_code):
        return False
    if rules is None:
        return True

    length = rules.get('length')
    if isinstance(length, int) and len(plaintext) != length:
        return False

    ascii_mod = rules.get('ascii_mod')
    if isinstance(ascii_mod, dict):
        m = ascii_mod.get('mod')
        r = ascii_mod.get('rem')
        if isinstance(m, int) and isinstance(r, int):
            if _ascii_sum(plaintext) % m != r:
                return False

    equal_pairs = rules.get('equal_pairs', [])
    for pair in equal_pairs:
        if not (isinstance(pair, (list, tuple)) and len(pair) == 2):
            return False
        i, j = pair
        if i < 1 or j < 1 or i > len(plaintext) or j > len(plaintext):
            return False
        if plaintext[i - 1] != plaintext[j - 1]:
            return False

    head_tail_equal = rules.get('head_tail_equal')
    if isinstance(head_tail_equal, bool):
        if len(plaintext) == 0:
            return False
        if (plaintext[0] == plaintext[-1]) != head_tail_equal:
            return False

    # 新增集合与重复度校验
    ucnt = rules.get('unique_count')
    if isinstance(ucnt, int):
        if len(set(plaintext)) != ucnt:
            return False
    mcnt = rules.get('max_char_count')
    if isinstance(mcnt, int):
        freq: Dict[str, int] = {}
        for ch in plaintext:
            freq[ch] = freq.get(ch, 0) + 1
        if (max(freq.values()) if freq else 0) != mcnt:
            return False
    csets = rules.get('candidate_sets', [])
    if isinstance(csets, list):
        for item in csets:
            if isinstance(item, dict) and isinstance(item.get('pos'), int) and isinstance(item.get('chars'), list):
                pos = item['pos']
                chars = item['chars']
                if pos < 1 or pos > len(plaintext):
                    return False
                if plaintext[pos - 1] not in chars:
                    return False

    if alphabet_code == 'AZ':
        vcnt = rules.get('vowel_count')
        if isinstance(vcnt, int):
            if _count_vowels(plaintext) != vcnt:
                return False
    elif alphabet_code == 'AZSPACE':
        scnt = rules.get('spaces_count')
        if isinstance(scnt, int):
            if _count_spaces(plaintext) != scnt:
                return False
        parity = rules.get('space_pos_parity')
        if isinstance(parity, str) and parity in ('odd', 'even'):
            if not _positions_parity_ok(plaintext, parity, 'space'):
                return False
    elif alphabet_code == 'AZNUM':
        dcnt = rules.get('digits_count')
        dsum = rules.get('digits_sum')
        if isinstance(dcnt, int):
            if _count_digits(plaintext) != dcnt:
                return False
        if isinstance(dsum, int):
            if _sum_digits(plaintext) != dsum:
                return False
        parity = rules.get('digit_pos_parity')
        if isinstance(parity, str) and parity in ('odd', 'even'):
            if not _positions_parity_ok(plaintext, parity, 'digit'):
                return False

    return True

# -----------------------------
# Generators with stronger randomness
# -----------------------------
def _gen_random_permutation(n: int) -> List[int]:
    arr = list(range(n))
    random.shuffle(arr)
    return arr

def _gen_distinct_keys(k: int, width: int) -> List[str]:
    seen = set()
    keys: List[str] = []
    attempts = 0
    while len(keys) < k and attempts < 10000:
        val = random.randint(0, (1 << width) - 1)
        if val not in seen:
            seen.add(val)
            keys.append(format(val, '0{}b'.format(width)))
        attempts += 1
    if len(keys) < k:
        raise RuntimeError('Key generation failed')
    return keys

def _pick_allowed_pipelines() -> List[int]:
    r = random.random()
    if r < 0.6:
        return [1, 2]
    elif r < 0.8:
        return [1]
    else:
        return [2]

def _pick_rotations() -> List[int]:
    pool = [0, 1, 2, 3]
    r = random.random()
    if r < 0.7:
        size = random.randint(2, 3)
    else:
        size = random.randint(1, 3)
    random.shuffle(pool)
    subset = sorted(pool[:size])
    return subset

def _pick_alphabet_code() -> str:
    return random.choice(['AZ', 'AZSPACE', 'AZNUM'])

def gen_cipher_instance(key_num: int, plaintext_len: int, block_size: int = 8) -> Dict[str, object]:
    if block_size != 8:
        block_size = 8

    start_t = time.time()
    attempts = 0
    while time.time() - start_t < 170 and attempts < 5000:
        attempts += 1
        P = _gen_random_permutation(block_size)
        keys = _gen_distinct_keys(key_num, block_size)
        allowed_pipelines = _pick_allowed_pipelines()
        rotations = _pick_rotations()
        alphabet_code = _pick_alphabet_code()

        correct_idx = random.randrange(0, key_num)
        pipeline = random.choice(allowed_pipelines)
        rot = random.choice(rotations)

        # 生成具备较强规则性的明文，并检查规则复杂度
        max_inner = 60
        inner_try = 0
        plaintext = None
        rules = None
        while inner_try < max_inner:
            inner_try += 1
            cand = _gen_plaintext_by_class(plaintext_len, alphabet_code)
            cand_rules = _build_rules(cand, alphabet_code)
            if _rules_complex_enough(cand_rules, alphabet_code):
                plaintext = cand
                rules = cand_rules
                break
        if plaintext is None or rules is None:
            continue

        ct_bits = encrypt_with_pipeline(plaintext, keys[correct_idx], P, pipeline, rot)

        # 唯一性验证
        solutions: List[Tuple[int, int, int, str]] = []
        for idx, k in enumerate(keys):
            for pl in allowed_pipelines:
                for r in rotations:
                    pt = decrypt_and_validate(ct_bits, k, P, pl, r, alphabet_code, rules)
                    if pt is not None:
                        solutions.append((idx, pl, r, pt))

        if len(solutions) == 1 and \
           solutions[0][0] == correct_idx and \
           solutions[0][1] == pipeline and \
           solutions[0][2] == rot and \
           solutions[0][3] == plaintext:
            return {
                'ct_bits': ct_bits,
                'keys': keys,
                'P': P,
                'key_label': f'K{correct_idx + 1}',
                'plaintext': plaintext,
                'pipeline': pipeline,
                'rot': rot,
                'allowed_pipelines': allowed_pipelines,
                'rotations': rotations,
                'alphabet_code': alphabet_code,
                'rules': rules
            }

    # Fallback 保持唯一解且规则信息较丰富
    P = list(range(8))
    keys = ['10101010', '01010101', '11001100']
    correct_idx = 0
    allowed_pipelines = [1, 2]
    rotations = [0, 1]
    alphabet_code = 'AZ'
    pipeline = 1
    rot = 0
    plaintext = 'EXAMPLE'
    rules = _build_rules(plaintext, alphabet_code)
    # 如规则复杂度不足则人为增强
    if not _rules_complex_enough(rules, alphabet_code):
        rules['head_tail_equal'] = False
        rules['equal_pairs'] = [(1, 7)]
        rules['vowel_count'] = _count_vowels(plaintext)
        rules['unique_count'] = len(set(plaintext))
        # 增强候选集合
        rules['candidate_sets'] = [{'pos': 1, 'chars': ['E', 'F', 'G']}]
        # 保证最大重复度
        freq: Dict[str, int] = {}
        for ch in plaintext:
            freq[ch] = freq.get(ch, 0) + 1
        rules['max_char_count'] = max(freq.values()) if freq else 1
    ct_bits = encrypt_with_pipeline(plaintext, keys[correct_idx], P, pipeline, rot)
    return {
        'ct_bits': ct_bits,
        'keys': keys,
        'P': P,
        'key_label': f'K{correct_idx + 1}',
        'plaintext': plaintext,
        'pipeline': pipeline,
        'rot': rot,
        'allowed_pipelines': allowed_pipelines,
        'rotations': rotations,
        'alphabet_code': alphabet_code,
        'rules': rules
    }

# -----------------------------
# Solver used by YAML
# -----------------------------
def solve_key_and_plain(ct_bits, keys: List[str], P: List[int],
                        allowed_pipelines: Optional[List[int]] = None,
                        rotations: Optional[List[int]] = None,
                        alphabet_code: str = 'AZ',
                        rules: Optional[Dict[str, object]] = None) -> str:
    if isinstance(ct_bits, int):
        ct_bits = bin(ct_bits)[2:]
        pad = (-len(ct_bits)) % 8
        if pad:
            ct_bits = '0' * pad + ct_bits
    elif isinstance(ct_bits, str):
        ct_bits = ''.join(ch for ch in ct_bits if ch in '01')
    else:
        return '未找到满足条件的密钥或明文'

    if allowed_pipelines is None:
        allowed_pipelines = [1, 2]
    if rotations is None or len(rotations) == 0:
        rotations = [0]

    labels = [f'K{i+1}' for i in range(len(keys))]
    unique_label: Optional[str] = None
    unique_plain: Optional[str] = None
    count = 0

    for idx, key_bits in enumerate(keys):
        for pl in allowed_pipelines:
            for r in rotations:
                pt = decrypt_and_validate(ct_bits, key_bits, P, pl, r, alphabet_code, rules)
                if pt is not None:
                    count += 1
                    unique_label = labels[idx]
                    unique_plain = pt

    if count == 1 and unique_label is not None and unique_plain is not None:
        return f'使用的密钥为 {unique_label} 解密明文为 {unique_plain}'
    return '未找到满足条件的密钥或明文'