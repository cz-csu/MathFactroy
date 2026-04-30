# filename: cipher_19_0.py
from typing import List, Tuple, Dict
import random

# -----------------------
# 随机配置与基础生成函数
# -----------------------
def gen_rule_config() -> Dict[str, str]:
    """
    随机生成规则配置：
    - size: 5 或 6
    - mode: 'concat' | 'swap' | 'interleave'
    """
    size = random.choice([5, 6])
    mode = random.choice(['concat', 'swap', 'interleave'])
    return {'size': size, 'mode': mode}

def gen_block_size() -> int:
    """
    随机选择区块长度，取值于 {2, 4, 6}
    """
    return random.choice([2, 4, 6])

def gen_charset_by_size(size: int) -> str:
    """
    根据 size 返回对应字符集的随机排列：
    - size=5 -> 'ADFGX'
    - size=6 -> 'ADFGVX'
    """
    if size == 5:
        chars = list('ADFGX')
    elif size == 6:
        chars = list('ADFGVX')
    else:
        raise ValueError("size must be 5 or 6")
    random.shuffle(chars)
    return ''.join(chars)

def gen_alphabet_n(size: int) -> List[str]:
    """
    生成 size*size 个互异字符的列表。
    候选字符来自 26个大写字母 + 10个数字。
    """
    total = size * size
    pool = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
    if total > len(pool):
        raise ValueError("total exceeds pool size")
    return random.sample(pool, total)

def gen_matrix_n(alphabet: List[str], size: int) -> List[List[str]]:
    """
    用 size*size 个字符按行填充为 size x size 矩阵。
    """
    if not isinstance(alphabet, list) or len(alphabet) != size * size:
        raise ValueError("alphabet length must equal size*size")
    return [alphabet[i*size:(i+1)*size] for i in range(size)]

def gen_plaintext(alphabet: List[str], length: int) -> str:
    """
    从给定字母表中等概率采样指定长度的明文。
    """
    if not isinstance(length, int) or length <= 0:
        raise ValueError("length must be a positive int")
    if not isinstance(alphabet, list) or len(alphabet) == 0:
        raise ValueError("alphabet must be a non-empty list")
    return ''.join(random.choice(alphabet) for _ in range(length))

def format_matrix_rows_text(matrix: List[List[str]]) -> str:
    """
    将矩阵格式化为一行字符串，行间用分号+空格分隔，行内用空格分隔。
    例：'A B C D E; F G H I J; ...'
    """
    if not isinstance(matrix, list) or len(matrix) == 0:
        raise ValueError("matrix must be a list")
    size = len(matrix)
    if any(len(r) != size for r in matrix):
        raise ValueError("matrix must be square")
    rows = [' '.join(row) for row in matrix]
    return '; '.join(rows)

# -----------------------
# 行列映射阶段
# -----------------------
def _build_pos_maps(matrix: List[List[str]], char_set: str) -> Tuple[Dict[str, Tuple[int, int]], Dict[str, int]]:
    """
    构建：
    - pos_in_matrix: 矩阵字符 -> (行, 列)
    - pos_in_charset: 字符集字符 -> 索引
    """
    pos_in_matrix: Dict[str, Tuple[int, int]] = {}
    for r, row in enumerate(matrix):
        for c, ch in enumerate(row):
            pos_in_matrix[ch] = (r, c)
    pos_in_charset: Dict[str, int] = {ch: i for i, ch in enumerate(char_set)}
    return pos_in_matrix, pos_in_charset

def encrypt_general(plaintext: str, matrix: List[List[str]], char_set: str, mode: str) -> str:
    """
    第一阶段通用加密：
    - 对明文每个字符，找到其在矩阵中的(行,列)。
    - 将行号与列号映射到字符集对应字符（字符集按从左到右对应索引0到size-1）。
    - 根据 mode 生成序列：
      * concat: 所有行映射序列在前，列映射序列在后
      * swap: 列映射序列在前，行映射序列在后
      * interleave: 逐字符交替拼接 行映射 与 列映射
    """
    if not isinstance(plaintext, str):
        raise ValueError("plaintext must be a string")
    size = len(matrix)
    if not isinstance(char_set, str) or len(char_set) != size:
        raise ValueError("char_set length must equal matrix size")
    if not isinstance(matrix, list) or len(matrix) == 0 or any(len(r) != size for r in matrix):
        raise ValueError("matrix must be a square list")

    pos_in_matrix, _ = _build_pos_maps(matrix, char_set)

    rows_seq: List[str] = []
    cols_seq: List[str] = []

    for ch in plaintext:
        if ch not in pos_in_matrix:
            raise ValueError(f"Character {ch} not found in matrix")
        r, c = pos_in_matrix[ch]
        rows_seq.append(char_set[r])
        cols_seq.append(char_set[c])

    if mode == 'concat':
        return "".join(rows_seq) + "".join(cols_seq)
    elif mode == 'swap':
        return "".join(cols_seq) + "".join(rows_seq)
    elif mode == 'interleave':
        out = []
        for rl, cl in zip(rows_seq, cols_seq):
            out.append(rl)
            out.append(cl)
        return "".join(out)
    else:
        raise ValueError("invalid mode")

