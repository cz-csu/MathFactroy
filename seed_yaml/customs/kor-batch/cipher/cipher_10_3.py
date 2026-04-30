# filename: cipher_10_7.py
import random

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
A_ORD = ord('A')

def _is_upper_letter(ch: str) -> bool:
    return 'A' <= ch <= 'Z'

def _char_to_idx(ch: str):
    if not _is_upper_letter(ch):
        return None
    return ord(ch) - A_ORD

def _idx_to_char(idx: int) -> str:
    return ALPHABET[idx % 26]

def _shift_char(ch: str, total_shift: int) -> str:
    if not ch.isalpha():
        return ch
    idx = ord(ch.upper()) - A_ORD
    return ALPHABET[(idx + (total_shift % 26)) % 26]

def encrypt_segmented_general(text: str, seg_boundaries, base_shifts, step_nonletter: bool, step_dir: int = 1, parity_extra: int = 0) -> str:
    """
    通用分段加密：
    - 分段：seg_boundaries 升序分割点（0基索引，取值为下一段起始位置）
    - 每段基位移：base_shifts，取值为0..25的整数（按26取模）
    - 计步规则：step_nonletter=True 表示非字母也计步；False 表示仅字母计步
    - 步进方向：step_dir ∈ {+1, -1}
    - 奇数步额外位移：parity_extra ∈ {0..5}，当段内步次k为奇数时额外加此值
    明文统一大写，非字母保持不变。
    """
    t = text.upper()
    n = len(t)
    starts = [0] + list(seg_boundaries)
    ends = list(seg_boundaries) + [n]
    out_chars = [''] * n

    for seg_idx, (st, ed) in enumerate(zip(starts, ends)):
        step = 0  # k，从0开始，每段独立计步
        base = base_shifts[seg_idx] % 26
        for i in range(st, ed):
            c = t[i]
            if c.isalpha():
                extra = parity_extra if (step % 2 == 1) else 0
                total = base + step_dir * step + extra
                out_chars[i] = _shift_char(c, total)
                step += 1
            else:
                out_chars[i] = c
                if step_nonletter:
                    step += 1
    return ''.join(out_chars)

def _segment_letter_parities(text: str, st: int, ed: int, step_nonletter: bool):
    """
    统计某段内被计步的字母步次奇偶分布，返回 (even_count, odd_count, total_letters_count)
    """
    t = text.upper()
    step = 0
    even = 0
    odd = 0
    total_letters = 0
    for i in range(st, ed):
        if t[i].isalpha():
            total_letters += 1
            if step % 2 == 0:
                even += 1
            else:
                odd += 1
            step += 1
        else:
            if step_nonletter:
                step += 1
    return even, odd, total_letters

