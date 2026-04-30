# operation_9_6.py
import random
import math
from typing import Tuple, List

def diamond(a: int, b: int, k: int) -> int:
    """
    带系数的二元运算：a⋄k b = a + k*b
    """
    if not (isinstance(a, int) and isinstance(b, int) and isinstance(k, int)):
        raise TypeError('diamond expects integers')
    return a + k * b

def sample_int(lo: int, hi: int) -> int:
    """
    在 [lo, hi] 区间内均匀采样一个整数
    """
    if lo > hi:
        lo, hi = hi, lo
    return random.randint(lo, hi)

def pick_coprime_to(base: int, lo: int = 2, hi: int = 9) -> int:
    """
    在 [lo, hi] 采样一个与 base 互素的整数
    """
    candidates = [t for t in range(lo, hi + 1) if math.gcd(t, base) == 1]
    if not candidates:
        lo2, hi2 = 2, 12
        candidates = [t for t in range(lo2, hi2 + 1) if math.gcd(t, base) == 1]
        if not candidates:
            raise ValueError('no coprime candidate found')
    return random.choice(candidates)

def _egcd(a: int, b: int) -> Tuple[int, int, int]:
    """
    扩展欧几里得算法，返回 (g, x, y)，使得 ax + by = g = gcd(a, b)
    """
    if b == 0:
        return (a, 1, 0)
    g, x1, y1 = _egcd(b, a % b)
    return (g, y1, x1 - (a // b) * y1)

def _modinv(a: int, m: int) -> int:
    """
    a 在模 m 下的乘法逆元（要求 gcd(a, m) = 1）
    """
    g, x, _ = _egcd(a, m)
    if g != 1:
        raise ValueError('modular inverse does not exist')
    return x % m

def _div_floor(a: int, b: int) -> int:
    return math.floor(a / b) if b != 0 else 0

def _div_ceil(a: int, b: int) -> int:
    if b == 0:
        return 0
    return -math.floor(-a / b)

def pick_bc_from_x(x: int, k1: int, k2: int, k3: int, lo: int, hi: int) -> Tuple[int, int]:
    """
    由等式 (a⋄k1 b)⋄k2 x = a⋄k3 c 反推满足整除的 (b, c)
    要求 gcd(k3, k1) = 1，构造 c = c0 + t*k1, b = b0 + t*k3 且 b, c ∈ [lo, hi]
    """
    if math.gcd(k3, k1) != 1:
        raise ValueError('k3 and k1 must be coprime')
    inv = _modinv(k3, k1)
    c0 = (inv * (k2 * x % k1)) % k1
    b0 = (k3 * c0 - k2 * x) // k1

    tc_low = _div_ceil(lo - c0, k1)
    tc_high = _div_floor(hi - c0, k1)
    tb_low = _div_ceil(lo - b0, k3)
    tb_high = _div_floor(hi - b0, k3)

    low = max(tc_low, tb_low)
    high = min(tc_high, tb_high)

    if low > high:
        lo2, hi2 = lo - 200, hi + 200
        tc_low = _div_ceil(lo2 - c0, k1)
        tc_high = _div_floor(hi2 - c0, k1)
        tb_low = _div_ceil(lo2 - b0, k3)
        tb_high = _div_floor(hi2 - b0, k3)
        low = max(tc_low, tb_low)
        high = min(tc_high, tb_high)
        t = 0 if low > high else sample_int(low, high)
    else:
        t = sample_int(low, high)

    c = c0 + t * k1
    b = b0 + t * k3
    return (b, c)

def pick_ef_from_x(x: int, k4: int, k5: int, k6: int, lo: int, hi: int) -> Tuple[int, int]:
    """
    由等式 (d⋄k4 e)⋄k5 x = d⋄k6 f 反推 (e, f)
    要求 gcd(k4, k6) = 1，构造 e = e0 + t*k6, f = f0 + t*k4
    """
    if math.gcd(k4, k6) != 1:
        raise ValueError('k4 and k6 must be coprime')
    inv = _modinv(k4, k6)
    e0 = ((-k5 * x) * inv) % k6
    f0 = (k4 * e0 + k5 * x) // k6

    te_low = _div_ceil(lo - e0, k6)
    te_high = _div_floor(hi - e0, k6)
    tf_low = _div_ceil(lo - f0, k4)
    tf_high = _div_floor(hi - f0, k4)

    low = max(te_low, tf_low)
    high = min(te_high, tf_high)
    if low > high:
        lo2, hi2 = lo - 200, hi + 200
        te_low = _div_ceil(lo2 - e0, k6)
        te_high = _div_floor(hi2 - e0, k6)
        tf_low = _div_ceil(lo2 - f0, k4)
        tf_high = _div_floor(hi2 - f0, k4)
        low = max(te_low, tf_low)
        high = min(te_high, tf_high)
        t = 0 if low > high else sample_int(low, high)
    else:
        t = sample_int(low, high)

    e = e0 + t * k6
    f = f0 + t * k4
    return (e, f)

def pick_hr_from_x(x: int, k7: int, k8: int, k9: int, lo: int, hi: int) -> Tuple[int, int]:
    """
    由等式 (g⋄k7 x)⋄k8 h = g⋄k9 r 反推 (h, r)
    要求 gcd(k8, k9) = 1，构造 h = h0 + t*k9, r = r0 + t*k8
    """
    if math.gcd(k8, k9) != 1:
        raise ValueError('k8 and k9 must be coprime')
    inv = _modinv(k8, k9)
    h0 = ((-k7 * x) * inv) % k9
    r0 = (k8 * h0 + k7 * x) // k9

    th_low = _div_ceil(lo - h0, k9)
    th_high = _div_floor(hi - h0, k9)
    tr_low = _div_ceil(lo - r0, k8)
    tr_high = _div_floor(hi - r0, k8)

    low = max(th_low, tr_low)
    high = min(th_high, tr_high)
    if low > high:
        lo2, hi2 = lo - 200, hi + 200
        th_low = _div_ceil(lo2 - h0, k9)
        th_high = _div_floor(hi2 - h0, k9)
        tr_low = _div_ceil(lo2 - r0, k8)
        tr_high = _div_floor(hi2 - r0, k8)
        low = max(th_low, tr_low)
        high = min(th_high, tr_high)
        t = 0 if low > high else sample_int(low, high)
    else:
        t = sample_int(low, high)

    h = h0 + t * k9
    r = r0 + t * k8
    return (h, r)

def pick_symbol() -> str:
    """
    随机选择一个用于题面展示的二元运算符号
    """
    return random.choice(['⋄', '⊙', '◦', '★'])

def choose_eq_flags(min_count: int = 2, max_count: int = 3) -> List[bool]:
    """
    在三条 x 规则中随机选择 min_count..max_count 条，返回 [use1, use2, use3]
    """
    if min_count < 1:
        min_count = 1
    if max_count > 3:
        max_count = 3
    if min_count > max_count:
        min_count, max_count = max_count, min_count
    cnt = random.randint(min_count, max_count)
    idxs = [0, 1, 2]
    chosen = set(random.sample(idxs, cnt))
    return [i in chosen for i in idxs]

def choose_y_eq_flags(min_count: int = 2, max_count: int = 3) -> List[bool]:
    """
    在三条 y 规则中随机选择 min_count..max_count 条，返回 [use_y1, use_y2, use_y3]
    """
    if min_count < 1:
        min_count = 1
    if max_count > 3:
        max_count = 3
    if min_count > max_count:
        min_count, max_count = max_count, min_count
    cnt = random.randint(min_count, max_count)
    idxs = [0, 1, 2]
    chosen = set(random.sample(idxs, cnt))
    return [i in chosen for i in idxs]

def choose_y_eq_flags_strict(min_count: int = 2, max_count: int = 3, must_index: int = 2) -> List[bool]:
    """
    在三条 y 规则中随机选择 min_count..max_count 条，且保证 must_index 对应规则必选
    返回 [use_y1, use_y2, use_y3]
    """
    if min_count < 1:
        min_count = 1
    if max_count > 3:
        max_count = 3
    if min_count > max_count:
        min_count, max_count = max_count, min_count
    cnt = random.randint(min_count, max_count)
    idxs = [0, 1, 2]
    # 先确保 must_index 入选
    chosen = {must_index}
    remaining = [i for i in idxs if i != must_index]
    need_more = max(0, cnt - len(chosen))
    if need_more > 0:
        chosen.update(random.sample(remaining, need_more))
    return [i in chosen for i in idxs]

def sample_y_with_parity(x: int, a: int, d: int, lo: int, hi: int) -> int:
    """
    采样满足奇偶性规则的 y：
    若 a 与 d 同奇偶，则 x 与 y 奇偶相反；否则 x 与 y 奇偶相同
    """
    need_same = (a % 2) != (d % 2)
    target_par = x % 2 if need_same else (1 - (x % 2))
    candidates = [t for t in range(lo, hi + 1) if (t % 2) == target_par]
    if not candidates:
        lo2, hi2 = lo - 50, hi + 50
        candidates = [t for t in range(lo2, hi2 + 1) if (t % 2) == target_par]
    return random.choice(candidates)

def pick_qs_from_y(y: int, m1: int, m2: int, m3: int, lo: int, hi: int) -> Tuple[int, int]:
    """
    由等式 (p⋄m1 q)⋄m2 y = p⋄m3 s（p 在等式两边抵消）反推 (q, s)
    整理得：m1*q + m2*y = m3*s
    要求 gcd(m3, m1) = 1，构造 s = s0 + t*m1, q = q0 + t*m3 且 q, s ∈ [lo, hi]
    """
    if math.gcd(m3, m1) != 1:
        raise ValueError('m3 and m1 must be coprime')
    inv = _modinv(m3, m1)
    s0 = (inv * (m2 * y % m1)) % m1
    q0 = (m3 * s0 - m2 * y) // m1

    ts_low = _div_ceil(lo - s0, m1)
    ts_high = _div_floor(hi - s0, m1)
    tq_low = _div_ceil(lo - q0, m3)
    tq_high = _div_floor(hi - q0, m3)

    low = max(ts_low, tq_low)
    high = min(ts_high, tq_high)
    if low > high:
        lo2, hi2 = lo - 200, hi + 200
        ts_low = _div_ceil(lo2 - s0, m1)
        ts_high = _div_floor(hi2 - s0, m1)
        tq_low = _div_ceil(lo2 - q0, m3)
        tq_high = _div_floor(hi2 - q0, m3)
        low = max(ts_low, tq_low)
        high = min(ts_high, tq_high)
        t = 0 if low > high else sample_int(low, high)
    else:
        t = sample_int(low, high)

    s = s0 + t * m1
    q = q0 + t * m3
    return (q, s)

def pick_m456_t(x: int, y: int, k_lo: int, k_hi: int, t_lo: int, t_hi: int) -> Tuple[int, int, int, int]:
    """
    构造耦合式 (u⋄m4 x)⋄m5 y = u⋄m6 t 中的 (m4, m5, m6, t)
    整理得：m4*x + m5*y = m6*t
    随机尝试，在给定范围内寻找满足 m5 为整数且在 [k_lo, k_hi] 的解；若 y==0 则令 m6*t == m4*x
    """
    for _ in range(800):
        m4 = sample_int(k_lo, k_hi)
        m6 = sample_int(k_lo, k_hi)
        t = sample_int(t_lo, t_hi)
        if y == 0:
            if m6 * t != m4 * x:
                continue
            m5 = sample_int(k_lo, k_hi)
            return (m4, m5, m6, t)
        num = m6 * t - m4 * x
        if num % y != 0:
            continue
        m5 = num // y
        if k_lo <= m5 <= k_hi:
            return (m4, m5, m6, t)
    for _ in range(1200):
        m4 = sample_int(max(1, k_lo - 3), k_hi + 3)
        m6 = sample_int(max(1, k_lo - 3), k_hi + 3)
        t = sample_int(t_lo - 50, t_hi + 50)
        if y == 0:
            if m6 * t != m4 * x:
                continue
            m5 = sample_int(max(1, k_lo - 3), k_hi + 3)
            return (m4, m5, m6, t)
        num = m6 * t - m4 * x
        if num % y != 0:
            continue
        m5 = num // y
        if max(1, k_lo - 3) <= m5 <= k_hi + 3:
            return (m4, m5, m6, t)
    m4 = sample_int(k_lo, k_hi)
    m5 = sample_int(k_lo, k_hi)
    m6 = 1
    t = m4 * x + m5 * y
    return (m4, m5, m6, t)

def render_equations_text(use1: bool, use2: bool, use3: bool,
                          op_sym: str,
                          k1: int, k2: int, k3: int,
                          k4: int, k5: int, k6: int,
                          k7: int, k8: int, k9: int) -> str:
    """
    将被选规则渲染为中文规则段落（只含 x 相关）
    """
    lines = []
    if use1:
        lines.append(f"第一条是 (a{op_sym}{k1} b){op_sym}{k2} x 等于 a{op_sym}{k3} c")
    if use2:
        ord_str = "第一条是" if len(lines) == 0 else ("第二条是" if len(lines) == 1 else "第三条是")
        lines.append(f"{ord_str} (d{op_sym}{k4} e){op_sym}{k5} x 等于 d{op_sym}{k6} f")
    if use3:
        ord_str = ["第一条是", "第二条是", "第三条是"][len(lines)]
        lines.append(f"{ord_str} (g{op_sym}{k7} x){op_sym}{k8} h 等于 g{op_sym}{k9} r")
    return "；".join(lines)

def render_equations_text_v2(use1: bool, use2: bool, use3: bool,
                             use_y1: bool, use_y2: bool, use_y3: bool,
                             op_sym: str,
                             k1: int, k2: int, k3: int,
                             k4: int, k5: int, k6: int,
                             k7: int, k8: int, k9: int,
                             m1: int, m2: int, m3: int,
                             m4: int, m5: int, m6: int) -> str:
    """
    同时渲染 x 与 y 的规则段落，y 的规则以“另外，关于 y”开始
    """
    lines = []
    cnt = 0
    if use1:
        lines.append(f"第一条是 (a{op_sym}{k1} b){op_sym}{k2} x 等于 a{op_sym}{k3} c")
        cnt += 1
    if use2:
        ord_str = "第一条是" if cnt == 0 else ("第二条是" if cnt == 1 else "第三条是")
        lines.append(f"{ord_str} (d{op_sym}{k4} e){op_sym}{k5} x 等于 d{op_sym}{k6} f")
        cnt += 1
    if use3:
        ord_str = ["第一条是", "第二条是", "第三条是"][cnt]
        lines.append(f"{ord_str} (g{op_sym}{k7} x){op_sym}{k8} h 等于 g{op_sym}{k9} r")
        cnt += 1
    y_lines = []
    if use_y1:
        y_lines.append(f"其一：(p{op_sym}{m1} q){op_sym}{m2} y 等于 p{op_sym}{m3} s")
    if use_y2:
        y_lines.append(f"其二：(u{op_sym}{m4} x){op_sym}{m5} y 等于 u{op_sym}{m6} t")
    if use_y3:
        y_lines.append("其三：若 a 与 d 同奇偶，则 x 与 y 奇偶相反；否则 x 与 y 奇偶相同")
    if y_lines:
        lines.append("另外，关于 y，还给出以下约束：" + "；".join(y_lines))
    return "；".join(lines)

def solve_x_general(use1: bool, use2: bool, use3: bool,
                    a: int, b: int, c: int,
                    d: int, e: int, f: int,
                    g: int, h: int, r: int,
                    k1: int, k2: int, k3: int,
                    k4: int, k5: int, k6: int,
                    k7: int, k8: int, k9: int) -> int:
    """
    针对被选用的 x 规则子集，计算并返回一致的整数 x；否则抛出异常
    """
    xs = []
    if use1:
        num1 = k3 * c - k1 * b
        if num1 % k2 != 0:
            raise ValueError('equation 1 not divisible')
        xs.append(num1 // k2)
    if use2:
        num2 = k6 * f - k4 * e
        if num2 % k5 != 0:
            raise ValueError('equation 2 not divisible')
        xs.append(num2 // k5)
    if use3:
        num3 = k9 * r - k8 * h
        if num3 % k7 != 0:
            raise ValueError('equation 3 not divisible')
        xs.append(num3 // k7)
    if len(xs) == 0:
        raise ValueError('no equation selected')
    if any(xi != xs[0] for xi in xs):
        raise ValueError('inconsistent solution among selected equations')
    return xs[0]

def verify_system_general(use1: bool, use2: bool, use3: bool,
                          a: int, b: int, c: int,
                          d: int, e: int, f: int,
                          g: int, h: int, r: int,
                          k1: int, k2: int, k3: int,
                          k4: int, k5: int, k6: int,
                          k7: int, k8: int, k9: int) -> bool:
    """
    针对被选用的 x 规则子集进行一致性验证：整除成立且得到相同整数 x，
    并用 diamond 展开做冗余校验
    """
    try:
        x = solve_x_general(use1, use2, use3,
                            a, b, c, d, e, f, g, h, r,
                            k1, k2, k3, k4, k5, k6, k7, k8, k9)
        ok = True
        if use1:
            ok &= (diamond(diamond(a, b, k1), x, k2) == diamond(a, c, k3))
        if use2:
            ok &= (diamond(diamond(d, e, k4), x, k5) == diamond(d, f, k6))
        if use3:
            ok &= (diamond(diamond(g, x, k7), h, k8) == diamond(g, r, k9))
        return ok
    except Exception:
        return False

def solve_xy_general(use1: bool, use2: bool, use3: bool,
                     use_y1: bool, use_y2: bool, use_y3: bool,
                     a: int, b: int, c: int,
                     d: int, e: int, f: int,
                     g: int, h: int, r: int,
                     p: int, u: int,
                     k1: int, k2: int, k3: int,
                     k4: int, k5: int, k6: int,
                     k7: int, k8: int, k9: int,
                     m1: int, m2: int, m3: int,
                     m4: int, m5: int, m6: int,
                     q: int, s: int, t: int) -> List[int]:
    """
    统一求解 x 与 y：
    - x：由被选的 x 规则子集计算；
    - y：由被选的 y 规则子集计算（两式若同时选用需一致）；若包含奇偶性规则亦需满足。
    返回 [x, y]
    """
    x = solve_x_general(use1, use2, use3,
                        a, b, c, d, e, f, g, h, r,
                        k1, k2, k3, k4, k5, k6, k7, k8, k9)
    ys = []
    if use_y1:
        num_y1 = m3 * s - m1 * q
        if num_y1 % m2 != 0:
            raise ValueError('y equation 1 not divisible')
        ys.append(num_y1 // m2)
    if use_y2:
        num_y2 = m6 * t - m4 * x
        if num_y2 % m5 != 0:
            raise ValueError('y equation 2 not divisible')
        ys.append(num_y2 // m5)
    if len(ys) == 0:
        raise ValueError('no y equation selected')
    y = ys[0]
    if any(yi != y for yi in ys):
        raise ValueError('inconsistent y among selected equations')
    if use_y3:
        same = (a % 2) != (d % 2)
        if same:
            if (x % 2) != (y % 2):
                raise ValueError('parity rule violated')
        else:
            if (x % 2) == (y % 2):
                raise ValueError('parity rule violated')
    return [x, y]

def verify_system_general_v2(use1: bool, use2: bool, use3: bool,
                             use_y1: bool, use_y2: bool, use_y3: bool,
                             a: int, b: int, c: int,
                             d: int, e: int, f: int,
                             g: int, h: int, r: int,
                             p: int, u: int,
                             k1: int, k2: int, k3: int,
                             k4: int, k5: int, k6: int,
                             k7: int, k8: int, k9: int,
                             m1: int, m2: int, m3: int,
                             m4: int, m5: int, m6: int,
                             q: int, s: int, t: int) -> bool:
    """
    统一验证所有被选规则：
    - x 与 y 可解且唯一；
    - 每条被选用的等式用 diamond 展开检查；
    - 奇偶性规则检查。
    """
    try:
        x, y = solve_xy_general(use1, use2, use3, use_y1, use_y2, use_y3,
                                a, b, c, d, e, f, g, h, r, p, u,
                                k1, k2, k3, k4, k5, k6, k7, k8, k9,
                                m1, m2, m3, m4, m5, m6, q, s, t)
        ok = True
        if use1:
            ok &= (diamond(diamond(a, b, k1), x, k2) == diamond(a, c, k3))
        if use2:
            ok &= (diamond(diamond(d, e, k4), x, k5) == diamond(d, f, k6))
        if use3:
            ok &= (diamond(diamond(g, x, k7), h, k8) == diamond(g, r, k9))
        if use_y1:
            ok &= (diamond(diamond(p, q, m1), y, m2) == diamond(p, s, m3))
        if use_y2:
            ok &= (diamond(diamond(u, x, m4), y, m5) == diamond(u, t, m6))
        if use_y3:
            same = (a % 2) != (d % 2)
            if same:
                ok &= ((x % 2) == (y % 2))
            else:
                ok &= ((x % 2) != (y % 2))
        return ok
    except Exception:
        return False