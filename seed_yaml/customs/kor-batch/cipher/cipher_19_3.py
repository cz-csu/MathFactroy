# File: cipher_19_7.py
import random
from typing import List, Sequence, Tuple

def random_int(a: int, b: int) -> int:
    """Return a random integer in [a, b]."""
    return random.randint(a, b)

def random_bool() -> bool:
    """Return a random boolean."""
    return bool(random.getrandbits(1))

def choose_from(options: Sequence):
    """Choose a random element from a non-empty sequence."""
    if not options:
        raise ValueError("options must be non-empty")
    return random.choice(list(options))

def _build_base_pool() -> List[str]:
    """Internal: build a large unique single-character pool."""
    upper = [chr(ord('A') + i) for i in range(26)]
    digits = [str(i) for i in range(10)]
    lower = [chr(ord('a') + i) for i in range(26)]
    # Enough for grid up to 7x7 (49) comfortably; 62 unique chars available.
    return upper + digits + lower

def gen_symbol_seq(mode: str, N: int, rotate_k: int, order_mode: str) -> List[str]:
    """
    Generate a sequence of unique single-character strings of length N*N.
    mode:
      - 'AZ' -> A..Z then 0..9 then a..z (truncated to N*N)
      - 'AZ09' -> A..Z then 0..9 then a..z (same as AZ)
      - 'AZ09_rev' -> reverse of the base pool
      - 'AZaz09' -> A..Z then a..z then 0..9
    order_mode:
      - 'rotate' -> apply rotation by rotate_k
      - 'shuffle' -> apply random shuffle
    """
    if N <= 1:
        raise ValueError("N must be >= 2")
    size = N * N
    base = _build_base_pool()
    if mode in ('AZ', 'AZ09'):
        seq = base[:]
    elif mode == 'AZ09_rev':
        seq = list(reversed(base))
    elif mode == 'AZaz09':
        upper = [chr(ord('A') + i) for i in range(26)]
        lower = [chr(ord('a') + i) for i in range(26)]
        digits = [str(i) for i in range(10)]
        seq = upper + lower + digits
    else:
        raise ValueError("Unsupported mode for gen_symbol_seq")
    if len(seq) < size:
        raise ValueError("Insufficient base pool size for requested N")
    seq = seq[:size]
    if order_mode == 'rotate':
        k = rotate_k % size
        seq = seq[k:] + seq[:k]
    elif order_mode == 'shuffle':
        random.shuffle(seq)
    else:
        raise ValueError("Unsupported order_mode")
    return seq

def build_matrix_generic(seq: Sequence[str], fill_mode: str, N: int) -> List[List[str]]:
    """
    Build an N x N matrix from an N*N sequence.
    fill_mode:
      - 'row' -> fill rows left-to-right, top-to-bottom
      - 'col' -> fill columns top-to-bottom, left-to-right
    """
    if len(seq) != N * N:
        raise ValueError("Sequence length must be N*N")
    M = [[None for _ in range(N)] for _ in range(N)]
    if fill_mode == 'row':
        it = iter(seq)
        for r in range(N):
            for c in range(N):
                M[r][c] = next(it)
    elif fill_mode == 'col':
        it = iter(seq)
        for c in range(N):
            for r in range(N):
                M[r][c] = next(it)
    else:
        raise ValueError("Unsupported fill_mode")
    return M

def gen_char_set(strategy: str, N: int) -> List[str]:
    """
    Generate an N-length code mapping for indices 0..N-1.
    strategy:
      - 'letters' -> sample N distinct uppercase letters A..Z
      - 'digits' -> sample N distinct digits 0..9 (fallback to mixed if N > 10)
      - 'letters_digits' -> sample N from uppercase letters + digits
    """
    if N <= 0:
        raise ValueError("N must be positive")
    upper = [chr(ord('A') + i) for i in range(26)]
    digits = [str(i) for i in range(10)]
    if strategy == 'letters':
        if N > len(upper):
            raise ValueError("N exceeds available uppercase letters")
        pool = upper
    elif strategy == 'digits':
        if N <= len(digits):
            pool = digits
        else:
            pool = upper + digits  # fallback mixed pool
    elif strategy == 'letters_digits':
        pool = upper + digits
    else:
        raise ValueError("Unsupported char_set generation strategy")
    sample = random.sample(pool, N)
    return sample

def generate_random_text(length: int, alphabet: Sequence[str]) -> str:
    """Generate a random text of given length from the provided alphabet."""
    if length <= 0:
        raise ValueError("length must be positive")
    if not alphabet:
        raise ValueError("alphabet must be non-empty")
    return ''.join(random.choice(alphabet) for _ in range(length))

