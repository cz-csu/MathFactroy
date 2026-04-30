# filename: cipher_8_0.py
import random

STANDARD_ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
PAIR_LABELS = ['AB', 'CD', 'EF', 'GH', 'IJ', 'KL', 'MN', 'OP', 'QR', 'ST', 'UV', 'WX', 'YZ']

def _caesar_shift(k: int) -> str:
    k = k % 26
    return STANDARD_ALPHABET[k:] + STANDARD_ALPHABET[:k]

def _random_permutation_alphabet() -> str:
    letters = list(STANDARD_ALPHABET)
    random.shuffle(letters)
    return ''.join(letters)

def rotate_alphabet(alpha: str, shift: int) -> str:
    """循环右移 shift 位。"""
    s = shift % 26
    if s == 0:
        return alpha
    return alpha[-s:] + alpha[:-s]

def atbash_letter(ch: str) -> str:
    """Atbash 镜像映射 A<->Z, B<->Y ..."""
    i = ord(ch) - ord('A')
    return chr(ord('Z') - i)

def letter_value(ch: str) -> int:
    """A=1, B=2, ..., Z=26"""
    return ord(ch.upper()) - ord('A') + 1

def _gen_alphabet_family(mode: str) -> list:
    """
    生成13张密码字母表:
    - 'caesar': 选取13个不同凯撒移位
    - 'perm':   13个完全随机的置换表
    """
    if mode == 'caesar':
        shifts = random.sample(list(range(1, 26)), 13)  # 避免0移位与标准相同
        return [_caesar_shift(k) for k in shifts]
    else:
        res = []
        for _ in range(13):
            res.append(_random_permutation_alphabet())
        return res

def build_random_rule_system():
    """
    随机构建一套复合规则系统:
    - 13张密码字母表
    - 混合表选择策略 selector: 奇数位用 by_index_mod, 偶数位用 by_key_mod（或两者对调，随机）
    - 动态微移位 micro_shift: pos_plus_key，s = (pos+1 + key_letter_value) % 26
    - 镜像开关 flip: by_key_parity 或 by_pos_mod
    返回字典:
    {
      'alphabets': [str x 13],
      'labels':    [str x 13],
      'policy': {
         'kind': 'composite' 或基础 'by_pair' | 'by_index_mod' | 'by_key_mod',
         # 当 kind='composite' 时：
         'selector': {
            'odd':  {'kind': 'by_index_mod', 'm': m1, 'mapping': list[int]},
            'even': {'kind': 'by_key_mod',   'm': m2, 'mapping': list[int]}
         } 或随机对调
         'micro_shift': {'type': 'pos_plus_key'},
         'flip': {'kind': 'by_key_parity'} 或 {'kind': 'by_pos_mod', 'd': int, 'r': int}
      }
    }
    """
    alpha_mode = random.choice(['caesar', 'perm'])
    alphabets = _gen_alphabet_family(alpha_mode)

    # 50% 概率使用复合策略；否则退化为单一策略（保持与旧版兼容）
    use_composite = True

    if not use_composite:
        policy_kind = random.choice(['by_pair', 'by_index_mod', 'by_key_mod'])
        policy = {'kind': policy_kind, 'm': None, 'mapping': None}
        if policy_kind == 'by_index_mod':
            m = random.choice([2, 3, 4, 5, 6])
            idxs = list(range(13))
            random.shuffle(idxs)
            mapping = [idxs[i % 13] for i in range(m)]
            policy['m'] = m
            policy['mapping'] = mapping
        elif policy_kind == 'by_key_mod':
            m = random.choice([2, 3, 4, 6, 13])
            idxs = list(range(13))
            random.shuffle(idxs)
            mapping = [idxs[i % 13] for i in range(m)]
            policy['m'] = m
            policy['mapping'] = mapping
    else:
        # 复合选择器：奇偶位分别一套
        # 随机决定奇偶位规则分配
        if random.choice([True, False]):
            # 奇数位 by_index_mod, 偶数位 by_key_mod
            m1 = random.choice([2, 3, 4, 5, 6])
            idxs1 = list(range(13))
            random.shuffle(idxs1)
            mapping1 = [idxs1[i % 13] for i in range(m1)]

            m2 = random.choice([2, 3, 4, 6, 13])
            idxs2 = list(range(13))
            random.shuffle(idxs2)
            mapping2 = [idxs2[i % 13] for i in range(m2)]

            selector = {
                'odd':  {'kind': 'by_index_mod', 'm': m1, 'mapping': mapping1},
                'even': {'kind': 'by_key_mod',   'm': m2, 'mapping': mapping2}
            }
        else:
            # 奇数位 by_key_mod, 偶数位 by_index_mod
            m1 = random.choice([2, 3, 4, 6, 13])
            idxs1 = list(range(13))
            random.shuffle(idxs1)
            mapping1 = [idxs1[i % 13] for i in range(m1)]

            m2 = random.choice([2, 3, 4, 5, 6])
            idxs2 = list(range(13))
            random.shuffle(idxs2)
            mapping2 = [idxs2[i % 13] for i in range(m2)]

            selector = {
                'odd':  {'kind': 'by_key_mod',   'm': m1, 'mapping': mapping1},
                'even': {'kind': 'by_index_mod', 'm': m2, 'mapping': mapping2}
            }

        # 微移位配置
        micro_shift = {'type': 'pos_plus_key'}  # 固定此种，描述清晰且强可逆

        # 镜像开关配置
        if random.choice([True, False]):
            flip = {'kind': 'by_key_parity'}
        else:
            d = random.choice([2, 3, 4, 5])
            r = random.randrange(d)
            flip = {'kind': 'by_pos_mod', 'd': d, 'r': r}

        policy = {
            'kind': 'composite',
            'selector': selector,
            'micro_shift': micro_shift,
            'flip': flip
        }

    return {
        'alphabets': alphabets,
        'labels': PAIR_LABELS,
        'policy': policy
    }

