# file: cipher_3_7.py
from typing import List, Dict, Any
import random
import re

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def _shift_char(ch: str, k: int) -> str:
    # 始终返回大写字母，非字母原样返回
    if 'A' <= ch <= 'Z':
        idx = ord(ch) - ord('A')
        return chr((idx + (k % 26)) % 26 + ord('A'))
    elif 'a' <= ch <= 'z':
        idx = ord(ch.upper()) - ord('A')
        return chr((idx + (k % 26)) % 26 + ord('A'))
        return ch
    else:
        return ch

def encrypt_caesar(text: str, shift: int) -> str:
    s = shift % 26
    return ''.join(_shift_char(ch, s) for ch in text)

def alt_shift(text: str, a: int, b: int) -> str:
    # 一基计数：奇数位加 a，偶数位加 b；仅字母移位，其余保持；返回全大写
    res: List[str] = []
    pos = 1
    for ch in text:
        if ch.isalpha():
            k = a if (pos % 2 == 1) else b
            res.append(_shift_char(ch.upper(), k))
        else:
            res.append(ch)
        pos += 1
    return ''.join(res)

def reverse_text(text: str) -> str:
    return text[::-1]

def reorder_segments(segments: List[str], order: List[int]) -> List[str]:
    # order 为 0 基下标的排列；需为严格的 0..n-1 排列
    n = len(segments)
    if len(order) != n or sorted(order) != list(range(n)):
        raise ValueError('invalid order permutation')
    return [segments[i] for i in order]

def rotate_string(text: str, r: int) -> str:
    if not text:
        return text
    n = len(text)
    r = r % n
    if r == 0:
        return text
    return text[-r:] + text[:-r]

def slice_rotate_each(text: str, r: int) -> str:
    # 对单段右环移 r 位（r 可超过段长，内部取模）
    return rotate_string(text, r)

def interleave_even_odd_total(text: str, mode: str) -> str:
    # 一基位置定义：
    # odd_first: 输出顺序为 1,3,5,... 再 2,4,6,...
    # even_first: 输出顺序为 2,4,6,... 再 1,3,5,...
    n = len(text)
    odds = [text[i] for i in range(n) if (i % 2 == 0)]  # 0,2,4,... => 1,3,5,...
    evens = [text[i] for i in range(n) if (i % 2 == 1)] # 1,3,5,... => 2,4,6,...
    if mode == 'odd_first':
        return ''.join(odds + evens)
    elif mode == 'even_first':
        return ''.join(evens + odds)
    else:
        raise ValueError('invalid interleave mode')

def gen_plaintexts(seg_num: int) -> List[str]:
    # 生成 seg_num 段大写字母明文；均为仅含 A-Z 的字符串
    pool = [
        'ORBIT', 'CHECK', 'VECTOR', 'LUNAR', 'EARTH', 'MARS', 'VENUS', 'SATURN',
        'NEPTUNE', 'JUPITER', 'PHOTON', 'SIGNAL', 'TELEMETRY', 'GALAXY',
        'MODULE', 'ROCKET', 'DELTA', 'OMEGA', 'ALPHA', 'BRAVO', 'CHARLIE',
        'QUANTUM', 'PLASMA', 'IONIC', 'COSMOS', 'PHASE', 'MAGNET',
        'AURORA', 'POLAR', 'SUNSPOT'
    ]
    res: List[str] = []
    if seg_num <= len(pool):
        choices = random.sample(pool, k=seg_num)
        res.extend(choices)
    else:
        choices = random.sample(pool, k=len(pool))
        res.extend(choices)
        while len(res) < seg_num:
            L = random.randint(4, 8)
            res.append(''.join(random.choice(ALPHABET) for _ in range(L)))
    return res

def _pick_nonzero_pair(a_range=(0,7), b_range=(0,7)) -> (int, int):
    a = random.randint(a_range[0], a_range[1])
    b = random.randint(b_range[0], b_range[1])
    if a == 0 and b == 0:
        # 保证交替移位不为全零
        a = 1
    return a, b

