# filename: cipher_23_1.py
from typing import List, Dict, Union, Tuple
import random
import math

# ---------------------------
# Number theory helpers
# ---------------------------
def _egcd(a: int, b: int) -> Tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = _egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1

def _modinv(a: int, m: int) -> int:
    g, x, _ = _egcd(a, m)
    if g != 1:
        raise ValueError("modular inverse does not exist")
    return x % m

def _is_prime(x: int) -> bool:
    if x < 2:
        return False
    if x % 2 == 0:
        return x == 2
    r = int(x ** 0.5)
    for i in range(3, r + 1, 2):
        if x % i == 0:
            return False
    return True

def _rand_prime(low: int, high: int) -> int:
    candidates = [n for n in range(max(3, low), high + 1) if _is_prime(n)]
    if not candidates:
        raise ValueError("no primes in range")
    return random.choice(candidates)

def _lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b)

# ---------------------------
# Public operators: randomness
# ---------------------------
def randint_180_500() -> int:
    return random.randint(180, 500)

def random_uppercase(n: int) -> str:
    if n <= 0:
        return ""
    letters = [chr(ord('A') + i) for i in range(26)]
    return ''.join(random.choice(letters) for _ in range(n))

# ---------------------------
# RSA parameter generator (using Carmichael lambda)
# ---------------------------
def gen_rsa_params(min_n: int, max_n: int) -> Dict[str, int]:
    """
    Generate RSA-like parameters with n in [min_n, max_n] and n > 255.
    Use Carmichael lambda(n) = lcm(p-1, q-1) to compute d = e^{-1} mod lambda(n).
    Returns dict with keys: p, q, n, phi, lam, e, d.
    """
    if min_n < 260:
        min_n = 260
    attempts = 0
    while attempts < 5000:
        attempts += 1
        p = _rand_prime(17, 97)
        q = _rand_prime(17, 127)
        if p == q:
            continue
        n = p * q
        if n < min_n or n > max_n or n <= 255:
            continue
        phi = (p - 1) * (q - 1)
        lam = _lcm(p - 1, q - 1)
        e_candidates = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
        random.shuffle(e_candidates)
        e = None
        for cand in e_candidates:
            if math.gcd(cand, lam) == 1:
                e = cand
                break
        if e is None:
            continue
        try:
            d = _modinv(e, lam)
        except ValueError:
            continue
        return {"p": p, "q": q, "n": n, "phi": phi, "lam": lam, "e": e, "d": d}
    raise RuntimeError("failed to generate RSA parameters")

# ---------------------------
# Single-layer helpers (reused in layered version)
# ---------------------------
def _mask_value(i_eff: int, k: int, rules: Dict[str, Union[int, str]]) -> int:
    a = int(rules['a'])
    b = int(rules['b'])
    mode = str(rules['mask_mode'])
    if mode == 'ak_i_plus_b':
        m = (a * k * i_eff + b) % 256
    else:
        m = (a * i_eff + b * k) % 256
    return m

def _apply_encrypt_byte(v: int, i0: int, k: int, rules: Dict[str, Union[int, str]]) -> int:
    i_eff = i0 + int(rules['index_base'])
    m = _mask_value(i_eff, k, rules)
    pre_sign = int(rules['pre_sign'])
    post_add = int(rules['post_add'])
    order = str(rules['order'])
    if order == 'shift_then_mask':
        u = (v + pre_sign * k) % 256
        u2 = (u + m) % 256
    else:
        u = (v + m) % 256
        u2 = (u + pre_sign * k) % 256
    v2 = (u2 + post_add) % 256
    return v2