def string_length(s) -> int:
    """Return the length of the string representation."""
    return len(str(s))

# ------------------ 基础二元编码（保留旧函数以兼容） ------------------ #

def encrypt_with_params_generic(plaintext: str,
                                matrix: List[List[str]],
                                char_set: Sequence[str],
                                rc_order: str,
                                pair_transform: str) -> str:
    """
    Encrypt plaintext using a generalized Polybius-like scheme on an N x N matrix:
    - Find (row, col) for each plaintext character.
    - Map indices 0..N-1 through char_set (length N, all distinct).
    - If rc_order == 'row_col', base pair = char_set[row] + char_set[col].
      If rc_order == 'col_row', base pair = char_set[col] + char_set[row].
    - pair_transform:
      - 'none': use base pair as is.
      - 'reverse_pair': swap the two characters of the base pair.
    - Output is the concatenation of all pairs, no spaces.
    """
    N = len(matrix)
    if N == 0 or any(len(row) != N for row in matrix):
        raise ValueError("matrix must be square N x N")
    if len(char_set) != N or len(set(char_set)) != N:
        raise ValueError("char_set must have length N with distinct symbols")
    pos = {}
    for r in range(N):
        for c in range(N):
            ch = matrix[r][c]
            if ch in pos:
                raise ValueError("Matrix contains duplicate characters")
            pos[ch] = (r, c)
    if rc_order not in ('row_col', 'col_row'):
        raise ValueError("rc_order must be 'row_col' or 'col_row'")
    if pair_transform not in ('none', 'reverse_pair'):
        raise ValueError("pair_transform must be 'none' or 'reverse_pair'")
    out = []
    for ch in str(plaintext):
        if ch not in pos:
            raise ValueError(f"Character {ch} not found in matrix")
        r, c = pos[ch]
        if rc_order == 'row_col':
            pair = char_set[r] + char_set[c]
        else:
            pair = char_set[c] + char_set[r]
        if pair_transform == 'reverse_pair':
            pair = pair[1] + pair[0]
        out.append(pair)
    return ''.join(out)

def check_uniqueness_generic(plaintext: str,
                             matrix: List[List[str]],
                             char_set: Sequence[str],
                             rc_order: str,
                             pair_transform: str) -> bool:
    """
    Determinism and sanity checks:
    - Matrix must be N x N with N*N distinct symbols.
    - char_set length is N and symbols are distinct.
    - All plaintext chars appear in matrix.
    - Re-encryption yields identical result.
    """
    N = len(matrix)
    if N == 0 or any(len(row) != N for row in matrix):
        return False
    flat = [x for row in matrix for x in row]
    if len(flat) != N * N or len(set(flat)) != N * N:
        return False
    if len(char_set) != N or len(set(char_set)) != N:
        return False
    S = set(flat)
    if any(ch not in S for ch in plaintext):
        return False
    try:
        c1 = encrypt_with_params_generic(plaintext, matrix, char_set, rc_order, pair_transform)
        c2 = encrypt_with_params_generic(plaintext, matrix, char_set, rc_order, pair_transform)
    except Exception:
        return False
    return c1 == c2

# ------------------ 新增：多阶段复合加密流水线 ------------------ #

def compute_r_shift(mask_text: str, N: int) -> int:
    """
    行移位计算：r_shift = (sum_{i} (ord(ch_i) * (i + 1))) % N
    """
    if N <= 0:
        raise ValueError("N must be positive")
    acc = 0
    for i, ch in enumerate(str(mask_text)):
        acc += ord(ch) * (i + 1)
    return acc % N

def compute_c_shift(mask_text: str, N: int) -> int:
    """
    列移位计算：c_shift = (sum_{i} (ord(ch_i) * (2*i + 3))) % N
    """
    if N <= 0:
        raise ValueError("N must be positive")
    acc = 0
    for i, ch in enumerate(str(mask_text)):
        acc += ord(ch) * (2 * i + 3)
    return acc % N

def build_perm_from_hint(hint: str, k: int) -> List[int]:
    """
    由提示串构造大小为 k 的稳定排序置换 π：
    - 对 i=0..k-1 计算权重 w_i = (ord(hint[i % len(hint)]) + 7*i) % 1000
    - 将索引 0..k-1 按 (w_i, i) 升序稳定排序
    - 返回排序后的索引列表 perm，使得新顺序 new[j] = old[perm[j]]
    """
    if k <= 0:
        raise ValueError("k must be positive")
    if not hint:
        raise ValueError("hint must be non-empty")
    weights = [ ( (ord(hint[i % len(hint)]) + 7 * i) % 1000, i ) for i in range(k) ]
    idxs = list(range(k))
    idxs.sort(key=lambda i: (weights[i][0], weights[i][1]))
    return idxs

