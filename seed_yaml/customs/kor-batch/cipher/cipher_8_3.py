# filename: cipher_8_7.py
import random
import string
from typing import List, Dict, Any


def vigenere_encrypt(text: str, key: str) -> str:
    """
    标准维吉尼亚加密，仅对A-Z字母移位，非字母原样保留，密钥只在遇到字母时推进。
    """
    return vigenere_encrypt_adv(text, key, advance_on='letters')


def vigenere_encrypt_adv(text: str, key: str, advance_on: str = 'letters') -> str:
    """
    可配置推进方式的维吉尼亚加密：
    - advance_on = 'letters'：仅当当前字符是字母时推进密钥指针
    - advance_on = 'all'：每处理一个字符位置都推进密钥指针（非字母也推进）
    仅A-Z移位，非字母保持不变；输入统一转为大写处理。
    """
    if not isinstance(text, str) or not isinstance(key, str):
        raise TypeError("text and key must be strings")
    if len(key) == 0:
        raise ValueError("key must be non-empty")
    if advance_on not in ('letters', 'all'):
        raise ValueError("advance_on must be 'letters' or 'all'")

    text_u = text.upper()
    key_u = key.upper()
    res_chars: List[str] = []
    klen = len(key_u)
    kpos = 0

    for ch in text_u:
        if 'A' <= ch <= 'Z':
            p = ord(ch) - ord('A')
            k = ord(key_u[kpos % klen]) - ord('A')
            c = (p + k) % 26
            res_chars.append(chr(c + ord('A')))
            kpos += 1
        else:
            res_chars.append(ch)
            if advance_on == 'all':
                kpos += 1

    return ''.join(res_chars)


def double_vigenere_encrypt(plaintext: str, key1: str, key2: str) -> str:
    """
    先用key1做维吉尼亚加密，再用key2对结果继续维吉尼亚加密。
    两层均采用仅在遇到字母时推进密钥的模式。
    """
    first = vigenere_encrypt(plaintext, key1)
    second = vigenere_encrypt(first, key2)
    return second


def caesar_shift(text: str, shift: int) -> str:
    """
    凯撒移位，仅对A-Z字母移位，非字母保持不变。
    """
    if not isinstance(shift, int):
        raise TypeError("shift must be int")
    shift = shift % 26
    res = []
    for ch in text.upper():
        if 'A' <= ch <= 'Z':
            p = ord(ch) - ord('A')
            c = (p + shift) % 26
            res.append(chr(c + ord('A')))
        else:
            res.append(ch)
    return ''.join(res)


def key_caesar_shift(text: str, key: str, advance_on: str = 'letters') -> str:
    """
    基于密钥的凯撒移位：
    - 每个位置的移位量为对应密钥字母的序号 A=0 ... Z=25
    - advance_on 控制密钥指针推进方式
    仅A-Z移位，非字母保持不变；输入统一转为大写。
    """
    if not isinstance(text, str) or not isinstance(key, str):
        raise TypeError("text and key must be strings")
    if len(key) == 0:
        raise ValueError("key must be non-empty")
    if advance_on not in ('letters', 'all'):
        raise ValueError("advance_on must be 'letters' or 'all'")

    text_u = text.upper()
    key_u = key.upper()
    res = []
    klen = len(key_u)
    kpos = 0

    for ch in text_u:
        if 'A' <= ch <= 'Z':
            p = ord(ch) - ord('A')
            shift = ord(key_u[kpos % klen]) - ord('A')
            c = (p + shift) % 26
            res.append(chr(c + ord('A')))
            kpos += 1
        else:
            res.append(ch)
            if advance_on == 'all':
                kpos += 1
    return ''.join(res)


def gen_upper_text_adv(min_len: int, max_len: int, non_letters: List[str], insert_prob_pct: int) -> str:
    """
    生成随机大写文本，长度[min_len, max_len]。
    以insert_prob_pct%的概率在某个位置放入一个非字母字符（若有候选）。
    """
    if not (isinstance(min_len, int) and isinstance(max_len, int) and isinstance(insert_prob_pct, int)):
        raise TypeError("min_len, max_len, insert_prob_pct must be integers")
    if min_len <= 0 or max_len < min_len:
        raise ValueError("invalid length range")
    if insert_prob_pct < 0 or insert_prob_pct > 100:
        raise ValueError("insert_prob_pct must be between 0 and 100 inclusive")
    if non_letters is None:
        non_letters = []

    length = random.randint(min_len, max_len)
    base = [random.choice(string.ascii_uppercase) for _ in range(length)]

    if non_letters and random.randint(1, 100) <= insert_prob_pct:
        insert_pos = random.randint(0, length - 1)
        base[insert_pos] = random.choice(non_letters)

    return ''.join(base)


