# filename: cipher_9_6.py
import random
import string
from typing import Optional


def _opposite_dir(direction: str) -> str:
    if direction == 'RIGHT':
        return 'LEFT'
    if direction == 'LEFT':
        return 'RIGHT'
    raise ValueError('direction must be LEFT or RIGHT')


def _rotate_upper(ch: str, shift: int, direction: str) -> str:
    """
    在 A-Z 字母环上旋转一个大写字母，非大写字符原样返回。
    direction: 'RIGHT' 或 'LEFT'
    """
    if not ('A' <= ch <= 'Z'):
        return ch
    base = ord('A')
    idx = ord(ch) - base
    if direction == 'RIGHT':
        new_idx = (idx + shift) % 26
    elif direction == 'LEFT':
        new_idx = (idx - shift) % 26
    else:
        raise ValueError('direction must be LEFT or RIGHT')
    return chr(base + new_idx)


def gen_plaintext(length: int) -> str:
    """
    生成指定长度的全大写英文明文。
    """
    if length is None or length <= 0:
        length = 1
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(length))


def _apply_group_permutation(chunk: str, mode: str, span: int) -> str:
    """
    对一个分组片段进行置换：
      - REVERSE: 整段反转
      - ZIGZAG: 先取偶索引序列, 再取奇索引序列
      - SHIFT_K: 将整段循环右移 k 位，其中 k = span % len(chunk)
    """
    n = len(chunk)
    if n <= 1:
        return chunk
    if mode == 'REVERSE':
        return chunk[::-1]
    elif mode == 'ZIGZAG':
        evens = [chunk[i] for i in range(0, n, 2)]
        odds = [chunk[i] for i in range(1, n, 2)]
        return ''.join(evens + odds)
    elif mode == 'SHIFT_K':
        k = span % n
        if k == 0:
            return chunk
        return chunk[-k:] + chunk[:-k]
    else:
        raise ValueError('unknown perm mode')


def _invert_group_permutation(chunk: str, mode: str, span: int) -> str:
    """
    对分组置换求逆：
      - REVERSE 的逆等于 REVERSE
      - ZIGZAG 的逆根据偶奇重排恢复原顺序
      - SHIFT_K 的逆是循环左移 k 位
    """
    n = len(chunk)
    if n <= 1:
        return chunk
    if mode == 'REVERSE':
        return chunk[::-1]
    elif mode == 'ZIGZAG':
        # chunk 当前是 [evens..., odds...] 的拼接
        evens_len = (n + 1) // 2
        evens = chunk[:evens_len]
        odds = chunk[evens_len:]
        out = [''] * n
        e_i = 0
        o_i = 0
        for i in range(n):
            if i % 2 == 0:
                out[i] = evens[e_i]
                e_i += 1
            else:
                out[i] = odds[o_i]
                o_i += 1
        return ''.join(out)
    elif mode == 'SHIFT_K':
        k = span % n
        if k == 0:
            return chunk
        # 右移 k 的逆是左移 k
        return chunk[k:] + chunk[:k]
    else:
        raise ValueError('unknown perm mode')


def _permute_by_groups(s: str, period: int, mode: str, span: int) -> str:
    out = []
    for i in range(0, len(s), period):
        chunk = s[i:i + period]
        out.append(_apply_group_permutation(chunk, mode, span))
    return ''.join(out)


def _invert_permute_by_groups(s: str, period: int, mode: str, span: int) -> str:
    out = []
    for i in range(0, len(s), period):
        chunk = s[i:i + period]
        out.append(_invert_group_permutation(chunk, mode, span))
    return ''.join(out)


