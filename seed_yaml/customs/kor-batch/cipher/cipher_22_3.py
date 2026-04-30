# filename: cipher_22_7.py
# Revised v5: add compute_hamming_pt_fin; keep numbered pipeline description and stage text with step index.

import random
from typing import List, Dict

def bytes_rotate_left(x: int, r: int) -> int:
    r = r % 8
    return ((x << r) & 0xFF) | (x >> (8 - r))

def bytes_rotate_right(x: int, r: int) -> int:
    r = r % 8
    return ((x >> r) & 0xFF) | ((x << (8 - r)) & 0xFF)

def nibble_swap(x: int) -> int:
    return ((x & 0x0F) << 4) | ((x & 0xF0) >> 4)

def gen_plaintext(alphabet: str, length: int) -> str:
    # 安全随机生成明文，避免首尾空格
    if not alphabet:
        alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 '
    chars = [random.choice(alphabet) for _ in range(length)]
    if chars[0] == ' ':
        chars[0] = random.choice([c for c in alphabet if c != ' '])
    if chars[-1] == ' ':
        chars[-1] = random.choice([c for c in alphabet if c != ' '])
    return ''.join(chars)

def gen_key(length: int) -> str:
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    return ''.join(random.choice(alphabet) for _ in range(length))

def to_hex2(n: int) -> str:
    return '0x' + format(n & 0xFF, '02X')

def _apply_key_xor(data: List[int], key_bytes: bytes) -> List[int]:
    out = []
    L = len(key_bytes) if len(key_bytes) > 0 else 1
    for i, b in enumerate(data):
        out.append((b ^ key_bytes[i % L]) & 0xFF)
    return out

def _apply_rotation(data: List[int], bits: int, dir_code: int) -> List[int]:
    if dir_code == 0:
        return [bytes_rotate_left(b, bits) for b in data]
    else:
        return [bytes_rotate_right(b, bits) for b in data]

def _apply_const_xor(data: List[int], k: int) -> List[int]:
    kk = k & 0xFF
    return [(b ^ kk) & 0xFF for b in data]

def _apply_nibble_swap(data: List[int]) -> List[int]:
    return [nibble_swap(b) for b in data]

def _apply_reverse(data: List[int]) -> List[int]:
    return list(reversed(data))

def _apply_fold_xor(data: List[int], step: int) -> List[int]:
    n = len(data)
    if n == 0:
        return []
    k = step % n
    if k == 0:
        k = 1
    return [(data[i] ^ data[(i + k) % n]) & 0xFF for i in range(n)]

def _is_upper_hex(s: str) -> bool:
    if not isinstance(s, str) or len(s) % 2 != 0 or len(s) == 0:
        return False
    for ch in s:
        if ch not in '0123456789ABCDEF':
            return False
    return True

def compute_cipher_ext(
    plaintext: str,
    key_str: str,
    pipe_code: int,
    rot_bits: int,
    rot_dir_code: int,
    const_xor: int,
    use_const_xor: bool,
    nibble_swap_flag: bool,
    reverse_bytes_flag: bool,
    use_key_xor: bool,
    use_fold: bool,
    fold_block: int
) -> str:
    """
    简化管线：不使用S盒、掩码或置换。
    模板（旋转始终执行）：
      0: [key_xor, rot, const_xor, nibble_swap, reverse, fold]
      1: [nibble_swap, key_xor, rot, reverse, const_xor, fold]
      2: [reverse, key_xor, rot, const_xor, fold, nibble_swap]
      3: [fold, key_xor, rot, const_xor, reverse]
    按题面声明的步骤顺序执行。
    返回大写十六进制。
    """
    if not isinstance(key_str, str) or len(key_str) == 0:
        key_str = 'DUTY'
    data = list(plaintext.encode('utf-8'))

    pipelines = {
        0: ['key_xor', 'rot', 'const_xor', 'nibble_swap', 'reverse', 'fold'],
        1: ['nibble_swap', 'key_xor', 'rot', 'reverse', 'const_xor', 'fold'],
        2: ['reverse', 'key_xor', 'rot', 'const_xor', 'fold', 'nibble_swap'],
        3: ['fold', 'key_xor', 'rot', 'const_xor', 'reverse'],
    }
    steps = pipelines.get(pipe_code, pipelines[0])
    key_bytes = key_str.encode('utf-8')

    for st in steps:
        if st == 'key_xor':
            if use_key_xor:
                data = _apply_key_xor(data, key_bytes)
        elif st == 'rot':
            data = _apply_rotation(data, rot_bits, rot_dir_code)
        elif st == 'const_xor':
            if use_const_xor:
                data = _apply_const_xor(data, const_xor)
        elif st == 'nibble_swap':
            if nibble_swap_flag:
                data = _apply_nibble_swap(data)
        elif st == 'reverse':
            if reverse_bytes_flag:
                data = _apply_reverse(data)
        elif st == 'fold':
            if use_fold:
                data = _apply_fold_xor(data, fold_block)

    return bytes(data).hex().upper()

