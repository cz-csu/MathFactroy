# cipher_2_1.py
import random
import string
from fractions import Fraction

# =========================
# 固定替换表（原始版本）
# =========================
ENCRYPTION_TABLE = {
    'A': '!', 'B': '@', 'C': '#', 'D': '$',
    'E': '%', 'F': '^', 'G': '&', 'H': '*',
    'I': '(', 'J': ')', 'K': '_', 'L': '+',
    'M': '=', 'N': '~', 'O': '?', 'P': '/',
    'Q': '0', 'R': ':', 'S': ';', 'T': '<',
    'U': '>', 'V': '1', 'W': '2', 'X': '3',
    'Y': '4', 'Z': '5'
}
DECRYPTION_TABLE = {v: k for k, v in ENCRYPTION_TABLE.items()}
SYMBOL_POOL = ['!', '@', '#', '$', '%', '^', '&', '*', '(', ')',
               '_', '+', '=', '~', '?', '/', '0', ':', ';', '<',
               '>', '1', '2', '3', '4', '5']

# =========================
# 基础校验与工具
# =========================
def _validate_plaintext(s: str) -> None:
    if not isinstance(s, str):
        raise ValueError('plaintext must be a string')
    if not s:
        raise ValueError('plaintext must be non-empty')
    for ch in s:
        if ch not in string.ascii_uppercase:
            raise ValueError(f'invalid plaintext character: {ch}')

def _validate_ciphertext(s: str, table=None) -> None:
    if not isinstance(s, str):
        raise ValueError('ciphertext must be a string')
    if not s:
        raise ValueError('ciphertext must be non-empty')
    mapping = table if table is not None else DECRYPTION_TABLE
    if table is not None:
        mapping = {v: k for k, v in table.items()}
    for ch in s:
        if ch not in mapping:
            raise ValueError(f'invalid ciphertext symbol: {ch}')

def make_range(n: int):
    if not isinstance(n, int) or n < 1:
        raise ValueError('n must be a positive integer')
    return list(range(n))

def pick_length(n_min: int, n_max: int) -> int:
    if not (isinstance(n_min, int) and isinstance(n_max, int)):
        raise ValueError('length bounds must be integers')
    if n_min < 0 or n_max < n_min:
        raise ValueError('invalid length bounds')
    return random.randint(n_min, n_max)

# =========================
# 文本/编码/移位/加密
# =========================
def encrypt_text(plaintext: str) -> str:
    _validate_plaintext(plaintext)
    return ''.join(ENCRYPTION_TABLE[ch] for ch in plaintext)

def decrypt_text(ciphertext: str) -> str:
    _validate_ciphertext(ciphertext)
    return ''.join(DECRYPTION_TABLE[ch] for ch in ciphertext)

def decrypt_with_table(ciphertext: str, table: dict) -> str:
    if not isinstance(table, dict) or set(table.keys()) != set(chr(65 + i) for i in range(26)):
        raise ValueError('invalid substitution table')
    _validate_ciphertext(ciphertext, table)
    inv = {v: k for k, v in table.items()}
    return ''.join(inv[ch] for ch in ciphertext)

def gen_plaintext_len(n: int) -> str:
    if not isinstance(n, int) or n < 1:
        raise ValueError('n must be a positive integer')
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(n))

def text_to_codes(s: str):
    _validate_plaintext(s)
    return [ord(ch) - 65 for ch in s]

def codes_to_text(codes):
    if not all(isinstance(x, int) and 0 <= x <= 25 for x in codes):
        raise ValueError('codes must be ints in [0,25]')
    return ''.join(chr(x + 65) for x in codes)

def shift_codes(codes, k: int):
    if not isinstance(k, int):
        raise ValueError('k must be int')
    return [(x + k) % 26 for x in codes]

def encrypt_pipeline(plaintext: str, k: int) -> str:
    _validate_plaintext(plaintext)
    y_codes = shift_codes(text_to_codes(plaintext), k)
    shifted_text = codes_to_text(y_codes)
    return encrypt_text(shifted_text)

