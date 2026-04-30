# filename: cipher_20_6.py
import math
import random
import string
from typing import List, Sequence

def rand_int(a: int, b: int) -> int:
    """
    Return a random integer N such that a <= N <= b.
    Assumes a <= b. If not, swap to be safe.
    """
    if a > b:
        a, b = b, a
    return random.randint(a, b)

def strlen(s: str) -> int:
    """
    Return the length of a string.
    """
    return len(s)

def get_alphabet(use_digits: bool) -> str:
    """
    Return the working alphabet for plaintext generation.
    - If use_digits is False: uppercase letters A-Z
    - If use_digits is True: uppercase letters A-Z plus digits 0-9
    """
    base = string.ascii_uppercase
    if use_digits:
        base += string.digits
    return base

def gen_plaintext_from_alphabet(length: int, alphabet: Sequence[str]) -> str:
    """
    Generate a random plaintext of given length using the provided alphabet.
    """
    if length <= 0:
        return ""
    if isinstance(alphabet, str):
        pool = alphabet
    else:
        pool = ''.join(alphabet)
    return ''.join(random.choice(pool) for _ in range(length))

def gen_pad_char(alphabet: Sequence[str]) -> str:
    """
    Pick a padding character that is guaranteed not to appear in the alphabet.
    """
    safe_pool = ['@', '#', '$', '%', '&', '*', '+', '-', '_', '=']
    if isinstance(alphabet, str):
        alphabet_set = set(alphabet)
    else:
        alphabet_set = set(''.join(alphabet))
    candidates = [ch for ch in safe_pool if ch not in alphabet_set]
    if not candidates:
        return '$'
    return random.choice(candidates)

def gen_perm(n: int) -> List[int]:
    """
    Generate a random permutation of 0..n-1, avoiding the identity permutation if possible.
    """
    if n <= 1:
        return [0]
    base = list(range(n))
    while True:
        p = random.sample(base, n)
        if p != base:
            return p

def display_perm(perm: List[int], base: int = 1) -> List[int]:
    """
    Display permutation with given base (0 or 1).
    """
    if base == 0:
        return list(perm)
    return [x + 1 for x in perm]

def count_rows(n: int, col_num: int) -> int:
    """
    Compute the number of rows when laying out n characters into col_num columns.
    """
    if col_num <= 0:
        raise ValueError("Column count must be positive.")
    return math.ceil(n / col_num)

# ---------- Internal helpers for general modes ----------

def _fill_matrix(data: str, rows: int, cols: int, mode: str, pad_char: str) -> List[List[str]]:
    """
    Fill a rows x cols matrix with data according to mode in {'row', 'col'}.
    Missing tail is padded with pad_char.
    """
    total = rows * cols
    if len(data) < total:
        data = data + pad_char * (total - len(data))
    matrix = [[pad_char] * cols for _ in range(rows)]
    idx = 0
    if mode == 'row':
        for r in range(rows):
            for c in range(cols):
                matrix[r][c] = data[idx]
                idx += 1
    elif mode == 'col':
        for c in range(cols):
            for r in range(rows):
                matrix[r][c] = data[idx]
                idx += 1
    else:
        raise ValueError("mode must be 'row' or 'col'")
    return matrix

def _read_matrix(matrix: List[List[str]], mode: str) -> str:
    """
    Read a matrix to string according to mode in {'row', 'col'}.
    """
    rows = len(matrix)
    cols = len(matrix[0]) if rows > 0 else 0
    out = []
    if mode == 'row':
        for r in range(rows):
            for c in range(cols):
                out.append(matrix[r][c])
    elif mode == 'col':
        for c in range(cols):
            for r in range(rows):
                out.append(matrix[r][c])
    else:
        raise ValueError("mode must be 'row' or 'col'")
    return ''.join(out)

def _apply_perm_from_orig(matrix_orig: List[List[str]], perm: List[int]) -> List[List[str]]:
    """
    Permutation semantics 'from_orig':
    perm[k] is the source column in original matrix used to form the k-th column in permuted matrix.
    """
    rows = len(matrix_orig)
    cols = len(matrix_orig[0]) if rows > 0 else 0
    matrix_perm = [[''] * cols for _ in range(rows)]
    for r in range(rows):
        for k in range(cols):
            matrix_perm[r][k] = matrix_orig[r][perm[k]]
    return matrix_perm

