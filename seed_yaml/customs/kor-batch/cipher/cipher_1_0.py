# filename: cipher_1_1.py
import random
from typing import List, Sequence, Dict, Any


# -----------------------------
# 通用小工具
# -----------------------------
def pick_from(seq: Sequence, k: int = 1, order: bool = True, duplicate: bool = False):
    """
    通用抽取函数：从序列中抽取k个元素。
    """
    if not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer")
    if not duplicate:
        if k > len(seq):
            raise ValueError("k cannot exceed sequence length when duplicate == False")
        items = random.sample(list(seq), k)
    else:
        items = [random.choice(seq) for _ in range(k)]
    if not order:
        try:
            return sorted(items)
        except Exception:
            return items
    return items


def rand_choice(seq: Sequence):
    """
    随机从给定序列中返回一个元素。
    """
    if not seq:
        raise ValueError("empty sequence")
    return random.choice(list(seq))


def rotate_alphabet(base_alphabet: str, k: int) -> str:
    """
    将字母表循环旋转k位，k>=0。
    """
    if not isinstance(base_alphabet, str) or len(base_alphabet) != 26:
        raise ValueError("base_alphabet must be a 26-length string")
    k = int(k) % 26
    return base_alphabet[k:] + base_alphabet[:k]


def _check_membership_only(s: str, alphabet: str) -> None:
    """
    确保s中所有字符均来自alphabet。
    """
    if not isinstance(s, str):
        raise ValueError("input must be a string")
    allowed = set(alphabet)
    for ch in s:
        if ch not in allowed:
            raise ValueError("input contains characters outside the allowed alphabet")


# -----------------------------
# 字母表相关生成
# -----------------------------
def gen_reversed_alphabet(standard_alphabet: str) -> str:
    """
    基于标准字母表生成逆序字母表。
    """
    if not isinstance(standard_alphabet, str) or len(standard_alphabet) != 26:
        raise ValueError("standard_alphabet must be a 26-length uppercase string")
    return standard_alphabet[::-1]


def gen_substitution_alphabet(standard_alphabet: str, ensure_derangement: bool = True) -> str:
    """
    基于标准字母表生成随机替换字母表。
    当ensure_derangement为True时尽量生成无定点置换，避免太多字符保持不变。
    """
    if not isinstance(standard_alphabet, str) or len(standard_alphabet) != 26:
        raise ValueError("standard_alphabet must be a 26-length uppercase string")
    base = list(standard_alphabet)
    attempts = 0
    while True:
        attempts += 1
        letters = base[:]
        random.shuffle(letters)
        sub = ''.join(letters)
        # 避免完全恒等
        if sub != standard_alphabet:
            if not ensure_derangement:
                return sub
            # 检查无定点或几乎无定点，至少保证定点数量<=1
            fixed = sum(1 for a, b in zip(standard_alphabet, sub) if a == b)
            if fixed <= 1:
                return sub
        # 安全阈值后放宽条件，避免死循环
        if attempts > 1000:
            return sub


def gen_plaintext(length: int, standard_alphabet: str) -> str:
    """
    基于标准字母表生成指定长度的随机明文。
    """
    if not isinstance(length, int) or length <= 0:
        raise ValueError("length must be a positive integer")
    _check_membership_only(standard_alphabet, standard_alphabet)
    return ''.join(random.choice(standard_alphabet) for _ in range(length))


# -----------------------------
# 管线模板与顺序生成
# -----------------------------
def gen_pipeline_templates(include_reverse: bool, include_affine: bool, include_pshift: bool, include_sub2: bool, include_mixsub: bool, include_blockswap: bool) -> List[str]:
    """
    生成步骤候选池。总是包含 shift 与 substitute，其余按标志选择加入。
    可能步骤：
      - 'shift'
      - 'substitute'
      - 'reverse'
      - 'pshift'
      - 'affine'
      - 'sub2'
      - 'mixsub'    需要配合sub2存在，奇偶位置分别使用两套替换表
      - 'blockswap' 将文本分为左右两段交换位置
    适度增强：若初始池过小（不足三步），强制补充一个复杂度增强步骤。
    """
    steps = ['shift', 'substitute']
    if bool(include_reverse):
        steps.append('reverse')
    if bool(include_pshift):
        steps.append('pshift')
    if bool(include_affine):
        steps.append('affine')
    if bool(include_sub2):
        steps.append('sub2')
        if bool(include_mixsub):
            steps.append('mixsub')
    if bool(include_blockswap):
        steps.append('blockswap')
    # 若候选池过小，强制补充一个增强复杂度的步骤
    if len(steps) < 3:
        extras = ['reverse', 'affine', 'pshift', 'sub2', 'blockswap']
        # 保证唯一加入，不引入mixsub以免缺少sub2依赖
        for _ in range(10):
            pick = random.choice(extras)
            if pick not in steps:
                steps.append(pick)
                break
    return steps