def _apply_decrypt_byte(v2: int, i0: int, k: int, rules: Dict[str, Union[int, str]]) -> int:
    i_eff = i0 + int(rules['index_base'])
    m = _mask_value(i_eff, k, rules)
    pre_sign = int(rules['pre_sign'])
    post_add = int(rules['post_add'])
    order = str(rules['order'])
    # remove post_add first
    t = (v2 - post_add) % 256
    if order == 'shift_then_mask':
        # encryption: v -> shift -> +m -> +post
        t2 = (t - m) % 256
        v = (t2 - pre_sign * k) % 256
    else:
        # encryption: v -> +m -> shift -> +post
        t2 = (t - pre_sign * k) % 256
        v = (t2 - m) % 256
    return v

# ---------------------------
# Layered rules and permutation
# ---------------------------
def _gen_single_rule_set() -> Dict[str, Union[int, str]]:
    index_base = random.choice([0, 1])
    order = random.choice(['shift_then_mask', 'mask_then_shift'])
    pre_sign = random.choice([1, -1])
    mask_mode = random.choice(['ak_i_plus_b', 'a_i_plus_bk'])
    a = random.randint(1, 3)
    b = random.randint(0, 25)
    post_add = random.choice([0, random.randint(1, 7)])
    return {
        "index_base": index_base,
        "order": order,
        "pre_sign": pre_sign,
        "mask_mode": mask_mode,
        "a": a,
        "b": b,
        "post_add": post_add,
    }

def build_permutation(length: int, rules: Dict[str, Union[int, dict, str]]) -> List[int]:
    """
    Build permutation p of length L with formula:
    j = (s1 * (i + perm_index_base) + s0) mod L, where i in [0, L-1]
    Returns list p with p[i] = j.
    """
    L = int(length)
    perm = rules['perm']
    s1 = int(perm['s1'])
    s0 = int(perm['s0'])
    ib = int(perm['perm_index_base'])
    p = [0] * L
    for i in range(L):
        j = (s1 * (i + ib) + s0) % L
        p[i] = j
    if len(set(p)) != L:
        raise ValueError("permutation not bijective")
    return p

def _inv_permutation(p: List[int]) -> List[int]:
    L = len(p)
    inv = [0] * L
    for i, j in enumerate(p):
        inv[j] = i
    return inv

def _rules_to_text_layered(rules: Dict[str, Union[int, dict, str]]) -> str:
    """
    Render human-readable layered rule description in Chinese without English quotes.
    明确第一层使用密钥 k1 第二层使用密钥 k2。
    同时在文本中区分层内索引基与置换索引基。
    """
    l1 = rules['layer1']
    l2 = rules['layer2']
    perm = rules['perm']

    def _layer_text(layer: Dict[str, Union[int, str]], tag: str, k_name: str) -> List[str]:
        idx_base = layer['index_base']
        order = layer['order']
        pre_sign = layer['pre_sign']
        mask_mode = layer['mask_mode']
        a = layer['a']
        b = layer['b']
        post_add = layer['post_add']
        sign_word = '加' if pre_sign == 1 else '减'
        if mask_mode == 'ak_i_plus_b':
            mask_desc = f"m_i 等于 a 乘以 {k_name} 再乘以 i 加 b 再对256取模 其中 a 等于 {a} b 等于 {b}"
        else:
            mask_desc = f"m_i 等于 a 乘以 i 加 b 乘以 {k_name} 再对256取模 其中 a 等于 {a} b 等于 {b}"

        lines = []
        lines.append(f"{tag}一 将当前序列每个元素所在位置的索引 i 从 {idx_base} 开始计数 此处索引基仅用于本层计算")
        if order == 'shift_then_mask':
            lines.append(f"{tag}二 先进行平移 u 等于 v {sign_word} 对应密钥 {k_name} 再对256取模")
            lines.append(f"{tag}三 先计算位置掩码 {mask_desc}")
            lines.append(f"{tag}四 计算 v2 等于 u 加 m_i 再对256取模")
        else:
            lines.append(f"{tag}二 先计算位置掩码 {mask_desc}")
            lines.append(f"{tag}三 计算 u 等于 v 加 m_i 再对256取模")
            lines.append(f"{tag}四 再进行平移 v2 等于 u {sign_word} 对应密钥 {k_name} 再对256取模")
        lines.append(f"{tag}五 额外常量叠加 v2 等于 v2 加 c0 再对256取模 其中 c0 等于 {post_add}")
        return lines

    p_lines: List[str] = []
    p_lines.append("置换步骤 在两层之间进行一次位置置换")
    p_lines.append(f"令 L 等于明文长度 置换使用公式 j 等于 s1 乘以 (i 加 索引基) 加 s0 再对 L 取模 其中 索引基 等于 {perm['perm_index_base']} s1 等于 {perm['s1']} s0 等于 {perm['s0']} 此处索引基仅用于置换计算")
    p_lines.append("将第一层输出的第 i 个位置的数移动到新位置 j 形成新的序列")

    all_lines: List[str] = []
    all_lines.append("字符转数值 每个大写字母转为ASCII整数 v 范围为65到90")
    all_lines.append("本题两层分别使用密钥 k1 与 k2 即第一层使用 k1 第二层使用 k2")
    all_lines += _layer_text(l1, "第一层步骤", "k1")
    all_lines += p_lines
    all_lines += _layer_text(l2, "第二层步骤", "k2")
    all_lines.append("最后计算密文分量 c 等于 v2 的 e 次幂模 n 即 c 等于 pow v2 e n")
    return "\n".join(all_lines)