def _infer_candidates_family(plaintext: str, ciphertext: str, seg_count: int, step_nonletter: bool, e_candidates, dir_candidates):
    """
    在给定 seg_count 与 step_nonletter 的族内，枚举边界、E 与 DIR，返回能精确复现密文的候选集合：
    元素为 (boundaries_list, base_shifts_list, step_dir, parity_extra)
    """
    p = plaintext.upper()
    c = ciphertext.upper()
    n = len(p)
    if len(c) != n or n == 0:
        return []

    p_idx = [_char_to_idx(ch) for ch in p]
    c_idx = [_char_to_idx(ch) for ch in c]

    def check_segment(start, end, base_init, step_dir, parity_extra):
        step = 0
        base_val = None if base_init is None else base_init
        for i in range(start, end):
            pi = p_idx[i]
            ci = c_idx[i]
            if pi is not None and ci is not None:
                extra = parity_extra if (step % 2 == 1) else 0
                # diff = (ci - (pi + base + step_dir*step + extra)) % 26 == 0
                # => base ≡ (ci - pi - step_dir*step - extra) mod 26
                cur = (ci - pi - step_dir * step - extra) % 26
                if base_val is None:
                    base_val = cur
                elif base_val != cur:
                    return None
                step += 1
            else:
                if step_nonletter:
                    step += 1
        return base_val

    candidates = []

    if seg_count == 2:
        for s1 in range(1, n):
            for e in e_candidates:
                for d in dir_candidates:
                    b1 = check_segment(0, s1, None, d, e)
                    if b1 is None:
                        continue
                    b2 = check_segment(s1, n, None, d, e)
                    if b2 is None:
                        continue
                    recon = encrypt_segmented_general(p, [s1], [b1, b2], step_nonletter, d, e)
                    if recon == c:
                        candidates.append(([s1], [b1, b2], d, e))
    elif seg_count == 3:
        for s1 in range(1, n - 1):
            for s2 in range(s1 + 1, n):
                for e in e_candidates:
                    for d in dir_candidates:
                        b1 = check_segment(0, s1, None, d, e)
                        if b1 is None:
                            continue
                        b2 = check_segment(s1, s2, None, d, e)
                        if b2 is None:
                            continue
                        b3 = check_segment(s2, n, None, d, e)
                        if b3 is None:
                            continue
                        recon = encrypt_segmented_general(p, [s1, s2], [b1, b2, b3], step_nonletter, d, e)
                        if recon == c:
                            candidates.append(([s1, s2], [b1, b2, b3], d, e))
    else:
        return []
    return candidates

def infer_params_str(plaintext: str, ciphertext: str, seg_count=None, step_nonletter=None) -> str:
    """
    由明文与密文反推出唯一参数，并返回标准答案串：
    'SEG=[...];DIR=±1;E=...;A=...;B=...' 或 '...;C=...'
    仅在 seg_count 与 step_nonletter 给定的族内搜索，枚举 E∈{0..5}, DIR∈{±1}
    """
    if seg_count is None or step_nonletter is None:
        raise ValueError('seg_count and step_nonletter must be provided for inference')
    cands = _infer_candidates_family(plaintext, ciphertext, seg_count, step_nonletter, e_candidates=range(0, 6), dir_candidates=[1, -1])
    if len(cands) != 1:
        raise ValueError(f'Non-unique or unsatisfied instance: found {len(cands)} candidates')
    boundaries, bases, d, e = cands[0]
    dir_str = '+1' if d == 1 else '-1'
    if seg_count == 2:
        return f'SEG=[{boundaries[0]}];DIR={dir_str};E={e};A={bases[0]};B={bases[1]}'
    elif seg_count == 3:
        return f'SEG=[{boundaries[0]},{boundaries[1]}];DIR={dir_str};E={e};A={bases[0]};B={bases[1]};C={bases[2]}'
    else:
        raise ValueError('Unsupported segment count')

def _random_plaintext(length: int, nonletters: int) -> str:
    """
    生成包含随机大写字母并插入空格或连字符的明文。
    """
    letters_count = length - nonletters
    pool = ''.join(random.choice(ALPHABET) for _ in range(letters_count))
    chars = list(pool)
    allowed = [' ', '-']
    for _ in range(nonletters):
        pos = random.randint(0, len(chars))
        chars.insert(pos, random.choice(allowed))
    return ''.join(chars).upper()

def _pick_boundaries(n: int, seg_count: int):
    if seg_count == 2:
        s1 = random.randint(1, n - 1)
        return [s1]
    elif seg_count == 3:
        s1 = random.randint(1, n - 2)
        s2 = random.randint(s1 + 1, n - 1)
        return [s1, s2]
    else:
        raise ValueError('seg_count must be 2 or 3')

def _segment_ranges(n: int, boundaries):
    starts = [0] + list(boundaries)
    ends = list(boundaries) + [n]
    return list(zip(starts, ends))

