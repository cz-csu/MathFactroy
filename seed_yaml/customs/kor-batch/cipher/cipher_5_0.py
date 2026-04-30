# cipher_5_0.py
# 高阶仿射加密与解密（双字母表、位置相关位移）及随机生成工具（含任务模式、参数恢复与唯一性验证）

import random
import string
from math import gcd

# 默认模（若未特别说明，使用26个大写字母）
M_DEFAULT = 26

def random_int(a: int, b: int) -> int:
    """返回区间[a, b]内的随机整数"""
    return random.randint(a, b)

def generate_affine_alphabet() -> str:
    """生成一个26个大写字母的随机排列作为自定义字母表"""
    letters = list(string.ascii_uppercase)
    random.shuffle(letters)
    return "".join(letters)

def generate_affine_alphabet_distinct(base_alphabet: str) -> str:
    """
    生成与base_alphabet显著不同的字母表，保证至少有13个位置不同
    """
    while True:
        cand = generate_affine_alphabet()
        diff = sum(1 for i in range(len(base_alphabet)) if base_alphabet[i] != cand[i])
        if diff >= 13:
            return cand

def pick_coprime_A() -> int:
    """从模26的可逆元中随机选择A，排除1以增加难度"""
    invertible = [3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
    return random.choice(invertible)

def pick_B() -> int:
    """随机选择位移B（0..25）"""
    return random.randint(0, M_DEFAULT - 1)

def compute_length(s: str) -> int:
    """返回字符串长度"""
    if s is None:
        return 0
    return len(s)

def egcd(a: int, b: int):
    """扩展欧几里得算法"""
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1

def modinv(a: int, m: int = M_DEFAULT) -> int:
    """返回a在模m下的乘法逆元，若不存在抛出异常"""
    a %= m
    g, x, _ = egcd(a, m)
    if g != 1:
        raise ValueError("no modular inverse")
    return x % m

def _build_maps(alphabet: str):
    """根据给定字母表构建索引映射"""
    lt = {ch: i for i, ch in enumerate(alphabet)}
    it = {i: ch for i, ch in enumerate(alphabet)}
    return lt, it

def modulus_of_alphabet(alphabet: str) -> int:
    """返回字母表长度"""
    return len(alphabet)

def generate_plaintext(alphabet: str, length: int) -> str:
    """基于给定字母表生成指定长度的随机明文"""
    return "".join(random.choice(alphabet) for _ in range(length))

def encrypt_text(plaintext: str, A: int = 3, B: int = 5, alphabet: str = None) -> str:
    """基础仿射加密：y = (A*x + B) mod M，其中M为字母表长度，统一字母表"""
    if alphabet is None:
        alphabet = string.ascii_uppercase
    lt, it = _build_maps(alphabet)
    M = len(alphabet)
    res = []
    for ch in plaintext:
        x = lt[ch]
        y = (A * x + B) % M
        res.append(it[y])
    return "".join(res)

def decrypt_text(ciphertext: str, A: int = 3, B: int = 5, alphabet: str = None) -> str:
    """基础仿射解密：x = A_inv * (y - B) mod M，统一字母表"""
    if alphabet is None:
        alphabet = string.ascii_uppercase
    lt, it = _build_maps(alphabet)
    M = len(alphabet)
    A_inv = modinv(A, M)
    res = []
    for ch in ciphertext:
        y = lt[ch]
        x = (A_inv * ((y - B) % M)) % M
        res.append(it[x])
    return "".join(res)

def pick_task_mode() -> int:
    """随机选择任务模式：1或2"""
    return random.choice([1, 2])

# ========================= 位置相关位移与双字母表增强 =========================

def encrypt_text_progressive(plaintext: str, A: int, B: int, K: int, alphabet: str) -> str:
    """
    单字母表位置相关位移加密：第i个字符使用 B_i = (B + i*K) mod M
    y_i = (A * x_i + B_i) mod M（输出字母来自同一alphabet）
    """
    lt, it = _build_maps(alphabet)
    M = len(alphabet)
    res = []
    for i, ch in enumerate(plaintext):
        x = lt[ch]
        Bi = (B + i * K) % M
        y = (A * x + Bi) % M
        res.append(it[y])
    return "".join(res)

def decrypt_text_progressive(ciphertext: str, A: int, B: int, K: int, alphabet: str) -> str:
    """
    单字母表位置相关位移解密：第i个字符使用 B_i = (B + i*K) mod M
    x_i = A_inv * (y_i - B_i) mod M（输入输出均使用同一alphabet）
    """
    lt, it = _build_maps(alphabet)
    M = len(alphabet)
    A_inv = modinv(A, M)
    res = []
    for i, ch in enumerate(ciphertext):
        y = lt[ch]
        Bi = (B + i * K) % M
        x = (A_inv * ((y - Bi) % M)) % M
        res.append(it[x])
    return "".join(res)

def encrypt_text_dual_progressive(plaintext: str, A: int, B: int, K: int, alphabet1: str, alphabet2: str) -> str:
    """
    双字母表位置相关位移加密：
    - 明文字母来自 alphabet1
    - 第i个位置的输出字母表为：偶数位置用 alphabet1，奇数位置用 alphabet2
    - B_i = (B + i*K) mod M，使用 M = len(alphabet1) = len(alphabet2)
    """
    lt1, it1 = _build_maps(alphabet1)
    lt2, it2 = _build_maps(alphabet2)
    M = len(alphabet1)
    res = []
    for i, ch in enumerate(plaintext):
        x = lt1[ch]
        Bi = (B + i * K) % M
        y_index = (A * x + Bi) % M
        if i % 2 == 0:
            res.append(it1[y_index])
        else:
            res.append(it2[y_index])
    return "".join(res)

def decrypt_text_dual_progressive(ciphertext: str, A: int, B: int, K: int, alphabet1: str, alphabet2: str) -> str:
    """
    双字母表位置相关位移解密：
    - 输入的第i个位置来自：偶数位置 alphabet1 索引，奇数位置 alphabet2 索引
    - 还原 x_index = A_inv * (y_index - B_i) mod M，输出字母来自 alphabet1
    """
    lt1, it1 = _build_maps(alphabet1)
    lt2, it2 = _build_maps(alphabet2)
    M = len(alphabet1)
    A_inv = modinv(A, M)
    res = []
    for i, ch in enumerate(ciphertext):
        Bi = (B + i * K) % M
        if i % 2 == 0:
            y_index = lt1[ch]
        else:
            y_index = lt2[ch]
        x_index = (A_inv * ((y_index - Bi) % M)) % M
        res.append(it1[x_index])
    return "".join(res)

def encrypt_char_progressive(ch: str, pos: int, A: int, B: int, K: int, alphabet: str) -> str:
    """单字符位置相关位移加密（统一字母表）"""
    lt, it = _build_maps(alphabet)
    M = len(alphabet)
    x = lt[ch]
    Bi = (B + pos * K) % M
    y_index = (A * x + Bi) % M
    return it[y_index]

# ========================= 参数采样（带位置）与求解、唯一性验证 =========================

def sample_pairs_with_pos_for_params(alphabet: str, A: int, B: int, K: int):
    """
    在给定 A、B、K 与字母表下，随机采样两对带位置的字符映射：
    (p1 -> c1 at pos1), (p2 -> c2 at pos2)
    要求 (x1 - x2) 与 M 互素，以保证可唯一恢复 A、B。
    位置范围统一为 [0, M-1] 且两位置不同。
    返回六元组 (p1, c1, pos1, p2, c2, pos2)。
    """
    M = len(alphabet)
    lt, it = _build_maps(alphabet)

    attempts = 0
    while True:
        p1 = random.choice(alphabet)
        p2 = random.choice(alphabet)
        if p1 == p2:
            continue
        x1, x2 = lt[p1], lt[p2]
        dx = (x1 - x2) % M
        if dx == 0:
            continue
        if gcd(dx, M) == 1:
            break
        attempts += 1
        if attempts > 1000:
            found = False
            for a in range(M):
                for b in range(M):
                    if a == b:
                        continue
                    dx2 = (a - b) % M
                    if dx2 != 0 and gcd(dx2, M) == 1:
                        p1, p2 = it[a], it[b]
                        x1, x2 = a, b
                        found = True
                        break
                if found:
                    break
            break

    pos1 = random.randint(0, M - 1)
    while True:
        pos2 = random.randint(0, M - 1)
        if pos2 != pos1:
            break

    c1 = encrypt_char_progressive(p1, pos1, A, B, K, alphabet)
    c2 = encrypt_char_progressive(p2, pos2, A, B, K, alphabet)
    return (p1, c1, pos1, p2, c2, pos2)

def solve_affine_params_from_pairs_with_pos(p1: str, c1: str, pos1: int,
                                            p2: str, c2: str, pos2: int,
                                            alphabet: str, K: int):
    """
    根据两对带位置的字符映射恢复 A、B（mod M），仅需两对即可：
    y1 - y2 == A * (x1 - x2) + (pos1 - pos2) * K (mod M)
    => A == ( (y1 - y2) - (pos1 - pos2)*K ) * inv(x1 - x2) (mod M)
    B == y1 - A * x1 - pos1*K (mod M)
    """
    M = len(alphabet)
    lt, _ = _build_maps(alphabet)
    x1, y1 = lt[p1], lt[c1]
    x2, y2 = lt[p2], lt[c2]
    dx = (x1 - x2) % M
    dy = (y1 - y2) % M
    delta = (pos1 - pos2) % M
    A = ((dy - (delta * K) % M) * modinv(dx, M)) % M
    B = (y1 - A * x1 - (pos1 * K) % M) % M
    return (A, B)

def verify_unique_params(p1: str, c1: str, pos1: int,
                         p2: str, c2: str, pos2: int,
                         alphabet: str, K: int) -> bool:
    """
    唯一解验证：枚举所有可逆A和所有B，统计满足两对映射的解数量，仅当唯一时返回True。
    """
    M = len(alphabet)
    lt, _ = _build_maps(alphabet)

    invertible_As = [a for a in range(M) if gcd(a % M, M) == 1]
    count = 0
    for A in invertible_As:
        try:
            _ = modinv(A, M)
        except ValueError:
            continue
        for B in range(M):
            y1 = lt[c1]
            y2 = lt[c2]
            x1 = lt[p1]
            x2 = lt[p2]
            Bi1 = (B + (pos1 * K) % M) % M
            Bi2 = (B + (pos2 * K) % M) % M
            if y1 == (A * x1 + Bi1) % M and y2 == (A * x2 + Bi2) % M:
                count += 1
                if count > 1:
                    return False
    return count == 1

# ========================= 题面文本生成与查询文本 =========================

def build_tasks_text(mode: int,
                     alphabet1: str,
                     alphabet2: str,
                     A: int,
                     B: int,
                     K: int,
                     plaintext1: str,
                     ciphertext2: str,
                     p1: str,
                     c1: str,
                     pos1: int,
                     p2: str,
                     c2: str,
                     pos2: int) -> str:
    """
    构建题面中的三项任务说明文本（不包含英文引号与未转义花括号）。
    提示双字母表与位置相关位移规则，并给出必要数据与格式示例。
    """
    M = len(alphabet1)
    base_intro = (
        f"采用自定义字母表进行仿射加密与解密 全程使用大写字符 "
        f"基本规则为 y 等于 A 乘以 x 加上 B_i 再模 {M} 其中 x y 表示字母在字母表中的位置从 0 开始计数 "
        f"B_i 表示位置相关位移 即在从 0 开始计数的位置 i 处 B_i 等于 B 加上 i 乘以 K 取模 {M} "
        f"例如 当 i 为 0 1 2 时 B_i 分别等于 B B 加 K B 加 2 乘以 K "
        f"本题使用两个字母表 记为 字母表一 与 字母表二 它们都是长度为 {M} 的大写字母排列 "
        f"字母表一为 {alphabet1} 字母表二为 {alphabet2} "
        f"在密文二的加解密中 偶数位置使用字母表一 奇数位置使用字母表二 "
        f"在明文一的加密与参数恢复中 统一使用字母表一 "
        f"位置范围为 0 到 {M - 1} 本题给定的位移增量 K 为 {K} "
    )
    if mode == 1:
        tasks = (
            f"给定参数 A 为 {A} B 为 {B} 共有三个任务\n"
            f"1 基于字母表一与位置相关位移规则对明文一进行加密 答案必须使用双中括号包裹的全大写密文 且不包含空格 答案中的字符必须来自字母表一 示例 [[ABC]]\n"
            f"2 在已知 A B K 的条件下 按照偶数位置使用字母表一 奇数位置使用字母表二 的规则对密文二进行解密 答案必须使用双中括号包裹的全大写明文 且不包含空格 输出字母必须来自字母表一 示例 [[ABC]]\n"
            f"3 计算 A 在模 {M} 下的乘法逆元 即满足 A 乘以 A_inv 在模 {M} 下等于 1 的非负最小整数 答案必须使用双中括号输出 示例 [[9]]\n"
            f"以下数据用于计算 明文一为 {plaintext1} 密文二为 {ciphertext2}"
        )
    else:
        tasks = (
            f"本题不直接给出 A 与 B 你需要先由两组带位置的一对一字符映射恢复 A 与 B 这两对映射足以恢复 A 与 B 位移增量 K 为 {K} 共有三个任务\n"
            f"1 使用给定的两对带位置字符映射 恢复仿射参数 A 与 B 答案格式为 [[A,B]] 示例 [[5,7]]\n"
            f"2 在任务一得到的参数基础上 按照偶数位置使用字母表一 奇数位置使用字母表二 的规则对给定的密文二进行解密 答案必须使用双中括号包裹的全大写明文 且不包含空格 输出字母必须来自字母表一 示例 [[ABC]]\n"
            f"3 计算参数 A 在模 {M} 下的乘法逆元 并使用双中括号输出 示例 [[9]]\n"
            f"以下数据用于计算 两对带位置的映射分别为 明文字母 {p1} 在位置 {pos1} 映射到密文字母 {c1} 与 明文字母 {p2} 在位置 {pos2} 映射到密文字母 {c2} 密文二为 {ciphertext2}"
        )
    return base_intro + "\n" + tasks

def is_string_over_alphabet(s: str, alphabet: str) -> bool:
    """检查字符串 s 是否全部由给定字母表的字符组成"""
    if s is None:
        return False
    aset = set(alphabet)
    for ch in s:
        if ch not in aset:
            return False
    return True

def build_query_descs(mode: int,
                      alphabet1: str,
                      alphabet2: str,
                      A: int,
                      B: int,
                      K: int,
                      plaintext1: str,
                      ciphertext2: str,
                      p1: str,
                      c1: str,
                      pos1: int,
                      p2: str,
                      c2: str,
                      pos2: int):
    """
    生成三个问题的专属说明文本 根据模式动态变化 不包含英文引号
    返回 (q1_desc, q2_desc, q3_desc)
    """
    M = len(alphabet1)
    if mode == 1:
        q1 = (
            f"任务一 使用字母表一与位置相关位移进行加密 明文一为 {plaintext1} 参数 A 为 {A} B 为 {B} 位移增量 K 为 {K} "
            f"输出为双中括号包裹的全大写密文 且不包含空格 示例 [[ABC]]"
        )
    else:
        q1 = (
            f"任务一 使用两对带位置的字符映射恢复 A 与 B 映射为 明文字母 {p1} 在位置 {pos1} 映射到 {c1} 与 明文字母 {p2} 在位置 {pos2} 映射到 {c2} "
            f"输出格式为 [[A,B]] 示例 [[5,7]]"
        )
    q2 = (
        f"任务二 解密密文二 为 {ciphertext2} 按偶数位置使用字母表一 奇数位置使用字母表二 "
        f"输出为双中括号包裹的全大写明文 字符必须来自字母表一 示例 [[ABC]]"
    )
    q3 = (
        f"任务三 计算 A 在模 {M} 下的乘法逆元 输出为双中括号包裹的非负最小整数 示例 [[9]]"
    )
    return (q1, q2, q3)