def decrypt_general(ciphertext: str, matrix: List[List[str]], char_set: str, mode: str) -> str:
    """
    第一阶段通用解密：
    - concat: 前半段为行序列，后半段为列序列
    - swap: 前半段为列序列，后半段为行序列
    - interleave: 密文按两个字符一组，组内前者为行映射，后者为列映射
    """
    if not isinstance(ciphertext, str):
        raise ValueError("ciphertext must be a string")
    size = len(matrix)
    if not isinstance(char_set, str) or len(char_set) != size:
        raise ValueError("char_set length must equal matrix size")
    if not isinstance(matrix, list) or len(matrix) == 0 or any(len(r) != size for r in matrix):
        raise ValueError("matrix must be a square list")

    n = len(ciphertext)
    if n % 2 != 0:
        raise ValueError("ciphertext length must be even")
    _, pos_in_charset = _build_pos_maps(matrix, char_set)

    plaintext_chars: List[str] = []

    if mode == 'concat':
        half = n // 2
        rows_part = ciphertext[:half]
        cols_part = ciphertext[half:]
        for rl, cl in zip(rows_part, cols_part):
            if rl not in pos_in_charset or cl not in pos_in_charset:
                raise ValueError("Invalid char in ciphertext mapping")
            r = pos_in_charset[rl]
            c = pos_in_charset[cl]
            plaintext_chars.append(matrix[r][c])
    elif mode == 'swap':
        half = n // 2
        cols_part = ciphertext[:half]
        rows_part = ciphertext[half:]
        for cl, rl in zip(cols_part, rows_part):
            if rl not in pos_in_charset or cl not in pos_in_charset:
                raise ValueError("Invalid char in ciphertext mapping")
            r = pos_in_charset[rl]
            c = pos_in_charset[cl]
            plaintext_chars.append(matrix[r][c])
    elif mode == 'interleave':
        for i in range(0, n, 2):
            rl = ciphertext[i]
            cl = ciphertext[i + 1]
            if rl not in pos_in_charset or cl not in pos_in_charset:
                raise ValueError("Invalid char in ciphertext mapping")
            r = pos_in_charset[rl]
            c = pos_in_charset[cl]
            plaintext_chars.append(matrix[r][c])
    else:
        raise ValueError("invalid mode")

    return "".join(plaintext_chars)

# -----------------------
# 第二阶段：区块置换
# -----------------------
def gen_perm_key(block_size: int) -> List[int]:
    """
    生成长度为 block_size 的置换键 p。
    语义：新区块第 j 位取自原区块第 p[j] 位（下标从 0 开始）。
    """
    if not isinstance(block_size, int) or block_size <= 0:
        raise ValueError("block_size must be positive int")
    p = list(range(block_size))
    random.shuffle(p)
    return p

def invert_perm(p: List[int]) -> List[int]:
    """
    求置换 p 的逆置换 q，使得 q[p[j]] = j
    """
    q = [0] * len(p)
    for j, k in enumerate(p):
        q[k] = j
    return q

def build_perm_text(p: List[int]) -> str:
    """
    返回人类可读的置换序列，使用 1 基计数。形如：'3 1 4 2'
    表示新区块第1位取原第3位，第2位取原第1位，...
    """
    return ' '.join(str(x + 1) for x in p)

def block_permute(text: str, p: List[int]) -> str:
    """
    按置换 p 对 text 做分组重排。要求 len(text) % len(p) == 0
    new[j] = old[p[j]] （每个区块内）
    """
    b = len(p)
    if len(text) % b != 0:
        raise ValueError("text length must be divisible by block size")
    out_blocks = []
    for i in range(0, len(text), b):
        block = text[i:i+b]
        new_block = ''.join(block[p[j]] for j in range(b))
        out_blocks.append(new_block)
    return ''.join(out_blocks)

def block_unpermute(text: str, p: List[int]) -> str:
    """
    逆置换：已知 new[j] = old[p[j]]，恢复 old
    old[k] = new[q[k]]，其中 q 是 p 的逆
    """
    b = len(p)
    if len(text) % b != 0:
        raise ValueError("text length must be divisible by block size")
    q = invert_perm(p)
    out_blocks = []
    for i in range(0, len(text), b):
        block = text[i:i+b]
        old_block = ''.join(block[q[k]] for k in range(b))
        out_blocks.append(old_block)
    return ''.join(out_blocks)

# -----------------------
# 两阶段管线与长度选择
# -----------------------
def encrypt_pipeline(plaintext: str, matrix: List[List[str]], char_set: str, mode: str, perm_key: List[int]) -> str:
    """
    两阶段加密：第一阶段行列映射 -> 第二阶段区块置换
    """
    stage1 = encrypt_general(plaintext, matrix, char_set, mode)
    return block_permute(stage1, perm_key)