def compute_stage_output(
    plaintext: str,
    key_str: str,
    pipe_code: int,
    rot_bits: int,
    rot_dir_code: int,
    const_xor: int,
    use_const_xor: bool,
    nibble_swap_flag: bool,
    reverse_bytes_flag: bool,
    use_key_xor: bool,
    use_fold: bool,
    fold_block: int,
    stage_code: int
) -> str:
    """
    返回选定阶段的中间值（大写十六进制）。
    阶段编码：
      10: key_xor
      30: rot
      40: const_xor
      50: nibble_swap
      60: reverse
      90: fold
    按题干流程顺序从头执行至该阶段结束后取值。
    """
    if not isinstance(key_str, str) or len(key_str) == 0:
        key_str = 'DUTY'
    data = list(plaintext.encode('utf-8'))
    key_bytes = key_str.encode('utf-8')

    pipelines = {
        0: ['key_xor', 'rot', 'const_xor', 'nibble_swap', 'reverse', 'fold'],
        1: ['nibble_swap', 'key_xor', 'rot', 'reverse', 'const_xor', 'fold'],
        2: ['reverse', 'key_xor', 'rot', 'const_xor', 'fold', 'nibble_swap'],
        3: ['fold', 'key_xor', 'rot', 'const_xor', 'reverse'],
    }
    steps = pipelines.get(pipe_code, pipelines[0])

    for st in steps:
        if st == 'key_xor':
            if use_key_xor:
                data = _apply_key_xor(data, key_bytes)
                if stage_code == 10:
                    return bytes(data).hex().upper()
        elif st == 'rot':
            data = _apply_rotation(data, rot_bits, rot_dir_code)
            if stage_code == 30:
                return bytes(data).hex().upper()
        elif st == 'const_xor':
            if use_const_xor:
                data = _apply_const_xor(data, const_xor)
                if stage_code == 40:
                    return bytes(data).hex().upper()
        elif st == 'nibble_swap':
            if nibble_swap_flag:
                data = _apply_nibble_swap(data)
                if stage_code == 50:
                    return bytes(data).hex().upper()
        elif st == 'reverse':
            if reverse_bytes_flag:
                data = _apply_reverse(data)
                if stage_code == 60:
                    return bytes(data).hex().upper()
        elif st == 'fold':
            if use_fold:
                data = _apply_fold_xor(data, fold_block)
                if stage_code == 90:
                    return bytes(data).hex().upper()

    # 安全兜底（阶段总会被选择为实际执行的步骤）
    return bytes(data).hex().upper()

def _enabled_steps(
    pipe_code: int,
    use_key_xor: bool,
    use_const_xor: bool,
    nibble_swap_flag: bool,
    reverse_bytes_flag: bool,
    use_fold: bool
) -> List[str]:
    pipelines = {
        0: ['key_xor', 'rot', 'const_xor', 'nibble_swap', 'reverse', 'fold'],
        1: ['nibble_swap', 'key_xor', 'rot', 'reverse', 'const_xor', 'fold'],
        2: ['reverse', 'key_xor', 'rot', 'const_xor', 'fold', 'nibble_swap'],
        3: ['fold', 'key_xor', 'rot', 'const_xor', 'reverse']
    }
    base_steps = pipelines.get(pipe_code, pipelines[0])
    enabled = []
    for s in base_steps:
        if s == 'key_xor' and use_key_xor:
            enabled.append(s)
        elif s == 'rot':
            enabled.append(s)
        elif s == 'const_xor' and use_const_xor:
            enabled.append(s)
        elif s == 'nibble_swap' and nibble_swap_flag:
            enabled.append(s)
        elif s == 'reverse' and reverse_bytes_flag:
            enabled.append(s)
        elif s == 'fold' and use_fold:
            enabled.append(s)
    return enabled

