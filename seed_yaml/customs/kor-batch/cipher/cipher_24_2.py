# cipher_24_6.py
from typing import List
import random
import string

# -----------------------
# 随机明文与密钥相关函数
# -----------------------
def gen_plaintext(n: int) -> str:
    """
    生成长度为 n 的纯大写明文。
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    return ''.join(random.choice(string.ascii_uppercase) for _ in range(n))

def gen_permutation(n: int) -> List[int]:
    """
    生成 1..n 的随机排列，表示置乱密钥：
    原第 i 段应被放到位置 perm[i]（1-based）。
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    perm = list(range(1, n + 1))
    random.shuffle(perm)
    return perm

def perm_to_str(perm_list: List[int]) -> str:
    """
    将置乱密钥序列转为展示字符串，如 [3,1,2] -> '3-1-2'
    """
    if not isinstance(perm_list, list) or not perm_list:
        raise ValueError("perm_list must be a non-empty list")
    return "-".join(str(x) for x in perm_list)

def gen_rule_type() -> str:
    """
    随机选择规则类型：'basic', 'parity', 'block_reverse', 'square_step'
    """
    choices = ['basic', 'parity', 'block_reverse', 'square_step']
    return random.choice(choices)

def gen_use_flag(p: float = 0.5) -> bool:
    """
    以概率 p 返回 True，否则 False。
    """
    if not isinstance(p, (int, float)) or p < 0 or p > 1:
        p = 0.5
    return random.random() < p

# -----------------------
# 内部辅助序列与变换
# -----------------------
def _lcg_seq(length: int, a: int, c: int, m: int, seed: int) -> List[int]:
    """
    线性同余递推序列，返回长度为 length 的整数序列。
    从 seed 开始，依次生成 length 项，每次对 m 取模。
    """
    if length <= 0:
        raise ValueError("length must be positive")
    if not (isinstance(a, int) and isinstance(c, int) and isinstance(m, int) and isinstance(seed, int)):
        raise ValueError("LCG parameters must be integers")
    if m <= 0:
        raise ValueError("m must be positive")
    s = seed % m
    out = []
    for _ in range(length):
        s = (a * s + c) % m
        out.append(s)
    return out

def _apply_mirror_swap(lst: List[int], mod: int, offset: int) -> List[int]:
    """
    镜面对位交换：位置编号从 1 开始，若 j % mod == offset，
    则将位置 j 与位置 n - j + 1 交换。自反操作。
    """
    if not isinstance(mod, int) or mod <= 1:
        raise ValueError("mod must be an integer > 1")
    if not isinstance(offset, int) or offset < 0 or offset >= mod:
        raise ValueError("offset must be in [0, mod-1]")
    n = len(lst)
    out = lst[:]
    for j in range(1, n + 1):
        if j % mod == offset:
            k = n - j + 1
            if j <= k:
                i = j - 1
                t = k - 1
                out[i], out[t] = out[t], out[i]
    return out

# -----------------------
# 规则与附加组件描述文本（与真实算法严格一致）
# -----------------------
def gen_rule_desc(rule_type: str, k: int, d: int, o: int,
                  p_even: int, p_odd: int, block_size: int, perm_list: List[int],
                  use_lcg_salt: bool, lcg_a: int, lcg_c: int, lcg_m: int, lcg_seed: int, noise_gain: int,
                  use_mirror_swap: bool, swap_mask_mod: int, swap_offset: int) -> str:
    """
    生成题面规则说明文本，不包含英文引号，分步编号，严格对应编码与解码顺序：
    位置序号统一从一开始编号。
    """
    steps: List[str] = []

    # 第一步：未置乱的每段计算
    if rule_type == 'basic':
        steps.append(f"第一步 将每个明文字母的ASCII码加上基础偏移量 {d} 之后乘以系数 {k} 再加上位置序号乘以步长 {o} 位置序号从一开始编号")
    elif rule_type == 'parity':
        steps.append(f"第一步 先根据位置奇偶分别加上附加偏移 偶数位加 {p_even} 奇数位加 {p_odd} 然后将每段在上述偏移与基础偏移量 {d} 后乘以系数 {k} 最后加上位置序号乘以步长 {o} 位置序号从一开始编号")
    elif rule_type == 'square_step':
        steps.append(f"第一步 将每个明文字母的ASCII码加上基础偏移量 {d} 之后乘以系数 {k} 再加上位置序号的平方乘以步长 {o} 位置序号从一开始编号")
    elif rule_type == 'block_reverse':
        steps.append(f"第一步 按基础模板计算每段 即每段为 ASCII 加 {d} 后乘以 {k} 再加上位置序号乘以步长 {o} 位置序号从一开始编号")
    else:
        raise ValueError("unknown rule_type")

    # 第二步：置乱前可选盐值叠加
    if use_lcg_salt:
        steps.append(f"第二步 在置乱之前对每一段额外加上噪声 序列由递推产生 参数 a 等于 {lcg_a} c 等于 {lcg_c} m 等于 {lcg_m} 初始值等于 {lcg_seed} 权重为 {noise_gain}")

    # 第三步：置乱映射
    steps.append(f"第三步 按置乱密钥序列 {perm_to_str(perm_list)} 的映射重新排序 映射规则为原第 i 段被放到序号等于该密钥第 i 项所指定的位置 位置编号从一开始")

    # 第四步：可选块逆序
    if rule_type == 'block_reverse':
        steps.append(f"第四步 按块大小 {block_size} 将序列分块并在每块内部逆序")

    # 最后一步：可选镜面对位交换
    if use_mirror_swap:
        steps.append(f"最后一步 执行镜面对位交换 当位置编号对 {swap_mask_mod} 取余等于 {swap_offset} 时 将该位置与其关于序列中点的对称位置交换 该操作自反 再次执行可还原")

    return "编码流程为 " + " ".join(steps)

