# cipher_11_6.py
import random
from typing import List, Dict

ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def _shift_char(c: str, k: int) -> str:
    if 'A' <= c <= 'Z':
        idx = ord(c) - ord('A')
        nidx = (idx + k) % 26
        return chr(nidx + ord('A'))
    return c

def _shift_char_left(c: str, k: int) -> str:
    if 'A' <= c <= 'Z':
        idx = ord(c) - ord('A')
        nidx = (idx - k) % 26
        return chr(nidx + ord('A'))
    return c

def caesar_encrypt(text: str, shift: int) -> str:
    return ''.join(_shift_char(ch, shift) for ch in text)

def caesar_decrypt(text: str, shift: int) -> str:
    return ''.join(_shift_char_left(ch, shift) for ch in text)

def generate_upper_string(n: int) -> str:
    return ''.join(random.choice(ALPHABET) for _ in range(n))

def choose_wrap_pair() -> list:
    # 避免花括号以免文本转义复杂化
    pairs = [['[[', ']]'], ['<<', '>>'], ['((', '))']]
    return random.choice(pairs)

def _pred_char(ch: str) -> str:
    if ch == 'A':
        return 'Z'
    return chr(ord(ch) - 1)

def _succ_char(ch: str) -> str:
    if ch == 'Z':
        return 'A'
    return chr(ord(ch) + 1)

def transform_positions(text: str, is_even: bool, is_pred: bool) -> str:
    """
    位置从1开始计数
    is_even True 则处理偶数位 否则奇数位
    is_pred True 则取前驱 A视为Z 否则取后继 Z视为A
    仅对大写字母生效
    """
    out = []
    for i, ch in enumerate(text, start=1):
        target = (i % 2 == 0) if is_even else (i % 2 == 1)
        if target and 'A' <= ch <= 'Z':
            out.append(_pred_char(ch) if is_pred else _succ_char(ch))
        else:
            out.append(ch)
    return ''.join(out)

def _rotate(s: str, step: int, dir_right: bool) -> str:
    if not s:
        return s
    n = len(s)
    k = step % n
    if k == 0:
        return s
    if dir_right:
        return s[-k:] + s[:-k]
    else:
        return s[k:] + s[:k]

def mirror_alpha(s: str) -> str:
    """
    字母镜像 A<->Z B<->Y ... 非大写字母保持不变
    """
    out = []
    for ch in s:
        if 'A' <= ch <= 'Z':
            idx = ord(ch) - ord('A')
            out.append(chr(ord('Z') - idx))
        else:
            out.append(ch)
    return ''.join(out)

def block_transform(s: str, size: int, op: str) -> str:
    """
    将字符串按固定分组大小 size 切分 不足一组的尾组也参与变换
    op == 'rev' : 各组内反转
    op == 'rot1': 各组内循环右移1位
    """
    n = len(s)
    if size <= 0:
        return s
    out_chars: List[str] = []
    for i in range(0, n, size):
        block = s[i:i+size]
        if op == 'rev':
            out_chars.append(block[::-1])
        elif op == 'rot1':
            if len(block) <= 1:
                out_chars.append(block)
            else:
                out_chars.append(block[-1] + block[:-1])
        else:
            out_chars.append(block)
    return ''.join(out_chars)

def stride_reorder(s: str, step: int, offset: int) -> str:
    """
    步长收集重排：先收集从 offset 开始每隔 step 位的字符，再将其余字符按原相对顺序接在后面
    位置从1开始计数，即 offset 范围 1..step
    """
    n = len(s)
    if n == 0:
        return s
    offset0 = (offset - 1) % max(1, step)
    group1 = list(range(offset0, n, step))
    in_g1 = set(group1)
    group2 = [i for i in range(n) if i not in in_g1]
    order = group1 + group2
    return ''.join(s[i] for i in order)