# =========================
# 随机/固定置换表与管道
# =========================
def gen_substitution_table(randomize_flag) -> dict:
    if randomize_flag:
        pool = SYMBOL_POOL[:]
        random.shuffle(pool)
        return {chr(ord('A') + i): pool[i] for i in range(26)}
    else:
        return ENCRYPTION_TABLE.copy()

def encrypt_with_table(plaintext: str, k: int, table: dict) -> str:
    _validate_plaintext(plaintext)
    if not isinstance(table, dict) or set(table.keys()) != set(chr(65 + i) for i in range(26)):
        raise ValueError('invalid substitution table')
    y_codes = shift_codes(text_to_codes(plaintext), k)
    shifted_text = codes_to_text(y_codes)
    return ''.join(table[ch] for ch in shifted_text)

def format_mapping(table: dict) -> str:
    items = [f"{chr(65 + i)}->{table[chr(65 + i)]}" for i in range(26)]
    return ', '.join(items)

# =========================
# 满秩矩阵与线性系统工具
# =========================
def _rank_over_rationals(mat):
    A = [[Fraction(x) for x in row] for row in mat]
    n_rows = len(A)
    n_cols = len(A[0]) if n_rows > 0 else 0
    rank = 0
    col = 0
    for r in range(n_rows):
        pivot_row = None
        for rr in range(r, n_rows):
            if col < n_cols and A[rr][col] != 0:
                pivot_row = rr
                break
        while pivot_row is None and col + 1 < n_cols:
            col += 1
            for rr in range(r, n_rows):
                if A[rr][col] != 0:
                    pivot_row = rr
                    break
        if pivot_row is None:
            break
        A[r], A[pivot_row] = A[pivot_row], A[r]
        pivot = A[r][col]
        A[r] = [v / pivot for v in A[r]]
        for rr in range(n_rows):
            if rr != r and A[rr][col] != 0:
                factor = A[rr][col]
                A[rr] = [A[rr][c] - factor * A[r][c] for c in range(n_cols)]
        rank += 1
        col += 1
        if col >= n_cols:
            break
    return rank

def random_invertible_matrix(n: int, min_coef: int, max_coef: int):
    if not (isinstance(n, int) and n >= 1):
        raise ValueError('n must be positive int')
    if not (isinstance(min_coef, int) and isinstance(max_coef, int)):
        raise ValueError('coef bounds must be int')
    if min_coef > max_coef:
        raise ValueError('invalid coef bounds')
    while True:
        A = [[random.randint(min_coef, max_coef) for _ in range(n)] for _ in range(n)]
        if _rank_over_rationals(A) == n:
            return A

def mat_vec_mul(A, v):
    n = len(A)
    if n == 0 or len(A[0]) != len(v):
        raise ValueError('dimension mismatch in mat_vec_mul')
    return [sum(A[i][j] * v[j] for j in range(len(v))) for i in range(n)]

def format_linear_system(A, b):
    rows = ['[' + ','.join(str(c) for c in row) + ']' for row in A]
    left = ';'.join(rows)
    right = '[' + ','.join(str(x) for x in b) + ']'
    n = len(A)
    return f'系数矩阵行为：{left}。右端常量为：{right}。变量依次为x1到x{n}。'

def pick_eq_rows(n: int):
    if not isinstance(n, int) or n < 1:
        raise ValueError('n must be positive')
    rmin = max(1, n - 3)
    rmax = max(1, n - 1)
    r = random.randint(rmin, rmax)
    rows = random.sample(range(n), r)
    rows.sort()
    return rows

def format_linear_system_subset(A, b, rows):
    terms = []
    for idx, r in enumerate(rows, 1):
        coeffs = A[r]
        lhs_terms = []
        for j, a in enumerate(coeffs, 1):
            if a == 0:
                continue
            if a == 1:
                lhs_terms.append(f'x{j}')
            else:
                lhs_terms.append(f'{a}*x{j}')
        lhs = ' + '.join(lhs_terms) if lhs_terms else '0'
        terms.append(f'({idx}) {lhs} = {b[r]}')
    return '；'.join(terms)