def gen_upper_key(min_len: int, max_len: int) -> str:
    """
    生成随机大写密钥，长度[min_len, max_len]。
    """
    if not (isinstance(min_len, int) and isinstance(max_len, int)):
        raise TypeError("min_len and max_len must be integers")
    if min_len <= 0 or max_len < min_len:
        raise ValueError("invalid length range")

    length = random.randint(min_len, max_len)
    key = ''.join(random.choice(string.ascii_uppercase) for _ in range(length))
    return key


def choose_caesar_pos() -> str:
    """
    随机选择凯撒移位的位置：'pre' 表示在所有维吉尼亚前，'post' 表示在所有维吉尼亚后。
    """
    return random.choice(['pre', 'post'])


def choose_block_op() -> str:
    """
    随机选择块操作：'reverse' 或 'rotate'
    """
    return random.choice(['reverse', 'rotate'])


def choose_key_select() -> str:
    """
    随机选择用于按密钥移位的密钥：返回 '1' 或 '2'
    """
    return random.choice(['1', '2'])


def block_transform(text: str, size: int, op: str) -> str:
    """
    块操作：
    - size 为块大小，按顺序分块，最后不足 size 的部分也作为一块
    - op = 'reverse'：每个块内反转
    - op = 'rotate'：每个块内容循环右移一位
    """
    if not isinstance(size, int) or size <= 0:
        raise ValueError("size must be positive int")
    if op not in ('reverse', 'rotate'):
        raise ValueError("op must be 'reverse' or 'rotate'")
    s = text.upper()
    res = []
    n = len(s)
    i = 0
    while i < n:
        blk = list(s[i:i + size])
        if op == 'reverse':
            blk = list(reversed(blk))
        else:  # rotate right by 1
            if len(blk) > 1:
                blk = [blk[-1]] + blk[:-1]
        res.append(''.join(blk))
        i += size
    return ''.join(res)


def rail_fence_transform(text: str, rails: int, advance_on: str = 'letters') -> str:
    """
    栅栏置换：
    - rails: 2或3
    - advance_on = 'letters'：仅将字母参与栅栏重排，非字母留在原位
    - advance_on = 'all'：所有字符参与栅栏重排
    """
    if rails not in (2, 3):
        raise ValueError("rails must be 2 or 3")
    if advance_on not in ('letters', 'all'):
        raise ValueError("advance_on must be 'letters' or 'all'")
    s = text.upper()
    if advance_on == 'letters':
        # 仅重排字母
        letters = [ch for ch in s if 'A' <= ch <= 'Z']
        if len(letters) <= 1:
            return s
        rows = [[] for _ in range(rails)]
        step = 1
        rail = 0
        for ch in letters:
            rows[rail].append(ch)
            rail += step
            if rail == rails - 1:
                step = -1
            elif rail == 0:
                step = 1
        ordered = []
        for r in rows:
            ordered.extend(r)
        res = list(s)
        p = 0
        for i, ch in enumerate(res):
            if 'A' <= ch <= 'Z':
                res[i] = ordered[p]
                p += 1
        return ''.join(res)
    else:
        # 所有字符参与
        if len(s) <= 1:
            return s
        rows = [[] for _ in range(rails)]
        rail = 0
        step = 1
        for ch in s:
            rows[rail].append(ch)
            rail += step
            if rail == rails - 1:
                step = -1
            elif rail == 0:
                step = 1
        ordered = []
        for r in rows:
            ordered.extend(r)
        return ''.join(ordered)