def format_pair_map_from_config(cfg: dict) -> str:
    """
    将键位对到字母表的对应关系转为人类可读文本:
    形如:
    AB: NOPQ...
    CD: ...
    """
    lines = []
    labels = cfg['labels']
    alphas = cfg['alphabets']
    for i, lab in enumerate(labels):
        lines.append(f"{lab}: {alphas[i]}")
    return '\n'.join(lines)

def _selector_desc_lines(cfg: dict) -> list:
    """
    返回选表策略与后续处理的人类可读描述行列表。
    """
    policy = cfg['policy']
    lines = []
    if policy['kind'] == 'by_pair':
        lines.append('选表步骤一 位序从1开始计数')
        lines.append('选表步骤二 按密钥当前字母所在键位对选择密码字母表 例如 A 或 B 使用 AB 表 C 或 D 使用 CD 表 依此类推')
    elif policy['kind'] == 'by_index_mod':
        m = policy['m']
        mapping = policy['mapping']
        lines.append('选表步骤一 位序从1开始计数 将位序减1后对 m 取模得到余数 r')
        lines.append(f'本题 m={m}')
        lines.append('选表步骤二 根据下表由余数选择键位对')
        for r, idx in enumerate(mapping):
            lines.append(f'余数 {r} 使用 {cfg["labels"][idx]} 表')
    elif policy['kind'] == 'by_key_mod':
        m = policy['m']
        mapping = policy['mapping']
        lines.append('选表步骤一 位序从1开始计数')
        lines.append('选表步骤二 取密钥当前字母的字母序号A=1到Z=26 对 m 取模得到余数 r')
        lines.append(f'本题 m={m}')
        lines.append('选表步骤三 根据下表由余数选择键位对')
        for r, idx in enumerate(mapping):
            lines.append(f'余数 {r} 使用 {cfg["labels"][idx]} 表')
    elif policy['kind'] == 'composite':
        sel = policy['selector']
        # 奇偶位分别说明
        lines.append('选表步骤一 位序从1开始计数 奇偶位使用不同规则')
        # odd
        if sel['odd']['kind'] == 'by_index_mod':
            m = sel['odd']['m']
            mapping = sel['odd']['mapping']
            lines.append(f'奇数位 使用位序模选择 先将位序减1对 m 取模得到余数 r 其中 m={m}')
            for r, idx in enumerate(mapping):
                lines.append(f'奇数位 余数 {r} 使用 {cfg["labels"][idx]} 表')
        else:
            m = sel['odd']['m']
            mapping = sel['odd']['mapping']
            lines.append(f'奇数位 使用密钥字母模选择 取密钥当前字母序号对 m 取模得到余数 r 其中 m={m}')
            for r, idx in enumerate(mapping):
                lines.append(f'奇数位 余数 {r} 使用 {cfg["labels"][idx]} 表')
        # even
        if sel['even']['kind'] == 'by_index_mod':
            m = sel['even']['m']
            mapping = sel['even']['mapping']
            lines.append(f'偶数位 使用位序模选择 先将位序减1对 m 取模得到余数 r 其中 m={m}')
            for r, idx in enumerate(mapping):
                lines.append(f'偶数位 余数 {r} 使用 {cfg["labels"][idx]} 表')
        else:
            m = sel['even']['m']
            mapping = sel['even']['mapping']
            lines.append(f'偶数位 使用密钥字母模选择 取密钥当前字母序号对 m 取模得到余数 r 其中 m={m}')
            for r, idx in enumerate(mapping):
                lines.append(f'偶数位 余数 {r} 使用 {cfg["labels"][idx]} 表')
        # 微移位说明
        if policy.get('micro_shift', {}).get('type') == 'pos_plus_key':
            lines.append('选表步骤二 动态微移位 将所选密码字母表循环右移 s 位 s=(位序加上密钥当前字母序号)对26取模')
        # 镜像开关
        flip = policy.get('flip', None)
        if flip:
            if flip['kind'] == 'by_key_parity':
                lines.append('选表步骤三 镜像开关 若密钥当前字母序号为奇数 则对字母做一次镜像映射A对Z B对Y 反之不做')
            else:
                d = flip['d']
                r = flip['r']
                lines.append(f'选表步骤三 镜像开关 若位序对 {d} 取模等于 {r} 则对字母做一次镜像映射A对Z B对Y 反之不做')
    return lines

