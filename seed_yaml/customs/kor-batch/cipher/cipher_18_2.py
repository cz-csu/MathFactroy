# filename: cipher_18_6.py
import random
import string
from typing import List, Tuple, Dict


def rand_even_between(min_v: int, max_v: int) -> int:
    lo, hi = (min_v, max_v) if min_v <= max_v else (max_v, min_v)
    evens = [x for x in range(lo, hi + 1) if x % 2 == 0]
    if evens:
        return random.choice(evens)
    candidate = lo if lo % 2 == 0 else lo + 1
    if candidate <= hi:
        return candidate
    return hi if hi % 2 == 0 else hi - 1


def rand_choice(seq):
    return random.choice(seq)


def alphabet_id_to_desc(aid: int) -> str:
    if aid == 0:
        return '仅大写字母'
    elif aid == 1:
        return '大写字母与数字'
    elif aid == 2:
        return '去除元音的大写字母'
    return '仅大写字母'


def _alphabet_by_id(aid: int) -> str:
    if aid == 0:
        return string.ascii_uppercase
    elif aid == 1:
        return string.ascii_uppercase + string.digits
    elif aid == 2:
        vowels = set('AEIOU')
        return ''.join(ch for ch in string.ascii_uppercase if ch not in vowels)
    return string.ascii_uppercase


def gen_plaintext(min_len: int, max_len: int, alphabet_id: int) -> str:
    if min_len < 1:
        min_len = 1
    if max_len < min_len:
        max_len = min_len
    L = random.randint(min_len, max_len)
    alphabet = _alphabet_by_id(alphabet_id)
    return ''.join(random.choice(alphabet) for _ in range(L))


def str_len(s: str) -> int:
    return len(s)


def _rotate(pos: Tuple[int, int], n: int, direction: str) -> Tuple[int, int]:
    r, c = pos
    d = (direction or '').lower()
    if d in ('ccw', 'counterclockwise', 'anticlockwise'):
        return (n - 1 - c, r)
    elif d in ('cw', 'clockwise'):
        return (c, n - 1 - r)
    else:
        return (n - 1 - c, r)


def rotation_to_desc(rotation: str) -> str:
    return '逆时针' if (rotation or '').lower() in ('ccw', 'counterclockwise', 'anticlockwise') else '顺时针'


def rotation_rule_desc(rotation: str, n: int) -> str:
    rot = (rotation or '').lower()
    if rot in ('ccw', 'counterclockwise', 'anticlockwise'):
        return f'旋转规则为逆时针 将坐标(r, c)变换为(n-1-c, r) 其中n为{n}'
    else:
        return f'旋转规则为顺时针 将坐标(r, c)变换为(c, n-1-r) 其中n为{n}'


def generate_grille_holes(n: int, rotation: str = 'ccw') -> List[Tuple[int, int]]:
    if n % 2 != 0 or n < 2:
        raise ValueError('Grid size必须为不小于2的偶数')
    visited = set()
    orbits: List[List[Tuple[int, int]]] = []
    for r in range(n):
        for c in range(n):
            p = (r, c)
            if p in visited:
                continue
            orbit = []
            curr = p
            for _ in range(4):
                orbit.append(curr)
                curr = _rotate(curr, n, rotation)
            for q in orbit:
                visited.add(q)
            orbits.append(orbit)
    holes = [random.choice(orbit) for orbit in orbits]
    holes.sort(key=lambda rc: (rc[0], rc[1]))
    if len(holes) != (n * n) // 4:
        raise RuntimeError('生成孔集合失败')
    return holes


def _spiral_indices(n: int) -> Dict[Tuple[int, int], int]:
    top, left = 0, 0
    bottom, right = n - 1, n - 1
    order: Dict[Tuple[int, int], int] = {}
    idx = 0
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            order[(top, c)] = idx
            idx += 1
        top += 1
        for r in range(top, bottom + 1):
            order[(r, right)] = idx
            idx += 1
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                order[(bottom, c)] = idx
                idx += 1
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                order[(r, left)] = idx
                idx += 1
            left += 1
    return order