def gen_step_order(steps_pool: List[str]) -> List[str]:
    """
    从步骤池中采样3-5步并随机排列，强制包含：
      - 至少含 'shift' 或 'pshift' 之一（位移类）
      - 至少含 'substitute' 或 'mixsub' 之一（替换类）
    若池中仍不足以满足要求则进行补充。
    """
    # 必含类别
    move_candidates = [s for s in steps_pool if s in ('pshift', 'shift')]
    sub_candidates = [s for s in steps_pool if s in ('mixsub', 'substitute')]

    selection = set()

    # 选择位移类
    if move_candidates:
        selection.add(random.choice(move_candidates))
    else:
        # 补位移
        selection.add('shift')

    # 选择替换类
    if sub_candidates:
        selection.add(random.choice(sub_candidates))
    else:
        selection.add('substitute')

    # 确定目标长度
    max_len = min(5, len(steps_pool))
    target_len = max(3, random.randint(3, max_len)) if max_len >= 3 else len(steps_pool)

    remaining = [s for s in steps_pool if s not in selection]
    random.shuffle(remaining)
    for s in remaining:
        if len(selection) >= target_len:
            break
        selection.add(s)

    sel_list = list(selection)
    random.shuffle(sel_list)
    return sel_list


# -----------------------------
# 参数生成：仿射与渐进位移
# -----------------------------
def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)


def _modinv(a: int, m: int) -> int:
    """
    计算 a 在模 m 下的乘法逆元；若不存在则抛出异常。
    """
    a = a % m
    if _gcd(a, m) != 1:
        raise ValueError("a and m are not coprime, modular inverse does not exist")
    # 扩展欧几里得
    t, new_t = 0, 1
    r, new_r = m, a
    while new_r != 0:
        q = r // new_r
        t, new_t = new_t, t - q * new_t
        r, new_r = new_r, r - q * new_r
    if r > 1:
        raise ValueError("a is not invertible")
    if t < 0:
        t += m
    return t


def gen_affine_params() -> Dict[str, int]:
    """
    生成仿射映射参数 a、b；要求 gcd(a,26)=1。
    为避免退化，a尽量不取1；若取1则要求b!=0。
    """
    units = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
    a = random.choice(units)
    b = random.randint(0, 25)
    # 避免完全恒等
    if a == 1 and b == 0:
        b = random.randint(1, 25)
    return {'a': a, 'b': b}


def gen_pshift_params() -> int:
    """
    生成渐进位移步长 inc，取 1..12。
    """
    return random.randint(1, 12)


# -----------------------------
# 规则描述
# -----------------------------
def format_pipeline(order: List[str], shift_k: int, shift_dir: str, affine_a: int, affine_b: int, pshift_inc: int) -> str:
    """
    将步骤顺序与关键参数描述为中文字符串，单句表达，便于题面直读。
    """
    name_map = {
        'reverse': '逆序映射',
        'shift': '位移',
        'substitute': '替换映射',
        'sub2': '第二替换映射',
        'affine': '仿射映射',
        'pshift': '渐进位移',
        'mixsub': '按奇偶位置使用不同替换映射',
        'blockswap': '左右分段交换位置'
    }
    steps_txt = []
    for s in order:
        if s == 'shift':
            steps_txt.append(f"{name_map[s]} 步数为 {int(shift_k)} 方向为 {shift_dir}")
        elif s == 'pshift':
            steps_txt.append(f"{name_map[s]} 起始步数为 {int(shift_k)} 步长为 {int(pshift_inc)} 方向为 {shift_dir}")
        elif s == 'affine':
            steps_txt.append(f"{name_map[s]} 参数 a 为 {int(affine_a)} b 为 {int(affine_b)}")
        else:
            steps_txt.append(f"{name_map[s]}")
    if len(steps_txt) == 2:
        return f"本题规则共有两步 顺序为 先 {steps_txt[0]} 再 {steps_txt[1]}"
    elif len(steps_txt) == 3:
        return f"本题规则共有三步 顺序为 先 {steps_txt[0]} 再 {steps_txt[1]} 最后 {steps_txt[2]}"
    else:
        mid = ' 然后 '.join(steps_txt[1:-1]) if len(steps_txt) > 2 else ''
        if mid:
            return f"本题规则共有{len(steps_txt)}步 顺序为 先 {steps_txt[0]} 然后 {mid} 最后 {steps_txt[-1]}"
        else:
            return f"本题规则共有{len(steps_txt)}步 顺序为 {' -> '.join(steps_txt)}"