def perm_order_text(hint: str, k: int) -> str:
    """
    返回可读的置换顺序描述，使用从1开始的位置编号，形如：1 3 2 4
    """
    perm = build_perm_from_hint(hint, k)
    one_based = [str(i + 1) for i in perm]
    return ' '.join(one_based)

def mix_index(r: int, c: int, N: int, r_shift: int, c_shift: int) -> Tuple[int, int]:
    """应用索引混洗 r2 = (r + r_shift) % N, c2 = (c + c_shift) % N"""
    return ((r + r_shift) % N, (c + c_shift) % N)

def derive_rc_pair(r2: int, c2: int, char_set: Sequence[str], rc_order: str, pair_transform: str) -> str:
    """从 r2, c2 生成编码对，并按 rc_order 与 pair_transform 输出二元字符"""
    if rc_order == 'row_col':
        pair = char_set[r2] + char_set[c2]
    elif rc_order == 'col_row':
        pair = char_set[c2] + char_set[r2]
    else:
        raise ValueError("rc_order must be 'row_col' or 'col_row'")
    if pair_transform == 'reverse_pair':
        pair = pair[1] + pair[0]
    elif pair_transform != 'none':
        raise ValueError("pair_transform must be 'none' or 'reverse_pair'")
    return pair

def apply_block_permutation(pairs: List[str], k: int, perm: List[int]) -> List[str]:
    """
    将 pairs 按每 k 对分组，对完整分组应用置换 perm，新顺序 new[j] = old[perm[j]]。
    最后一组若不足 k 对则保持原顺序不改变。
    """
    if k <= 0:
        raise ValueError("k must be positive")
    if len(perm) != k:
        raise ValueError("perm length mismatch")
    out: List[str] = []
    n = len(pairs)
    i = 0
    while i < n:
        remain = n - i
        if remain >= k:
            block = pairs[i:i+k]
            new_block = [ block[perm[j]] for j in range(k) ]
            out.extend(new_block)
            i += k
        else:
            out.extend(pairs[i:n])
            break
    return out

def _build_pos(matrix: List[List[str]]) -> dict:
    N = len(matrix)
    pos = {}
    for r in range(N):
        for c in range(N):
            ch = matrix[r][c]
            if ch in pos:
                raise ValueError("Matrix contains duplicate characters")
            pos[ch] = (r, c)
    return pos

def encrypt_pipeline(plaintext: str,
                     matrix: List[List[str]],
                     char_set: Sequence[str],
                     rc_order: str,
                     pair_transform: str,
                     r_shift: int,
                     c_shift: int,
                     block_size: int,
                     perm_hint: str) -> str:
    """
    多阶段复合加密：
    1) 查位：对每个明文字母 ch 定位 r, c
    2) 索引混洗：r2 = (r + r_shift) % N, c2 = (c + c_shift) % N
    3) 二元编码：按 rc_order 映射到 char_set 并按 pair_transform 处理
    4) 分组置换：每 block_size 对为一组，完整组内应用由 perm_hint 构造的置换
       最后一组不足 block_size 对时不置换
    """
    N = len(matrix)
    if N == 0 or any(len(row) != N for row in matrix):
        raise ValueError("matrix must be square N x N")
    if len(char_set) != N or len(set(char_set)) != N:
        raise ValueError("char_set must have length N with distinct symbols")
    pos = _build_pos(matrix)
    # 阶段1-3：得到 pairs 列表
    pairs: List[str] = []
    for ch in str(plaintext):
        if ch not in pos:
            raise ValueError(f"Character {ch} not found in matrix")
        r, c = pos[ch]
        r2, c2 = mix_index(r, c, N, r_shift, c_shift)
        pair = derive_rc_pair(r2, c2, char_set, rc_order, pair_transform)
        pairs.append(pair)
    # 阶段4：分组置换
    perm = build_perm_from_hint(perm_hint, block_size)
    permuted = apply_block_permutation(pairs, block_size, perm)
    return ''.join(permuted)

