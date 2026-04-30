# operation_10_6.py

import math
import random
from fractions import Fraction

def op_c(a, b, c=1):
    """
    自定义二元运算 ￠：a ￠ b = a + c / b
    参数:
        a: float
        b: float，需 b != 0
        c: int，系数，默认为 1
    返回:
        float
    """
    if b == 0:
        raise ZeroDivisionError("b must be non-zero for operation op_c")
    return a + (c * 1.0 / b)

def gen_beta():
    """
    随机生成 X 的下界 β ∈ [2, 6]
    返回:
        int
    """
    return random.randint(2, 6)

def gen_c():
    """
    随机生成系数 c ∈ {1, 2}
    返回:
        int
    """
    return random.choice([1, 2])

def gen_R_beta(beta, c):
    """
    精确生成满足 R > beta + c/beta 的有理数 R，形式为
      R = beta + c/beta + n/d
    其中 d ∈ [40, 800], n ∈ [1, d]。
    返回:
        dict: {'num': int, 'den': int}
    """
    d = random.randint(40, 800)
    n = random.randint(1, d)
    t = Fraction(beta, 1) + Fraction(c, beta)
    R_frac = t + Fraction(n, d)
    R_frac = Fraction(R_frac.numerator, R_frac.denominator)  # 最简
    return {'num': R_frac.numerator, 'den': R_frac.denominator}

def format_R(R):
    """
    兼容保留：将 R（float 或 Fraction）格式化为分数字符串。
    不再在 YAML 中使用此函数进行近似转分数，仅保留以兼容引用。
    """
    if isinstance(R, Fraction):
        frac = R
    else:
        frac = Fraction(R).limit_denominator(10000)
    return f"{frac.numerator}/{frac.denominator}"

def format_R_num_den(num, den):
    """
    按分子分母直接格式化 R，避免任何近似。
    """
    return f"{num}/{den}"

def gen_mod_constraints():
    """
    随机生成 2~3 条互素模数组成的同余约束，并合并为总模 M 与余数 r0。
    返回:
        dict: {
            'm_list': List[int],
            'r_list': List[int],
            'M': int,
            'r0': int
        }
    """
    count = random.randint(2, 3)
    candidates = [3, 5, 7, 11, 13]
    m_list = random.sample(candidates, count)
    M = 1
    for m in m_list:
        M *= m
    r0 = random.randint(0, M - 1)
    r_list = [r0 % m for m in m_list]
    return {'m_list': m_list, 'r_list': r_list, 'M': M, 'r0': r0}

def format_mod_constraints(m_list, r_list):
    """
    文本化同余约束
    返回:
        str
    """
    parts = []
    for mi, ri in zip(m_list, r_list):
        parts.append(f"Y 模 {mi} 的余数为 {ri}")
    return "；".join(parts)

def gen_forbidden_set(M, r0):
    """
    随机生成禁止因子集合 D，大小为 0~2，取值于 [3, 13]，且互异。
    过滤掉会造成结构性矛盾的因子：
      - 若 d | M 且 r0 % d == 0，则所有 Y ≡ r0 (mod M) 都被 d 整除，和 'Y 不被 d 整除' 矛盾
    返回:
        dict: {'D': List[int]}
    """
    k = random.randint(0, 2)
    pool = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    valid = []
    for d in pool:
        if M % d == 0 and (r0 % d) == 0:
            continue
        valid.append(d)
    if k > len(valid):
        k = len(valid)
    D = random.sample(valid, k)
    return {'D': D}

def format_forbidden_set(D):
    """
    文本化禁止整除约束
    返回:
        str
    """
    if not D:
        return ""
    return "Y 不被 " + "、".join([str(x) for x in D]) + " 整除"

def gen_parity(M, r0):
    """
    以一定概率加入奇偶约束，与 r0 奇偶保持一致。
    返回:
        None 或 'even' 或 'odd'
    """
    include = random.random() < 0.6
    if not include:
        return None
    parity = r0 % 2
    return 'even' if parity == 0 else 'odd'

def format_parity(parity):
    """
    文本化奇偶约束
    返回:
        str
    """
    if parity is None:
        return ""
    return "Y 为偶数" if parity == 'even' else "Y 为奇数"

def gen_coprime(M, r0):
    """
    以一定概率加入互素约束 gcd(Y, g) = 1，并筛选满足与同余进程兼容的 g：
      - 要求 gcd(r0, gcd(M, g)) == 1
    选取 g 为素数以降低约束强度。
    返回:
        None 或 int g
    """
    include = random.random() < 0.5
    if not include:
        return None
    prime_pool = [7, 11, 13, 17, 19, 23, 29, 31, 37]
    random.shuffle(prime_pool)
    for g in prime_pool:
        gc = math.gcd(M, g)
        if math.gcd(r0, gc) == 1:
            return g
    return None