def gen_pipeline(seg_num: int, shift_base: int) -> List[Dict[str, Any]]:
    """
    生成规则流水线（顺序即执行顺序）：
    段内（至少三步：基础凯撒 + 交替移位 + 逆序或右环移之一；如两者皆选则按步骤顺序依次执行；多段必重排）：
      - {'type': 'caesar_each', 'k': int}
      - {'type': 'alt_shift_each', 'a': int, 'b': int}
      - {'type': 'reverse_each'} 与/或 {'type': 'slice_rotate_each', 'r': int}
      - {'type': 'reorder', 'order': [int,...]}  # 0 基（seg_num > 1 时必有）
    整体（至少两种不同变换，按步骤顺序执行）：
      - {'type': 'concat'}
      - {'type': 'caesar_total', 'k': int}
      - {'type': 'rotate_total', 'r': int}
      - {'type': 'interleave_total', 'mode': 'odd_first' 或 'even_first'}
    """
    ops: List[Dict[str, Any]] = []

    # 1) 每段基础凯撒移位（强制）
    k1 = shift_base % 26
    if k1 == 0:
        k1 = 3
    ops.append({'type': 'caesar_each', 'k': k1})

    # 2) 交替移位（强制，a 与 b 至少一个非零）
    a, b = _pick_nonzero_pair()
    ops.append({'type': 'alt_shift_each', 'a': a, 'b': b})

    # 3) 逆序或分段右环移，至少一个；可能两者皆选
    take_reverse = (random.random() < 0.5)
    take_rotate_each = (random.random() < 0.5)
    if not (take_reverse or take_rotate_each):
        take_reverse = True
    if take_reverse:
        ops.append({'type': 'reverse_each'})
    if take_rotate_each:
        r_each = random.randint(1, 3)
        ops.append({'type': 'slice_rotate_each', 'r': r_each})

    # 4) 段重排（seg_num > 1 时强制）
    if seg_num > 1:
        order = list(range(seg_num))
        random.shuffle(order)
        # 避免恒等重排
        if all(order[i] == i for i in range(seg_num)):
            if seg_num >= 2:
                order[0], order[1] = order[1], order[0]
        ops.append({'type': 'reorder', 'order': order})

    # 5) 拼接（必有且仅一次）
    ops.append({'type': 'concat'})

    # 6) 整体后处理（至少两种不同类型，按步骤顺序执行）
    global_ops: List[Dict[str, Any]] = []
    if random.random() < 0.8:
        k2 = random.randint(1, 25)
        global_ops.append({'type': 'caesar_total', 'k': k2})
    if random.random() < 0.9:
        r = random.randint(1, 8)
        global_ops.append({'type': 'rotate_total', 'r': r})
    if random.random() < 0.7:
        mode = 'odd_first' if random.random() < 0.5 else 'even_first'
        global_ops.append({'type': 'interleave_total', 'mode': mode})

    # 去重类型，确保至少两种
    seen = set()
    filtered = []
    for op in global_ops:
        t = op['type']
        if t not in seen:
            filtered.append(op)
            seen.add(t)
    if len(filtered) < 2:
        if 'rotate_total' not in seen:
            filtered.append({'type': 'rotate_total', 'r': random.randint(1, 8)})
            seen.add('rotate_total')
        extra_candidates = []
        if 'caesar_total' not in seen:
            extra_candidates.append({'type': 'caesar_total', 'k': random.randint(1, 25)})
        if 'interleave_total' not in seen:
            extra_candidates.append({'type': 'interleave_total', 'mode': ('odd_first' if random.random() < 0.5 else 'even_first')})
        if extra_candidates:
            filtered.append(random.choice(extra_candidates))

    ops.extend(filtered)
    return ops

def apply_pipeline(segments: List[str], pipeline: List[Dict[str, Any]]) -> str:
    # 根据流水线执行全部步骤，返回最终连续密文；返回值仅含大写字母
    segs = [s for s in segments]
    combined: str = ''
    concatenated = False

    for op in pipeline:
        t = op.get('type')
        if t == 'caesar_each':
            k = int(op['k'])
            segs = [encrypt_caesar(s, k) for s in segs]
        elif t == 'alt_shift_each':
            a = int(op['a']); b = int(op['b'])
            segs = [alt_shift(s, a, b) for s in segs]
        elif t == 'reverse_each':
            segs = [reverse_text(s) for s in segs]
        elif t == 'slice_rotate_each':
            r_each = int(op['r'])
            segs = [slice_rotate_each(s, r_each) for s in segs]
        elif t == 'reorder':
            order = list(map(int, op['order']))
            segs = reorder_segments(segs, order)
        elif t == 'concat':
            combined = ''.join(segs)
            concatenated = True
        elif t == 'caesar_total':
            if not concatenated:
                combined = ''.join(segs)
                concatenated = True
            combined = encrypt_caesar(combined, int(op['k']))
        elif t == 'rotate_total':
            if not concatenated:
                combined = ''.join(segs)
                concatenated = True
            combined = rotate_string(combined, int(op['r']))
        elif t == 'interleave_total':
            if not concatenated:
                combined = ''.join(segs)
                concatenated = True
            combined = interleave_even_odd_total(combined, str(op['mode']))
        else:
            raise ValueError(f'unknown op type: {t}')

    if not concatenated:
        combined = ''.join(segs)
    return combined

def compute_mid(segments: List[str], pipeline: List[Dict[str, Any]]) -> str:
    # 计算拼接步骤完成后的中间串（concat 之后，整体操作之前）
    segs = [s for s in segments]
    for op in pipeline:
        t = op.get('type')
        if t == 'caesar_each':
            segs = [encrypt_caesar(s, int(op['k'])) for s in segs]
        elif t == 'alt_shift_each':
            segs = [alt_shift(s, int(op['a']), int(op['b'])) for s in segs]
        elif t == 'reverse_each':
            segs = [reverse_text(s) for s in segs]
        elif t == 'slice_rotate_each':
            segs = [slice_rotate_each(s, int(op['r'])) for s in segs]
        elif t == 'reorder':
            segs = reorder_segments(segs, list(map(int, op['order'])))
        elif t == 'concat':
            return ''.join(segs)
        else:
            # 略过整体操作（concat 之后的操作不影响中间串）
            continue
    return ''.join(segs)