def gen_rules_layered(text_len: int) -> Dict[str, Union[int, dict, str]]:
    """
    Generate two-layer rules and a permutation between layers.
    """
    L = int(text_len)
    layer1 = _gen_single_rule_set()
    layer2 = _gen_single_rule_set()

    if L <= 0:
        L = 1
    candidates = [x for x in range(1, L) if math.gcd(x, L) == 1]
    if not candidates:
        s1 = 1
    else:
        s1 = random.choice(candidates)
    s0 = random.randint(0, max(0, L - 1))
    perm_index_base = random.choice([0, 1])

    rules: Dict[str, Union[int, dict, str]] = {
        "layer1": layer1,
        "layer2": layer2,
        "perm": {
            "s1": s1,
            "s0": s0,
            "perm_index_base": perm_index_base
        }
    }
    rules["text"] = _rules_to_text_layered(rules)
    return rules

# ---------------------------
# Layered encryption and decryption
# ---------------------------
def encrypt_text_layered(plaintext: str, k1: int, k2: int, e: int, n: int,
                         rules: Dict[str, Union[int, dict, str]]) -> List[int]:
    """
    Two-layer encryption with a permutation between layers.
    Step: v -> layer1(k1) -> permute -> layer2(k2) -> RSA pow e mod n.
    """
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be a string")
    for ch in plaintext:
        if not ('A' <= ch <= 'Z'):
            raise ValueError("plaintext must contain only uppercase A-Z")
    if not (1 <= k1 <= 255 and 1 <= k2 <= 255):
        raise ValueError("k1 and k2 must be in [1, 255]")

    L = len(plaintext)
    l1 = rules['layer1']
    l2 = rules['layer2']
    p = build_permutation(L, rules)

    # layer1
    t1: List[int] = []
    for i, ch in enumerate(plaintext):
        v = ord(ch)
        v2 = _apply_encrypt_byte(v, i, k1, l1)
        t1.append(v2)

    # permute t1 -> tperm
    tperm = [0] * L
    for i in range(L):
        j = p[i]
        tperm[j] = t1[i]

    # layer2
    t2: List[int] = []
    for j in range(L):
        v2 = _apply_encrypt_byte(tperm[j], j, k2, l2)
        t2.append(v2)

    # RSA pow
    res: List[int] = []
    for v2 in t2:
        c = pow(v2, e, n)
        res.append(c)
    return res