def format_coprime(g):
    """
    文本化互素约束
    返回:
        str
    """
    if g is None:
        return ""
    return f"Y 与 {g} 互素"

def gen_digit_checksum_3(M, r0):
    """
    以一定概率加入数字性质约束：
      - 数位和对 3 取模等于 r0 对 3 取模
    返回:
        dict: {'use': bool, 's3': int}
    """
    use = random.random() < 0.7
    s3 = r0 % 3
    return {'use': use, 's3': s3}

def format_checksum_3(use, s3):
    """
    文本化数字性质约束
    返回:
        str
    """
    if not use:
        return ""
    return f"Y 的数位和对 3 取模等于 {s3}"

def gen_primefactor_min():
    """
    以一定概率要求 Y 至少具有两个不同的质因子
    返回:
        dict: {'pf_min': Optional[int]}
    """
    include = random.random() < 0.5
    if not include:
        return {'pf_min': None}
    return {'pf_min': 2}

def format_primefactor_min(pf_min):
    """
    文本化质因子结构约束
    返回:
        str
    """
    if pf_min is None:
        return ""
    if pf_min == 2:
        return "Y 至少具有两个不同的质因子"
    return ""

def combine_constraints_text(mod_text, parity_text, coprime_text, forbidden_text, checksum3_text, pf_text):
    """
    将各约束文本按语义组合为一段可阅读的总约束描述
    返回:
        str
    """
    parts = [mod_text]
    for s in [parity_text, coprime_text, forbidden_text, checksum3_text, pf_text]:
        if s:
            parts.append(s)
    return "；".join(parts)

def _sum_digits(n):
    """
    计算十进制数位和
    """
    s = 0
    while n > 0:
        s += n % 10
        n //= 10
    return s

def _distinct_prime_factor_count(n):
    """
    计算 n 的不同质因子个数（n >= 2）
    """
    count = 0
    x = n
    if x % 2 == 0:
        count += 1
        while x % 2 == 0:
            x //= 2
    p = 3
    while p * p <= x:
        if x % p == 0:
            count += 1
            while x % p == 0:
                x //= p
        p += 2
    if x > 1:
        count += 1
    return count

def ensure_extras(M, r0, parity, g, D, checksum3_use, checksum3_s, pf_min, R_num, R_den, beta, c):
    """
    保证至少两类附加约束启用，并保障存在解。
    若初始约束组合下在合理步数内未探测到解，则按兼容原则减轻约束（但仍保证至少两类启用），直到探测到存在解。
    返回:
        dict: {'parity': ..., 'g': ..., 'D': ..., 'checksum3_use': ..., 'pf_min': ...}
    """
    R = Fraction(R_num, R_den)
    t = Fraction(beta, 1) + Fraction(c, beta)
    if R <= t:
        # 极端异常：R 不满足题面要求时直接兜底
        return {'parity': parity, 'g': g, 'D': D if D else [], 'checksum3_use': bool(checksum3_use), 'pf_min': pf_min}

    threshold = Fraction(c, 1) / (R - t)
    base = threshold.numerator // threshold.denominator + 1
    if base < 2:
        base = 2
    mod_base = base % M
    delta = (r0 - mod_base) % M
    y0 = base + delta

    def extras_count(parity_v, g_v, D_v, checksum_use_v, pf_min_v):
        return (1 if parity_v is not None else 0) + \
               (1 if g_v is not None else 0) + \
               (1 if D_v and len(D_v) > 0 else 0) + \
               (1 if checksum_use_v else 0) + \
               (1 if pf_min_v is not None else 0)

    def ok_y(yc, p, gg, DD, ck, pf):
        # 禁止整除
        if DD:
            for d in DD:
                if yc % d == 0:
                    return False
        # 奇偶
        if p is not None:
            if p == 'even':
                if yc % 2 != 0:
                    return False
            else:
                if yc % 2 != 1:
                    return False
        # 互素
        if gg is not None:
            if math.gcd(yc, gg) != 1:
                return False
        # 数位和模 3
        if ck:
            if (_sum_digits(yc) % 3) != (checksum3_s % 3):
                return False
        # 至少两个不同质因子
        if pf is not None:
            if _distinct_prime_factor_count(yc) < pf:
                return False
        # X 存在且 X > beta 的可解性检查
        S = R - Fraction(c, yc)
        if S <= t:
            return False
        left = S.numerator * S.numerator
        right = 4 * c * S.denominator * S.denominator
        if left < right:
            return False
        return True

    def exists_with(p, gg, DD, ck, pf, limit=150000):
        y = y0
        for _ in range(limit):
            if ok_y(y, p, gg, DD, ck, pf):
                return True
            y += M
        return False

    # 初始参数
    p, gg, DD, ck, pf = parity, g, D if D else [], bool(checksum3_use), pf_min
    # 至少两类启用
    if extras_count(p, gg, DD, ck, pf) < 2:
        # 尝试补足到 2 类
        if p is None:
            p = 'even' if (r0 % 2) == 0 else 'odd'
        if not ck:
            ck = True
        if extras_count(p, gg, DD, ck, pf) < 2:
            if gg is None:
                # 选一个兼容的素数 g
                prime_pool = [7, 11, 13, 17, 19, 23, 29, 31, 37]
                random.shuffle(prime_pool)
                gg = None
                for gtry in prime_pool:
                    gc = math.gcd(M, gtry)
                    if math.gcd(r0, gc) == 1:
                        gg = gtry
                        break
        if extras_count(p, gg, DD, ck, pf) < 2 and not DD:
            # 补一个兼容的禁止因子
            pool = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
            valid = []
            for d in pool:
                if M % d == 0 and (r0 % d) == 0:
                    continue
                valid.append(d)
            if valid:
                DD = [random.choice(valid)]

    # 可行性探测与减轻策略
    if not exists_with(p, gg, DD, ck, pf, limit=150000):
        # 逐步减轻：先缩减 D，后移除 pf，后移除 g
        if DD and len(DD) > 1:
            DD = [random.choice(DD)]
        if not exists_with(p, gg, DD, ck, pf, limit=150000):
            if pf is not None:
                pf = None
        if not exists_with(p, gg, DD, ck, pf, limit=150000):
            if gg is not None:
                gg = None
        # 保证至少两类启用
        if extras_count(p, gg, DD, ck, pf) < 2:
            ck = True
            if p is None:
                p = 'even' if (r0 % 2) == 0 else 'odd'
        # 兜底：若仍未探测到，则进一步简化到最温和但仍满足“两类”
        if not exists_with(p, gg, DD, ck, pf, limit=150000):
            gg = None
            pf = None
            DD = []
            ck = True
            p = 'even' if (r0 % 2) == 0 else 'odd'

    return {'parity': p, 'g': gg, 'D': DD, 'checksum3_use': ck, 'pf_min': pf}