def format_step_semantics(order: List[str]) -> str:
    """
    输出本题实际使用步骤的严格操作定义说明文本。
    统一说明：所有步骤均在标准字母表的下标体系上进行。对任意字符 c 记其在标准字母表中的下标为 i 范围 0..25。
    具体参数以规则说明给出，不在此处给出具体数值。
    """
    parts = []
    header = "统一说明 所有步骤均在标准字母表的下标体系上进行 对任意字符 c 记其在标准字母表中的下标为 i 范围 0 到 25"
    parts.append(header)
    if 'shift' in order:
        parts.append("位移 对每个字符 新下标 j 等于 i 加或减起始步数 参数由规则说明给出 结果对 26 取模 在标准字母表的下标 j 处取字符")
    if 'pshift' in order:
        parts.append("渐进位移 对于位置下标为 pos 的字符 pos 从 0 开始计算 位移量为起始步数加 pos 乘步长 参数由规则说明给出 若方向为向右 则 j 等于 i 加该位移量 若方向为向左 则 j 等于 i 减该位移量 结果对 26 取模 在标准字母表的下标 j 处取字符")
    if 'affine' in order:
        parts.append("仿射映射 对每个字符 新下标 j 等于 a 乘 i 加 b 对 26 取模 在标准字母表的下标 j 处取字符 a 与 26 互素 参数由规则说明给出")
    if 'substitute' in order:
        parts.append("替换映射 对每个字符 在相同下标位置用替换字母表中的字符替换 即在下标 i 处取替换字母表的字符")
    if 'sub2' in order:
        parts.append("第二替换映射 对每个字符 在相同下标位置用替换字母表2中的字符替换 即在下标 i 处取替换字母表2的字符")
    if 'mixsub' in order:
        parts.append("按奇偶位置使用不同替换映射 位置下标 i 从 0 计数 当 i 为偶数时使用替换字母表 当 i 为奇数时使用替换字母表2 在相同下标位置取字符")
    if 'reverse' in order:
        parts.append("逆序映射 不对整串做反转 而是对每个字符在相同下标位置用逆序字母表中的字符替换 即在下标 i 处取逆序字母表的字符")
    if 'blockswap' in order:
        parts.append("左右分段交换位置 设长度为 n 若 n 为偶数 将前 n 除以 2 个字符与后 n 除以 2 个字符整体交换 若 n 为奇数 保持中心位置字符不动 其余左右两段整体对调")
    return "；".join(parts)


def format_order_list(order: List[str]) -> str:
    """
    将步骤名称按序号列出为简表，便于题面快速检索。
    """
    name_map = {
        'reverse': '逆序映射',
        'shift': '位移',
        'substitute': '替换映射',
        'sub2': '第二替换映射',
        'affine': '仿射映射',
        'pshift': '渐进位移',
        'mixsub': '按奇偶位置使用不同替换映射',
        'blockswap': '左右分段交换位置'
    }
    parts = []
    for i, s in enumerate(order, 1):
        parts.append(f"第{i}步 {name_map.get(s, s)}")
    return "；".join(parts)


# -----------------------------
# 步骤原子操作（字符级）
# -----------------------------
def _apply_reverse_char(ch: str, standard_alphabet: str, reversed_alphabet: str) -> str:
    idx = standard_alphabet.index(ch)
    return reversed_alphabet[idx]


