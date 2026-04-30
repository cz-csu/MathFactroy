# cipher_18_5.py
from typing import List, Tuple, Dict
import random
import time

# -----------------------------
# 基础生成函数
# -----------------------------
def choose_even_grid_n(min_n: int = 4, max_n: int = 10) -> int:
    """随机选择[min_n, max_n]范围内的偶数网格大小。"""
    candidates = [n for n in range(min_n, max_n + 1) if n % 2 == 0]
    if not candidates:
        raise ValueError("No even grid size in the given range")
    return random.choice(candidates)

def choose_direction() -> str:
    """随机方向（不直接用于最终题面）。"""
    return random.choice(['cw', 'ccw'])

def filler_pool() -> List[str]:
    """填充字符候选集合。"""
    # 选取常见且ASCII不重复的字符集合
    return ['#', '*', 'X', '0', '@', '&', '+', '=']

def filler_pool_text(pool: List[str]) -> str:
    """将填充字符集合转换为题面友好的无引号文本。"""
    return ' '.join(pool)

def random_plaintext_length_nonmultiple(block_size: int, min_blocks: int = 2, max_blocks: int = 5) -> int:
    """
    生成长度为 k*block + r，且 1 <= r <= block-1，保证最后一块需要填充，
    且 k >= min_blocks，确保首块完整不需要填充。
    """
    if block_size <= 1:
        k = max(2, random.randint(2, 5))
        r = 1
        return k * block_size + r
    k = random.randint(min_blocks, max_blocks)
    r = random.randint(1, max(1, block_size - 1))
    return k * block_size + r