def reorder_holes(holes: List[Tuple[int, int]], n: int, order: str) -> List[Tuple[int, int]]:
    order_l = (order or '').lower()
    if order_l in ('row', 'row-major'):
        return sorted(holes, key=lambda rc: (rc[0], rc[1]))
    elif order_l in ('column', 'column-major', 'col'):
        return sorted(holes, key=lambda rc: (rc[1], rc[0]))
    elif order_l in ('spiral',):
        idx = _spiral_indices(n)
        return sorted(holes, key=lambda rc: idx[rc])
    else:
        return sorted(holes, key=lambda rc: (rc[0], rc[1]))


def present_holes(holes: List[Tuple[int, int]], base: int) -> str:
    if base not in (0, 1):
        base = 0
    items = []
    for r, c in holes:
        rr = r + base
        cc = c + base
        items.append(f"({rr}, {cc})")
    return "[" + ", ".join(items) + "]"


def read_order_to_desc(order: str) -> str:
    return '按列读出' if (order or '').lower() in ('column', 'column-major', 'col') else '按行读出'


def pass_order_to_desc(po: str) -> str:
    return '递增' if (po or '').lower() not in ('reverse',) else '递减'


def hole_order_to_desc(ho: str) -> str:
    ho_l = (ho or '').lower()
    if ho_l in ('row', 'row-major'):
        return '行优先'
    if ho_l in ('column', 'column-major', 'col'):
        return '列优先'
    if ho_l in ('spiral',):
        return '顺时针螺旋'
    return '行优先'


def coord_base_to_desc(base: int) -> str:
    return '以零为起点' if int(base) == 0 else '以一起点'


def opposite_order(order: str) -> str:
    o = (order or '').lower()
    if o in ('column', 'column-major', 'col'):
        return 'row-major'
    return 'column-major'


def _read_grid(grid: List[List[str]], order: str) -> str:
    n = len(grid)
    order_l = (order or '').lower()
    out = []
    if order_l in ('column', 'column-major', 'col'):
        for c in range(n):
            for r in range(n):
                out.append(grid[r][c])
    elif order_l in ('row', 'row-major'):
        for r in range(n):
            for c in range(n):
                out.append(grid[r][c])
    else:
        for c in range(n):
            for r in range(n):
                out.append(grid[r][c])
    return ''.join(out)


def get_blocks_num(total_len: int, n: int) -> int:
    cap = n * n
    if cap <= 0:
        return 0
    return (total_len + cap - 1) // cap


def _phase_sequence(start_phase: int, pass_order: str) -> List[int]:
    s = start_phase % 4
    if (pass_order or '').lower() in ('reverse',):
        return [(s - i) % 4 for i in range(4)]
    return [(s + i) % 4 for i in range(4)]


def _block_cipher(block_chars: List[str],
                  holes: List[Tuple[int, int]],
                  n: int,
                  rotation: str,
                  read_order: str,
                  start_phase: int,
                  pass_order: str) -> str:
    grid = [['' for _ in range(n)] for _ in range(n)]
    idx = 0
    seq = _phase_sequence(start_phase, pass_order)
    for s in seq:
        for (hr, hc) in holes:
            rr, cc = hr, hc
            for _ in range(s):
                rr, cc = _rotate((rr, cc), n, rotation)
            grid[rr][cc] = block_chars[idx]
            idx += 1
    return _read_grid(grid, read_order)


def compute_grille_cipher(plaintext: str,
                          holes: List[Tuple[int, int]],
                          block_size: int,
                          pad_char: str,
                          rotation: str = 'ccw',
                          read_order: str = 'column-major',
                          start_phase: int = 0,
                          pass_order: str = 'forward') -> str:
    n = int(block_size)
    if n <= 0 or n % 2 != 0:
        raise ValueError('block_size必须为正偶数')
    cap = n * n
    chars = list(plaintext)
    rem = len(chars) % cap
    if rem != 0:
        chars.extend([pad_char] * (cap - rem))
    out_parts = []
    for bstart in range(0, len(chars), cap):
        block = chars[bstart:bstart + cap]
        part = _block_cipher(block, holes, n, rotation, read_order, start_phase, pass_order)
        out_parts.append(part)
    return ''.join(out_parts)