def _apply_shift_char(ch: str, standard_alphabet: str, shift_k: int, shift_dir: str) -> str:
    idx = standard_alphabet.index(ch)
    if shift_dir == 'right':
        j = (idx + int(shift_k)) % 26
    else:
        j = (idx - int(shift_k)) % 26
    return standard_alphabet[j]


def _apply_pshift_char(ch: str, pos: int, standard_alphabet: str, shift_k: int, inc: int, shift_dir: str) -> str:
    """
    渐进位移：在第 pos 位的位移量为 shift_k + pos*inc。
    """
    idx = standard_alphabet.index(ch)
    delta = (int(shift_k) + int(pos) * int(inc)) % 26
    if shift_dir == 'right':
        j = (idx + delta) % 26
    else:
        j = (idx - delta) % 26
    return standard_alphabet[j]


def _apply_substitute_char(ch: str, standard_alphabet: str, substitution_alphabet: str) -> str:
    idx = standard_alphabet.index(ch)
    return substitution_alphabet[idx]


def _apply_affine_char(ch: str, standard_alphabet: str, a: int, b: int) -> str:
    """
    仿射映射：j = (a*i + b) mod 26
    """
    idx = standard_alphabet.index(ch)
    j = (int(a) * idx + int(b)) % 26
    return standard_alphabet[j]


# -----------------------------
# 唯一性验证
# -----------------------------
def validate_unique_pipeline(
    standard_alphabet: str,
    substitution_alphabet: str,
    shift_k: int,
    shift_dir: str,
    order: List[str],
    text_len: int,
    reversed_alphabet: str = None,
    affine_a: int = None,
    affine_b: int = None,
    pshift_inc: int = None,
    substitution_alphabet_2: str = None,
    samples: int = 64
) -> bool:
    """
    抽样验证：encrypt 后再 decrypt 能回到原文；各步骤参数合法。
    额外检查：所有字母表均为标准字母表的排列（同一字符集合）。
    控制在 O(samples * text_len * steps) 范围内，默认 64 次。
    """
    # 基本参数与排列性检查
    def is_permutation(a: str, b: str) -> bool:
        return isinstance(a, str) and isinstance(b, str) and len(a) == len(b) == 26 and set(a) == set(b)

    if not isinstance(standard_alphabet, str) or len(standard_alphabet) != 26:
        return False
    if not isinstance(substitution_alphabet, str) or len(substitution_alphabet) != 26:
        return False
    if not is_permutation(standard_alphabet, substitution_alphabet):
        return False
    if ('sub2' in order or 'mixsub' in order):
        if substitution_alphabet_2 is None or len(substitution_alphabet_2) != 26:
            return False
        if not is_permutation(standard_alphabet, substitution_alphabet_2):
            return False
    if 'reverse' in order:
        if reversed_alphabet is None or len(reversed_alphabet) != 26:
            return False
        if not is_permutation(standard_alphabet, reversed_alphabet):
            return False
    if 'pshift' in order and (pshift_inc is None):
        return False
    if 'affine' in order and (affine_a is None or affine_b is None):
        return False

    # 抽样测试
    for _ in range(samples):
        s = gen_plaintext(text_len, standard_alphabet)
        c = encrypt_cipher(
            s, standard_alphabet, substitution_alphabet, shift_k, shift_dir, order,
            reversed_alphabet, affine_a, affine_b, pshift_inc, substitution_alphabet_2, _skip_validation=True
        )
        r = decrypt_cipher(
            c, standard_alphabet, substitution_alphabet, shift_k, shift_dir, order,
            reversed_alphabet, affine_a, affine_b, pshift_inc, substitution_alphabet_2
        )
        if r != s:
            return False
    return True


