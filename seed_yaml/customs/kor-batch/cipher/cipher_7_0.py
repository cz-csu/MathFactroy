# filename: cipher_7_0.py
import random
from typing import List, Tuple, Dict

ALPHABET_NO_J = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'  # 25 letters used in grids
ALPHABET_WITH_J = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'  # for random text generation


def _build_grids() -> List[List[List[str]]]:
    """
    Construct the 8 cipher grids (5x5 each, J excluded).
    Grid5 == Grid0, Grid6 == Grid1, Grid7 == Grid2.
    """
    grid0 = [
        ['P', 'H', 'I', 'L', 'S'],
        ['A', 'B', 'C', 'D', 'E'],
        ['F', 'G', 'K', 'M', 'N'],
        ['O', 'Q', 'R', 'T', 'U'],
        ['V', 'W', 'X', 'Y', 'Z'],
    ]
    grid1 = [
        ['V', 'W', 'X', 'Y', 'Z'],
        ['P', 'H', 'I', 'L', 'S'],
        ['A', 'B', 'C', 'D', 'E'],
        ['F', 'G', 'K', 'M', 'N'],
        ['O', 'Q', 'R', 'T', 'U'],
    ]
    grid2 = [
        ['O', 'Q', 'R', 'T', 'U'],
        ['V', 'W', 'X', 'Y', 'Z'],
        ['P', 'H', 'I', 'L', 'S'],
        ['A', 'B', 'C', 'D', 'E'],
        ['F', 'G', 'K', 'M', 'N'],
    ]
    grid3 = [
        ['F', 'G', 'K', 'M', 'N'],
        ['O', 'Q', 'R', 'T', 'U'],
        ['V', 'W', 'X', 'Y', 'Z'],
        ['P', 'H', 'I', 'L', 'S'],
        ['A', 'B', 'C', 'D', 'E'],
    ]
    grid4 = [
        ['A', 'B', 'C', 'D', 'E'],
        ['F', 'G', 'K', 'M', 'N'],
        ['O', 'Q', 'R', 'T', 'U'],
        ['V', 'W', 'X', 'Y', 'Z'],
        ['P', 'H', 'I', 'L', 'S'],
    ]
    grid5 = [row[:] for row in grid0]
    grid6 = [row[:] for row in grid1]
    grid7 = [row[:] for row in grid2]
    return [grid0, grid1, grid2, grid3, grid4, grid5, grid6, grid7]


_GRIDS = _build_grids()


def _pos_map_for_grid(grid: List[List[str]]) -> dict:
    """Create a mapping from letter to (row, col) for the given grid."""
    mapping = {}
    for r in range(5):
        for c in range(5):
            mapping[grid[r][c]] = (r, c)
    return mapping


def _sanitize_text(text: str) -> str:
    """Uppercase and keep only A-Z characters."""
    if not text:
        return ''
    return ''.join(ch for ch in text.upper() if ch.isalpha())


def _dir_vec(direction: str) -> Tuple[int, int]:
    """
    Map direction code to (dr, dc):
    'rd' 右下, 'ru' 右上, 'ld' 左下, 'lu' 左上
    """
    if direction == 'rd':
        return (1, 1)
    if direction == 'ru':
        return (-1, 1)
    if direction == 'ld':
        return (1, -1)
    if direction == 'lu':
        return (-1, -1)
    # fallback
    return (1, 1)


def _move_in_grid(grid: List[List[str]],
                  pos_map: dict,
                  ch: str,
                  direction: str,
                  step: int,
                  mirror_mode: str,
                  inverse: bool = False) -> str:
    """
    Core single-char transform in one grid:
    - shift along diagonal 'direction' by 'step' (inverse reverses direction)
    - then apply mirror_mode in {'none','row','col'}:
      row: r -> 4 - r; col: c -> 4 - c
    """
    r, c = pos_map[ch]
    dr, dc = _dir_vec(direction)
    if inverse:
        dr, dc = -dr, -dc
    r2 = (r + dr * step) % 5
    c2 = (c + dc * step) % 5
    if mirror_mode == 'row':
        r2 = 4 - r2
    elif mirror_mode == 'col':
        c2 = 4 - c2
    return grid[r2][c2]