def gen_cipher_profile(v_layers: int,
                       include_caesar: bool,
                       caesar_shift_v: int,
                       caesar_pos: str,
                       include_reverse: bool,
                       include_key_caesar: bool,
                       key_caesar_key_select: str,
                       key_caesar_pos: str,
                       include_block: bool,
                       block_size: int,
                       block_op: str,
                       include_rail_fence: bool,
                       rails: int,
                       key1: str,
                       key2: str) -> Dict[str, Any]:
    """
    生成加密步骤配置profile，强化复杂度：
    - 至少4步
    - 至少2个替换类步骤（vigenere/caesar/key_caesar）
    - 至少2个结构类步骤（block/rail_fence/reverse）
    """
    # 规范化输入
    if v_layers not in (1, 2):
        v_layers = 1 if v_layers <= 1 else 2
    if caesar_pos not in ('pre', 'post'):
        caesar_pos = 'pre'
    if key_caesar_key_select not in ('1', '2'):
        key_caesar_key_select = '1'
    if key_caesar_pos not in ('pre', 'post'):
        key_caesar_pos = 'pre'
    if rails not in (2, 3):
        rails = 2

    steps: List[Dict[str, Any]] = []

    # Vigenère推进策略
    v_adv_modes = [random.choice(['letters', 'all']) for _ in range(v_layers)]
    keys = [key1] if v_layers == 1 else [key1, key2]
    key_names = ['密钥1'] if v_layers == 1 else ['密钥1', '密钥2']

    # Key Caesar推进策略与位置（位置由外部变量提供）
    key_caesar_adv = random.choice(['letters', 'all'])
    key_caesar_key = key1 if key_caesar_key_select == '1' else key2
    key_caesar_name = '密钥1' if key_caesar_key_select == '1' else '密钥2'

    # Rail fence推进策略
    rf_adv = random.choice(['letters', 'all'])

    # Caesar是否需要强制增加以保证步数
    _include_caesar = include_caesar

    # 若选择都很少且只有1层维吉尼亚，强制增加凯撒
    selected_flags = [
        include_caesar, include_reverse, include_key_caesar,
        include_block, include_rail_fence
    ]
    if v_layers == 1 and sum(1 for f in selected_flags if f) < 1:
        _include_caesar = True

    # 前置步骤
    if include_key_caesar and key_caesar_pos == 'pre':
        steps.append({'type': 'key_caesar', 'key': key_caesar_key, 'key_name': key_caesar_name, 'advance_on': key_caesar_adv})

    if _include_caesar and caesar_pos == 'pre':
        steps.append({'type': 'caesar', 'shift': int(caesar_shift_v)})

    # 维吉尼亚层
    for i in range(v_layers):
        steps.append({'type': 'vigenere', 'key': keys[i], 'key_name': key_names[i], 'advance_on': v_adv_modes[i]})

    # 中间变换
    if include_block:
        steps.append({'type': 'block', 'size': int(block_size), 'op': block_op})

    if include_rail_fence:
        steps.append({'type': 'rail_fence', 'rails': int(rails), 'advance_on': rf_adv})

    # 后置步骤
    if _include_caesar and caesar_pos == 'post':
        steps.append({'type': 'caesar', 'shift': int(caesar_shift_v)})

    if include_key_caesar and key_caesar_pos == 'post':
        steps.append({'type': 'key_caesar', 'key': key_caesar_key, 'key_name': key_caesar_name, 'advance_on': key_caesar_adv})

    if include_reverse:
        steps.append({'type': 'reverse'})

    # --------- 强化复杂度与多样性约束 ----------
    def count_classes(lst: List[Dict[str, Any]]) -> (int, int):
        subs = sum(1 for st in lst if st['type'] in ('vigenere', 'caesar', 'key_caesar'))
        structs = sum(1 for st in lst if st['type'] in ('block', 'rail_fence', 'reverse'))
        return subs, structs

    # 最少4步
    while len(steps) < 4:
        # 优先补结构或替换，随机选择
        if random.choice([True, False]):
            steps.append({'type': 'reverse'})
        else:
            steps.append({'type': 'caesar', 'shift': int(caesar_shift_v)})

    # 至少两种不同类型
    types_set = set(st['type'] for st in steps)
    if len(types_set) < 2:
        add_candidates = []
        if 'block' not in types_set:
            add_candidates.append({'type': 'block', 'size': int(block_size), 'op': block_op})
        if 'rail_fence' not in types_set:
            add_candidates.append({'type': 'rail_fence', 'rails': int(rails), 'advance_on': rf_adv})
        if 'caesar' not in types_set:
            add_candidates.append({'type': 'caesar', 'shift': int(caesar_shift_v)})
        if 'reverse' not in types_set:
            add_candidates.append({'type': 'reverse'})
        if add_candidates:
            steps.append(random.choice(add_candidates))

    # 替换类>=2，结构类>=2
    subs, structs = count_classes(steps)
    # 先补结构类
    while structs < 2:
        if all(st.get('type') != 'block' for st in steps):
            steps.append({'type': 'block', 'size': int(block_size), 'op': block_op})
        elif all(st.get('type') != 'rail_fence' for st in steps):
            steps.append({'type': 'rail_fence', 'rails': int(rails), 'advance_on': rf_adv})
        else:
            steps.append({'type': 'reverse'})
        subs, structs = count_classes(steps)
    # 再补替换类
    while subs < 2:
        # 随机加一种替换类
        choice = random.choice(['caesar', 'vigenere', 'key_caesar'])
        if choice == 'caesar':
            steps.append({'type': 'caesar', 'shift': int(caesar_shift_v)})
        elif choice == 'vigenere':
            adv = random.choice(['letters', 'all'])
            key_pick = random.choice([('密钥1', key1), ('密钥2', key2)])
            steps.append({'type': 'vigenere', 'key': key_pick[1], 'key_name': key_pick[0], 'advance_on': adv})
        else:
            adv = random.choice(['letters', 'all'])
            key_pick = random.choice([('密钥1', key1), ('密钥2', key2)])
            steps.append({'type': 'key_caesar', 'key': key_pick[1], 'key_name': key_pick[0], 'advance_on': adv})
        subs, structs = count_classes(steps)

    return {'steps': steps}