def _invert_pair_to_rc(pair: str,
                       char_set: Sequence[str],
                       rc_order: str,
                       pair_transform: str) -> Tuple[int, int]:
    """从二元字符对逆推出 r2, c2"""
    if len(pair) != 2:
        raise ValueError("pair length must be 2")
    a, b = pair[0], pair[1]
    if pair_transform == 'reverse_pair':
        a, b = b, a
    elif pair_transform != 'none':
        raise ValueError("pair_transform must be 'none' or 'reverse_pair'")
    # 此时 a,b 已对应 rc_order 的原始顺序
    if rc_order == 'row_col':
        r2 = char_set.index(a)
        c2 = char_set.index(b)
    elif rc_order == 'col_row':
        c2 = char_set.index(a)
        r2 = char_set.index(b)
    else:
        raise ValueError("rc_order must be 'row_col' or 'col_row'")
    return (r2, c2)

def _inverse_perm(perm: List[int]) -> List[int]:
    """
    若 new[j] = old[perm[j]]，则 inv[i] = j 使得 old[i] = new[inv[i]]
    """
    k = len(perm)
    inv = [0] * k
    for j in range(k):
        inv[perm[j]] = j
    return inv

def decrypt_pipeline(ciphertext: str,
                     matrix: List[List[str]],
                     char_set: Sequence[str],
                     rc_order: str,
                     pair_transform: str,
                     r_shift: int,
                     c_shift: int,
                     block_size: int,
                     perm_hint: str) -> str:
    """与 encrypt_pipeline 互逆，恢复明文"""
    N = len(matrix)
    if N == 0 or any(len(row) != N for row in matrix):
        raise ValueError("matrix must be square N x N")
    if len(char_set) != N or len(set(char_set)) != N:
        raise ValueError("char_set must have length N with distinct symbols")
    if len(ciphertext) % 2 != 0:
        raise ValueError("ciphertext length must be even")
    # 还原分组置换
    pairs = [ciphertext[i:i+2] for i in range(0, len(ciphertext), 2)]
    k = block_size
    perm = build_perm_from_hint(perm_hint, k)
    inv = _inverse_perm(perm)
    restored: List[str] = []
    i = 0
    n = len(pairs)
    while i < n:
        remain = n - i
        if remain >= k:
            blk = pairs[i:i+k]
            old_blk = [ None ] * k
            # old[i] = new[inv[i]]
            for idx in range(k):
                old_blk[idx] = blk[inv[idx]]
            restored.extend(old_blk)
            i += k
        else:
            restored.extend(pairs[i:n])
            break
    # 逐对解出 r2, c2 再反混洗到 r, c
    plain_chars: List[str] = []
    for pr in restored:
        r2, c2 = _invert_pair_to_rc(pr, char_set, rc_order, pair_transform)
        r = (r2 - r_shift) % N
        c = (c2 - c_shift) % N
        plain_chars.append(matrix[r][c])
    return ''.join(plain_chars)

def check_pipeline_uniqueness(plaintext: str,
                              matrix: List[List[str]],
                              char_set: Sequence[str],
                              rc_order: str,
                              pair_transform: str,
                              r_shift: int,
                              c_shift: int,
                              block_size: int,
                              perm_hint: str) -> bool:
    """
    唯一解与稳定性验证：
    - 结构合法性、字符全集检查
    - 两次加密一致性
    - 解密能严格还原明文
    """
    try:
        N = len(matrix)
        if N == 0 or any(len(row) != N for row in matrix):
            return False
        flat = [x for row in matrix for x in row]
        if len(flat) != N * N or len(set(flat)) != N * N:
            return False
        if len(char_set) != N or len(set(char_set)) != N:
            return False
        S = set(flat)
        if any(ch not in S for ch in plaintext):
            return False
        c1 = encrypt_pipeline(plaintext, matrix, char_set, rc_order, pair_transform,
                              r_shift, c_shift, block_size, perm_hint)
        c2 = encrypt_pipeline(plaintext, matrix, char_set, rc_order, pair_transform,
                              r_shift, c_shift, block_size, perm_hint)
        if c1 != c2:
            return False
        p = decrypt_pipeline(c1, matrix, char_set, rc_order, pair_transform,
                             r_shift, c_shift, block_size, perm_hint)
        return p == plaintext
    except Exception:
        return False

# ------------------ 新增：矩阵行文本格式化（增强可操作性） ------------------ #
def format_matrix_rows(matrix: List[List[str]]) -> str:
    """
    输出矩阵各行的紧凑字符串描述：第1行 xxxx 第2行 xxxx ...
    使用中文标注与空格分隔，避免引号。
    """
    N = len(matrix)
    rows = []
    for i in range(N):
        rows.append(f"第{i+1}行 {''.join(matrix[i])}")
    return ' '.join(rows)