def _apply_perm_to_pos(matrix_orig: List[List[str]], perm: List[int]) -> List[List[str]]:
    """
    Permutation semantics 'to_pos':
    perm[j] is the destination column index of original column j in permuted matrix.
    """
    rows = len(matrix_orig)
    cols = len(matrix_orig[0]) if rows > 0 else 0
    matrix_perm = [[''] * cols for _ in range(rows)]
    for r in range(rows):
        for j in range(cols):
            matrix_perm[r][perm[j]] = matrix_orig[r][j]
    return matrix_perm

def _undo_perm_from_orig(matrix_perm: List[List[str]], perm: List[int]) -> List[List[str]]:
    """
    Inverse for 'from_orig':
    matrix_perm[r][k] = matrix_orig[r][perm[k]]
    => matrix_orig[r][j] = matrix_perm[r][inv[j]]
    """
    rows = len(matrix_perm)
    cols = len(matrix_perm[0]) if rows > 0 else 0
    inv = [0] * cols
    for k, j in enumerate(perm):
        inv[j] = k
    matrix_orig = [[''] * cols for _ in range(rows)]
    for r in range(rows):
        for j in range(cols):
            matrix_orig[r][j] = matrix_perm[r][inv[j]]
    return matrix_orig

def _undo_perm_to_pos(matrix_perm: List[List[str]], perm: List[int]) -> List[List[str]]:
    """
    Inverse for 'to_pos':
    matrix_perm[r][perm[j]] = matrix_orig[r][j]
    => matrix_orig[r][j] = matrix_perm[r][perm[j]]
    """
    rows = len(matrix_perm)
    cols = len(matrix_perm[0]) if rows > 0 else 0
    matrix_orig = [[''] * cols for _ in range(rows)]
    for r in range(rows):
        for j in range(cols):
            matrix_orig[r][j] = matrix_perm[r][perm[j]]
    return matrix_orig

# ---------- Legacy simple row-wise helpers (kept for compatibility) ----------

def _invert_perm(perm: List[int]) -> List[int]:
    inv = [0] * len(perm)
    for k, j in enumerate(perm):
        inv[j] = k
    return inv

def encrypt_transpose(plain_text: str, perm: List[int], col_num: int, pad_char: str = '$') -> str:
    """
    Legacy encryption: fill row-wise, apply 'from_orig', read row-wise.
    """
    return encrypt_transpose_general(plain_text, perm, col_num, pad_char, 'row', 'row', 'from_orig')

def decrypt_transpose(cipher_text: str, perm: List[int], col_num: int, pad_char: str = '$') -> str:
    """
    Legacy decryption: match legacy encryption.
    """
    return decrypt_transpose_general(cipher_text, perm, col_num, pad_char, 'row', 'row', 'from_orig')

# ---------- General encryption and decryption ----------

def encrypt_transpose_general(plain_text: str, perm: List[int], col_num: int, pad_char: str,
                              fill_mode: str, read_mode: str, perm_sem: str) -> str:
    """
    Generalized encryption:
    1) Fill original-order matrix by fill_mode
    2) Apply column permutation by perm_sem
    3) Read permuted matrix by read_mode to get ciphertext
    """
    if len(perm) != col_num:
        raise ValueError("Permutation length must equal column count.")
    rows = count_rows(len(plain_text), col_num)
    matrix_orig = _fill_matrix(plain_text, rows, col_num, fill_mode, pad_char)
    if perm_sem == 'from_orig':
        matrix_perm = _apply_perm_from_orig(matrix_orig, perm)
    elif perm_sem == 'to_pos':
        matrix_perm = _apply_perm_to_pos(matrix_orig, perm)
    else:
        raise ValueError("perm_sem must be 'from_orig' or 'to_pos'")
    return _read_matrix(matrix_perm, read_mode)