def cipher_encrypt(text: str, block_size: int) -> str:
    """
    Baseline encrypt per the fixed 8-grid rule, right-down shift by 1, J passes unchanged.
    Maintained for backward compatibility.
    """
    pt = _sanitize_text(text)
    if not pt:
        return ''
    blocks = [pt[i:i + block_size] for i in range(0, len(pt), block_size)]
    out_blocks: List[str] = []
    for b_idx, block in enumerate(blocks):
        grid = _GRIDS[b_idx % 8]
        pos_map = _pos_map_for_grid(grid)
        enc = []
        for ch in block:
            if ch == 'J':
                enc.append('J')
            else:
                enc.append(_move_in_grid(grid, pos_map, ch, 'rd', 1, 'none', inverse=False))
        out_blocks.append(''.join(enc))
    return ''.join(out_blocks)


def cipher_decrypt(text: str, block_size: int) -> str:
    """
    Baseline decrypt per the fixed 8-grid rule, inverse of right-down shift by 1, J passes unchanged.
    Maintained for backward compatibility.
    """
    ct = _sanitize_text(text)
    if not ct:
        return ''
    blocks = [ct[i:i + block_size] for i in range(0, len(ct), block_size)]
    out_blocks: List[str] = []
    for b_idx, block in enumerate(blocks):
        grid = _GRIDS[b_idx % 8]
        pos_map = _pos_map_for_grid(grid)
        dec = []
        for ch in block:
            if ch == 'J':
                dec.append('J')
            else:
                dec.append(_move_in_grid(grid, pos_map, ch, 'rd', 1, 'none', inverse=True))
        out_blocks.append(''.join(dec))
    return ''.join(out_blocks)


def gen_random_text(length: int, include_j: bool = True) -> str:
    """
    Generate a random uppercase string of given length.
    - If include_j is True, letters are drawn from A-Z (including J).
    - Otherwise, letters are drawn from the 25-letter grid alphabet (excluding J).
    """
    if length <= 0:
        return ''
    alphabet = ALPHABET_WITH_J if include_j else ALPHABET_NO_J
    return ''.join(random.choice(alphabet) for _ in range(length))


def grid_description() -> str:
    """
    Return a compact single-line description of the 8 grids.
    Format: G0 rows joined by '/', grids separated by '; '.
    No quotes are included to comply with desc constraints.
    """
    parts = []
    for gi, grid in enumerate(_GRIDS):
        rows = [''.join(row) for row in grid]
        parts.append(f'G{gi} ' + '/'.join(rows))
    return '; '.join(parts)


def _random_nontrivial_rotate(block_size: int) -> int:
    """
    Return a small rotation amount for group-level cyclic right shift.
    0..min(3, block_size-1).
    """
    if block_size <= 1:
        return 0
    return random.choice(list(range(0, min(4, block_size))))


def make_rule_profile(block_size: int) -> Dict[str, object]:
    """
    Create a randomized rule profile:
    - grid_order: a permutation of [0..7]
    - dir_seq: a sequence of directions, length 1..3, elements in {'rd','ru','ld','lu'}
    - step_seq: a sequence of steps, length 1..2, each in {1,2}
    - mirror_seq: a sequence in {'none','row','col'}, length 1..2
    - rotate_seq: a sequence of right-rotation amounts per group, length 1..2
    - j_mode: 'pass' or 'merge_to_I'
    """
    grid_order = list(range(8))
    random.shuffle(grid_order)

    directions_pool = ['rd', 'ru', 'ld', 'lu']
    dir_len = random.choice([1, 2, 3])
    dir_seq = random.sample(directions_pool, k=dir_len)

    step_len = random.choice([1, 2])
    step_seq = [random.choice([1, 2]) for _ in range(step_len)]

    mirror_len = random.choice([1, 2])
    mirror_seq = [random.choice(['none', 'row', 'col']) for _ in range(mirror_len)]

    rotate_len = random.choice([1, 2])
    rotate_seq = [_random_nontrivial_rotate(block_size) for _ in range(rotate_len)]

    j_mode = random.choice(['pass', 'merge_to_I'])

    return {
        'grid_order': grid_order,
        'dir_seq': dir_seq,
        'step_seq': step_seq,
        'mirror_seq': mirror_seq,
        'rotate_seq': rotate_seq,
        'j_mode': j_mode,
        'block_size': block_size,
    }