def describe_policy(cfg: dict) -> str:
    """
    生成选表策略的整体描述文本（多行，换行用\\n）。
    """
    return '\n'.join(_selector_desc_lines(cfg))

def _pair_index_from_key_letter(ch: str) -> int:
    L = ch.upper()
    return (ord(L) - ord('A')) // 2

def _alphabet_index_for_position(cfg: dict, key: str, pos: int) -> int:
    """
    给定规则、密钥、位置pos(从0计)，返回应使用的密码字母表索引0..12。
    """
    policy = cfg['policy']
    kind = policy['kind']
    if kind == 'by_pair':
        kch = key[pos % len(key)].upper()
        return _pair_index_from_key_letter(kch)
    elif kind == 'by_index_mod':
        m = policy['m']
        mapping = policy['mapping']
        r = (pos % m)
        return mapping[r]
    elif kind == 'by_key_mod':
        m = policy['m']
        mapping = policy['mapping']
        kch = key[pos % len(key)].upper()
        val = letter_value(kch) % m
        return mapping[val]
    elif kind == 'composite':
        pos1 = pos + 1
        par = 'odd' if (pos1 % 2 == 1) else 'even'
        sel = policy['selector'][par]
        if sel['kind'] == 'by_index_mod':
            m = sel['m']
            mapping = sel['mapping']
            r = (pos % m)
            return mapping[r]
        else:
            m = sel['m']
            mapping = sel['mapping']
            kch = key[pos % len(key)].upper()
            val = letter_value(kch) % m
            return mapping[val]
    else:
        raise ValueError('unknown policy kind')

def _effective_alphabet(cfg: dict, key: str, pos: int, base_alpha: str) -> str:
    """应用动态微移位，得到当前位置的有效字母表。"""
    ms = cfg['policy'].get('micro_shift', None)
    if not ms:
        return base_alpha
    if ms.get('type') == 'pos_plus_key':
        kch = key[pos % len(key)]
        s = (pos + 1 + letter_value(kch)) % 26
        return rotate_alphabet(base_alpha, s)
    return base_alpha

def _flip_active(cfg: dict, key: str, pos: int) -> bool:
    """当前位置是否启用Atbash镜像。"""
    flip = cfg['policy'].get('flip', None)
    if not flip:
        return False
    if flip['kind'] == 'by_key_parity':
        kch = key[pos % len(key)]
        return (letter_value(kch) % 2 == 1)
    elif flip['kind'] == 'by_pos_mod':
        d = flip['d']
        r = flip['r']
        return ((pos + 1) % d == r)
    return False