def decrypt_transpose_general(cipher_text: str, perm: List[int], col_num: int, pad_char: str,
                              fill_mode: str, read_mode: str, perm_sem: str) -> str:
    """
    Generalized decryption:
    1) Reconstruct permuted matrix by filling with cipher_text according to read_mode
    2) Undo permutation by perm_sem to restore original column order
    3) Read original-order matrix by fill_mode and remove all pad_char
    """
    if len(perm) != col_num:
        raise ValueError("Permutation length must equal column count.")
    rows = count_rows(len(cipher_text), col_num)
    matrix_perm = _fill_matrix(cipher_text, rows, col_num, read_mode, pad_char)
    if perm_sem == 'from_orig':
        matrix_orig = _undo_perm_from_orig(matrix_perm, perm)
    elif perm_sem == 'to_pos':
        matrix_orig = _undo_perm_to_pos(matrix_perm, perm)
    else:
        raise ValueError("perm_sem must be 'from_orig' or 'to_pos'")
    plain = _read_matrix(matrix_orig, fill_mode)
    return plain.replace(pad_char, '')

# ---------- Blocks-based helpers (new) ----------

def encrypt_blocks_general(plain_text: str, perm: List[int], col_num: int, pad_char: str,
                           fill_mode: str, read_mode: str, perm_sem: str, block_rows: int) -> str:
    """
    Encrypt per block, each block is block_rows x col_num, pad last block if needed.
    """
    if len(perm) != col_num:
        raise ValueError("Permutation length must equal column count.")
    if block_rows <= 0:
        raise ValueError("block_rows must be positive.")
    block_size = block_rows * col_num
    out = []
    total_len = len(plain_text)
    idx = 0
    while idx < total_len:
        chunk = plain_text[idx:idx + block_size]
        if len(chunk) < block_size:
            chunk = chunk + pad_char * (block_size - len(chunk))
        matrix_orig = _fill_matrix(chunk, block_rows, col_num, fill_mode, pad_char)
        if perm_sem == 'from_orig':
            matrix_perm = _apply_perm_from_orig(matrix_orig, perm)
        elif perm_sem == 'to_pos':
            matrix_perm = _apply_perm_to_pos(matrix_orig, perm)
        else:
            raise ValueError("perm_sem must be 'from_orig' or 'to_pos'")
        out.append(_read_matrix(matrix_perm, read_mode))
        idx += block_size
    return ''.join(out)

def decrypt_blocks_general(cipher_text: str, perm: List[int], col_num: int, pad_char: str,
                           fill_mode: str, read_mode: str, perm_sem: str, block_rows: int) -> str:
    """
    Decrypt per block. Ciphertext length is multiple of block_size due to padding at encryption time.
    """
    if len(perm) != col_num:
        raise ValueError("Permutation length must equal column count.")
    if block_rows <= 0:
        raise ValueError("block_rows must be positive.")
    block_size = block_rows * col_num
    if len(cipher_text) % block_size != 0:
        # Generator ensures divisibility; tolerate if not.
        pass
    out = []
    total_len = len(cipher_text)
    idx = 0
    while idx < total_len:
        chunk = cipher_text[idx:idx + block_size]
        matrix_perm = _fill_matrix(chunk, block_rows, col_num, read_mode, pad_char)
        if perm_sem == 'from_orig':
            matrix_orig = _undo_perm_from_orig(matrix_perm, perm)
        elif perm_sem == 'to_pos':
            matrix_orig = _undo_perm_to_pos(matrix_perm, perm)
        else:
            raise ValueError("perm_sem must be 'from_orig' or 'to_pos'")
        out.append(_read_matrix(matrix_orig, fill_mode))
        idx += block_size
    plain = ''.join(out)
    return plain.replace(pad_char, '')

# ---------- Multi-round pipeline (new) ----------