def pipeline_desc(
    pipe_code: int,
    use_key_xor: bool,
    rot_bits: int,
    rot_dir_code: int,
    use_const_xor: bool,
    nibble_swap_flag: bool,
    reverse_bytes_flag: bool,
    const_xor_hex: str,
    use_fold: bool,
    fold_block: int
) -> str:
    """
    构建仅包含已启用步骤的中文说明，并标注步序。旋转步骤始终显示。
    """
    dir_text = '左旋' if rot_dir_code == 0 else '右旋'
    enabled = _enabled_steps(pipe_code, use_key_xor, use_const_xor, nibble_swap_flag, reverse_bytes_flag, use_fold)

    rendered = []
    step_idx = 1
    for s in enabled:
        if s == 'key_xor':
            rendered.append('第' + str(step_idx) + '步 密钥循环异或')
        elif s == 'rot':
            rendered.append('第' + str(step_idx) + '步 位旋转' + dir_text + str(rot_bits) + '位')
        elif s == 'const_xor':
            rendered.append('第' + str(step_idx) + '步 常量异或' + const_xor_hex)
        elif s == 'nibble_swap':
            rendered.append('第' + str(step_idx) + '步 半字节交换')
        elif s == 'reverse':
            rendered.append('第' + str(step_idx) + '步 反转字节序')
        elif s == 'fold':
            rendered.append('第' + str(step_idx) + '步 块折叠异或步长' + str(fold_block))
        step_idx += 1

    if not rendered:
        rendered = ['第1步 位旋转' + dir_text + str(rot_bits) + '位']
    return '加工流程依次为' + '、'.join(rendered) + ' 该顺序即为实际执行顺序 最终以大写十六进制输出'

def pick_stage_code(
    pipe_code: int,
    use_key_xor: bool,
    use_const_xor: bool,
    nibble_swap_flag: bool,
    reverse_bytes_flag: bool,
    use_fold: bool
) -> int:
    """
    从已启用步骤中选择一个阶段用于第二问，优先顺序：
      const_xor -> key_xor -> nibble_swap -> reverse -> fold -> rot
    """
    pipelines = {
        0: ['key_xor', 'rot', 'const_xor', 'nibble_swap', 'reverse', 'fold'],
        1: ['nibble_swap', 'key_xor', 'rot', 'reverse', 'const_xor', 'fold'],
        2: ['reverse', 'key_xor', 'rot', 'const_xor', 'fold', 'nibble_swap'],
        3: ['fold', 'key_xor', 'rot', 'const_xor', 'reverse'],
    }
    steps = pipelines.get(pipe_code, pipelines[0])

    def present(name: str) -> bool:
        if name == 'key_xor':
            return use_key_xor and ('key_xor' in steps)
        if name == 'const_xor':
            return use_const_xor and ('const_xor' in steps)
        if name == 'nibble_swap':
            return nibble_swap_flag and ('nibble_swap' in steps)
        if name == 'reverse':
            return reverse_bytes_flag and ('reverse' in steps)
        if name == 'fold':
            return use_fold and ('fold' in steps)
        if name == 'rot':
            return 'rot' in steps
        return False

    if present('const_xor'):
        return 40
    if present('key_xor'):
        return 10
    if present('nibble_swap'):
        return 50
    if present('reverse'):
        return 60
    if present('fold'):
        return 90
    return 30  # 旋转始终存在