# =========================
# 额外线性约束构造（和/差/三元和）
# =========================
def pick_pair_count(n: int) -> int:
    if n < 2:
        return 0
    return random.randint(1, min(2, max(1, n // 2)))

def pick_triple_count(n: int) -> int:
    return random.randint(0, min(1, max(0, n // 3)))

def pick_diff_count(n: int) -> int:
    return random.randint(0, min(2, max(0, n - 1)))

def _unique_pairs(n, count):
    all_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    random.shuffle(all_pairs)
    return all_pairs[:min(count, len(all_pairs))]

def _unique_triples(n, count):
    indices = list(range(n))
    triples = []
    tried = 0
    target = min(count, max(0, n * (n - 1) * (n - 2) // 6))
    while len(triples) < target and tried < 1000:
        t = tuple(sorted(random.sample(indices, 3)))
        if t not in triples:
            triples.append(t)
        tried += 1
    return triples

def build_pair_sums(x_codes, count: int):
    n = len(x_codes)
    pairs = _unique_pairs(n, count)
    return [[i, j, x_codes[i] + x_codes[j]] for (i, j) in pairs]

def build_triple_sums(x_codes, count: int):
    n = len(x_codes)
    triples = _unique_triples(n, count)
    return [[i, j, k, x_codes[i] + x_codes[j] + x_codes[k]] for (i, j, k) in triples]

def build_diffs(x_codes, count: int):
    n = len(x_codes)
    pairs = _unique_pairs(n, count)
    return [[i, j, x_codes[i] - x_codes[j]] for (i, j) in pairs]

def format_pair_constraints(pairs):
    if not pairs:
        return '无'
    items = [f'({idx}) x{p[0] + 1} + x{p[1] + 1} = {p[2]}' for idx, p in enumerate(pairs, 1)]
    return '；'.join(items)

def format_triple_constraints(triples):
    if not triples:
        return '无'
    items = [f'({idx}) x{t[0] + 1} + x{t[1] + 1} + x{t[2] + 1} = {t[3]}' for idx, t in enumerate(triples, 1)]
    return '；'.join(items)

def format_diff_constraints(diffs):
    if not diffs:
        return '无'
    items = [f'({idx}) x{d[0] + 1} - x{d[1] + 1} = {d[2]}' for idx, d in enumerate(diffs, 1)]
    return '；'.join(items)

# =========================
# 权重和与区块和
# =========================
def pick_weighted_count(n: int) -> int:
    if n < 2:
        return 0
    return random.randint(1, min(2, max(1, n // 2)))

def build_weighted_checks(x_codes, count: int):
    n = len(x_codes)
    res = []
    for _ in range(count):
        term_cnt = random.randint(2, min(5, n))
        idxs = random.sample(range(n), term_cnt)
        weights = [random.randint(1, 5) for _ in range(term_cnt)]
        tgt = sum(w * x_codes[i] for w, i in zip(weights, idxs))
        res.append([idxs, weights, tgt])
    return res

def lengths_of_weighted(wlist):
    return [len(item[0]) for item in wlist]

def format_weighted_checks(wlist):
    if not wlist:
        return '无'
    items = []
    for idx, (idxs, ws, tgt) in enumerate(wlist, 1):
        terms = []
        for i, w in zip(idxs, ws):
            if w == 1:
                terms.append(f'x{i + 1}')
            else:
                terms.append(f'{w}*x{i + 1}')
        lhs = ' + '.join(terms) if terms else '0'
        items.append(f'({idx}) {lhs} = {tgt}')
    return '；'.join(items)

def pick_block_count(n: int) -> int:
    if n < 3:
        return 0
    return random.randint(0, 1)

def build_block_sums(x_codes, count: int):
    n = len(x_codes)
    chosen = set()
    res = []
    tries = 0
    while len(res) < count and tries < 100:
        s = random.randint(0, n - 2)
        L = random.randint(2, min(5, n - s))
        key = (s, L)
        if key not in chosen:
            chosen.add(key)
            tgt = sum(x_codes[s:s + L])
            res.append([s, L, tgt])
        tries += 1
    return res

def format_block_constraints(blist):
    if not blist:
        return '无'
    items = []
    for idx, (s, L, tgt) in enumerate(blist, 1):
        terms = [f'x{j + 1}' for j in range(s, s + L)]
        lhs = ' + '.join(terms) if terms else '0'
        items.append(f'({idx}) {lhs} = {tgt}')
    return '；'.join(items)