def gen_perm_chain(col_num: int, rounds: int) -> List[List[int]]:
    """
    Generate permutation chain for given rounds.
    Round 1: random non-identity permutation.
    Round 2: either inverse of round1 or another random nontrivial permutation distinct from round1.
    """
    if rounds not in (1, 2):
        rounds = 1
    p1 = gen_perm(col_num)
    chain = [p1]
    if rounds == 2:
        if random.choice([True, False]):
            # inverse of p1
            inv = _invert_perm(p1)
            # ensure not identity and not equal to p1
            if inv == list(range(col_num)) or inv == p1:
                # fallback to random distinct
                p2 = gen_perm(col_num)
                while p2 == p1 or p2 == list(range(col_num)):
                    p2 = gen_perm(col_num)
                chain.append(p2)
            else:
                chain.append(inv)
        else:
            p2 = gen_perm(col_num)
            while p2 == p1 or p2 == list(range(col_num)):
                p2 = gen_perm(col_num)
            chain.append(p2)
    return chain

def gen_fill_modes(rounds: int) -> List[str]:
    return [random.choice(['row', 'col']) for _ in range(rounds)]

def gen_read_modes(rounds: int) -> List[str]:
    return [random.choice(['row', 'col']) for _ in range(rounds)]

def gen_perm_sem_list(rounds: int) -> List[str]:
    return [random.choice(['from_orig', 'to_pos']) for _ in range(rounds)]

def encrypt_multi_round(plain_text: str, perm_chain: List[List[int]], col_num: int, pad_char: str,
                        fill_modes: List[str], read_modes: List[str], perm_sem_list: List[str],
                        block_rows: int) -> str:
    """
    Apply blocks-general encryption for each round sequentially.
    """
    if not (len(perm_chain) == len(fill_modes) == len(read_modes) == len(perm_sem_list)):
        raise ValueError("Round parameters length mismatch.")
    data = plain_text
    for r in range(len(perm_chain)):
        data = encrypt_blocks_general(data, perm_chain[r], col_num, pad_char,
                                      fill_modes[r], read_modes[r], perm_sem_list[r], block_rows)
    return data

def decrypt_multi_round(cipher_text: str, perm_chain: List[List[int]], col_num: int, pad_char: str,
                        fill_modes: List[str], read_modes: List[str], perm_sem_list: List[str],
                        block_rows: int) -> str:
    """
    Reverse of multi-round encryption: process rounds in reverse order.
    """
    if not (len(perm_chain) == len(fill_modes) == len(read_modes) == len(perm_sem_list)):
        raise ValueError("Round parameters length mismatch.")
    data = cipher_text
    for r in reversed(range(len(perm_chain))):
        data = decrypt_blocks_general(data, perm_chain[r], col_num, pad_char,
                                      fill_modes[r], read_modes[r], perm_sem_list[r], block_rows)
    return data

# ---------- Sanity checks and uniqueness ----------

def sanity_check(plain_text: str, perm: List[int], col_num: int, pad_char: str) -> bool:
    """
    Legacy sanity check for row-row-from_orig.
    """
    c = encrypt_transpose(plain_text, perm, col_num, pad_char)
    p = decrypt_transpose(c, perm, col_num, pad_char)
    return p == plain_text

def sanity_check_general(plain_text: str, perm: List[int], col_num: int, pad_char: str,
                         fill_mode: str, read_mode: str, perm_sem: str) -> bool:
    """
    General sanity check under given modes.
    """
    c = encrypt_transpose_general(plain_text, perm, col_num, pad_char, fill_mode, read_mode, perm_sem)
    p = decrypt_transpose_general(c, perm, col_num, pad_char, fill_mode, read_mode, perm_sem)
    return p == plain_text

def sanity_check_multi(plain_text: str, perm_chain: List[List[int]], col_num: int, pad_char: str,
                       fill_modes: List[str], read_modes: List[str], perm_sem_list: List[str],
                       block_rows: int) -> bool:
    """
    Sanity check for multi-round blocks pipeline.
    """
    c = encrypt_multi_round(plain_text, perm_chain, col_num, pad_char, fill_modes, read_modes, perm_sem_list, block_rows)
    p = decrypt_multi_round(c, perm_chain, col_num, pad_char, fill_modes, read_modes, perm_sem_list, block_rows)
    return p == plain_text