def pick_stage_text2(
    stage_code: int,
    pipe_code: int,
    use_key_xor: bool,
    use_const_xor: bool,
    nibble_swap_flag: bool,
    reverse_bytes_flag: bool,
    use_fold: bool
) -> str:
    """
    返回包含步序的阶段文本，例如：第3步 常量异或后的中间值
    """
    enabled = _enabled_steps(pipe_code, use_key_xor, use_const_xor, nibble_swap_flag, reverse_bytes_flag, use_fold)
    name_map = {
        'key_xor': '密钥循环异或',
        'rot': '位旋转',
        'const_xor': '常量异或',
        'nibble_swap': '半字节交换',
        'reverse': '反转字节序',
        'fold': '块折叠异或'
    }
    code_to_step = {
        10: 'key_xor',
        30: 'rot',
        40: 'const_xor',
        50: 'nibble_swap',
        60: 'reverse',
        90: 'fold'
    }
    target = code_to_step.get(stage_code, 'rot')
    idx = 1
    for s in enabled:
        if s == target:
            return '第' + str(idx) + '步' + name_map.get(target, '位旋转') + '后的中间值'
        idx += 1
    # 兜底（理论上不会触发，因为阶段保证已启用）
    return '位旋转后的中间值'

def _hamming_ratio(a: List[int], b: List[int]) -> float:
    if len(a) != len(b) or len(a) == 0:
        return 1.0
    diff = sum(1 for i in range(len(a)) if a[i] != b[i])
    return diff / float(len(a))

def compute_hamming_pt_fin(
    plaintext: str,
    key_str: str,
    pipe_code: int,
    rot_bits: int,
    rot_dir_code: int,
    const_xor: int,
    use_const_xor: bool,
    nibble_swap_flag: bool,
    reverse_bytes_flag: bool,
    use_key_xor: bool,
    use_fold: bool,
    fold_block: int
) -> int:
    """
    计算明文与最终密文在字节层面的不同位置个数（汉明距离，单位为字节）。
    """
    final_hex = compute_cipher_ext(
        plaintext, key_str, pipe_code, rot_bits, rot_dir_code, const_xor, use_const_xor,
        nibble_swap_flag, reverse_bytes_flag, use_key_xor, use_fold, fold_block
    )
    pt_bytes = list(plaintext.encode('utf-8'))
    fin_bytes = list(bytes.fromhex(final_hex))
    # 长度一致性由唯一性校验保证；此处安全处理
    if len(pt_bytes) != len(fin_bytes):
        return max(len(pt_bytes), len(fin_bytes))
    return sum(1 for i in range(len(pt_bytes)) if pt_bytes[i] != fin_bytes[i])

def pick_flags(pipe_code: int) -> Dict[str, bool]:
    """
    生成满足至少4步（含旋转）启用的开关组合：
    在管线中实际存在的 [key_xor, const_xor, nibble_swap, reverse, fold] 至少选择3个为True。
    """
    pipelines = {
        0: ['key_xor', 'rot', 'const_xor', 'nibble_swap', 'reverse', 'fold'],
        1: ['nibble_swap', 'key_xor', 'rot', 'reverse', 'const_xor', 'fold'],
        2: ['reverse', 'key_xor', 'rot', 'const_xor', 'fold', 'nibble_swap'],
        3: ['fold', 'key_xor', 'rot', 'const_xor', 'reverse'],
    }
    steps = pipelines.get(pipe_code, pipelines[0])

    names = ['use_key_xor', 'use_const_xor', 'nibble_swap', 'reverse_bytes', 'use_fold']
    step_name_map = {
        'use_key_xor': 'key_xor',
        'use_const_xor': 'const_xor',
        'nibble_swap': 'nibble_swap',
        'reverse_bytes': 'reverse',
        'use_fold': 'fold'
    }

    flags = {n: bool(random.getrandbits(1)) for n in names}

    present_controls = [n for n in names if step_name_map[n] in steps]

    trues = [n for n in present_controls if flags[n]]
    if len(trues) < 3:
        need = 3 - len(trues)
        offs = [n for n in present_controls if not flags[n]]
        random.shuffle(offs)
        for i in range(min(need, len(offs))):
            flags[offs[i]] = True

    return flags

def fix_const_xor(const_xor: int, use_const_xor: bool) -> int:
    """
    若启用常量异或且常量为0，则修正为1..255的非零值；否则按原值返回。
    """
    if use_const_xor and ((const_xor & 0xFF) == 0):
        return random.randint(1, 255)
    return const_xor & 0xFF

