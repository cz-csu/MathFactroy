# filename: cipher_3_5.py
import random
from typing import List, Tuple

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'


# -----------------------------
# 基础随机选择器
# -----------------------------
def choose_strategy_name(key_count: int) -> str:
    """
    随机选择基础密钥串构造策略名称：'concat_cycle'、'round_robin'、'repeat_each'
    """
    candidates = ['concat_cycle', 'round_robin', 'repeat_each']
    return random.choice(candidates)

def choose_repeat_r() -> int:
    """
    repeat_each 策略下，每个字母重复次数 r，取 2 或 3
    """
    return random.choice([2, 3])

def choose_op_mode() -> str:
    """
    运算模式：'add'、'sub'、'alt'
    """
    return random.choice(['add', 'sub', 'alt'])

def choose_transform() -> str:
    """
    密钥变换：'none'、'reverse_each'、'reverse_order'
    """
    return random.choice(['none', 'reverse_each', 'reverse_order'])

def choose_post_shift() -> int:
    """
    最终位置值偏移量（Caesar方向的加法偏移），0至3。0出现概率更高以保持题目难度平衡。
    """
    return random.choices([0, 1, 2, 3], weights=[4, 2, 1, 1], k=1)[0]

def choose_mask_mode() -> str:
    """
    掩膜模式：'none'、'even_add'、'odd_add'、'even_sub'、'odd_sub'
    适度降低 'none' 概率以增强步骤复杂度。
    """
    return random.choices(
        ['none', 'even_add', 'odd_add', 'even_sub', 'odd_sub'],
        weights=[2, 2, 2, 2, 2],
        k=1
    )[0]


# -----------------------------
# 描述文本生成器（与实现严格一致）
# -----------------------------
def describe_strategy(strategy: str, repeat_r: int) -> str:
    """
    生成密钥流构造策略的中文描述（基础密钥流）
    """
    if strategy == 'concat_cycle':
        return '将多把密钥按给定顺序直接拼接为基础密钥串 然后循环扩展至与明文等长'
    elif strategy == 'round_robin':
        return '采用轮换交织方式构造基础密钥串 即依次取每把密钥的第一个字母组成一段 接着取每把密钥的第二个字母 直至所有密钥字符用尽 然后循环扩展至与明文等长'
    elif strategy == 'repeat_each':
        return f'对每把密钥的每个字母按顺序各重复 {int(repeat_r)} 次再拼接为基础密钥串 然后循环扩展至与明文等长'
    else:
        return '将多把密钥拼接并循环扩展至与明文等长'

def describe_op(op_mode: str, post_shift: int) -> str:
    """
    生成字母运算与最终偏移的中文描述（位置编号从1开始）
    明确“右移”为：对每个位置的字母位置值整体加上固定偏移并取模二十六。
    """
    if op_mode == 'add':
        core = '对位相加取模二十六'
    elif op_mode == 'sub':
        core = '对位相减取模二十六'
    else:
        core = '按位置交替运算 位置编号从1开始 偶数位相加 奇数位相减 均取模二十六'
    if post_shift and int(post_shift) > 0:
        return f'{core} 最后将每个位置的字母位置值整体再加上 {int(post_shift)} 并取模二十六'
    return f'{core} 最后将每个位置的字母位置值整体再加上 0 并取模二十六'

def describe_transform(transform: str) -> str:
    """
    生成密钥变换规则的中文描述
    """
    if transform == 'none':
        return '不进行任何变换'
    if transform == 'reverse_each':
        return '将每把密钥的字符串逐个反转后再参与后续步骤'
    if transform == 'reverse_order':
        return '先将多把密钥的顺序整体反转后再参与后续步骤'
    return '不进行任何变换'

def describe_mask(mask_mode: str) -> str:
    """
    生成掩膜流构造与应用规则的中文描述（位置编号从1开始）
    掩膜流来源：取基础密钥流整体反转 后再右循环移位一位 使其与明文等长
    应用位置：根据模式对位作用（均在模二十六）
    - none：不使用掩膜
    - even_add：仅在偶数位将掩膜对应位置值相加
    - odd_add：仅在奇数位将掩膜对应位置值相加
    - even_sub：仅在偶数位将掩膜对应位置值相减
    - odd_sub：仅在奇数位将掩膜对应位置值相减
    """
    base = '掩膜流构造为将基础密钥流整体反转 再右循环移位一位 使其与明文等长'
    if mask_mode == 'none':
        return f'{base} 本题不使用掩膜'
    if mask_mode == 'even_add':
        return f'{base} 掩膜在偶数位按相加规则作用 奇数位不作用 位置编号从1开始'
    if mask_mode == 'odd_add':
        return f'{base} 掩膜在奇数位按相加规则作用 偶数位不作用 位置编号从1开始'
    if mask_mode == 'even_sub':
        return f'{base} 掩膜在偶数位按相减规则作用 奇数位不作用 位置编号从1开始'
    if mask_mode == 'odd_sub':
        return f'{base} 掩膜在奇数位按相减规则作用 偶数位不作用 位置编号从1开始'
    return base