def random_plaintext(n: int, alphabet: str = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ') -> str:
    """生成长度为n的明文。"""
    return ''.join(random.choice(alphabet) for _ in range(n))

# -----------------------------
# 旋转与加密核心
# -----------------------------
def _rotate_pos(pos: Tuple[int, int], n: int, direction: str) -> Tuple[int, int]:
    r, c = pos
    if direction == 'cw':
        return (c, n - 1 - r)
    elif direction == 'ccw':
        return (n - 1 - c, r)
    else:
        raise ValueError("direction must be 'cw' or 'ccw'")

def _orbit_of_cell(r: int, c: int, n: int) -> List[Tuple[int, int]]:
    p0 = (r, c)
    p1 = (c, n - 1 - r)
    p2 = (n - 1 - r, n - 1 - c)
    p3 = (n - 1 - c, r)
    return [p0, p1, p2, p3]

def random_base_holes(n: int) -> List[Tuple[int, int]]:
    """
    为n×n栅栏生成随机合法初始孔位集合：
    - 从每个旋转轨道中随机选择一个代表孔；
    - 总数应为 n^2 / 4；
    - 返回值按行优先排序，便于玩家核对；
    """
    if n % 2 != 0:
        raise ValueError("n must be even to use four-rotation grille")
    visited = set()
    base: List[Tuple[int, int]] = []
    for r in range(n):
        for c in range(n):
            if (r, c) in visited:
                continue
            orbit = _orbit_of_cell(r, c, n)
            visited.update(orbit)
            chosen = random.choice(orbit)
            base.append(chosen)
    expected = (n * n) // 4
    if len(base) != expected:
        raise RuntimeError(f"unexpected base holes count {len(base)} for n={n}")
    # 以行优先排序，便于题面核对与推演
    base.sort(key=lambda x: (x[0], x[1]))
    return base

def _compute_rotated_positions(base_holes: List[Tuple[int, int]], n: int, direction: str) -> List[List[Tuple[int, int]]]:
    """
    计算四轮旋转后的孔位坐标，并在每一轮将孔位按行优先排序，保证填充顺序一致可复现。
    同时校验四轮合并后恰好覆盖全部n*n格子。
    """
    if n <= 0:
        raise ValueError("n must be positive")
    if len(base_holes) != (n * n) // 4:
        raise ValueError(f"base_holes must have length {n*n//4} for an {n}x{n} grid")
    positions_by_step: List[List[Tuple[int, int]]] = []
    for t in range(4):
        step_positions = []
        for pos in base_holes:
            rp = pos
            for _ in range(t):
                rp = _rotate_pos(rp, n, direction)
            step_positions.append(rp)
        step_positions.sort(key=lambda x: (x[0], x[1]))
        positions_by_step.append(step_positions)
    seen = set()
    for step in positions_by_step:
        for p in step:
            seen.add(p)
    if len(seen) != n * n:
        raise ValueError(f"Base holes do not cover all cells uniquely across 4 rotations for grid size {n}")
    return positions_by_step

def grille_encrypt(plaintext: str,
                   base_holes: List[Tuple[int, int]],
                   n: int,
                   filler: str = '#',
                   direction: str = 'cw') -> str:
    """
    旋转栅栏加密：
    - 支持顺时针cw或逆时针ccw；
    - 每块n*n字符，不足用filler补齐；
    - 每轮填充时，按该轮孔位的行优先顺序依次填入；
    - 最终按行优先读出密文。
    """
    positions_by_step = _compute_rotated_positions(base_holes, n, direction)
    block = n * n
    res_chunks: List[str] = []
    text = plaintext if isinstance(plaintext, str) else str(plaintext)
    i = 0
    if block == 0:
        return ''
    while i < len(text) or (len(text) == 0 and i == 0):
        part = text[i:i + block]
        if len(part) < block:
            part = part + (filler * (block - len(part)))
        grid = [[''] * n for _ in range(n)]
        idx = 0
        for step in positions_by_step:
            for (r, c) in step:
                grid[r][c] = part[idx]
                idx += 1
        out = ''.join(''.join(row) for row in grid)
        res_chunks.append(out)
        i += block
    return ''.join(res_chunks)

def grille_encrypt_clockwise(plaintext: str, base_holes: List[Tuple[int, int]], n: int = 4, filler: str = '#') -> str:
    """兼容旧接口：顺时针版本的旋转栅栏加密。"""
    return grille_encrypt(plaintext, base_holes, n, filler, 'cw')

# -----------------------------
# 文本辅助：孔位转为更友好的 [[r,c], ...] 文本
# -----------------------------
def holes_to_text(base_holes: List[Tuple[int, int]]) -> str:
    """
    将[(r,c), ...]转换为[[r,c], ...]的字符串，便于题面阅读与手工核对。
    保持行优先排序。
    """
    if not isinstance(base_holes, list):
        return '[]'
    parts = []
    for r, c in base_holes:
        parts.append(f'[{r}, {c}]')
    return '[' + ', '.join(parts) + ']'

# -----------------------------
# 掩码与校验值计算
# -----------------------------
def _is_prime(x: int) -> bool:
    if x < 2:
        return False
    if x == 2:
        return True
    if x % 2 == 0:
        return False
    p = 3
    while p * p <= x:
        if x % p == 0:
            return False
        p += 2
    return True

def cell_mask(n: int, mask_type: str) -> List[Tuple[int, int]]:
    """根据掩码类型生成格子坐标列表。"""
    coords: List[Tuple[int, int]] = []
    if mask_type == 'prime_cols':
        prime_cols = [c for c in range(n) if _is_prime(c)]
        for r in range(n):
            for c in prime_cols:
                coords.append((r, c))
    elif mask_type == 'prime_rows':
        prime_rows = [r for r in range(n) if _is_prime(r)]
        for r in prime_rows:
            for c in range(n):
                coords.append((r, c))
    elif mask_type == 'main_diag':
        coords = [(i, i) for i in range(n)]
    elif mask_type == 'anti_diag':
        coords = [(i, n - 1 - i) for i in range(n)]
    elif mask_type == 'border':
        for r in range(n):
            for c in range(n):
                if r == 0 or c == 0 or r == n - 1 or c == n - 1:
                    coords.append((r, c))
    elif mask_type == 'even_cells':
        for r in range(n):
            for c in range(n):
                if (r + c) % 2 == 0:
                    coords.append((r, c))
    else:
        raise ValueError("unknown mask_type")
    return coords

def mask_type_to_text(mask_type: str) -> str:
    """掩码类型的人类可读描述（统一为“...位置”以避免题面冗余）。"""
    mapping = {
        'prime_cols': '列索引为素数的位置',
        'prime_rows': '行索引为素数的位置',
        'main_diag': '主对角线位置',
        'anti_diag': '副对角线位置',
        'border': '边界所有位置',
        'even_cells': '行列索引之和为偶数的位置',
    }
    return mapping.get(mask_type, '未知位置')

def _first_block_string(plaintext: str, base_holes: List[Tuple[int, int]], n: int, direction: str) -> str:
    """
    仅对首块进行加密并返回首块的行优先字符串。
    当前生成逻辑保证首块长度为n*n，不进行填充。
    """
    block = n * n
    part = plaintext[:block]
    enc = grille_encrypt(part, base_holes, n, filler='#', direction=direction)
    return enc

def ascii_sum_on_mask(block_str: str, n: int, mask_type: str) -> int:
    """计算首块在指定掩码上的ASCII和。"""
    coords = cell_mask(n, mask_type)
    total = 0
    for (r, c) in coords:
        ch = block_str[r * n + c]
        total += ord(ch)
    return total

def ascii_sum_main_diag_mod(block_str: str, n: int, mod_base: int) -> int:
    """首块主对角线ASCII和取模。"""
    total = 0
    for i in range(n):
        ch = block_str[i * n + i]
        total += ord(ch)
    return total % mod_base

def _pad_count(plaintext_len: int, block_size: int) -> int:
    rem = plaintext_len % block_size
    return 0 if rem == 0 else (block_size - rem)

def last_block_total_ascii_sum(plaintext: str, plaintext_len: int, block_size: int, filler_char: str) -> int:
    """最后一个块的ASCII总和，独立于方向，只取明文末尾与填充。"""
    rem = plaintext_len % block_size
    pad = _pad_count(plaintext_len, block_size)
    if rem == 0:
        part = plaintext[-block_size:]
        base_sum = sum(ord(ch) for ch in part)
        return base_sum
    else:
        part = plaintext[-rem:]
        base_sum = sum(ord(ch) for ch in part)
        return base_sum + pad * ord(filler_char)

def choose_mask_type() -> str:
    """随机选择掩码类型。"""
    return random.choice(['prime_cols', 'prime_rows', 'main_diag', 'anti_diag', 'border', 'even_cells'])

def choose_mod_base() -> int:
    """随机选择模数基底。"""
    return random.choice([7, 9, 10, 11, 13])

# -----------------------------
# 唯一解生成与验证
# -----------------------------
def setup_unique_puzzle(n: int,
                        base_holes: List[Tuple[int, int]],
                        plaintext: str,
                        filler_candidates: List[str],
                        time_limit_sec: int = 180) -> Dict[str, object]:
    """
    尝试选择掩码与模数，使得：
    - 方向由两条首块线索唯一确定（基于首块加密后网格字符串）
    - 填充字符由最后一块ASCII总和唯一确定
    超时或失败将抛出异常。
    返回字典包含：sum1, sum2_mod, last_block_sum, pad_count, direction, filler, unique_ok, mask_type, mod_base
    """
    start = time.time()
    block_size = n * n
    plen = len(plaintext)
    if _pad_count(plen, block_size) == 0:
        raise ValueError("plaintext length is a multiple of block_size, need non-multiple length")
    while time.time() - start < time_limit_sec:
        direction_true = random.choice(['cw', 'ccw'])
        filler_true = random.choice(filler_candidates)
        mask_type = choose_mask_type()
        mod_base = choose_mod_base()

        # 计算方向线索（首块加密后的网格字符串）
        bstr_true = _first_block_string(plaintext, base_holes, n, direction_true)
        sum1_true = ascii_sum_on_mask(bstr_true, n, mask_type)
        sum2_true_mod = ascii_sum_main_diag_mod(bstr_true, n, mod_base)

        # 检查方向唯一性
        matches_dir = 0
        for d in ['cw', 'ccw']:
            bstr_d = _first_block_string(plaintext, base_holes, n, d)
            s1 = ascii_sum_on_mask(bstr_d, n, mask_type)
            s2 = ascii_sum_main_diag_mod(bstr_d, n, mod_base)
            if s1 == sum1_true and s2 == sum2_true_mod:
                matches_dir += 1
        dir_unique = (matches_dir == 1)

        # 计算末块总和线索（填充字符唯一）
        last_sum_true = last_block_total_ascii_sum(plaintext, plen, block_size, filler_true)
        pad = _pad_count(plen, block_size)
        match_filler = 0
        for f in filler_candidates:
            s_last = last_block_total_ascii_sum(plaintext, plen, block_size, f)
            if s_last == last_sum_true:
                match_filler += 1
        filler_unique = (match_filler == 1)

        if dir_unique and filler_unique:
            return {
                'sum1': sum1_true,
                'sum2_mod': sum2_true_mod,
                'last_block_sum': last_sum_true,
                'pad_count': pad,
                'direction': direction_true,
                'filler': filler_true,
                'unique_ok': True,
                'mask_type': mask_type,
                'mod_base': mod_base,
            }
    raise RuntimeError("Failed to generate a unique puzzle within time limit")

def get_field(d: Dict[str, object], key: str):
    """通用字典取值器。"""
    return d[key]

# -----------------------------
# 解参数与最终密文
# -----------------------------
def deduce_params_direction(n: int,
                            base_holes: List[Tuple[int, int]],
                            plaintext: str,
                            filler_candidates: List[str],
                            clue_sum1: int,
                            clue_sum2_mod: int,
                            mod_base: int,
                            mask_type: str) -> str:
    """
    根据线索一、二判定方向。若不唯一或无解则抛出异常。
    """
    candidates = []
    for d in ['cw', 'ccw']:
        bstr = _first_block_string(plaintext, base_holes, n, d)
        s1 = ascii_sum_on_mask(bstr, n, mask_type)
        s2 = ascii_sum_main_diag_mod(bstr, n, mod_base)
        if s1 == clue_sum1 and s2 == clue_sum2_mod:
            candidates.append(d)
    if len(candidates) != 1:
        raise ValueError(f"direction not uniquely determined, candidates={candidates}")
    return candidates[0]

def deduce_params_filler(plaintext: str,
                         plaintext_len: int,
                         block_size: int,
                         filler_candidates: List[str],
                         last_block_sum: int) -> str:
    """
    根据最后一块ASCII总和严格反解填充字符。若不唯一或无解则抛出异常。
    """
    pad = _pad_count(plaintext_len, block_size)
    if pad == 0:
        raise ValueError("no padding required but a padding-based clue is provided")
    rem = plaintext_len % block_size
    if rem <= 0 or rem >= block_size:
        raise ValueError("invalid remainder when computing last block")
    base_sum = sum(ord(ch) for ch in plaintext[-rem:])
    filler_ascii_total = last_block_sum - base_sum
    if filler_ascii_total % pad != 0:
        raise ValueError("inconsistent last_block_sum and padding count")
    filler_ascii = filler_ascii_total // pad
    matches = [f for f in filler_candidates if ord(f) == filler_ascii]
    if len(matches) != 1:
        raise ValueError(f"filler not uniquely determined, matches={matches}")
    return matches[0]

def deduce_and_encrypt(n: int,
                       base_holes: List[Tuple[int, int]],
                       plaintext: str,
                       filler_candidates: List[str],
                       clue_sum1: int,
                       clue_sum2_mod: int,
                       mod_base: int,
                       mask_type: str,
                       last_block_sum: int,
                       plaintext_len: int,
                       block_size: int) -> str:
    """
    综合利用三条线索，唯一确定方向与填充字符，并输出最终密文。
    """
    direction = deduce_params_direction(n, base_holes, plaintext, filler_candidates, clue_sum1, clue_sum2_mod, mod_base, mask_type)
    filler = deduce_params_filler(plaintext, plaintext_len, block_size, filler_candidates, last_block_sum)
    ciphertext = grille_encrypt(plaintext, base_holes, n, filler, direction)
    return ciphertext