def decrypt_text_layered(cipher_list: Union[str, List[int]], k1: int, k2: int, d: int, n: int,
                         rules: Dict[str, Union[int, dict, str]]) -> str:
    """
    Inverse of encrypt_text_layered with the same rules.
    Step: RSA pow d mod n -> inv layer2(k2) -> inv permute -> inv layer1(k1) -> chars.
    """
    if isinstance(cipher_list, str):
        parts = [int(seg.strip()) for seg in cipher_list.split(',') if seg.strip() != ""]
    elif isinstance(cipher_list, list):
        parts = [int(v) for v in cipher_list]
    else:
        raise TypeError("cipher_list must be a list of ints or a comma-separated string")

    L = len(parts)
    l1 = rules['layer1']
    l2 = rules['layer2']
    p = build_permutation(L, rules)
    inv_p = _inv_permutation(p)

    # RSA inverse
    t2: List[int] = []
    for c in parts:
        v2 = pow(c, d, n)
        t2.append(v2)

    # inverse layer2
    tperm: List[int] = []
    for j in range(L):
        v = _apply_decrypt_byte(t2[j], j, k2, l2)
        tperm.append(v)

    # inverse permutation tperm -> t1 where tperm[j] came from i with j = p[i]
    t1 = [0] * L
    for j in range(L):
        i = _inv_permutation(p)[j]
        t1[i] = tperm[j]

    # inverse layer1
    chars: List[str] = []
    for i in range(L):
        v = _apply_decrypt_byte(t1[i], i, k1, l1)
        if not (0 <= v <= 255):
            raise ValueError("byte out of range")
        ch = chr(v)
        if not ('A' <= ch <= 'Z'):
            raise ValueError("decrypted text must be uppercase A-Z only")
        chars.append(ch)
    return ''.join(chars)

def check_roundtrip_layered(plaintext: str, k1: int, k2: int, e: int, d: int, n: int,
                            rules: Dict[str, Union[int, dict, str]]) -> bool:
    try:
        cts = encrypt_text_layered(plaintext, k1, k2, e, n, rules)
        pt2 = decrypt_text_layered(cts, k1, k2, d, n, rules)
        return pt2 == plaintext
    except Exception:
        return False

def ensure_unique_solution(text_len: int, e: int, d: int, n: int, k1: int, k2: int,
                           rules: Dict[str, Union[int, dict, str]]) -> bool:
    """
    Ensure bijection by structural checks and strengthened roundtrip tests.
    Conditions:
      - n > 255 and e,d valid
      - permutation bijective: gcd(s1, L) == 1
      - layered pipeline passes multiple roundtrip tests including edge cases
    """
    if n <= 255:
        return False
    L = int(text_len)
    try:
        p = build_permutation(L, rules)
    except Exception:
        return False
    if len(set(p)) != L:
        return False

    # edge cases
    edge_texts = []
    if L > 0:
        edge_texts.append('A' * L)
        edge_texts.append('Z' * L)
    # randomized tests
    trials = min(6, max(2, L // 2))
    for _ in range(trials):
        edge_texts.append(random_uppercase(L))

    for txt in edge_texts:
        try:
            cts = encrypt_text_layered(txt, k1, k2, e, n, rules)
            back = decrypt_text_layered(cts, k1, k2, d, n, rules)
            if back != txt:
                return False
        except Exception:
            return False
    return True

# ---------------------------
# Safe helpers for YAML (no built-ins in YAML formulas)
# ---------------------------
def get_list_len(lst: List[Union[int, str]]) -> int:
    return len(lst)

def get_str_len(s: str) -> int:
    return len(s)

def check_perm_seq(seq: List[int], length: int) -> bool:
    """
    Check whether seq is a permutation of 0..length-1 and has exact length.
    """
    if not isinstance(seq, list):
        return False
    if len(seq) != int(length):
        return False
    L = int(length)
    try:
        vals = [int(x) for x in seq]
    except Exception:
        return False
    if any((v < 0 or v >= L) for v in vals):
        return False
    return len(set(vals)) == L

def list_to_csv(lst: List[Union[int, str]]) -> str:
    """
    Render list of ints (or str-int) into compact comma-separated string without spaces.
    """
    return ','.join(str(int(x)) for x in lst)