def compute_grille_cipher_blocks(plaintext: str,
                                 holes: List[Tuple[int, int]],
                                 block_size: int,
                                 pad_char: str,
                                 rotation: str = 'ccw',
                                 read_order: str = 'column-major',
                                 start_phase: int = 0,
                                 pass_order: str = 'forward') -> List[str]:
    n = int(block_size)
    cap = n * n
    chars = list(plaintext)
    rem = len(chars) % cap
    if rem != 0:
        chars.extend([pad_char] * (cap - rem))
    parts = []
    for bstart in range(0, len(chars), cap):
        block = chars[bstart:bstart + cap]
        parts.append(_block_cipher(block, holes, n, rotation, read_order, start_phase, pass_order))
    return parts


def compute_grille_cipher_block_k(plaintext: str,
                                  holes: List[Tuple[int, int]],
                                  block_size: int,
                                  pad_char: str,
                                  rotation: str,
                                  read_order: str,
                                  k: int,
                                  start_phase: int = 0,
                                  pass_order: str = 'forward') -> str:
    parts = compute_grille_cipher_blocks(
        plaintext, holes, block_size, pad_char, rotation, read_order, start_phase, pass_order
    )
    if k < 1 or k > len(parts):
        raise ValueError('k不在块数量范围内')
    return parts[k - 1]


def read_scheme_to_desc(scheme: str, base_order: str) -> str:
    base = read_order_to_desc(base_order)
    sc = (scheme or '').lower()
    if sc in ('fixed',):
        return f'固定以{base}为基准'
    if sc in ('alt', 'alternate', 'alternating'):
        other = read_order_to_desc(opposite_order(base_order))
        return f'交替块读出 奇数块{base} 偶数块{other}'
    if sc in ('keyed',):
        other = read_order_to_desc(opposite_order(base_order))
        return f'键控块读出 基准{base}与相对{other}按公式切换 相对读出表示与基准相反的读出方式'
    return f'固定以{base}为基准'


def phase_rule_to_desc(rule: str) -> str:
    rc = (rule or '').lower()
    if rc in ('fixed',):
        return '起始相位固定'
    if rc in ('offset', 'increment'):
        return '起始相位随块号递增或递减后取模四'
    if rc in ('keyed',):
        return '起始相位按键控偏移规则取模四'
    return '起始相位固定'


def block_read_order_for(b: int, base_order: str, scheme: str, key: int) -> str:
    sc = (scheme or '').lower()
    if sc in ('fixed',):
        return base_order
    if sc in ('alt', 'alternate', 'alternating'):
        return base_order if (b % 2 == 1) else opposite_order(base_order)
    if sc in ('keyed',):
        v = (b + (key or 0)) % 2
        return base_order if v == 0 else opposite_order(base_order)
    return base_order


def block_start_phase_for(b: int, start_phase: int, rule: str, key: int, pass_order: str) -> int:
    rc = (rule or '').lower()
    if rc in ('fixed',):
        return start_phase % 4
    if rc in ('offset', 'increment'):
        if (pass_order or '').lower() in ('reverse',):
            return (start_phase - b) % 4
        else:
            return (start_phase + b) % 4
    if rc in ('keyed',):
        return (start_phase + (key % 4) * b) % 4
    return start_phase % 4


def compute_grille_cipher_adv(plaintext: str,
                              holes: List[Tuple[int, int]],
                              block_size: int,
                              pad_char: str,
                              rotation: str,
                              read_order: str,
                              start_phase: int,
                              pass_order: str,
                              read_scheme: str,
                              read_key: int,
                              phase_rule: str,
                              phase_key: int) -> str:
    n = int(block_size)
    if n <= 0 or n % 2 != 0:
        raise ValueError('block_size必须为正偶数')
    cap = n * n
    chars = list(plaintext)
    rem = len(chars) % cap
    if rem != 0:
        chars.extend([pad_char] * (cap - rem))
    out_parts = []
    total_blocks = len(chars) // cap
    for b in range(1, total_blocks + 1):
        bstart = (b - 1) * cap
        block = chars[bstart:bstart + cap]
        ro = block_read_order_for(b, read_order, read_scheme, read_key)
        sp = block_start_phase_for(b, start_phase, phase_rule, phase_key, pass_order)
        part = _block_cipher(block, holes, n, rotation, ro, sp, pass_order)
        out_parts.append(part)
    return ''.join(out_parts)


