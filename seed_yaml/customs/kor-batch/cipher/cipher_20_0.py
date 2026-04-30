# cipher_20_0.py
import random
from typing import List, Tuple, Optional
from itertools import permutations

UPPER = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def rand_int(a: int, b: int) -> int:
    return random.randint(a, b)

def rand_choice(seq):
    if not seq:
        return None
    return random.choice(seq)

def rand_non_multiple(a: int, b: int, k: int) -> int:
    """
    在区间[a,b]内随机取一个不被k整除的整数；若失败则回退到最接近的非倍数。
    """
    if k == 0:
        return rand_int(a, b)
    candidates = [x for x in range(a, b + 1) if x % k != 0]
    if candidates:
        return random.choice(candidates)
    # 兜底：从a开始向上找最近的非倍数
    x = a
    while x <= b and x % k == 0:
        x += 1
    if x <= b:
        return x
    # 再从b向下找
    x = b
    while x >= a and x % k == 0:
        x -= 1
    return x if x >= a else a

def gen_perm(cols: int) -> List[int]:
    if cols <= 0:
        return []
    return random.sample(list(range(cols)), cols)

def gen_plaintext(n: int, pad: str, alphabet: str = UPPER) -> str:
    if n <= 0:
        return ''
    # 避免使用补齐符号
    safe_alphabet = ''.join(ch for ch in alphabet if ch != pad)
    if not safe_alphabet:
        safe_alphabet = alphabet
    return ''.join(random.choice(safe_alphabet) for _ in range(n))

def _chunk(s: str, n: int) -> List[str]:
    if n <= 0:
        return []
    return [s[i:i+n] for i in range(0, len(s), n)]

def _is_valid_perm(perm: List[int], cols: int) -> bool:
    return isinstance(perm, list) and len(perm) == cols and sorted(perm) == list(range(cols))

def _apply_perm_row(row: str, perm: List[int], perm_mode: str) -> str:
    cols = len(row)
    if not _is_valid_perm(perm, cols):
        return ''
    out = [''] * cols
    if perm_mode == 'take':
        for i in range(cols):
            out[i] = row[perm[i]]
    elif perm_mode == 'place':
        for i in range(cols):
            out[perm[i]] = row[i]
    else:
        return ''
    return ''.join(out)

def _invert_row(row: str, perm: List[int], perm_mode: str) -> str:
    cols = len(row)
    if not _is_valid_perm(perm, cols):
        return ''
    out = [''] * cols
    if perm_mode == 'take':
        inv = [0] * cols
        for i, p in enumerate(perm):
            inv[p] = i
        for j in range(cols):
            out[j] = row[inv[j]]
    elif perm_mode == 'place':
        for i in range(cols):
            out[i] = row[perm[i]]
    else:
        return ''
    return ''.join(out)

def encrypt_transpose_ext(plaintext: str,
                          perm: List[int],
                          cols: int,
                          pad: str,
                          perm_mode: str,
                          emit_by: str) -> str:
    if cols <= 0 or not _is_valid_perm(perm, cols) or not isinstance(pad, str) or len(pad) != 1:
        return ''
    rows = _chunk(plaintext, cols)
    if not rows:
        return ''
    last = rows[-1]
    if len(last) < cols:
        rows[-1] = last + pad * (cols - len(last))
    permuted_rows = []
    for r in rows:
        if len(r) < cols:
            r = r + pad * (cols - len(r))
        out_r = _apply_perm_row(r, perm, perm_mode)
        if not out_r:
            return ''
        permuted_rows.append(out_r)
    if emit_by == 'row':
        return ''.join(permuted_rows)
    elif emit_by == 'col':
        nrows = len(permuted_rows)
        out_chars = []
        for c in range(cols):
            for rr in range(nrows):
                out_chars.append(permuted_rows[rr][c])
        return ''.join(out_chars)
    else:
        return ''