def encrypt_general(rule_template: str,
                    rotation_direction: str,
                    period: int,
                    increment: int,
                    plaintext: str,
                    base_shift: int = 0,
                    direction_change_every: int = 1,
                    use_perm: bool = False,
                    perm_mode: str = 'REVERSE',
                    perm_span: int = 2) -> str:
    """
    通用加密入口，支持两阶段：
      第一步：按 rule_template 做位置相关的旋转，只作用于大写字母
        - 'ARITH_GROUP'：按组递增位移，位移 s = base_shift + increment * (g + 1)
        - 'ALT_DIRECTION'：同上，并且每隔 direction_change_every 个组翻转一次旋转方向（起始方向为 rotation_direction）
        - 'STAIRCASE_IN_GROUP'：组内阶梯位移，位移 s = base_shift + increment * (k + 1)
        其中分组按 period 切分，最后一组若不足 period 也作为一组处理
      第二步：可选的组内置换，当 use_perm 为 True 时按 perm_mode 对每组长度不超过 period 的片段置换
        - 'REVERSE'：整组反转
        - 'ZIGZAG'：偶位在前奇位在后
        - 'SHIFT_K'：按 k = perm_span 循环右移（仅在该模式下使用 perm_span）
    """
    if rotation_direction not in ('LEFT', 'RIGHT'):
        raise ValueError('rotation_direction must be LEFT or RIGHT')
    if period <= 0:
        raise ValueError('period must be positive')
    if increment < 0 or base_shift < 0:
        raise ValueError('increment and base_shift must be non-negative')
    if direction_change_every <= 0:
        direction_change_every = 1

    # 第一阶段：按位旋转
    rotated = []
    for i, ch in enumerate(plaintext):
        g = i // period
        k = i % period
        if rule_template == 'ARITH_GROUP':
            s = base_shift + increment * (g + 1)
            dirc = rotation_direction
        elif rule_template == 'ALT_DIRECTION':
            s = base_shift + increment * (g + 1)
            block = (g // direction_change_every) % 2
            dirc = rotation_direction if block == 0 else _opposite_dir(rotation_direction)
        elif rule_template == 'STAIRCASE_IN_GROUP':
            s = base_shift + increment * (k + 1)
            dirc = rotation_direction
        else:
            raise ValueError('unknown rule_template')
        rotated.append(_rotate_upper(ch, s, dirc))
    tmp = ''.join(rotated)

    # 第二阶段：组内置换（可选）
    if use_perm:
        tmp = _permute_by_groups(tmp, period, perm_mode, perm_span)

    return tmp


def decrypt_general(rule_template: str,
                    rotation_direction: str,
                    period: int,
                    increment: int,
                    ciphertext: str,
                    base_shift: int = 0,
                    direction_change_every: int = 1,
                    use_perm: bool = False,
                    perm_mode: str = 'REVERSE',
                    perm_span: int = 2) -> str:
    """
    通用解密入口：
      - 若存在组内置换，首先按组求逆置换
      - 然后按 rule_template 对每个位置执行与加密相反方向的旋转
      分组按 period 切分，最后一组若不足 period 也作为一组处理
    """
    if rotation_direction not in ('LEFT', 'RIGHT'):
        raise ValueError('rotation_direction must be LEFT or RIGHT')
    if period <= 0:
        raise ValueError('period must be positive')
    if increment < 0 or base_shift < 0:
        raise ValueError('increment and base_shift must be non-negative')
    if direction_change_every <= 0:
        direction_change_every = 1

    # 先逆置换
    tmp = ciphertext
    if use_perm:
        tmp = _invert_permute_by_groups(tmp, period, perm_mode, perm_span)

    # 再做相反方向的旋转
    out = []
    for i, ch in enumerate(tmp):
        g = i // period
        k = i % period
        if rule_template == 'ARITH_GROUP':
            s = base_shift + increment * (g + 1)
            enc_dir = rotation_direction
        elif rule_template == 'ALT_DIRECTION':
            s = base_shift + increment * (g + 1)
            block = (g // direction_change_every) % 2
            enc_dir = rotation_direction if block == 0 else _opposite_dir(rotation_direction)
        elif rule_template == 'STAIRCASE_IN_GROUP':
            s = base_shift + increment * (k + 1)
            enc_dir = rotation_direction
        else:
            raise ValueError('unknown rule_template')
        dec_dir = _opposite_dir(enc_dir)
        out.append(_rotate_upper(ch, s, dec_dir))
    return ''.join(out)


def gen_rule_desc(rule_template: str,
                  rotation_direction: str,
                  period: int,
                  increment: int,
                  base_shift: int = 0,
                  direction_change_every: int = 1,
                  plaintext_len: Optional[int] = None,
                  use_perm: bool = False,
                  perm_mode: str = 'REVERSE',
                  perm_span: int = 2) -> str:
    """
    生成题面规则描述，覆盖旋转与可选的组内置换步骤。
    中文表述明确计数方式，说明最后一组不足 period 时亦同样处理，与实现保持一致。
    返回文本不含英文引号，满足 desc 渲染约束。
    """
    base = f'字符串按等长分组每组长度为 {period} 所有字符均为大写英文字母系统仅对大写字母在字母环上旋转 最后一组不足 {period} 的片段亦按同样规则处理'
    if rule_template == 'ARITH_GROUP':
        core = f'分组从 1 开始计数记为 g 每组采用统一位移量 s 等于 {base_shift} 加上 {increment} 乘以 g 旋转方向为 {rotation_direction}'
    elif rule_template == 'ALT_DIRECTION':
        core = f'分组从 1 开始计数记为 g 每组采用统一位移量 s 等于 {base_shift} 加上 {increment} 乘以 g 起始旋转方向为 {rotation_direction} 并且每隔 {direction_change_every} 组切换一次旋转方向'
    elif rule_template == 'STAIRCASE_IN_GROUP':
        core = f'组内位置从 1 开始计数记为 r 第 r 个字符的位移量 s 等于 {base_shift} 加上 {increment} 乘以 r 旋转方向为 {rotation_direction}'
    else:
        core = '规则描述不可用'
    if not use_perm:
        return f'{base} {core}'
    # 组内置换说明（仅在 use_perm 为 True 时出现）
    if perm_mode == 'REVERSE':
        perm_txt = '随后对每组内部顺序整体反转'
    elif perm_mode == 'ZIGZAG':
        perm_txt = '随后对每组内部重新排列先按偶数位置递增再按奇数位置递增'
    elif perm_mode == 'SHIFT_K':
        perm_txt = f'随后对每组内部做循环右移步数为 {perm_span}'
    else:
        perm_txt = '随后进行组内置换'
    return f'{base} {core} {perm_txt}'


def validate_uniqueness(rule_template: str,
                        rotation_direction: str,
                        period: int,
                        increment: int,
                        plaintext: str,
                        base_shift: int = 0,
                        direction_change_every: int = 1,
                        use_perm: bool = False,
                        perm_mode: str = 'REVERSE',
                        perm_span: int = 2) -> bool:
    """
    唯一性验证：
      1. 用给定参数加密再解密应还原为原文
      2. 随机抽取若干不同明文 p2 与当前参数加密后不应与当前密文相同
         （算法为双射，此处作为健壮性安全网）
    """
    ct = encrypt_general(rule_template, rotation_direction, period, increment, plaintext,
                         base_shift, direction_change_every, use_perm, perm_mode, perm_span)
    rec = decrypt_general(rule_template, rotation_direction, period, increment, ct,
                          base_shift, direction_change_every, use_perm, perm_mode, perm_span)
    if rec != plaintext:
        return False
    trials = min(24, max(12, len(plaintext)))
    for _ in range(trials):
        p2 = gen_plaintext(len(plaintext))
        if p2 == plaintext:
            continue
        c2 = encrypt_general(rule_template, rotation_direction, period, increment, p2,
                             base_shift, direction_change_every, use_perm, perm_mode, perm_span)
        if c2 == ct:
            return False
    return True


def template_name_zh(rule_template: str) -> str:
    """
    将模板英文标识映射为中文标签，便于题面呈现。
    """
    mapping = {
        'ARITH_GROUP': '按组递增位移',
        'ALT_DIRECTION': '交替方向',
        'STAIRCASE_IN_GROUP': '组内阶梯位移'
    }
    return mapping.get(rule_template, rule_template)


def alt_switch_text(rule_template: str, direction_change_every: int) -> str:
    """
    仅在 ALT_DIRECTION 模板下返回方向切换提示，否则返回空串。
    返回内容不包含英文引号，满足 desc 渲染约束。
    """
    if rule_template == 'ALT_DIRECTION':
        return f' 每隔 {direction_change_every} 组切换一次方向'
    return ''


def perm_state_text(use_perm: bool, perm_mode: str, perm_span: int) -> str:
    """
    返回组内置换启用状态与细节文本。
    不包含英文引号，满足 desc 渲染约束。
    """
    if use_perm:
        mode_zh = {
            'REVERSE': '整组反转',
            'ZIGZAG': '偶位在前奇位在后',
            'SHIFT_K': '循环右移'
        }.get(perm_mode, perm_mode)
        if perm_mode == 'SHIFT_K':
            extra = f' 步数为 {perm_span}'
        else:
            extra = ''
        return f' 本题启用组内置换方式为 {perm_mode}（{mode_zh}）{extra}'
    else:
        return ' 本题不启用组内置换'


# 简单自测
if __name__ == '__main__':
    for _ in range(10):
        pt_len = random.randint(7, 14)
        pt = gen_plaintext(pt_len)
        dirc = random.choice(['LEFT', 'RIGHT'])
        per = random.randint(3, 8)
        inc = random.randint(1, 5)
        b = random.randint(0, 3)
        dce = random.randint(1, 3)
        template = random.choice(['ARITH_GROUP', 'ALT_DIRECTION', 'STAIRCASE_IN_GROUP'])
        usep = True if template == 'ARITH_GROUP' else random.choice([True, False])
        pmode = random.choice(['REVERSE', 'ZIGZAG', 'SHIFT_K'])
        pspan = random.randint(1, max(1, per - 1))
        ct = encrypt_general(template, dirc, per, inc, pt, b, dce, usep, pmode, pspan)
        rec = decrypt_general(template, dirc, per, inc, ct, b, dce, usep, pmode, pspan)
        assert rec == pt
        assert validate_uniqueness(template, dirc, per, inc, pt, b, dce, usep, pmode, pspan)