def apply_profile(text: str, profile: Dict[str, Any]) -> str:
    """
    按profile的步骤顺序依次处理文本，返回最终密文。
    """
    res = text.upper()
    steps = profile.get('steps', [])
    for st in steps:
        t = st.get('type')
        if t == 'vigenere':
            key = st['key']
            adv = st.get('advance_on', 'letters')
            res = vigenere_encrypt_adv(res, key, adv)
        elif t == 'caesar':
            res = caesar_shift(res, int(st['shift']))
        elif t == 'key_caesar':
            key = st['key']
            adv = st.get('advance_on', 'letters')
            res = key_caesar_shift(res, key, adv)
        elif t == 'block':
            size = int(st['size'])
            op = st['op']
            res = block_transform(res, size, op)
        elif t == 'rail_fence':
            rails = int(st['rails'])
            adv = st.get('advance_on', 'letters')
            res = rail_fence_transform(res, rails, adv)
        elif t == 'reverse':
            res = res[::-1]
        else:
            raise ValueError(f"unknown step type {t}")
    return res


def apply_profile_until(text: str, profile: Dict[str, Any], k: int) -> str:
    """
    按profile前k步处理文本，返回中间结果。k基于1起始，k<=0时返回原文，k>=总步数时等同于全部执行。
    """
    res = text.upper()
    steps = profile.get('steps', [])
    if not isinstance(k, int):
        raise TypeError("k must be int")
    if k <= 0:
        return res
    k = min(k, len(steps))
    for idx in range(k):
        st = steps[idx]
        t = st.get('type')
        if t == 'vigenere':
            key = st['key']
            adv = st.get('advance_on', 'letters')
            res = vigenere_encrypt_adv(res, key, adv)
        elif t == 'caesar':
            res = caesar_shift(res, int(st['shift']))
        elif t == 'key_caesar':
            key = st['key']
            adv = st.get('advance_on', 'letters')
            res = key_caesar_shift(res, key, adv)
        elif t == 'block':
            size = int(st['size'])
            op = st['op']
            res = block_transform(res, size, op)
        elif t == 'rail_fence':
            rails = int(st['rails'])
            adv = st.get('advance_on', 'letters')
            res = rail_fence_transform(res, rails, adv)
        elif t == 'reverse':
            res = res[::-1]
        else:
            raise ValueError(f"unknown step type {t}")
    return res