def format_salt_desc(use_lcg_salt: bool, lcg_a: int, lcg_c: int, lcg_m: int, lcg_seed: int, noise_gain: int) -> str:
    """
    根据是否启用盐值叠加生成明确描述。
    """
    if use_lcg_salt:
        return f"已启用递推盐值叠加 参数 a 等于 {lcg_a} c 等于 {lcg_c} m 等于 {lcg_m} 初始值等于 {lcg_seed} 权重为 {noise_gain}"
    else:
        return "未启用递推盐值叠加"

def format_mirror_desc(use_mirror_swap: bool, swap_mask_mod: int, swap_offset: int) -> str:
    """
    根据是否启用镜面对位交换生成明确描述。
    """
    if use_mirror_swap:
        return f"已启用镜面对位交换 条件为位置编号对 {swap_mask_mod} 取余等于 {swap_offset}"
    else:
        return "未启用镜面对位交换"

# -----------------------
# 编码与解码（通用多模板 强化版）
# -----------------------
def _encode_segments_general(plaintext: str, rule_type: str, k: int, d: int, o: int,
                             p_even: int, p_odd: int) -> List[int]:
    """
    依据 rule_type 生成未置乱的段列表。
    位置序号从 1 开始编号；parity 的奇偶附加偏移在乘以系数之前。
    """
    if not isinstance(plaintext, str) or not plaintext:
        raise ValueError("plaintext must be a non-empty string")
    if any(ch not in string.ascii_uppercase for ch in plaintext):
        raise ValueError("plaintext must be all uppercase ASCII letters")
    if not isinstance(k, int) or k <= 0:
        raise ValueError("k must be positive int")
    if not isinstance(d, int) or d < 0:
        raise ValueError("d must be non-negative int")
    if not isinstance(o, int) or o < 0:
        raise ValueError("o must be non-negative int")

    segs: List[int] = []
    for i, ch in enumerate(plaintext, start=1):
        base_ascii = ord(ch)
        if rule_type in ('basic', 'block_reverse', 'square_step'):
            extra = 0
        elif rule_type == 'parity':
            extra = (p_even if (i % 2 == 0) else p_odd)
        else:
            raise ValueError("unknown rule_type")
        if rule_type == 'square_step':
            step_term = (i * i) * o
        else:
            step_term = i * o
        val = (base_ascii + d + extra) * k + step_term
        segs.append(val)
    return segs

def _permute_by_key(segs: List[int], perm_list: List[int]) -> List[int]:
    """
    应用置乱密钥，将原第 i 段放到 perm_list[i]-1 的位置。
    """
    n = len(segs)
    if not isinstance(perm_list, list) or len(perm_list) != n:
        raise ValueError("perm_list must be a permutation list with same length as segs")
    if sorted(perm_list) != list(range(1, n + 1)):
        raise ValueError("perm_list must be a permutation of 1..n")
    out = [None] * n
    for i in range(n):
        j = perm_list[i] - 1
        out[j] = segs[i]
    return out

def _block_reverse(segs: List[int], block_size: int) -> List[int]:
    """
    将列表以 block_size 为单位分块，每块内部逆序。最后不足一块的也逆序。
    自反操作：再次执行可还原。
    """
    if not isinstance(block_size, int) or block_size <= 1:
        raise ValueError("block_size must be an int greater than 1")
    n = len(segs)
    out: List[int] = []
    for start in range(0, n, block_size):
        end = min(start + block_size, n)
        chunk = segs[start:end]
        out.extend(reversed(chunk))
    return out