def compute_grille_cipher_block_k_adv(plaintext: str,
                                      holes: List[Tuple[int, int]],
                                      block_size: int,
                                      pad_char: str,
                                      rotation: str,
                                      read_order: str,
                                      start_phase: int,
                                      pass_order: str,
                                      read_scheme: str,
                                      read_key: int,
                                      phase_rule: str,
                                      phase_key: int,
                                      k: int) -> str:
    n = int(block_size)
    if n <= 0 or n % 2 != 0:
        raise ValueError('block_size必须为正偶数')
    cap = n * n
    chars = list(plaintext)
    rem = len(chars) % cap
    if rem != 0:
        chars.extend([pad_char] * (cap - rem))
    total_blocks = len(chars) // cap
    if k < 1 or k > total_blocks:
        raise ValueError('k不在块数量范围内')
    b = k
    bstart = (b - 1) * cap
    block = chars[bstart:bstart + cap]
    ro = block_read_order_for(b, read_order, read_scheme, read_key)
    sp = block_start_phase_for(b, start_phase, phase_rule, phase_key, pass_order)
    return _block_cipher(block, holes, n, rotation, ro, sp, pass_order)


def block_read_order_seq(blocks_num: int,
                         read_order: str,
                         read_scheme: str,
                         read_key: int) -> list:
    seq = []
    for b in range(1, int(blocks_num) + 1):
        ro = block_read_order_for(b, read_order, read_scheme, read_key)
        seq.append('C' if ro in ('column-major', 'column', 'col') else 'R')
    return seq


def validate_grille(holes: List[Tuple[int, int]], n: int, rotation: str) -> bool:
    seen = set()
    for (r, c) in holes:
        p = (r, c)
        orbit = []
        curr = p
        for _ in range(4):
            orbit.append(curr)
            curr = _rotate(curr, n, rotation)
        if len(set(orbit)) != 4:
            return False
        for q in orbit:
            if q in seen:
                return False
            seen.add(q)
    return len(seen) == n * n


def unique_read_phase(read_scheme: str, phase_rule: str) -> bool:
    sc = (read_scheme or '').lower()
    pr = (phase_rule or '').lower()
    return (sc in ('fixed', 'alt', 'alternate', 'alternating', 'keyed')) and (pr in ('fixed', 'offset', 'increment', 'keyed'))


def validate_read_order_seq(seq: list, blocks_num: int) -> bool:
    if not isinstance(seq, list):
        return False
    if len(seq) != int(blocks_num):
        return False
    for x in seq:
        if x not in ('R', 'C'):
            return False
    return True


def compute_read_key(total_len: int, block_size: int) -> int:
    return random.randint(0, 1)


def read_key_to_desc(read_scheme: str, read_key: int) -> str:
    """
    条件化说明：仅当读出方案为keyed时输出密钥与切换公式，否则明确声明不使用键控读出。
    """
    sc = (read_scheme or '').lower()
    if sc in ('keyed',):
        return f'键控读出以密钥s按公式b加s模二决定块读出方式 此处b为从1开始的块号 s为{read_key} 切换结果0为基准读出 1为相对读出'
    return '本题不使用键控读出密钥'


def phase_key_to_desc(phase_rule: str, phase_key: int) -> str:
    """
    条件化说明：仅当相位规则为keyed时给出phase_key，否则明确声明未使用键控偏移。
    """
    pr = (phase_rule or '').lower()
    if pr in ('keyed',):
        return f'其中phase_key为{phase_key}'
    return '本题未使用键控相位偏移'