def decrypt_pipeline(ciphertext: str, matrix: List[List[str]], char_set: str, mode: str, perm_key: List[int]) -> str:
    """
    两阶段解密：逆第二阶段区块置换 -> 第一阶段逆映射
    """
    stage1 = block_unpermute(ciphertext, perm_key)
    return decrypt_general(stage1, matrix, char_set, mode)

def pick_len_divisible(block_size: int, min_len: int, max_len: int) -> int:
    """
    选择一个明文长度 L，使得 2*L 可以被 block_size 整除。
    若区间内不存在可行 L，则退化为就近上调到可行值。
    """
    if min_len > max_len:
        min_len, max_len = max_len, min_len
    candidates = [L for L in range(min_len, max_len + 1) if (2 * L) % block_size == 0]
    if candidates:
        return random.choice(candidates)
    # 不存在可行值，取最小可行上调
    L = min_len
    while (2 * L) % block_size != 0:
        L += 1
    return L

# -----------------------
# 规则文本与唯一性验证
# -----------------------
def build_rule_text(size: int, mode: str, block_size: int, perm_key: List[int]) -> str:
    """
    返回中文规则说明文本，不包含英文引号。
    明确索引与方向约定：
    - 矩阵的行号与列号按从上到下从左到右以0到(size-1)计数
    - 字符集的字符顺序按从左到右对应索引0到(size-1)
    并解释两阶段流程与置换序列的含义（使用 1 基计数展示置换）。
    """
    size_minus_one = size - 1
    pre = f"{size}x{size}矩阵与长度为{size}的字符集用于分数化加密 索引约定为矩阵行列以0到{size_minus_one}计数 从上到下从左到右 对应字符集按从左到右映射索引0到{size_minus_one}"
    core1 = "第一阶段 对每个明文字符在矩阵中找到其行号与列号 将行号映射为字符集对应位置的字符 将列号映射为字符集对应位置的字符"
    if mode == 'concat':
        core1_tail = "第一阶段结果为全部行映射序列在前列映射序列在后的连接"
    elif mode == 'swap':
        core1_tail = "第一阶段结果为全部列映射序列在前行映射序列在后的连接"
    else:
        core1_tail = "第一阶段结果按明文字符逐个交替拼接行映射字符与列映射字符"
    perm_text = build_perm_text(perm_key)
    core2 = (
        f"第二阶段 将第一阶段得到的序列按长度为{block_size}的区块切分 "
        f"对每个区块按重排序列 {perm_text} 重新排列 "
        f"含义为新区块第j位取原区块第p_j位 位置从1开始计数 题目保证长度可整分"
    )
    end = "请严格按照题目要求输出统一格式的答案"
    return f"{pre} 规则如下 {core1} {core1_tail} {core2} {end}"

def enforce_uniqueness(ciphertext: str, matrix: List[List[str]], char_set: str, mode: str, perm_key: List[int]) -> bool:
    """
    闭环验证唯一性：解密得到明文，再按相同规则加密，应还原为相同密文。
    若失败则抛出异常以触发重抽样。
    """
    plain = decrypt_pipeline(ciphertext, matrix, char_set, mode, perm_key)
    re_enc = encrypt_pipeline(plain, matrix, char_set, mode, perm_key)
    if re_enc != ciphertext:
        raise ValueError("Uniqueness check failed: re-encoded ciphertext mismatch")
    return True

# 兼容旧接口（如被其他规范使用）
def gen_alphabet36() -> List[str]:
    base = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
    random.shuffle(base)
    return base

def gen_matrix(alphabet36: List[str]) -> List[List[str]]:
    if not isinstance(alphabet36, list) or len(alphabet36) != 36:
        raise ValueError("alphabet36 must be a list of length 36")
    return [alphabet36[i*6:(i+1)*6] for i in range(6)]

def encrypt_adfgvx(plaintext: str, matrix: List[List[str]], char_set: str) -> str:
    return encrypt_general(plaintext, matrix, char_set, 'concat')

def decrypt_adfgvx(ciphertext: str, matrix: List[List[str]], char_set: str) -> str:
    return decrypt_general(ciphertext, matrix, char_set, 'concat')

def build_answer_wrappers() -> Dict[str, str]:
    """
    随机选择答案包裹样式：
    - 双方括号: [[ ]]
    - 双小括号: (( ))
    - 双尖括号: << >>
    返回 dict: {'prefix','suffix','type_text'}
    """
    schemes = [
        {'prefix': '[[', 'suffix': ']]', 'type_text': '双方括号'},
        {'prefix': '((', 'suffix': '))', 'type_text': '双小括号'},
        {'prefix': '<<', 'suffix': '>>', 'type_text': '双尖括号'},
    ]
    return random.choice(schemes)

def render_example(prefix: str, suffix: str, content: str) -> str:
    """
    生成示例文本，不含英文引号。
    """
    return f"{prefix}{content}{suffix}"

def build_answer_note() -> str:
    """
    返回统一且强制的答案格式说明。
    """
    return "请仅输出包裹后的最终字符串 不要包含空格或其他附加字符"