def encode_geo_cipher_general(plaintext: str, rule_type: str, k: int, d: int, o: int,
                              perm_list: List[int], p_even: int, p_odd: int,
                              block_size: int,
                              use_lcg_salt: bool, lcg_a: int, lcg_c: int, lcg_m: int, lcg_seed: int, noise_gain: int,
                              use_mirror_swap: bool, swap_mask_mod: int, swap_offset: int) -> str:
    """
    强化通用编码：未置乱段 -> 可选盐值叠加 -> 置乱 -> 可选块逆序 -> 可选镜面对位交换 -> 逗号分隔输出。
    """
    base = _encode_segments_general(plaintext, rule_type, k, d, o, p_even, p_odd)

    if use_lcg_salt:
        seq = _lcg_seq(len(base), lcg_a, lcg_c, lcg_m, lcg_seed)
        base = [val + noise_gain * s for val, s in zip(base, seq)]

    permuted = _permute_by_key(base, perm_list)

    if rule_type == 'block_reverse':
        permuted = _block_reverse(permuted, block_size)

    if use_mirror_swap:
        permuted = _apply_mirror_swap(permuted, swap_mask_mod, swap_offset)

    return ",".join(str(x) for x in permuted)

def decode_geo_cipher_general(ciphertext_str: str, rule_type: str, k: int, d: int, o: int,
                              perm_list: List[int], p_even: int, p_odd: int,
                              block_size: int,
                              use_lcg_salt: bool, lcg_a: int, lcg_c: int, lcg_m: int, lcg_seed: int, noise_gain: int,
                              use_mirror_swap: bool, swap_mask_mod: int, swap_offset: int) -> str:
    """
    强化通用解码：解析 -> 可选镜面对位交换复原 -> 可选块逆序复原 -> 逆置乱 -> 可选去盐 -> 逐段反向还原得到明文。
    """
    if not isinstance(ciphertext_str, str) or not ciphertext_str.strip():
        raise ValueError("ciphertext_str must be a non-empty string")
    parts = [p.strip() for p in ciphertext_str.split(",") if p.strip() != ""]
    arr: List[int] = []
    for idx, p in enumerate(parts):
        try:
            arr.append(int(p))
        except ValueError:
            raise ValueError(f"Invalid cipher segment at position {idx}: {p}")
    n = len(arr)

    # 自反：镜面对位交换再执行一次可复原
    if use_mirror_swap:
        arr = _apply_mirror_swap(arr, swap_mask_mod, swap_offset)

    # 自反：块逆序再执行一次可复原
    if rule_type == 'block_reverse':
        arr = _block_reverse(arr, block_size)

    # 逆置乱
    if not isinstance(perm_list, list) or len(perm_list) != n:
        raise ValueError("perm_list must be a list whose length equals the number of segments")
    if sorted(perm_list) != list(range(1, n + 1)):
        raise ValueError("perm_list must be a permutation of 1..n")
    inv = [None] * n
    for i in range(n):
        j = perm_list[i] - 1
        inv[j] = i
    orig = [None] * n
    for j in range(n):
        i = inv[j]
        orig[i] = arr[j]

    # 去盐
    if use_lcg_salt:
        seq = _lcg_seq(n, lcg_a, lcg_c, lcg_m, lcg_seed)
        orig = [val - noise_gain * s for val, s in zip(orig, seq)]

    # 逐段反向还原
    chars: List[str] = []
    for i in range(n):
        val = orig[i]
        if rule_type == 'square_step':
            step_term = (i + 1) * (i + 1) * o
        else:
            step_term = (i + 1) * o
        base = val - step_term
        if base % k != 0:
            raise ValueError(f"Segment {i+1} after removing step is not divisible by k")
        ascii_plus_all = base // k
        if rule_type == 'parity':
            extra = (p_even if ((i + 1) % 2 == 0) else p_odd)
        else:
            extra = 0
        code = ascii_plus_all - d - extra
        if code < 65 or code > 90:
            raise ValueError(f"Decoded ASCII out of uppercase range at position {i+1}: {code}")
        chars.append(chr(code))
    return "".join(chars)

