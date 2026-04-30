# filename: cipher_9_7.py
import random
import string
from typing import List, Dict, Any, Tuple


def generate_plaintext(n: int) -> str:
    """
    Generate an uppercase plaintext string of length n composed of A-Z.
    """
    if n <= 0:
        raise ValueError("generate_plaintext: n must be positive")
    letters = string.ascii_uppercase
    return ''.join(random.choice(letters) for _ in range(n))


def _caesar_shift(ch: str, shift: int, direction: str) -> str:
    """
    Shift a single uppercase letter ch by shift steps in the given direction.
    direction: 'LEFT' means shift backward, 'RIGHT' means shift forward.
    """
    if not ch.isalpha():
        return ch
    base = ord('A')
    offset = ord(ch.upper()) - base
    s = (-shift) % 26 if direction.upper() == 'LEFT' else (shift % 26)
    new_offset = (offset + s) % 26
    return chr(base + new_offset)


def _random_split_with_min(total: int, k: int, min_each: int) -> List[int]:
    """
    Split 'total' into k positive integers, each at least min_each.
    """
    if k * min_each > total:
        raise ValueError("random split impossible with given constraints")
    remainder = total - k * min_each
    parts = [min_each] * k
    for _ in range(remainder):
        idx = random.randrange(k)
        parts[idx] += 1
    random.shuffle(parts)
    return parts


def _choose_transpose_width(n: int) -> int:
    """
    Choose a transpose width for columnar transposition.
    Keep it between 3 and min(8, n-1) to avoid trivial identities and enlarge variety.
    """
    hi = min(8, max(4, n - 1))  # at least 4 if possible
    lo = 3
    if hi < lo:
        hi = max(lo, 3)
    if lo > hi:
        lo = hi
    return random.randint(lo, hi)