# -----------------------------
# 数据生成器与辅助
# -----------------------------
def gen_plaintext(length: int) -> str:
    """
    生成只含A至Z的大写明文
    """
    if length is None or int(length) <= 0:
        length = 10
    return ''.join(random.choice(ALPHABET) for _ in range(int(length)))

def gen_keys(key_count: int, min_len: int, max_len: int) -> List[str]:
    """
    生成只含A至Z的大写密钥列表
    """
    if key_count is None or int(key_count) < 1:
        key_count = 2
    if min_len is None or int(min_len) < 2:
        min_len = 3
    if max_len is None or int(max_len) < int(min_len):
        max_len = int(min_len) + 2
    keys: List[str] = []
    for _ in range(int(key_count)):
        klen = random.randint(int(min_len), int(max_len))
        key = ''.join(random.choice(ALPHABET) for _ in range(klen))
        keys.append(key)
    return keys

def join_with(items: List[str], sep: str) -> str:
    """
    安全连接列表为字符串
    """
    return ('' if items is None else sep.join(str(x) for x in items))


# -----------------------------
# 密钥流构造与掩膜流
# -----------------------------
def _transform_keys(keys: List[str], transform: str) -> List[str]:
    if keys is None:
        return []
    if transform == 'reverse_each':
        return [k[::-1].upper() for k in keys]
    if transform == 'reverse_order':
        return list(reversed([k.upper() for k in keys]))
    return [k.upper() for k in keys]

def build_keystream(keys: List[str],
                    target_len: int,
                    strategy: str = 'concat_cycle',
                    repeat_r: int = 2,
                    transform: str = 'none') -> str:
    """
    根据给定策略构造与明文等长的基础密钥流
    - keys: 多把密钥列表
    - target_len: 目标长度
    - strategy: 'concat_cycle' | 'round_robin' | 'repeat_each'
    - repeat_r: 当 strategy 为 'repeat_each' 时字母重复次数
    - transform: 'none' | 'reverse_each' | 'reverse_order'
    """
    if target_len is None or int(target_len) < 0:
        target_len = 0
    keys2 = _transform_keys(keys, transform)

    # 过滤非A至Z字符
    keys2 = [''.join(ch for ch in k if 'A' <= ch <= 'Z') for k in keys2]
    if not any(keys2) or target_len == 0:
        return ''

    base = ''
    if strategy == 'round_robin':
        i = 0
        parts = []
        while True:
            picked_any = False
            for k in keys2:
                if i < len(k):
                    parts.append(k[i])
                    picked_any = True
            if not picked_any:
                break
            i += 1
        base = ''.join(parts)
    elif strategy == 'repeat_each':
        rr = max(1, int(repeat_r))
        parts = []
        for k in keys2:
            for ch in k:
                parts.append(ch * rr)
        base = ''.join(parts)
    else:
        # 默认 concat_cycle
        base = ''.join(keys2)

    if not base:
        return ''
    repeats = (int(target_len) + len(base) - 1) // len(base)
    return (base * repeats)[:int(target_len)]

def build_mask_stream(keys: List[str],
                      target_len: int,
                      strategy: str = 'concat_cycle',
                      repeat_r: int = 2,
                      transform: str = 'none') -> str:
    """
    掩膜流：取基础密钥流 base 后整体反转 再右循环移位一位
    """
    base = build_keystream(keys, target_len, strategy, repeat_r, transform)
    if not base:
        return ''
    rev = base[::-1]
    # 右循环移位一位
    return (rev[-1] + rev[:-1]) if len(rev) > 0 else ''


# -----------------------------
# 加密与校验（位置编号从1开始判断奇偶）
# -----------------------------
def _pos_val(ch: str) -> int:
    return ord(ch) - 65

def _norm_letter(val: int) -> str:
    return chr((val % 26) + 65)