def verify_uniqueness_general(cipher_text: str, perm_chain: List[List[int]], col_num: int, pad_char: str,
                              fill_modes: List[str], read_modes: List[str], perm_sem_list: List[str],
                              block_rows: int, alphabet: Sequence[str]) -> bool:
    """
    Verify unique solution for the given ciphertext and rules.
    Conditions:
    - pad_char not in alphabet, so all padding is removable without ambiguity.
    - decryption is deterministic and is the exact inverse of encryption chain.
    - re-encryption of the decrypted plaintext equals the original ciphertext.
    This check is O(n) on length of ciphertext.
    """
    if isinstance(alphabet, str):
        alphabet_set = set(alphabet)
    else:
        alphabet_set = set(''.join(alphabet))
    if pad_char in alphabet_set:
        return False
    dec = decrypt_multi_round(cipher_text, perm_chain, col_num, pad_char, fill_modes, read_modes, perm_sem_list, block_rows)
    rec = encrypt_multi_round(dec, perm_chain, col_num, pad_char, fill_modes, read_modes, perm_sem_list, block_rows)
    return rec == cipher_text

def format_answer(plaintext: str, rows: int) -> str:
    """
    Produce the required answer format: [[明文]]====[[行数]]
    """
    return f'[[{plaintext}]]====[[{rows}]]'

# ---------- Random pickers and rule rendering ----------

def pick_fill_mode() -> str:
    return random.choice(['row', 'col'])

def pick_read_mode() -> str:
    return random.choice(['row', 'col'])

def pick_perm_sem() -> str:
    return random.choice(['from_orig', 'to_pos'])

def pick_rounds() -> int:
    # kept for compatibility; not used when rounds is fixed by YAML
    return random.choice([1, 2])

def _cn_fill(mode: str) -> str:
    return '按行从左到右逐行填入' if mode == 'row' else '按列从上到下逐列填入'

def _cn_read(mode: str) -> str:
    return '按行从左到右逐行读出' if mode == 'row' else '按列从上到下逐列读出'

def render_rules(fill_mode: str, read_mode: str, perm_sem: str, perm_base: int) -> str:
    """
    Render a concise Chinese description of rules consistent with the algorithm.
    """
    part_fill = _cn_fill(fill_mode)
    part_read = _cn_read(read_mode)
    if perm_sem == 'from_orig':
        perm_clause = f'置换采用以 {perm_base} 为起点的索引表示，其中第k个位置的数字表示置换后的第k列来自原始的该数字列'
    else:
        perm_clause = f'置换采用以 {perm_base} 为起点的索引表示，其中原始的第k列被放置到目标的第该数字列'
    return f'先{part_fill}矩阵并用填充符补齐整行整列，然后对列执行上述置换，最后{part_read}得到密文；解密则依反向流程恢复'

def render_rules_multi(fill_modes: List[str], read_modes: List[str], perm_sem_list: List[str],
                       perm_base: int, block_rows: int) -> str:
    """
    Render multi-round block rules in Chinese, aligned with algorithm.
    Now explicitly states that decryption removes all padding characters.
    """
    rounds = len(fill_modes)
    parts = [f'本题采用按 {block_rows} 行为一块的分块处理']
    for i in range(rounds):
        part_fill = _cn_fill(fill_modes[i])
        part_read = _cn_read(read_modes[i])
        if perm_sem_list[i] == 'from_orig':
            perm_clause = f'置换采用以 {perm_base} 为起点的索引表示，序号含义为置换后的第k列来自原始的该数字列'
        else:
            perm_clause = f'置换采用以 {perm_base} 为起点的索引表示，序号含义为原始的第k列被放置到目标的该数字列'
        parts.append(f'第 {i + 1} 轮流程为先{part_fill}并对所在块补齐整行整列，然后对列执行上述置换，最后{part_read}得到该轮输出（{perm_clause}）')
    parts.append('解密则按轮次逆序逐块执行反向流程恢复原始文本，并去除所有填充符得到明文')
    return '；'.join(parts)

def display_perm_list_text(perm_chain: List[List[int]], base: int) -> str:
    """
    Display multi-round permutation sequences with given base into a single text.
    """
    seqs = []
    for i, p in enumerate(perm_chain, 1):
        shown = display_perm(p, base)
        seqs.append(f'第{i}轮序列 {shown}')
    return '；'.join(seqs)