def generate_cipher_plan(p_len: int) -> Dict[str, Any]:
    """
    Generate a randomized two-pass plan:
      Pass 1: Multi-segment rotational Caesar rules.
      Pass 2: Columnar transposition with width and mode.
    """
    if p_len < 12:
        raise ValueError("p_len must be at least 12")
    # decide segment count
    if p_len < 18:
        seg_num = 2
    else:
        seg_num = 2 if random.random() < 0.5 else 3

    # minimal length per segment
    min_each = 6
    lengths = _random_split_with_min(p_len, seg_num, min_each)

    segments = []
    start = 0
    for seg_len in lengths:
        max_period = min(6, seg_len // 2)
        period = random.randint(2, max(2, max_period))
        increment_mode = 'ARITH' if random.random() < 0.6 else 'CONST'
        step = random.randint(1, 3)

        r = random.random()
        if r < 0.5:
            direction_mode = 'CONST'
            direction = 'LEFT' if random.random() < 0.5 else 'RIGHT'
        elif r < 0.75:
            direction_mode = 'ALT_START_LEFT'
            direction = None
        else:
            direction_mode = 'ALT_START_RIGHT'
            direction = None

        seg = {
            'start': start,
            'length': seg_len,
            'period': period,  # interpreted as block size in pass description
            'increment_mode': increment_mode,
            'step': step,
            'direction_mode': direction_mode
        }
        if direction_mode == 'CONST':
            seg['direction'] = direction  # LEFT or RIGHT
        segments.append(seg)
        start += seg_len

    # Pass 2: columnar transposition parameters
    width = _choose_transpose_width(p_len)
    mode = random.choice(['DOWN', 'UP', 'ZIGZAG'])

    plan = {
        'segments': segments,
        'transpose': {
            'width': width,
            'mode': mode
        }
    }
    return plan


def _iter_blocks(start: int, seg_len: int, period: int) -> List[Tuple[int, int]]:
    """
    Produce (block_start, block_end) within [start, start+seg_len) by block size 'period'.
    """
    blocks = []
    end_seg = start + seg_len
    for block_start in range(start, end_seg, period):
        block_end = min(block_start + period, end_seg)
        blocks.append((block_start, block_end))
    return blocks


def _compute_shift(step: int, increment_mode: str, block_index: int) -> int:
    if increment_mode == 'ARITH':
        return step * (block_index + 1)
    else:
        return step


def _compute_direction(direction_mode: str, const_dir: str, block_index: int) -> str:
    if direction_mode == 'CONST':
        return const_dir
    elif direction_mode == 'ALT_START_LEFT':
        return 'LEFT' if (block_index % 2 == 0) else 'RIGHT'
    else:
        return 'RIGHT' if (block_index % 2 == 0) else 'LEFT'


def _apply_pass1(text: str, plan: Dict[str, Any], invert: bool = False) -> str:
    """
    Apply or invert the rotational Caesar pass according to segments.
    If invert is True, apply the inverse shift.
    """
    arr = list(text)
    total_len = len(arr)
    for seg in plan.get('segments', []):
        start = seg['start']
        seg_len = seg['length']
        period = seg['period']
        step = seg['step']
        inc_mode = seg['increment_mode']
        dir_mode = seg['direction_mode']
        const_dir = seg.get('direction')

        if start < 0 or seg_len < 0 or start + seg_len > total_len:
            raise ValueError("Invalid segment range in plan")

        blocks = _iter_blocks(start, seg_len, period)
        for idx, (b_start, b_end) in enumerate(blocks):
            shift = _compute_shift(step, inc_mode, idx)
            direction = _compute_direction(dir_mode, const_dir, idx)
            # invert by flipping direction
            if invert:
                direction = 'LEFT' if direction == 'RIGHT' else 'RIGHT'
            for i in range(b_start, b_end):
                arr[i] = _caesar_shift(arr[i], shift, direction)
    return ''.join(arr)


def _grid_shape(n: int, width: int) -> Tuple[int, int, int]:
    """
    Given string length n and grid width, return (rows, full_cols, last_row_len).
    rows = ceil(n / width)
    full_cols = n % width  -> columns [0, full_cols-1] have length rows, others rows-1
    last_row_len = n - (rows-1)*width
    """
    rows = (n + width - 1) // width
    full_cols = n % width
    if full_cols == 0:
        full_cols = width
    last_row_len = n - (rows - 1) * width
    return rows, full_cols, last_row_len


def _transpose_pass2(text: str, width: int, mode: str) -> str:
    """
    Columnar transposition pass:
      - Fill the grid row-wise (left to right, top to bottom)
      - Read columns left to right with direction:
          DOWN: top -> bottom
          UP: bottom -> top
          ZIGZAG: even-indexed column top->bottom, odd-indexed bottom->top
      - Skip non-existing cells in the last row
    """
    n = len(text)
    if width <= 1:
        return text
    rows, full_cols, _ = _grid_shape(n, width)

    # Build grid as list of rows of length up to width
    grid: List[List[str]] = []
    idx = 0
    for r in range(rows):
        row_len = width if r < rows - 1 else (n - (rows - 1) * width)
        grid.append([text[idx + c] for c in range(row_len)])
        idx += row_len

    out: List[str] = []
    for c in range(width):
        col_len = rows if c < full_cols else (rows - 1)
        if col_len <= 0:
            continue
        if mode == 'DOWN':
            r_iter = range(col_len)
        elif mode == 'UP':
            r_iter = range(col_len - 1, -1, -1)
        else:  # ZIGZAG
            if c % 2 == 0:
                r_iter = range(col_len)
            else:
                r_iter = range(col_len - 1, -1, -1)
        for r in r_iter:
            out.append(grid[r][c])
    return ''.join(out)


def _inverse_transpose_pass2(cipher: str, width: int, mode: str) -> str:
    """
    Invert the columnar transposition. Reconstruct the grid by filling columns
    according to the same mode, then read out row-wise.
    """
    n = len(cipher)
    if width <= 1:
        return cipher
    rows, full_cols, _ = _grid_shape(n, width)

    # Determine column lengths
    col_lens = [(rows if c < full_cols else (rows - 1)) for c in range(width)]

    # Prepare empty grid with variable row lengths
    grid: List[List[str]] = [[] for _ in range(rows)]

    # Fill columns from cipher according to mode
    idx = 0
    for c in range(width):
        col_len = col_lens[c]
        if col_len <= 0:
            continue
        slice_seg = cipher[idx: idx + col_len]
        idx += col_len
        if mode == 'DOWN':
            r_positions = list(range(col_len))
        elif mode == 'UP':
            r_positions = list(range(col_len - 1, -1, -1))
        else:  # ZIGZAG
            if c % 2 == 0:
                r_positions = list(range(col_len))
            else:
                r_positions = list(range(col_len - 1, -1, -1))
        for i, r in enumerate(r_positions):
            ch = slice_seg[i]
            while len(grid[r]) < c:
                grid[r].append(None)
            grid[r].append(ch)

    out: List[str] = []
    for r in range(rows):
        for ch in grid[r]:
            if ch is not None:
                out.append(ch)
    return ''.join(out)


def apply_cipher_with_plan(plaintext: str, plan: Dict[str, Any]) -> str:
    """
    Apply two-pass cipher:
      Pass 1: Segment-wise rotational Caesar (per plan.segments)
      Pass 2: Columnar transposition (per plan.transpose)
    """
    text1 = _apply_pass1(plaintext.upper(), plan, invert=False)
    t = plan.get('transpose', {})
    width = int(t.get('width', 3))
    mode = str(t.get('mode', 'DOWN'))
    text2 = _transpose_pass2(text1, width, mode)
    return text2


def _is_pass1_nondegenerate(plan: Dict[str, Any]) -> bool:
    """
    Ensure that for every segment, at least one block has nonzero shift mod 26.
    """
    for seg in plan.get('segments', []):
        step = seg['step']
        inc = seg['increment_mode']
        for k in range(3):
            s = _compute_shift(step, inc, k) % 26
            if s != 0:
                return True
    return False


def _is_pass2_nondegenerate(plan: Dict[str, Any], n: int) -> bool:
    """
    Ensure transpose is not identity-like by requiring width >= 3 and < n.
    """
    t = plan.get('transpose', {})
    width = int(t.get('width', 3))
    return (3 <= width < n)


def _is_all_upper_alpha(s: str) -> bool:
    """
    Check if s consists only of uppercase A-Z letters.
    """
    return all(('A' <= ch <= 'Z') for ch in s)


def verify_unique_answer(plaintext: str, plan: Dict[str, Any], cipher: str) -> bool:
    """
    Verify uniqueness and soundness:
      1) Recompute encryption equals provided cipher
      2) Non-degeneracy of both passes
      3) Cipher text consists only of A-Z uppercase letters
      4) Invertibility check: inverse of pass 2 then pass 1 applied to the provided cipher recovers plaintext
    """
    # 1) recompute
    enc = apply_cipher_with_plan(plaintext, plan)
    if enc != cipher:
        return False

    n = len(plaintext)
    # 2) non-degenerate passes
    if not _is_pass1_nondegenerate(plan):
        return False
    if not _is_pass2_nondegenerate(plan, n):
        return False

    # 3) uppercase constraint
    if not _is_all_upper_alpha(cipher):
        return False

    # 4) invert both passes from the provided cipher
    t = plan.get('transpose', {})
    width = int(t.get('width', 3))
    mode = str(t.get('mode', 'DOWN'))
    after_inv_2 = _inverse_transpose_pass2(cipher, width, mode)
    recovered = _apply_pass1(after_inv_2, plan, invert=True)

    return recovered == plaintext


def build_plan_description(plan: Dict[str, Any]) -> str:
    """
    Build a clear Chinese description of the two-pass plan for human solvers.
    No English quotes; keep text concise and deterministic.
    """
    segs = plan.get('segments', [])
    lines: List[str] = []
    # Phase 1 overview
    lengths = [str(seg['length']) for seg in segs]
    lines.append(f"第一阶段 将明文从左至右依次划分为 {len(segs)} 段 各段长度依次为 " + "、".join(lengths))
    # Details per segment
    for idx, seg in enumerate(segs, 1):
        period = seg['period']
        step = seg['step']
        inc_mode = seg['increment_mode']
        dir_mode = seg['direction_mode']
        if inc_mode == 'ARITH':
            inc_text = f"每块位移等于步长乘以块编号加一 步长为 {step}"
        else:
            inc_text = f"每块位移恒为 {step}"
        if dir_mode == 'CONST':
            d = seg.get('direction', 'LEFT')
            dir_text = f"方向恒为向{ '左' if d == 'LEFT' else '右' }"
        elif dir_mode == 'ALT_START_LEFT':
            dir_text = "方向按块交替 从第0块开始向左 下一块向右 如此循环"
        else:
            dir_text = "方向按块交替 从第0块开始向右 下一块向左 如此循环"
        lines.append(
            f"第{idx}段按每 {period} 个字符为一块 块编号从0起 该段{inc_text} {dir_text} 每块内所有字母按统一位移与方向进行26字母循环移动"
        )
    # Phase 2 description
    t = plan.get('transpose', {})
    width = int(t.get('width', 3))
    mode = str(t.get('mode', 'DOWN'))
    if mode == 'DOWN':
        mode_text = "按列自上而下读取"
    elif mode == 'UP':
        mode_text = "按列自下而上读取"
    else:
        mode_text = "按列交替方向读取 偶数列自上而下 奇数列自下而上"
    lines.append(
        f"第二阶段 列换位 列宽为 {width} 先按行优先从左到右 自上到下填入表格 再从第0列到最后一列依次{mode_text} 拼接得到最终密文 最后一行可能不满 读取时跳过不存在的位置"
    )
    # Final clarifications
    lines.append("仅对大写字母按26个字母循环移动 非字母保持不变")
    return "；".join(lines)