def render_rules_text(profile: Dict[str, Any]) -> str:
    """
    将profile渲染为通俗中文的单行步骤说明。
    """
    parts = []
    steps = profile.get('steps', [])
    n = len(steps)
    parts.append(f"共有{n}步")
    for i, st in enumerate(steps, start=1):
        if st['type'] == 'vigenere':
            adv = st.get('advance_on', 'letters')
            adv_text = "仅在遇到字母时推进" if adv == 'letters' else "对每个字符位置都推进"
            parts.append(f"第{i}步 使用维吉尼亚加密 使用{st.get('key_name', '密钥')} 仅对大写字母A到Z进行移位 非字母保持不变 密钥按{adv_text}")
        elif st['type'] == 'caesar':
            parts.append(f"第{i}步 凯撒移位 将每个大写字母向后移动{int(st['shift'])}位 超过Z从A继续 非字母保持不变")
        elif st['type'] == 'key_caesar':
            adv = st.get('advance_on', 'letters')
            adv_text = "仅在遇到字母时推进" if adv == 'letters' else "对每个字符位置都推进"
            parts.append(f"第{i}步 按密钥移位 使用{st.get('key_name', '密钥')} 每个位置的移位量为对应密钥字母的序号A为0到Z为25 非字母保持不变 密钥指针按{adv_text}")
        elif st['type'] == 'block':
            if st['op'] == 'reverse':
                parts.append(f"第{i}步 按块处理 将字符串按块大小{int(st['size'])}划分 每个块内反转 最后不足一块的部分也作为一块处理")
            else:
                parts.append(f"第{i}步 按块处理 将字符串按块大小{int(st['size'])}划分 每个块内容循环右移一位 最后不足一块的部分也作为一块处理")
        elif st['type'] == 'rail_fence':
            adv = st.get('advance_on', 'letters')
            if adv == 'letters':
                parts.append(f"第{i}步 栅栏置换 轨道数为{int(st['rails'])} 仅重排字母 非字母留在原位 写入后按行读出完成重排")
            else:
                parts.append(f"第{i}步 栅栏置换 轨道数为{int(st['rails'])} 所有字符参与重排 写入后按行读出完成重排")
        elif st['type'] == 'reverse':
            parts.append(f"第{i}步 将整段字符串完全反转")
    return '；'.join(parts)


def validate_profile(profile: Dict[str, Any]) -> bool:
    """
    对步骤配置进行合法性与多样性校验：
    - 步骤数不少于4
    - 步骤类型合法
    - 至少两种不同类型
    - 替换类步骤（vigenere/caesar/key_caesar）不少于2
    - 结构类步骤（block/rail_fence/reverse）不少于2
    - 每步参数合法
    """
    if not isinstance(profile, dict):
        return False
    steps = profile.get('steps')
    if not isinstance(steps, list) or len(steps) < 4:
        return False

    allowed_types = {'vigenere', 'caesar', 'key_caesar', 'block', 'rail_fence', 'reverse'}
    types_set = set()
    subs = 0
    structs = 0

    for st in steps:
        if not isinstance(st, dict):
            return False
        t = st.get('type')
        if t not in allowed_types:
            return False
        types_set.add(t)
        if t in ('vigenere', 'caesar', 'key_caesar'):
            subs += 1
        if t in ('block', 'rail_fence', 'reverse'):
            structs += 1

        if t == 'vigenere':
            if not isinstance(st.get('key', ''), str) or len(st.get('key', '')) == 0:
                return False
            if st.get('advance_on', 'letters') not in ('letters', 'all'):
                return False
        elif t == 'caesar':
            try:
                int(st.get('shift'))
            except Exception:
                return False
        elif t == 'key_caesar':
            if not isinstance(st.get('key', ''), str) or len(st.get('key', '')) == 0:
                return False
            if st.get('advance_on', 'letters') not in ('letters', 'all'):
                return False
        elif t == 'block':
            try:
                size = int(st.get('size'))
                if size <= 0:
                    return False
            except Exception:
                return False
            if st.get('op') not in ('reverse', 'rotate'):
                return False
        elif t == 'rail_fence':
            try:
                rails = int(st.get('rails'))
                if rails not in (2, 3):
                    return False
            except Exception:
                return False
            if st.get('advance_on', 'letters') not in ('letters', 'all'):
                return False
        elif t == 'reverse':
            pass

    if len(types_set) < 2:
        return False
    if subs < 2 or structs < 2:
        return False

    return True


def answer_valid_charset(ans: str, pool: List[str]) -> bool:
    """
    校验最终答案的字符集是否合法：仅允许A-Z或来自给定非字母池的字符。
    """
    if not isinstance(ans, str) or len(ans) == 0:
        return False
    allowed = set(pool if isinstance(pool, list) else [])
    for ch in ans:
        if ('A' <= ch <= 'Z') or (ch in allowed):
            continue
        return False
    return True


def choose_intermediate_k(profile: Dict[str, Any]) -> int:
    """
    基于已生成步骤返回一个用于中间结果的问题步索引k：
    - 优先从[2, n-1]中选择（保证非首非末，更具挑战）
    - 若n<=2则返回1
    """
    steps = profile.get('steps', [])
    n = len(steps)
    if n <= 2:
        return 1
    # 选择2到n-1之间的整数
    return random.randint(2, n - 1)