# -----------------------------
# 加解密（向量级管线）
# -----------------------------
def encrypt_cipher(
    plaintext: str,
    standard_alphabet: str,
    substitution_alphabet: str,
    shift_k: int,
    shift_dir: str,
    order: List[str],
    reversed_alphabet: str = None,
    affine_a: int = None,
    affine_b: int = None,
    pshift_inc: int = None,
    substitution_alphabet_2: str = None,
    _skip_validation: bool = False
) -> str:
    """
    通用加密：根据order依次执行以下步骤（mixsub/blockswap 为向量级，其余为字符级）：
      - reverse      使用reversed_alphabet在standard_alphabet索引处做逆序映射
      - shift        在standard_alphabet上按方向与步数做循环位移
      - pshift       渐进位移 第i位的位移量为 shift_k + i*pshift_inc
      - affine       仿射索引映射 j = (a*i + b) mod 26
      - substitute   在standard_alphabet索引处做替换映射到substitution_alphabet
      - mixsub       奇偶位置分别使用两套替换表 substitution_alphabet 与 substitution_alphabet_2
      - sub2         第二替换映射 到 substitution_alphabet_2
      - blockswap    将文本分为左右两段并交换 奇数长度时中间字符保持原位
    """
    # 参数检查
    if not isinstance(standard_alphabet, str) or len(standard_alphabet) != 26:
        raise ValueError("standard_alphabet must be 26-length")
    if not isinstance(substitution_alphabet, str) or len(substitution_alphabet) != 26:
        raise ValueError("substitution_alphabet must be 26-length")
    if 'reverse' in order:
        if reversed_alphabet is None or len(reversed_alphabet) != 26:
            raise ValueError("reversed_alphabet must be provided and 26-length when using reverse")
    if 'pshift' in order and (pshift_inc is None):
        raise ValueError("pshift requires pshift_inc")
    if 'affine' in order and (affine_a is None or affine_b is None):
        raise ValueError("affine requires affine_a and affine_b")
    if ('sub2' in order or 'mixsub' in order) and (substitution_alphabet_2 is None or len(substitution_alphabet_2) != 26):
        raise ValueError("sub2/mixsub requires substitution_alphabet_2 of length 26")

    _check_membership_only(plaintext, standard_alphabet)

    # 唯一性验证（抽样）
    if not _skip_validation:
        ok = validate_unique_pipeline(
            standard_alphabet, substitution_alphabet, shift_k, shift_dir, order,
            len(plaintext), reversed_alphabet, affine_a, affine_b, pshift_inc, substitution_alphabet_2
        )
        if not ok:
            raise ValueError("pipeline failed uniqueness validation")

    chars: List[str] = list(plaintext)
    for step in order:
        if step == 'reverse':
            chars = [_apply_reverse_char(ch, standard_alphabet, reversed_alphabet) for ch in chars]
        elif step == 'shift':
            chars = [_apply_shift_char(ch, standard_alphabet, shift_k, shift_dir) for ch in chars]
        elif step == 'pshift':
            chars = [_apply_pshift_char(ch, i, standard_alphabet, shift_k, pshift_inc, shift_dir) for i, ch in enumerate(chars)]
        elif step == 'affine':
            chars = [_apply_affine_char(ch, standard_alphabet, affine_a, affine_b) for ch in chars]
        elif step == 'substitute':
            chars = [_apply_substitute_char(ch, standard_alphabet, substitution_alphabet) for ch in chars]
        elif step == 'mixsub':
            # 奇偶位置分别使用不同替换表
            new_chars = []
            for i, ch in enumerate(chars):
                if i % 2 == 0:
                    new_chars.append(_apply_substitute_char(ch, standard_alphabet, substitution_alphabet))
                else:
                    new_chars.append(_apply_substitute_char(ch, standard_alphabet, substitution_alphabet_2))
            chars = new_chars
        elif step == 'sub2':
            chars = [_apply_substitute_char(ch, standard_alphabet, substitution_alphabet_2) for ch in chars]
        elif step == 'blockswap':
            n = len(chars)
            h = n // 2
            if n % 2 == 0:
                chars = chars[h:] + chars[:h]
            else:
                # 中间字符保持原位
                mid = h
                left = chars[:mid]
                center = [chars[mid]]
                right = chars[mid+1:]
                chars = right + center + left
        else:
            raise ValueError(f"unknown step {step}")
    return ''.join(chars)