def decrypt_transpose_ext(ciphertext: str,
                          perm: List[int],
                          cols: int,
                          pad: str,
                          perm_mode: str,
                          emit_by: str) -> str:
    if cols <= 0 or not _is_valid_perm(perm, cols) or not isinstance(pad, str) or len(pad) != 1:
        return ''
    if not ciphertext:
        return ''
    if len(ciphertext) % cols != 0:
        return ''
    nrows = len(ciphertext) // cols
    if emit_by == 'row':
        permuted_rows = _chunk(ciphertext, cols)
    elif emit_by == 'col':
        grid = [[''] * cols for _ in range(nrows)]
        idx = 0
        for c in range(cols):
            for r in range(nrows):
                grid[r][c] = ciphertext[idx]
                idx += 1
        permuted_rows = [''.join(grid[r]) for r in range(nrows)]
    else:
        return ''
    orig_rows = []
    for pr in permuted_rows:
        orig = _invert_row(pr, perm, perm_mode)
        if not orig:
            return ''
        orig_rows.append(orig)
    # 若存在补齐符号，仅去除末尾连续补齐符号（明文生成避免补齐符号，因此不会误删真实字符）
    return ''.join(orig_rows).rstrip(pad)

def validate_encryption_ext(plaintext: str,
                            perm: List[int],
                            cols: int,
                            pad: str,
                            perm_mode: str,
                            emit_by: str,
                            ciphertext: str) -> bool:
    if not _is_valid_perm(perm, cols):
        return False
    expected = encrypt_transpose_ext(plaintext, perm, cols, pad, perm_mode, emit_by)
    return expected == ciphertext

def validate_decryption_ext(ciphertext: str,
                            perm: List[int],
                            cols: int,
                            pad: str,
                            perm_mode: str,
                            emit_by: str,
                            plaintext: str) -> bool:
    if not _is_valid_perm(perm, cols):
        return False
    dec = decrypt_transpose_ext(ciphertext, perm, cols, pad, perm_mode, emit_by)
    if dec != plaintext:
        return False
    reen = encrypt_transpose_ext(dec, perm, cols, pad, perm_mode, emit_by)
    return reen == ciphertext

def perm_definition_sentence(perm_mode: str) -> str:
    if perm_mode == 'take':
        return '置换定义为新行第i列取自原行第perm[i]列 下标从0开始'
    elif perm_mode == 'place':
        return '置换定义为新行的perm[i]列取自原行第i列 下标从0开始'
    return '置换定义未设置'

def emit_sentence(emit_by: str) -> str:
    if emit_by == 'row':
        return '每行重排后按行顺序直接连接'
    elif emit_by == 'col':
        return '每行重排后按列自上而下逐列连接'
    return '读出顺序未设置'

def invert_perm(perm: List[int]) -> List[int]:
    cols = len(perm)
    inv = [0] * cols
    for i, p in enumerate(perm):
        inv[p] = i
    return inv

def effective_perm(perm: List[int], perm_mode: str) -> List[int]:
    if perm_mode == 'take':
        return list(perm)
    elif perm_mode == 'place':
        return invert_perm(perm)
    else:
        return []

def _format_key_string(perm: List[int], perm_mode: str, emit_by: str) -> str:
    pstr = '[' + ','.join(str(x) for x in perm) + ']'
    return f'perm={pstr};perm_mode={perm_mode};emit_by={emit_by}'

def _format_canonical_string(eff_perm: List[int], emit_by: str) -> str:
    return _format_key_string(eff_perm, 'take', emit_by)

def _enumerate_matching_keys(plain: str, cipher: str, cols: int, pad: str) -> List[Tuple[List[int], str, str]]:
    if cols <= 0:
        return []
    matches: List[Tuple[List[int], str, str]] = []
    for perm in permutations(range(cols)):
        perm_list = list(perm)
        for perm_mode in ('take', 'place'):
            for emit_by in ('row', 'col'):
                enc = encrypt_transpose_ext(plain, perm_list, cols, pad, perm_mode, emit_by)
                if enc == cipher:
                    matches.append((perm_list, perm_mode, emit_by))
    return matches

def enumerate_canonical_matching_keys(plain: str, cipher: str, cols: int, pad: str):
    raw = _enumerate_matching_keys(plain, cipher, cols, pad)
    canon = set()
    for perm, mode, emit_by in raw:
        eff = tuple(effective_perm(perm, mode))
        canon.add((eff, emit_by))
    return canon

def _gen_discriminative_plain(cols: int, rows: int, pad: str) -> str:
    # 构造具有位置差异的明文，避免使用补齐符号
    choices = [ch for ch in UPPER if ch != pad] + [ch for ch in '0123456789' if ch != pad]
    if not choices:
        choices = list(UPPER)
    base = []
    nxt = 0
    for _ in range(rows * cols):
        base.append(choices[nxt % len(choices)])
        nxt += 1
    return ''.join(base)