def generate_ops(plen: int) -> Dict:
    """
    生成复合操作规范
    {
      'pos_transform': {'even': bool, 'pred': bool},
      'extra_steps': [
         {'type': 'mirror'},
         {'type': 'reverse'},
         {'type': 'rotate', 'dir': 'L'/'R', 'step': int},
         {'type': 'block', 'size': int, 'op': 'rev'/'rot1'},
         {'type': 'stride', 's': int, 'offset': int}
      ]  // 1~3 个，顺序即执行顺序
    }
    """
    even = bool(random.getrandbits(1))
    pred = bool(random.getrandbits(1))

    pool = ['reverse', 'rotate', 'mirror', 'block', 'stride']
    # 至少1步，最多3步
    extra_count = random.choice([1, 2, 3])
    chosen_types = random.sample(pool, k=extra_count)

    extras: List[Dict] = []
    for t in chosen_types:
        if t == 'rotate':
            if plen > 1:
                step = random.randint(1, max(1, min(7, plen - 1)))
                dir_right = bool(random.getrandbits(1))
                extras.append({'type': 'rotate', 'dir': 'R' if dir_right else 'L', 'step': step})
        elif t == 'reverse':
            extras.append({'type': 'reverse'})
        elif t == 'mirror':
            extras.append({'type': 'mirror'})
        elif t == 'block':
            if plen >= 2:
                size = random.randint(2, max(2, min(6, plen)))
                op = random.choice(['rev', 'rot1'])
                extras.append({'type': 'block', 'size': size, 'op': op})
        elif t == 'stride':
            if plen >= 2:
                s = random.randint(2, max(2, min(6, plen)))
                offset = random.randint(1, s)
                extras.append({'type': 'stride', 's': s, 'offset': offset})
    # 过滤可能产生的空项
    extras = [e for e in extras if e is not None]
    return {'pos_transform': {'even': even, 'pred': pred}, 'extra_steps': extras}

def render_ops_desc(ops_spec: Dict, shiftk: int) -> str:
    """
    按 ops_spec 与 shiftk 渲染可读步骤说明
    全中文 无英文引号 无花括号
    """
    lines: List[str] = []
    # 1 解密
    lines.append(f'1 首先按移位量进行解密 移位量为 {shiftk} 得到全大写字母字符串')
    # 2 奇偶位前驱后继替换
    even = ops_spec.get('pos_transform', {}).get('even', True)
    pred = ops_spec.get('pos_transform', {}).get('pred', True)
    pos_word = '偶数位置' if even else '奇数位置'
    dir_word = '前驱' if pred else '后继'
    lines.append(f'2 在解密结果中按位置从1开始计数 对{pos_word}的字母进行替换 使用{dir_word}规则 A的前驱视为Z Z的后继视为A 本步骤仅对大写字母生效')
    # 3 额外步骤
    idx = 3
    for st in ops_spec.get('extra_steps', []):
        t = st.get('type')
        if t == 'rotate':
            dir_word2 = '向右' if st.get('dir') == 'R' else '向左'
            step = int(st.get('step', 1))
            lines.append(f'{idx} 再将字符串整体{dir_word2}循环移动 {step} 位 边界按循环处理')
        elif t == 'reverse':
            lines.append(f'{idx} 再将字符串整体反转')
        elif t == 'mirror':
            lines.append(f'{idx} 再对所有大写字母做镜像替换 A与Z互换 B与Y互换 以此类推 非字母保持不变')
        elif t == 'block':
            size = int(st.get('size', 2))
            op = st.get('op', 'rev')
            if op == 'rev':
                lines.append(f'{idx} 再按分组大小 {size} 将字符串切分 各组内分别反转 不足一组的尾组也参与反转')
            else:
                lines.append(f'{idx} 再按分组大小 {size} 将字符串切分 各组内分别循环右移 1 位 不足一组的尾组也参与该操作')
        elif t == 'stride':
            s = int(st.get('s', 2))
            offset = int(st.get('offset', 1))
            lines.append(f'{idx} 再进行步长收集重排 步长为 {s} 偏移为 {offset} 即先收集从位置 {offset} 开始每隔 {s} 位的字符按顺序放到前面 然后将其余字符按原相对顺序接在后面')
        idx += 1
    return '\n'.join(lines)