def decrypt_cipher(
    ciphertext: str,
    standard_alphabet: str,
    substitution_alphabet: str,
    shift_k: int,
    shift_dir: str,
    order: List[str],
    reversed_alphabet: str = None,
    affine_a: int = None,
    affine_b: int = None,
    pshift_inc: int = None,
    substitution_alphabet_2: str = None
) -> str:
    """
    通用解密：按加密order的逆序执行各步骤的逆操作。
      - substitute 的逆：在替换表中查索引，映射回standard_alphabet
      - mixsub 的逆：奇偶位置分别使用两套替换表反查索引
      - sub2 的逆：在第二替换表中查索引
      - affine 的逆：j = a_inv * (idx - b) mod 26
      - pshift 的逆：按相反方向位移量 delta = 起始步数 + pos*步长
      - shift 的逆：按相反方向位移
      - reverse 的逆：在reversed_alphabet中查索引，映射回standard_alphabet
      - blockswap 的逆：再次左右分段交换（自身即为其逆）
    """
    if not isinstance(standard_alphabet, str) or len(standard_alphabet) != 26:
        raise ValueError("standard_alphabet must be 26-length")
    if not isinstance(substitution_alphabet, str) or len(substitution_alphabet) != 26:
        raise ValueError("substitution_alphabet must be 26-length")
    if 'reverse' in order:
        if reversed_alphabet is None or len(reversed_alphabet) != 26:
            raise ValueError("reversed_alphabet must be provided and 26-length when using reverse")
    if 'pshift' in order and (pshift_inc is None):
        raise ValueError("pshift requires pshift_inc")
    if 'affine' in order and (affine_a is None or affine_b is None):
        raise ValueError("affine requires affine_a and affine_b")
    if ('sub2' in order or 'mixsub' in order) and (substitution_alphabet_2 is None or len(substitution_alphabet_2) != 26):
        raise ValueError("sub2/mixsub requires substitution_alphabet_2 of length 26")

    # 允许输入字符来自多套字母表的并集（所有步骤均为A-Z闭包）
    allowed = set(standard_alphabet) | set(substitution_alphabet)
    if reversed_alphabet is not None:
        allowed |= set(reversed_alphabet)
    if substitution_alphabet_2 is not None:
        allowed |= set(substitution_alphabet_2)
    _check_membership_only(ciphertext, ''.join(sorted(allowed)))

    std_index = {ch: i for i, ch in enumerate(standard_alphabet)}
    sub_index = {ch: i for i, ch in enumerate(substitution_alphabet)}
    sub2_index = {ch: i for i, ch in enumerate(substitution_alphabet_2)} if substitution_alphabet_2 else None
    a_inv = _modinv(affine_a, 26) if ('affine' in order) else None

    chars: List[str] = list(ciphertext)
    for step in reversed(order):
        if step == 'substitute':
            # 反查 substitution 映射回标准字母表
            chars = [standard_alphabet[sub_index[ch]] for ch in chars]
        elif step == 'mixsub':
            # 奇偶位置分别使用两套表反查
            new_chars = []
            for i, ch in enumerate(chars):
                if i % 2 == 0:
                    j = sub_index[ch]
                else:
                    if sub2_index is None:
                        raise ValueError("sub2_index not available for mixsub inverse")
                    j = sub2_index[ch]
                new_chars.append(standard_alphabet[j])
            chars = new_chars
        elif step == 'sub2':
            if sub2_index is None:
                raise ValueError("sub2_index not available")
            chars = [standard_alphabet[sub2_index[ch]] for ch in chars]
        elif step == 'affine':
            chars = [standard_alphabet[(a_inv * (std_index[ch] - int(affine_b))) % 26] for ch in chars]
        elif step == 'pshift':
            new_chars = []
            for i, ch in enumerate(chars):
                idx = std_index[ch]
                delta = (int(shift_k) + int(i) * int(pshift_inc)) % 26
                if shift_dir == 'right':
                    j = (idx - delta) % 26
                else:
                    j = (idx + delta) % 26
                new_chars.append(standard_alphabet[j])
            chars = new_chars
        elif step == 'shift':
            new_chars = []
            for ch in chars:
                idx = std_index[ch]
                if shift_dir == 'right':
                    j = (idx - int(shift_k)) % 26
                else:
                    j = (idx + int(shift_k)) % 26
                new_chars.append(standard_alphabet[j])
            chars = new_chars
        elif step == 'reverse':
            chars = [standard_alphabet[reversed_alphabet.index(ch)] for ch in chars]
        elif step == 'blockswap':
            n = len(chars)
            h = n // 2
            if n % 2 == 0:
                chars = chars[h:] + chars[:h]
            else:
                mid = h
                left = chars[:mid]
                center = [chars[mid]]
                right = chars[mid+1:]
                chars = right + center + left
        else:
            raise ValueError(f"unknown step {step}")
    return ''.join(chars)