def gen_unique_instance() -> dict:
    """
    生成带唯一解的实例，族参数：
      - seg_count ∈ {2,3}
      - step_nonletter ∈ {True, False}
      - step_dir ∈ {+1, -1}
      - parity_extra E ∈ {0..5}
    输出字段：
      - plaintext, ciphertext, seg_count, step_nonletter, length
      - rule_desc：面向玩家的规则摘要
      - example_answer：答案格式样例（非真实答案）
    """
    for _ in range(2000):
        seg_count = random.choice([2, 2, 3])  # 略偏向两段
        step_nonletter = random.choice([True, False])
        step_dir = random.choice([1, -1])
        e = random.choice([0, 1, 2, 3, 4, 5])

        n = random.randint(12, 22)
        nonletters = random.choice([0, 0, 1, 1, 2, 2, 3])
        plaintext = _random_plaintext(n, nonletters)

        # 总体字母数量下限
        need_letters = 6 if seg_count == 2 else 8
        if sum(ch.isalpha() for ch in plaintext) < need_letters:
            continue

        success = False
        trials = 0
        while trials < 30 and not success:
            trials += 1
            # 选边界并做段内约束
            if seg_count == 2:
                # 留出空间保证每段至少有2个字母
                s1 = random.randint(2, n - 2)
                boundaries = [s1]
            else:
                s1 = random.randint(2, n - 3)
                s2 = random.randint(s1 + 1, n - 2)
                boundaries = [s1, s2]

            segs = _segment_ranges(n, boundaries)
            # 每段至少两字母
            if any(sum(plaintext[i].isalpha() for i in range(a, b)) < 2 for a, b in segs):
                continue

            # 若E>0，确保存在奇偶两类步位字母以识别E；并确保整体存在奇偶两类
            overall_even = 0
            overall_odd = 0
            identifiable_for_e = False
            for a, b in segs:
                even_c, odd_c, total_c = _segment_letter_parities(plaintext, a, b, step_nonletter)
                overall_even += even_c
                overall_odd += odd_c
                if even_c > 0 and odd_c > 0:
                    identifiable_for_e = True
            if e > 0:
                if not identifiable_for_e:
                    continue
                if overall_even == 0 or overall_odd == 0:
                    continue

            # 基位移
            if seg_count == 2:
                bases = [random.randint(0, 25), random.randint(0, 25)]
            else:
                bases = [random.randint(0, 25), random.randint(0, 25), random.randint(0, 25)]

            ciphertext = encrypt_segmented_general(plaintext, boundaries, bases, step_nonletter, step_dir, e)

            # 唯一性验证：在给定族内（seg_count, step_nonletter），枚举 E∈0..5 与 DIR∈{±1}
            cands = _infer_candidates_family(plaintext, ciphertext, seg_count, step_nonletter, e_candidates=range(0, 6), dir_candidates=[1, -1])
            target = (boundaries, bases, step_dir, e)
            if len(cands) == 1 and cands[0] == target:
                success = True
                # 规则摘要（不含生成与唯一性信息）
                seg_desc = '本题采用两段加密' if seg_count == 2 else '本题采用三段加密'
                step_desc = '步进规则为每处理一个字符步进一格包括非字母' if step_nonletter else '步进规则为仅在遇到字母时步进一格非字母不步进'
                dir_desc = '步进方向未知为正向每步加一或反向每步减一'
                e_desc = '此外当段内步次k为奇数时还会额外加E位移E取0到5之间的整数E的取值未知需由你推断'
                rule_desc = seg_desc + '，' + step_desc + '，' + dir_desc + '，' + e_desc

                # 示例为纯格式样例，非真实答案
                if seg_count == 2:
                    example_answer = 'SEG=[s1];DIR=+1;E=e;A=a;B=b'
                else:
                    example_answer = 'SEG=[s1,s2];DIR=+1;E=e;A=a;B=b;C=c'

                return {
                    'plaintext': plaintext,
                    'ciphertext': ciphertext,
                    'seg_count': seg_count,
                    'step_nonletter': step_nonletter,
                    'length': len(plaintext),
                    'rule_desc': rule_desc,
                    'example_answer': example_answer
                }
    raise RuntimeError('Failed to generate a unique-instance cipher with extended rules after many attempts')