def compute_result(ciphertext: str, shiftk: int, ops_spec: Dict, lwrap: str, rwrap: str) -> str:
    """
    完整流水线：
    1) 凯撒解密
    2) 奇偶位前驱或后继替换
    3) 依次应用额外步骤：rotate reverse mirror block stride
    4) 使用给定包裹符号包裹一次
    """
    # 1 解密
    pt = caesar_decrypt(ciphertext, shiftk)
    # 2 奇偶位替换
    even = ops_spec.get('pos_transform', {}).get('even', True)
    pred = ops_spec.get('pos_transform', {}).get('pred', True)
    s = transform_positions(pt, even, pred)
    # 3 额外步骤
    for st in ops_spec.get('extra_steps', []):
        t = st.get('type')
        if t == 'rotate':
            dir_right = st.get('dir') == 'R'
            step = int(st.get('step', 1))
            if len(s) > 0:
                s = _rotate(s, step, dir_right)
        elif t == 'reverse':
            s = s[::-1]
        elif t == 'mirror':
            s = mirror_alpha(s)
        elif t == 'block':
            size = int(st.get('size', 2))
            op = st.get('op', 'rev')
            s = block_transform(s, size, op)
        elif t == 'stride':
            step = int(st.get('s', 2))
            offset = int(st.get('offset', 1))
            s = stride_reorder(s, step, offset)
        else:
            # 未知类型忽略
            pass
    # 4 包裹
    return f'{lwrap}{s}{rwrap}'

# ---------- 唯一性验证模块 ----------
def _perm_block_indices(n: int, size: int, op: str) -> List[int]:
    idxs: List[int] = []
    for i in range(0, n, size):
        block = list(range(i, min(i + size, n)))
        if op == 'rev':
            block = list(reversed(block))
        elif op == 'rot1':
            if len(block) > 1:
                block = [block[-1]] + block[:-1]
        idxs.extend(block)
    return idxs

def _perm_stride_indices(n: int, s: int, offset: int) -> List[int]:
    offset0 = (offset - 1) % max(1, s)
    g1 = list(range(offset0, n, s))
    in_g1 = set(g1)
    g2 = [i for i in range(n) if i not in in_g1]
    return g1 + g2

def _is_perm(n: int, idxs: List[int]) -> bool:
    if len(idxs) != n:
        return False
    return sorted(idxs) == list(range(n))

def verify_uniqueness(ciphertext: str, shiftk: int, ops_spec: Dict, wrap_pair: List[str]) -> bool:
    """
    验证以下几点以保证唯一解：
    1) 所有步骤均为双射（置换或字母一一映射），不会引入歧义
    2) 长度与参数在合理范围，步长与偏移定义明确
    3) 包裹符号成对定义
    该函数仅做快速静态校验 不做暴力搜索 时间复杂度 O(n)
    """
    try:
        n = len(ciphertext)
        if n <= 0:
            return False
        if not isinstance(shiftk, int):
            return False
        if not (isinstance(wrap_pair, (list, tuple)) and len(wrap_pair) == 2):
            return False

        # 校验 pos_transform 参数
        pos = ops_spec.get('pos_transform', {})
        if not isinstance(pos.get('even', True), bool):
            return False
        if not isinstance(pos.get('pred', True), bool):
            return False

        # 针对每一步做双射校验
        for st in ops_spec.get('extra_steps', []):
            t = st.get('type')
            if t == 'rotate':
                if n == 0:
                    continue
                step = int(st.get('step', 1))
                # 任何循环位移均为置换
                if step < 0:
                    return False
            elif t == 'reverse':
                # 反转是置换
                continue
            elif t == 'mirror':
                # 字母镜像是 A-Z 之间的双射
                continue
            elif t == 'block':
                size = int(st.get('size', 2))
                if size <= 0:
                    return False
                op = st.get('op', 'rev')
                idxs = _perm_block_indices(n, size, op)
                if not _is_perm(n, idxs):
                    return False
            elif t == 'stride':
                s = int(st.get('s', 2))
                offset = int(st.get('offset', 1))
                if s <= 0:
                    return False
                idxs = _perm_stride_indices(n, s, offset)
                if not _is_perm(n, idxs):
                    return False
            else:
                # 未知类型则视为不安全
                return False

        # 额外进行一次计算确保管线可执行
        lwrap, rwrap = wrap_pair
        _ = compute_result(ciphertext, shiftk, ops_spec, lwrap, rwrap)

        return True
    except Exception:
        return False