def vigenere_encrypt(plaintext: str,
                     keys: List[str],
                     strategy: str = 'concat_cycle',
                     op_mode: str = 'add',
                     post_shift: int = 0,
                     repeat_r: int = 2,
                     transform: str = 'none',
                     mask_mode: str = 'none') -> str:
    """
    两流复合加密：
    1) transform 变换 keys
    2) strategy + repeat_r 生成基础密钥流 ks
    3) 与明文做基本运算：op_mode in {'add','sub','alt'}（模26）
    4) 掩膜流 ms = reverse(ks) 再右循环移位一位；按 mask_mode 在偶/奇位加/减（位置编号从1开始，模26）
    5) 最后对每个位置的字母位置值整体加上 post_shift 并取模26（Caesar方向）
    """
    if plaintext is None:
        plaintext = ''
    pt = ''.join(ch for ch in str(plaintext).upper() if 'A' <= ch <= 'Z')
    n = len(pt)
    ks = build_keystream(keys, n, strategy, repeat_r, transform)
    ms = build_mask_stream(keys, n, strategy, repeat_r, transform)
    out_vals = []
    ps = int(post_shift) if post_shift is not None else 0

    for i, (p, k) in enumerate(zip(pt, ks)):
        j = i + 1  # 位置编号从1开始
        p_val = _pos_val(p)
        k_val = _pos_val(k)
        # 基本运算
        if op_mode == 'sub':
            c_val = (p_val - k_val) % 26
        elif op_mode == 'alt':
            if (j % 2) == 0:  # 偶数位相加
                c_val = (p_val + k_val) % 26
            else:             # 奇数位相减
                c_val = (p_val - k_val) % 26
        else:
            c_val = (p_val + k_val) % 26

        # 掩膜运算（若使用，位置编号从1开始）
        if mask_mode != 'none' and i < len(ms):
            m_val = _pos_val(ms[i])
            if mask_mode == 'even_add' and (j % 2) == 0:
                c_val = (c_val + m_val) % 26
            elif mask_mode == 'odd_add' and (j % 2) == 1:
                c_val = (c_val + m_val) % 26
            elif mask_mode == 'even_sub' and (j % 2) == 0:
                c_val = (c_val - m_val) % 26
            elif mask_mode == 'odd_sub' and (j % 2) == 1:
                c_val = (c_val - m_val) % 26

        # 最终位置值加法偏移
        c_val = (c_val + ps) % 26
        out_vals.append(_norm_letter(c_val))

    return ''.join(out_vals)

def checksum26(text: str) -> int:
    """
    返回文本各字母位置值之和的模二十六（仅A-Z参与）
    """
    vals = [_pos_val(ch) for ch in str(text).upper() if 'A' <= ch <= 'Z']
    return sum(vals) % 26


# -----------------------------
# 唯一性验证（穷举邻域版，严格）
# -----------------------------
def _triple(plaintext: str,
            keys: List[str],
            strategy: str,
            op_mode: str,
            post_shift: int,
            repeat_r: int,
            transform: str,
            mask_mode: str) -> Tuple[str, str, str]:
    """
    返回 (ciphertext, keystream, mask_stream) 三元组
    """
    pt = ''.join(ch for ch in str(plaintext).upper() if 'A' <= ch <= 'Z')
    n = len(pt)
    ks = build_keystream(keys, n, strategy, repeat_r, transform)
    ms = build_mask_stream(keys, n, strategy, repeat_r, transform)
    ct = vigenere_encrypt(pt, keys, strategy, op_mode, post_shift, repeat_r, transform, mask_mode)
    return ct, ks, ms

def unique_ok(plaintext: str,
              keys: List[str],
              strategy: str,
              op_mode: str,
              post_shift: int,
              repeat_r: int,
              transform: str,
              mask_mode: str) -> bool:
    """
    唯一性验证模块（穷举邻域严格版）：
    在 post_shift ∈ {0,1,2,3}、op_mode ∈ {'add','sub','alt'}、mask_mode ∈
    {'none','even_add','odd_add','even_sub','odd_sub'} 的全域内（排除当前配置）检验，
    若存在任一不同配置得到相同 (ct, ks)，则判定不唯一。
    """
    ref_ct, ref_ks, _ = _triple(plaintext, keys, strategy, op_mode, post_shift, repeat_r, transform, mask_mode)

    # 空或退化情况直接通过，避免误判
    if len(ref_ct) == 0 or len(ref_ks) == 0:
        return True

    op_space = ['add', 'sub', 'alt']
    mask_space = ['none', 'even_add', 'odd_add', 'even_sub', 'odd_sub']
    shift_space = [0, 1, 2, 3]

    for ps2 in shift_space:
        for op2 in op_space:
            for mm2 in mask_space:
                if ps2 == int(post_shift) and op2 == op_mode and mm2 == mask_mode:
                    continue
                alt_ct, alt_ks, _ = _triple(plaintext, keys, strategy, op2, ps2, repeat_r, transform, mm2)
                if alt_ct == ref_ct and alt_ks == ref_ks:
                    return False

    return True


# -----------------------------
# 答案格式包装（避免生成器误拼为非法语法）
# -----------------------------
def wrap_square(value) -> str:
    """
    将值包装为双方括号格式字符串：[[...]]
    """
    return f'[[{value}]]'

def wrap_angles(value) -> str:
    """
    将值包装为双尖括号格式字符串：<<...>>
    """
    return f'<<{value}>>'