def _rotate_right(s: str, k: int) -> str:
    if not s:
        return s
    n = len(s)
    k = k % n if n > 0 else 0
    if k == 0:
        return s
    return s[-k:] + s[:-k]


def _rotate_left(s: str, k: int) -> str:
    if not s:
        return s
    n = len(s)
    k = k % n if n > 0 else 0
    if k == 0:
        return s
    return s[k:] + s[:k]


def cipher_encrypt_profile(text: str, block_size: int, profile: Dict[str, object]) -> str:
    """
    Encrypt text according to the given profile.
    Pipeline per group:
    1) J handling: 'pass' keeps J unchanged; 'merge_to_I' turns J into I before shifting.
    2) For each block, pick:
       grid = _GRIDS[grid_order[b_idx % len(grid_order)]]
       direction = dir_seq[b_idx % len(dir_seq)]
       step = step_seq[b_idx % len(step_seq)]
       mirror_mode = mirror_seq[b_idx % len(mirror_seq)]
       rotate_k = rotate_seq[b_idx % len(rotate_seq)]
    3) For each char in block: diagonal shift -> mirror
    4) After whole block processed: cyclic right rotate by rotate_k
    """
    pt = _sanitize_text(text)
    if not pt:
        return ''
    j_mode = profile.get('j_mode', 'pass')
    grid_order: List[int] = profile.get('grid_order', list(range(8)))
    dir_seq: List[str] = profile.get('dir_seq', ['rd'])
    step_seq: List[int] = profile.get('step_seq', [1])
    mirror_seq: List[str] = profile.get('mirror_seq', ['none'])
    rotate_seq: List[int] = profile.get('rotate_seq', [0])

    if j_mode == 'merge_to_I':
        pt = pt.replace('J', 'I')

    blocks = [pt[i:i + block_size] for i in range(0, len(pt), block_size)]
    out_blocks: List[str] = []
    for b_idx, block in enumerate(blocks):
        gidx = grid_order[b_idx % len(grid_order)]
        grid = _GRIDS[gidx]
        pos_map = _pos_map_for_grid(grid)
        direction = dir_seq[b_idx % len(dir_seq)]
        step = step_seq[b_idx % len(step_seq)]
        mirror_mode = mirror_seq[b_idx % len(mirror_seq)]
        rotate_k = rotate_seq[b_idx % len(rotate_seq)]

        enc_chars = []
        for ch in block:
            if j_mode == 'pass' and ch == 'J':
                enc_chars.append('J')
            else:
                enc_chars.append(_move_in_grid(grid, pos_map, ch, direction, step, mirror_mode, inverse=False))
        enc_block = ''.join(enc_chars)
        enc_block = _rotate_right(enc_block, rotate_k)
        out_blocks.append(enc_block)
    return ''.join(out_blocks)