def minimal_Y_general(R_num, R_den, beta, c, M, r0, D, parity, g, checksum3_use=None, checksum3_s=None, pf_min=None):
    """
    精确分数版本：
    在运算定义 a ￠ b = a + c / b 下，使得 (X ￠ X) ￠ Y = R 且 X > beta。
    约束：
      - Y 为整数、Y > 1
      - Y ≡ r0 (mod M)
      - Y 不被 D 中任一因子整除
      - 若 parity 非 None，则满足对应奇偶
      - 若 g 非 None，则 gcd(Y, g) == 1
      - 若 checksum3_use 为 True，则 sum_digits(Y) % 3 == checksum3_s
      - 若 pf_min 非 None，则不同质因子个数 >= pf_min
    返回:
        int，最小满足条件的 Y
    """
    R = Fraction(R_num, R_den)
    t = Fraction(beta, 1) + Fraction(c, beta)
    if R <= t:
        raise ValueError("R must be greater than beta + c/beta to ensure existence")
    threshold = Fraction(c, 1) / (R - t)  # 正数
    base = threshold.numerator // threshold.denominator + 1
    if base < 2:
        base = 2
    # 对齐到主同余类
    mod_base = base % M
    delta = (r0 - mod_base) % M
    y = base + delta

    def ok(yc):
        if D:
            for d in D:
                if yc % d == 0:
                    return False
        if parity is not None:
            if parity == 'even':
                if yc % 2 != 0:
                    return False
            else:
                if yc % 2 != 1:
                    return False
        if g is not None:
            if math.gcd(yc, g) != 1:
                return False
        if checksum3_use:
            if (_sum_digits(yc) % 3) != (checksum3_s % 3):
                return False
        if pf_min is not None:
            if _distinct_prime_factor_count(yc) < pf_min:
                return False
        # 存在 X > beta 使等式成立：
        # S = R - c/Y，要求 S > t 且 判别式 S^2 - 4c >= 0
        S = R - Fraction(c, yc)
        if S <= t:
            return False
        left = S.numerator * S.numerator
        right = 4 * c * S.denominator * S.denominator
        if left < right:
            return False
        return True

    max_iter = 1000000  # 加大迭代上限，提升命中概率
    i = 0
    while i < max_iter and not ok(y):
        y += M
        i += 1
    if i >= max_iter:
        raise ValueError("Failed to find Y under given constraints")
    return y

def verify_unique_general(R_num, R_den, beta, c, M, r0, D, parity, g, y, checksum3_use=None, checksum3_s=None, pf_min=None):
    """
    验证给定 y 是否等于在完整约束下的唯一最小解。
    返回:
        bool
    """
    try:
        return y == minimal_Y_general(R_num, R_den, beta, c, M, r0, D, parity, g, checksum3_use, checksum3_s, pf_min)
    except Exception:
        return False