def _format_order_cn(order: List[int]) -> str:
    # 将 0 基顺序转为中文展示的一基序号
    return ' '.join(str(i + 1) for i in order)

def format_steps_cn(pipeline: List[Dict[str, Any]]) -> str:
    # 以中文描述流水线的每一步（顺序即执行顺序）
    parts: List[str] = []
    idx = 1
    for op in pipeline:
        t = op.get('type')
        if t == 'caesar_each':
            parts.append(f'步骤{idx} 对每段执行凯撒移位{int(op["k"])}位')
        elif t == 'alt_shift_each':
            parts.append(f'步骤{idx} 对每段按奇位加{int(op["a"])}偶位加{int(op["b"])}的交替移位')
        elif t == 'reverse_each':
            parts.append(f'步骤{idx} 将每段整体逆序')
        elif t == 'slice_rotate_each':
            parts.append(f'步骤{idx} 将每段整体右环移{int(op["r"])}位')
        elif t == 'reorder':
            parts.append(f'步骤{idx} 将各段按序号{_format_order_cn(list(map(int, op["order"])))}重新排序')
        elif t == 'concat':
            parts.append(f'步骤{idx} 将各段按当前顺序直接拼接为一条字符串')
        elif t == 'caesar_total':
            parts.append(f'步骤{idx} 对拼接后的整体执行凯撒移位{int(op["k"])}位')
        elif t == 'rotate_total':
            parts.append(f'步骤{idx} 将拼接后的整体右环移{int(op["r"])}位')
        elif t == 'interleave_total':
            mode = str(op.get('mode'))
            if mode == 'odd_first':
                parts.append(f'步骤{idx} 将拼接后的整体按奇位先取再偶位的顺序交错重排')
            elif mode == 'even_first':
                parts.append(f'步骤{idx} 将拼接后的整体按偶位先取再奇位的顺序交错重排')
            else:
                parts.append(f'步骤{idx} 进行交错重排')
        else:
            parts.append(f'步骤{idx} 未知操作')
        idx += 1
    return '；'.join(parts)

def is_pipeline_invertible(pipeline: List[Dict[str, Any]]) -> bool:
    # 所有定义的操作在给定参数下均可逆，因此整体可逆
    invertible_types = {
        'caesar_each', 'alt_shift_each', 'reverse_each', 'slice_rotate_each',
        'reorder', 'concat', 'caesar_total', 'rotate_total', 'interleave_total'
    }
    for op in pipeline:
        if op.get('type') not in invertible_types:
            return False
    return True

def _is_all_upper_letters(s: str) -> bool:
    # 严格校验：仅允许 A-Z 的大写字母，至少一个字符
    return isinstance(s, str) and bool(re.fullmatch(r'[A-Z]+', s))

def validate_pipeline(ans: str, plaintexts: List[str], pipeline: List[Dict[str, Any]]) -> bool:
    try:
        calc = apply_pipeline(plaintexts, pipeline)
        return _is_all_upper_letters(ans) and ans == calc
    except Exception:
        return False

def validate_mid(ans: str, plaintexts: List[str], pipeline: List[Dict[str, Any]]) -> bool:
    try:
        mid = compute_mid(plaintexts, pipeline)
        return _is_all_upper_letters(ans) and ans == mid
    except Exception:
        return False

def validate_all(ans: str, plaintexts: List[str], pipeline: List[Dict[str, Any]]) -> bool:
    # 最终严格校验：流水线可逆 + 结果匹配 + 格式合法
    try:
        if not is_pipeline_invertible(pipeline):
            return False
        calc = apply_pipeline(plaintexts, pipeline)
        if not (_is_all_upper_letters(ans) and ans == calc):
            return False
        return True
    except Exception:
        return False

def validate_unique(ans: str, plaintexts: List[str], pipeline: List[Dict[str, Any]]) -> bool:
    # 显式唯一性验证：在可逆流水线下，按给定参数计算的结果唯一且与答案一致
    try:
        if not is_pipeline_invertible(pipeline):
            return False
        calc = apply_pipeline(plaintexts, pipeline)
        return _is_all_upper_letters(ans) and (ans == calc)
    except Exception:
        return False

def wrap_brackets(s: str) -> str:
    # 将纯密文包装为 [[TEXT]]，不引入多余引号或大括号
    return f'[[{s}]]'

def extract_brackets(wrapped: str) -> str:
    # 从 [[TEXT]] 提取 TEXT；若格式不合法返回空串使验证失败
    if isinstance(wrapped, str):
        m = re.fullmatch(r'\[\[([A-Z]+)\]\]', wrapped)
        if m:
            return m.group(1)
    return ''