def cipher_decrypt_profile(text: str, block_size: int, profile: Dict[str, object]) -> str:
    """
    Decrypt text according to the given profile (exact inverse of encryption pipeline).
    Pipeline per group:
    1) For each block, pick same grid/direction/step/mirror/rotate as encryption.
    2) Inverse group rotation first: cyclic left rotate by rotate_k
    3) For each char: apply inverse mirror (mirror is self-inverse) by same mode, then inverse diagonal shift.
    4) If j_mode is 'merge_to_I', original Js are not recovered.
       题目生成阶段在 j_mode 为 merge_to_I 时不生成含 J 的随机文本 与说明保持一致。
    """
    ct = _sanitize_text(text)
    if not ct:
        return ''
    j_mode = profile.get('j_mode', 'pass')
    grid_order: List[int] = profile.get('grid_order', list(range(8)))
    dir_seq: List[str] = profile.get('dir_seq', ['rd'])
    step_seq: List[int] = profile.get('step_seq', [1])
    mirror_seq: List[str] = profile.get('mirror_seq', ['none'])
    rotate_seq: List[int] = profile.get('rotate_seq', [0])

    blocks = [ct[i:i + block_size] for i in range(0, len(ct), block_size)]
    out_blocks: List[str] = []
    for b_idx, block in enumerate(blocks):
        gidx = grid_order[b_idx % len(grid_order)]
        grid = _GRIDS[gidx]
        pos_map = _pos_map_for_grid(grid)
        direction = dir_seq[b_idx % len(dir_seq)]
        step = step_seq[b_idx % len(step_seq)]
        mirror_mode = mirror_seq[b_idx % len(mirror_seq)]
        rotate_k = rotate_seq[b_idx % len(rotate_seq)]

        block_unrot = _rotate_left(block, rotate_k)

        dec_chars = []
        for ch in block_unrot:
            if j_mode == 'pass' and ch == 'J':
                dec_chars.append('J')
            else:
                r, c = pos_map[ch]
                if mirror_mode == 'row':
                    r = 4 - r
                elif mirror_mode == 'col':
                    c = 4 - c
                dr, dc = _dir_vec(direction)
                r2 = (r - dr * step) % 5
                c2 = (c - dc * step) % 5
                dec_chars.append(grid[r2][c2])

        out_blocks.append(''.join(dec_chars))
    return ''.join(out_blocks)


def _dir_name_cn(direction: str) -> str:
    return {
        'rd': '右下',
        'ru': '右上',
        'ld': '左下',
        'lu': '左上',
    }.get(direction, '右下')


def _mirror_name_cn(mode: str) -> str:
    return {
        'none': '不镜像',
        'row': '按行镜像',
        'col': '按列镜像',
    }.get(mode, '不镜像')


def grid_profile_description(profile: Dict[str, object]) -> str:
    """
    Produce a human-readable Chinese description summarizing:
    - the 8 grids content
    - grid using order
    - direction and step sequences
    - mirror sequence
    - group-level cyclic right-rotation sequence
    - J handling mode
    - and a concise pipeline explanation with disambiguation:
      所有序列均按分组索引循环取用 分组内全字符使用同一组参数 不按字符变化
    """
    grid_text = []
    for gi, grid in enumerate(_GRIDS):
        rows = [''.join(row) for row in grid]
        grid_text.append(f'G{gi} ' + '/'.join(rows))
    grids_desc = '; '.join(grid_text)

    grid_order: List[int] = profile.get('grid_order', list(range(8)))
    dir_seq: List[str] = profile.get('dir_seq', ['rd'])
    step_seq: List[int] = profile.get('step_seq', [1])
    mirror_seq: List[str] = profile.get('mirror_seq', ['none'])
    rotate_seq: List[int] = profile.get('rotate_seq', [0])
    j_mode = profile.get('j_mode', 'pass')

    order_desc = ' '.join([f'G{idx}' for idx in grid_order])
    dirs_desc = ' '.join([_dir_name_cn(d) for d in dir_seq])
    steps_desc = ' '.join([str(s) for s in step_seq])
    mirror_desc = ' '.join([_mirror_name_cn(m) for m in mirror_seq])
    rotate_desc = ' '.join([str(k) for k in rotate_seq])
    j_desc = '保持不变' if j_mode == 'pass' else '与 I 合并 视为 I 且本题给出的明文与密文均不包含 J'

    pipeline = '处理流程为 先对每个字符进行对角移动 越界从另一侧回到网格 随后按镜像序列在行或列上做镜像 最后对分组整体按循环右移序列进行循环右移'
    disamb = '各序列均按分组索引循环取用 第一个分组使用各序列第一项 第二个分组使用各序列第二项 超出长度则从头循环 每个分组内的所有字符使用同一组参数 不按字符变化'

    return (
        f'共有 8 个 5×5 网格 为 {grids_desc} 。'
        f'分组使用的网格按顺序循环为 {order_desc} 。'
        f'移动方向按序列循环为 {dirs_desc} 步长按序列循环为 {steps_desc} 。'
        f'镜像模式按序列循环为 {mirror_desc} 分组循环右移步数按序列循环为 {rotate_desc} 。'
        f'字母 J 的处理方式为 {j_desc} 。{pipeline} 。{disamb} 。'
    )