def fix_fold_block(step: int, plain_len: int) -> int:
    """
    避免折叠步长是明文长度的倍数导致退化，保持范围在2..6。
    """
    s = step
    if plain_len <= 0:
        return max(2, min(6, s))
    if s % plain_len == 0:
        candidates = [k for k in range(2, 7) if (k % plain_len) != 0]
        if not candidates:
            return 3
        return random.choice(candidates)
    return max(2, min(6, s))

def verify_instance_uniqueness(
    plaintext: str,
    key_str: str,
    pipe_code: int,
    rot_bits: int,
    rot_dir_code: int,
    const_xor: int,
    use_const_xor: bool,
    nibble_swap_flag: bool,
    reverse_bytes_flag: bool,
    use_key_xor: bool,
    use_fold: bool,
    fold_block: int,
    stage_code: int
) -> bool:
    """
    合理性与唯一性校验：
    - 实际执行步骤至少4个（含旋转）
    - 第二问阶段必须出现
    - 当使用常量异或时常量不可为0x00
    - 当使用折叠异或时步长不可为明文长度的倍数（避免退化）
    - 阶段输出与最终输出为大写十六进制，且长度与明文相同
    - 阶段输出不可等于明文或最终输出，且与明文的差异（汉明距离）足够大
    """
    pipelines = {
        0: ['key_xor', 'rot', 'const_xor', 'nibble_swap', 'reverse', 'fold'],
        1: ['nibble_swap', 'key_xor', 'rot', 'reverse', 'const_xor', 'fold'],
        2: ['reverse', 'key_xor', 'rot', 'const_xor', 'fold', 'nibble_swap'],
        3: ['fold', 'key_xor', 'rot', 'const_xor', 'reverse'],
    }
    steps = pipelines.get(pipe_code, pipelines[0])

    executed = []
    if 'key_xor' in steps and use_key_xor:
        executed.append('key_xor')
    if 'rot' in steps:
        executed.append('rot')
    if 'const_xor' in steps and use_const_xor:
        executed.append('const_xor')
    if 'nibble_swap' in steps and nibble_swap_flag:
        executed.append('nibble_swap')
    if 'reverse' in steps and reverse_bytes_flag:
        executed.append('reverse')
    if 'fold' in steps and use_fold:
        executed.append('fold')

    if len(executed) < 4:
        return False

    if use_const_xor and ((const_xor & 0xFF) == 0):
        return False

    if use_fold:
        n = len(plaintext.encode('utf-8'))
        if n > 0 and (fold_block % n == 0):
            return False

    code_to_step = {
        10: 'key_xor',
        30: 'rot',
        40: 'const_xor',
        50: 'nibble_swap',
        60: 'reverse',
        90: 'fold'
    }
    req_step = code_to_step.get(stage_code, None)
    if req_step is None or req_step not in executed:
        return False

    stage_hex = compute_stage_output(
        plaintext, key_str, pipe_code, rot_bits, rot_dir_code, const_xor, use_const_xor,
        nibble_swap_flag, reverse_bytes_flag, use_key_xor, use_fold, fold_block,
        stage_code
    )
    final_hex = compute_cipher_ext(
        plaintext, key_str, pipe_code, rot_bits, rot_dir_code, const_xor, use_const_xor,
        nibble_swap_flag, reverse_bytes_flag, use_key_xor, use_fold, fold_block
    )

    if not _is_upper_hex(stage_hex) or not _is_upper_hex(final_hex):
        return False

    pt_bytes = list(plaintext.encode('utf-8'))
    st_bytes = list(bytes.fromhex(stage_hex))
    fin_bytes = list(bytes.fromhex(final_hex))

    if len(st_bytes) != len(pt_bytes) or len(fin_bytes) != len(pt_bytes):
        return False

    if stage_hex == final_hex:
        return False
    if stage_hex == plaintext.encode('utf-8').hex().upper():
        return False

    if _hamming_ratio(pt_bytes, st_bytes) < 0.30:
        return False
    if _hamming_ratio(pt_bytes, fin_bytes) < 0.40:
        return False

    return True