def encrypt_with_config(plaintext: str, key: str, cfg: dict) -> str:
    """
    按cfg给定的规则对明文加密：选择表 -> 动态微移位 -> 定位 -> 可选镜像。
    """
    if not isinstance(plaintext, str) or not isinstance(key, str):
        raise TypeError('plaintext and key must be strings')
    if len(key) == 0:
        raise ValueError('key must be non-empty')
    pt = plaintext.upper()
    k = key.upper()
    res = []
    for i, ch in enumerate(pt):
        if ch < 'A' or ch > 'Z':
            raise ValueError('plaintext must contain only A-Z letters')
        idx_alpha = _alphabet_index_for_position(cfg, k, i)
        base_alpha = cfg['alphabets'][idx_alpha]
        eff_alpha = _effective_alphabet(cfg, k, i, base_alpha)
        pos = ord(ch) - ord('A')
        mapped = eff_alpha[pos]
        if _flip_active(cfg, k, i):
            mapped = atbash_letter(mapped)
        res.append(mapped)
    return ''.join(res)

def decrypt_with_config(ciphertext: str, key: str, cfg: dict) -> str:
    """
    按cfg给定的规则对密文解密：若启用镜像则先逆镜像 -> 动态微移位 -> 反定位。
    """
    if not isinstance(ciphertext, str) or not isinstance(key, str):
        raise TypeError('ciphertext and key must be strings')
    if len(key) == 0:
        raise ValueError('key must be non-empty')
    ct = ciphertext.upper()
    k = key.upper()
    res = []
    for i, ch in enumerate(ct):
        if ch < 'A' or ch > 'Z':
            raise ValueError('ciphertext must contain only A-Z letters')
        idx_alpha = _alphabet_index_for_position(cfg, k, i)
        base_alpha = cfg['alphabets'][idx_alpha]
        eff_alpha = _effective_alphabet(cfg, k, i, base_alpha)
        # 若加密时做了镜像 这里先还原
        ch2 = atbash_letter(ch) if _flip_active(cfg, k, i) else ch
        pos = eff_alpha.find(ch2)
        if pos == -1:
            raise ValueError('ciphertext letter not found in effective alphabet')
        res.append(STANDARD_ALPHABET[pos])
    return ''.join(res)

def generate_random_upper(n: int) -> str:
    if not isinstance(n, int) or n <= 0:
        raise ValueError('n must be a positive integer')
    return ''.join(random.choice(STANDARD_ALPHABET) for _ in range(n))

def text_length(s: str) -> int:
    if not isinstance(s, str):
        raise TypeError('s must be a string')
    return len(s)

def rand_bool() -> bool:
    return random.choice([True, False])

def verify_instance_unique(cfg: dict, pt1: str, k1: str, ct1: str, pt2: str, k2: str, ct2: str) -> bool:
    """
    实例唯一性与可逆性快速校验：
    1) 校验给定明密钥与密文的一致性
    2) 随机若干轮往返加解密测试，验证双射性
    """
    try:
        # 与已生成答案一致性
        if encrypt_with_config(pt1, k1, cfg) != ct1:
            return False
        if decrypt_with_config(ct2, k2, cfg) != pt2:
            return False
        # 双射性抽查
        for _ in range(5):
            L = random.randint(6, 10)
            p = generate_random_upper(L)
            kk = generate_random_upper(random.randint(3, 8))
            c = encrypt_with_config(p, kk, cfg)
            if decrypt_with_config(c, kk, cfg) != p:
                return False
        return True
    except Exception:
        return False

# 为兼容保留的旧接口（未在本yaml中使用）
def encrypt_with_pairs(plaintext: str, key: str) -> str:
    cfg = {
        'alphabets': [_caesar_shift(k) for k in [13, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]],
        'labels': PAIR_LABELS,
        'policy': {'kind': 'by_pair', 'm': None, 'mapping': None}
    }
    return encrypt_with_config(plaintext, key, cfg)

def decrypt_with_pairs(ciphertext: str, key: str) -> str:
    cfg = {
        'alphabets': [_caesar_shift(k) for k in [13, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]],
        'labels': PAIR_LABELS,
        'policy': {'kind': 'by_pair', 'm': None, 'mapping': None}
    }
    return decrypt_with_config(ciphertext, key, cfg)

def get_pair_alphabets():
    alphas = [_caesar_shift(k) for k in [13, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]]
    return list(zip(PAIR_LABELS, alphas))

def format_pair_map(pairs):
    lines = []
    for label, alpha in pairs:
        lines.append(f"{label}: {alpha}")
    return '\n'.join(lines)