def verify_geo_cipher_general(ciphertext_str: str, rule_type: str, k: int, d: int, o: int,
                              perm_list: List[int], p_even: int, p_odd: int,
                              block_size: int,
                              use_lcg_salt: bool, lcg_a: int, lcg_c: int, lcg_m: int, lcg_seed: int, noise_gain: int,
                              use_mirror_swap: bool, swap_mask_mod: int, swap_offset: int,
                              plaintext: str) -> bool:
    """
    唯一性与正确性验证：
    1 用解答明文回编码并比对密文
    2 再次解码回验是否一致
    """
    try:
        if not plaintext or any(ch not in string.ascii_uppercase for ch in plaintext):
            return False
        reenc = encode_geo_cipher_general(plaintext, rule_type, k, d, o, perm_list, p_even, p_odd,
                                          block_size, use_lcg_salt, lcg_a, lcg_c, lcg_m, lcg_seed, noise_gain,
                                          use_mirror_swap, swap_mask_mod, swap_offset)
        if reenc != ciphertext_str:
            return False
        dec = decode_geo_cipher_general(ciphertext_str, rule_type, k, d, o, perm_list, p_even, p_odd,
                                        block_size, use_lcg_salt, lcg_a, lcg_c, lcg_m, lcg_seed, noise_gain,
                                        use_mirror_swap, swap_mask_mod, swap_offset)
        return dec == plaintext
    except Exception:
        return False

# -----------------------
# 保留原版基础编码与解码（未在 YAML 中直接使用，可用于扩展）
# -----------------------
def _encode_segments(plaintext: str, k: int, d: int, o: int) -> List[int]:
    """
    原始基础模板的未置乱段计算。
    """
    if not isinstance(plaintext, str) or not plaintext:
        raise ValueError("plaintext must be a non-empty string")
    if not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer")
    if not isinstance(d, int) or d < 0:
        raise ValueError("d must be a non-negative integer")
    if not isinstance(o, int) or o < 0:
        raise ValueError("o must be a non-negative integer")
    if any(ch not in string.ascii_uppercase for ch in plaintext):
        raise ValueError("plaintext must be all uppercase ASCII letters")
    segs: List[int] = []
    for i, ch in enumerate(plaintext, start=1):
        val = (ord(ch) + d) * k + i * o
        segs.append(val)
    return segs

def encode_geo_cipher(plaintext: str, k: int, d: int, o: int, perm_list: List[int]) -> str:
    """
    原始基础模板编码。
    """
    n = len(plaintext)
    if not isinstance(perm_list, list) or not perm_list:
        raise ValueError("perm_list must be a non-empty list")
    if len(perm_list) != n or sorted(perm_list) != list(range(1, n + 1)):
        raise ValueError("perm_list must be a permutation of 1..n with length equal to plaintext length")
    base = _encode_segments(plaintext, k, d, o)
    out = [None] * n
    for i in range(n):
        j = perm_list[i] - 1
        out[j] = base[i]
    return ",".join(str(x) for x in out)

def decode_geo_cipher(ciphertext_str: str, k: int, d: int, o: int, perm_list: List[int]) -> str:
    """
    原始基础模板解码。
    """
    if not isinstance(ciphertext_str, str) or not ciphertext_str.strip():
        raise ValueError("ciphertext_str must be a non-empty string")
    parts = [p.strip() for p in ciphertext_str.split(",") if p.strip() != ""]
    arr: List[int] = []
    for idx, p in enumerate(parts):
        try:
            arr.append(int(p))
        except ValueError:
            raise ValueError(f"Invalid cipher segment at position {idx}: {p}")
    n = len(arr)
    if not isinstance(perm_list, list) or len(perm_list) != n:
        raise ValueError("perm_list must be a list whose length equals the number of segments")
    if sorted(perm_list) != list(range(1, n + 1)):
        raise ValueError("perm_list must be a permutation of 1..n")
    inv = [None] * n
    for i in range(n):
        j = perm_list[i] - 1
        inv[j] = i
    orig = [None] * n
    for j in range(n):
        i = inv[j]
        orig[i] = arr[j]
    chars: List[str] = []
    for i in range(n):
        val = orig[i]
        base = val - (i + 1) * o
        if base % k != 0:
            raise ValueError(f"Segment {i+1} after removing step is not divisible by k")
        ascii_plus_d = base // k
        code = ascii_plus_d - d
        if code < 65 or code > 90:
            raise ValueError(f"Decoded ASCII out of uppercase range at position {i+1}: {code}")
        chars.append(chr(code))
    return "".join(chars)

def verify_geo_cipher(ciphertext_str: str, k: int, d: int, o: int, perm_list: List[int], plaintext: str) -> bool:
    """
    原始基础模板验证。
    """
    try:
        if not plaintext or any(ch not in string.ascii_uppercase for ch in plaintext):
            return False
        reenc = encode_geo_cipher(plaintext, k, d, o, perm_list)
        return reenc == ciphertext_str
    except Exception:
        return False