def gen_training_pair_unique(cols: int,
                             perm: List[int],
                             pad: str,
                             perm_mode: str,
                             emit_by: str,
                             max_tries: int = 800,
                             rows: int = 3) -> Tuple[str, str]:
    """
    生成唯一可判定的参考明密对 (plain, cipher)，确保 canonical (effective_perm, emit_by) 唯一。
    参考明文长度为列数的整数倍，不包含补齐符号。
    """
    if cols <= 0 or not _is_valid_perm(perm, cols) or not isinstance(pad, str) or len(pad) != 1:
        return ('', '')
    row_plan = [max(2, rows), rows + 1, rows + 2, rows + 3, rows + 4, rows + 5]
    for r in row_plan:
        length = r * cols
        tries = 0
        while tries < max_tries:
            tries += 1
            # 明文不含补齐符号且长度为列数倍数
            plain = gen_plaintext(length, pad)
            cipher = encrypt_transpose_ext(plain, perm, cols, pad, perm_mode, emit_by)
            if not cipher:
                continue
            canon = enumerate_canonical_matching_keys(plain, cipher, cols, pad)
            if len(canon) == 1:
                return (plain, cipher)
    # 结构化兜底
    for r in range(row_plan[-1], row_plan[-1] + 6):
        plain = _gen_discriminative_plain(cols, r, pad)
        cipher = encrypt_transpose_ext(plain, perm, cols, pad, perm_mode, emit_by)
        if not cipher:
            continue
        canon = enumerate_canonical_matching_keys(plain, cipher, cols, pad)
        if len(canon) == 1:
            return (plain, cipher)
    # 进一步兜底（极少发生）
    r = row_plan[-1] + 6
    while r < row_plan[-1] + 20:
        plain = _gen_discriminative_plain(cols, r, pad)
        cipher = encrypt_transpose_ext(plain, perm, cols, pad, perm_mode, emit_by)
        if cipher:
            canon = enumerate_canonical_matching_keys(plain, cipher, cols, pad)
            if len(canon) == 1:
                return (plain, cipher)
        r += 1
    plain = _gen_discriminative_plain(cols, max(2, rows), pad)
    cipher = encrypt_transpose_ext(plain, perm, cols, pad, perm_mode, emit_by)
    return (plain, cipher if cipher else '')

def recover_key_string(plain: str, cipher: str, cols: int, pad: str) -> str:
    canon = enumerate_canonical_matching_keys(plain, cipher, cols, pad)
    if len(canon) != 1:
        return ''
    (eff_perm_t, emit_by) = next(iter(canon))
    eff_perm = list(eff_perm_t)
    return _format_canonical_string(eff_perm, emit_by)

def _parse_key_answer_string(ans_str: str) -> Optional[Tuple[List[int], str, str]]:
    if not isinstance(ans_str, str):
        return None
    s = ans_str.strip()
    parts = s.split(';')
    if len(parts) != 3:
        return None
    p0 = parts[0].strip()
    if not p0.startswith('perm='):
        return None
    p_br = p0[len('perm='):]
    if not (p_br.startswith('[') and p_br.endswith(']')):
        return None
    inner = p_br[1:-1]
    if inner == '':
        perm_list = []
    else:
        try:
            # 允许存在小的空格
            perm_list = [int(x.strip()) for x in inner.split(',')]
        except Exception:
            return None
    p1 = parts[1].strip()
    if not p1.startswith('perm_mode='):
        return None
    perm_mode = p1[len('perm_mode='):].strip()
    if perm_mode not in ('take', 'place'):
        return None
    p2 = parts[2].strip()
    if not p2.startswith('emit_by='):
        return None
    emit_by = p2[len('emit_by='):].strip()
    if emit_by not in ('row', 'col'):
        return None
    return (perm_list, perm_mode, emit_by)

def validate_key_answer_string(plain: str, cipher: str, cols: int, pad: str, ans_str: str) -> bool:
    canon = recover_key_string(plain, cipher, cols, pad)
    if canon == '':
        return False
    parsed = _parse_key_answer_string(ans_str)
    if parsed is None:
        return False
    perm_list, perm_mode, emit_by = parsed
    if not _is_valid_perm(perm_list, cols):
        return False
    eff = effective_perm(perm_list, perm_mode)
    user_canon = _format_canonical_string(eff, emit_by)
    return user_canon == canon

# 将答案安全包裹为[[...]]，避免外层系统二次封装污染
def wrap_brackets(s: str) -> str:
    if not isinstance(s, str):
        s = str(s)
    return f'[[{s}]]'