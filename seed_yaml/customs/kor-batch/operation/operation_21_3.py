# operation_21_7.py
import random
import math

# -------------------------------
# 基础采样
# -------------------------------
def sample_m():
    r = random.random()
    if r < 0.55:
        return float(random.randint(-5, 6))
    elif r < 0.9:
        return float(random.uniform(-4.0, 6.0))
    else:
        return -2.0

def sample_p():
    r = random.random()
    if r < 0.55:
        return float(random.randint(-5, 6))
    elif r < 0.9:
        return float(random.uniform(-4.0, 6.0))
    else:
        return -2.0

def sample_alpha():
    return float(random.uniform(-math.pi, math.pi))

def sample_beta(alpha):
    width = random.uniform(0.6, 2.8)
    return float(alpha + width)

def sample_r_interval():
    R1 = random.uniform(0.5, 3.0)
    width = random.uniform(0.6, 3.0)
    return float(R1), float(R1 + width)

def sample_term_counts():
    ks = random.randint(0, 3)
    kc = random.randint(0, 3)
    if ks == 0 and kc == 0:
        if random.random() < 0.5:
            ks = 1
        else:
            kc = 1
    return ks, kc

def _sample_freq_one():
    if random.random() < 0.5:
        return float(random.randint(1, 6))
    return float(random.uniform(0.5, 6.0))

def sample_freqs(k_sin, k_cos):
    n_sin = []
    for _ in range(k_sin):
        n_sin.append(_sample_freq_one())
    n_cos = []
    for _ in range(k_cos):
        if random.random() < 0.2:
            n_cos.append(0.0)
        else:
            n_cos.append(_sample_freq_one())
    return n_sin, n_cos

def sample_phase_list(k):
    """
    相位采样：以一定概率取 0，否则在 [-π, π] 均匀
    """
    res = []
    for _ in range(k):
        if random.random() < 0.5:
            res.append(0.0)
        else:
            res.append(float(random.uniform(-math.pi, math.pi)))
    return res

def sample_weights_multi(k_sin, k_cos):
    def pick_w():
        r = random.random()
        if r < 0.25:
            return 0.0
        elif r < 0.6:
            return float(random.uniform(-3.0, 3.0))
        else:
            return float(random.randint(-3, 3))
    a_list = [pick_w() for _ in range(k_sin)]
    b_list = [pick_w() for _ in range(k_cos)]
    c = 1.0 if random.random() < 0.25 else pick_w()
    if abs(c) < 1e-12:
        c = pick_w()
        if abs(c) < 1e-12:
            c = 1.0
    return {'a_list': a_list, 'b_list': b_list, 'c': float(c)}

def sample_weights_multi2(k_sin, k_cos):
    """
    第二组权重与系数
    """
    def pick_w():
        r = random.random()
        if r < 0.25:
            return 0.0
        elif r < 0.6:
            return float(random.uniform(-3.0, 3.0))
        else:
            return float(random.randint(-3, 3))
    a2_list = [pick_w() for _ in range(k_sin)]
    b2_list = [pick_w() for _ in range(k_cos)]
    c2 = 1.0 if random.random() < 0.25 else pick_w()
    if abs(c2) < 1e-12:
        c2 = pick_w()
        if abs(c2) < 1e-12:
            c2 = 1.0
    return {'a2_list': a2_list, 'b2_list': b2_list, 'c2': float(c2)}

# -------------------------------
# 数值与文本工具
# -------------------------------
def _fmt_num(x, nd=6):
    try:
        if abs(x) >= 1e4 or (abs(x) > 0 and abs(x) < 1e-4):
            return f'{float(x):.{nd}e}'
        return f'{float(x):.{nd}f}'
    except Exception:
        return str(x)

def format_pair_string(tag, v1, v2):
    return f'{tag}=[{float(v1):.6f}, {float(v2):.6f}]'

def format_terms_answer(k):
    return f'terms={int(k)}'

def format_q1(m, p, alpha, beta, R1, R2, value):
    """
    q1 答案统一格式化：
    dependence=[m, p, α, β, R1, R2]; value=数值
    所有数值保留六位小数
    """
    return (
        'dependence=['
        f'{float(m):.6f}, {float(p):.6f}, {float(alpha):.6f}, {float(beta):.6f}, {float(R1):.6f}, {float(R2):.6f}'
        ']; value='
        f'{float(value):.6f}'
    )

def format_dominant(ch):
    return f'dominant={ch}'

# -------------------------------
# 核心计算：两组角向与两段径向
# -------------------------------
def _radial_core(exp, R1, R2):
    if abs(exp + 2.0) < 1e-12:
        if R1 <= 0.0:
            raise ValueError('R1 must be positive when exponent = -2')
        return math.log(R2 / R1)
    return (R2 ** (exp + 2.0) - R1 ** (exp + 2.0)) / (exp + 2.0)

def _angular_sin_group(alpha, beta, a_list, n_list, phi_list):
    s = 0.0
    for a, n, phi in zip(a_list, n_list, phi_list):
        if abs(n) < 1e-12:
            contrib = 0.0  # 零频正弦项积分为 0
        else:
            contrib = (math.cos(n * alpha + phi) - math.cos(n * beta + phi)) / n
        s += float(a) * contrib
    return s

def _angular_cos_group(alpha, beta, b_list, n_list, psi_list):
    s = 0.0
    for b, n, psi in zip(b_list, n_list, psi_list):
        if abs(n) < 1e-12:
            contrib = (beta - alpha) * math.cos(psi)
        else:
            contrib = (math.sin(n * beta + psi) - math.sin(n * alpha + psi)) / n
        s += float(b) * contrib
    return s

def compute_radials(m, p, R1, R2):
    r1 = _radial_core(m, R1, R2)
    r2 = _radial_core(p, R1, R2)
    return (float(r1), float(r2))

def compute_angulars(alpha, beta,
                     a1_list, n1_sin_list, phi1_list,
                     b1_list, n1_cos_list, psi1_list,
                     a2_list, n2_sin_list, phi2_list,
                     b2_list, n2_cos_list, psi2_list):
    ang1 = _angular_sin_group(alpha, beta, a1_list, n1_sin_list, phi1_list) + \
           _angular_cos_group(alpha, beta, b1_list, n1_cos_list, psi1_list)
    ang2 = _angular_sin_group(alpha, beta, a2_list, n2_sin_list, phi2_list) + \
           _angular_cos_group(alpha, beta, b2_list, n2_cos_list, psi2_list)
    return (float(ang1), float(ang2))

def compute_integral_value_multi2(m, p, alpha, beta, R1, R2,
                                  a1_list, b1_list, n1_sin_list, n1_cos_list, phi1_list, psi1_list, c1,
                                  a2_list, b2_list, n2_sin_list, n2_cos_list, phi2_list, psi2_list, c2):
    r1 = _radial_core(m, R1, R2)
    r2 = _radial_core(p, R1, R2)
    ang1 = _angular_sin_group(alpha, beta, a1_list, n1_sin_list, phi1_list) + \
           _angular_cos_group(alpha, beta, b1_list, n1_cos_list, psi1_list)
    ang2 = _angular_sin_group(alpha, beta, a2_list, n2_sin_list, phi2_list) + \
           _angular_cos_group(alpha, beta, b2_list, n2_cos_list, psi2_list)
    return float(c1) * float(r1) * float(ang1) + float(c2) * float(r2) * float(ang2)

def compare_dominant(m, p, alpha, beta, R1, R2,
                     a1_list, b1_list, n1_sin_list, n1_cos_list, phi1_list, psi1_list, c1,
                     a2_list, b2_list, n2_sin_list, n2_cos_list, phi2_list, psi2_list, c2):
    """
    比较两组在 I 中的绝对贡献大小：
    返回 'A' 或 'B' 或 'E'（相等）
    """
    r1, r2 = compute_radials(m, p, R1, R2)
    ang1, ang2 = compute_angulars(alpha, beta,
                                  a1_list, n1_sin_list, phi1_list,
                                  b1_list, n1_cos_list, psi1_list,
                                  a2_list, n2_sin_list, phi2_list,
                                  b2_list, n2_cos_list, psi2_list)
    comp1 = abs(float(c1) * float(r1) * float(ang1))
    comp2 = abs(float(c2) * float(r2) * float(ang2))
    if abs(comp1 - comp2) <= 1e-9:
        return 'E'
    return 'A' if comp1 > comp2 else 'B'

# -------------------------------
# 文本构造（保留用于题面说明）
# -------------------------------
def build_integrand_text_multi2(c1, m, a1_list, b1_list, n1_sin_list, n1_cos_list, phi1_list, psi1_list,
                                c2, p, a2_list, b2_list, n2_sin_list, n2_cos_list, phi2_list, psi2_list):
    """
    构造被积函数文本，不含英文引号与花括号。
    两组结构，包含相位提示。
    """
    def one_group_text(tag_c, c, exp, a_list, n_s, phi, b_list, n_c, psi):
        parts = []
        parts.append(f'{_fmt_num(c)} 乘以 r 的 {_fmt_num(exp)} 加 1 次方')
        sins = []
        for a, n, ph in zip(a_list, n_s, phi):
            sins.append(f'{_fmt_num(a)} 倍的 sin {_fmt_num(n)}θ 加相位 {_fmt_num(ph)}')
        coss = []
        for b, n, ps in zip(b_list, n_c, psi):
            if abs(n) < 1e-12:
                coss.append(f'{_fmt_num(b)} 倍的 cos 0θ 加相位 {_fmt_num(ps)} 即常数项乘以 cos 相位')
            else:
                coss.append(f'{_fmt_num(b)} 倍的 cos {_fmt_num(n)}θ 加相位 {_fmt_num(ps)}')
        if len(sins) == 0 and len(coss) == 0:
            ang = '角向为 0'
        elif len(sins) == 0:
            ang = '角向为 ' + ' 加 '.join(coss)
        elif len(coss) == 0:
            ang = '角向为 ' + ' 加 '.join(sins)
        else:
            ang = '角向为 ' + ' 加 '.join(sins + coss)
        return f'组{tag_c} 为 ' + parts[0] + ' 乘以 ' + ang

    t1 = one_group_text('A', c1, m, a1_list, n1_sin_list, phi1_list, b1_list, n1_cos_list, psi1_list)
    t2 = one_group_text('B', c2, p, a2_list, n2_sin_list, phi2_list, b2_list, n2_cos_list, psi2_list)
    return 'f r θ 等于 ' + t1 + ' 再加上 ' + t2

def build_dependence_text_multi2(m, p, alpha, beta, R1, R2,
                                 a1_list, b1_list, n1_sin_list, n1_cos_list, phi1_list, psi1_list, c1,
                                 a2_list, b2_list, n2_sin_list, n2_cos_list, phi2_list, psi2_list, c2):
    # 径向一般表达
    if abs(m + 2.0) < 1e-12:
        r1_expr = 'ln R2 除以 R1'
    else:
        r1_expr = 'R2 的 m 加 2 次幂 减去 R1 的 m 加 2 次幂 再除以 m 加 2'
    if abs(p + 2.0) < 1e-12:
        r2_expr = 'ln R2 除以 R1'
    else:
        r2_expr = 'R2 的 p 加 2 次幂 减去 R1 的 p 加 2 次幂 再除以 p 加 2'
    def ang_general(a_list, n_s, phi, b_list, n_c, psi):
        sin_g = []
        for i, (n, ph) in enumerate(zip(n_s, phi), start=1):
            sin_g.append(f'a{i} 乘以 cos n{i}α 加 φ{i} 减 cos n{i}β 加 φ{i} 再除以 n{i}')
        cos_g = []
        for j, (n, ps) in enumerate(zip(n_c, psi), start=1):
            if abs(n) < 1e-12:
                cos_g.append(f'b{j} 乘以 β 减 α 再乘以 cos ψ{j}')
            else:
                cos_g.append(f'b{j} 乘以 sin n{j}β 加 ψ{j} 减 sin n{j}α 加 ψ{j} 再除以 n{j}')
        if len(sin_g) == 0 and len(cos_g) == 0:
            return '0'
        return ' 加 '.join(sin_g + cos_g)
    ang1_g = ang_general(a1_list, n1_sin_list, phi1_list, b1_list, n1_cos_list, psi1_list)
    ang2_g = ang_general(a2_list, n2_sin_list, phi2_list, b2_list, n2_cos_list, psi2_list)
    general = f'一般表达为 I 等于 c1 乘以 {r1_expr} 乘以 角向A 加 c2 乘以 {r2_expr} 乘以 角向B 其中 角向A 等于 {ang1_g} 角向B 等于 {ang2_g}'
    # 代入数值
    if abs(m + 2.0) < 1e-12:
        r1_num = f'ln {_fmt_num(R2)} 除以 {_fmt_num(R1)}'
    else:
        r1_num = f'({_fmt_num(R2**(m+2.0))} 减 {_fmt_num(R1**(m+2.0))}) 再除以 {_fmt_num(m+2.0)}'
    if abs(p + 2.0) < 1e-12:
        r2_num = f'ln {_fmt_num(R2)} 除以 {_fmt_num(R1)}'
    else:
        r2_num = f'({_fmt_num(R2**(p+2.0))} 减 {_fmt_num(R1**(p+2.0))}) 再除以 {_fmt_num(p+2.0)}'
    def ang_num(alpha, beta, a_list, n_s, phi, b_list, n_c, psi, tag):
        res = []
        for i, (a, n, ph) in enumerate(zip(a_list, n_s, phi), start=1):
            if abs(n) < 1e-12:
                term = f'{_fmt_num(a)} 乘以 0'
            else:
                term = f'{_fmt_num(a)} 乘以 ({_fmt_num(math.cos(n*alpha+ph))} 减 {_fmt_num(math.cos(n*beta+ph))}) 再除以 {_fmt_num(n)}'
            res.append(f'{tag} 正弦第{i}项贡献 等于 {term}')
        for j, (b, n, ps) in enumerate(zip(b_list, n_c, psi), start=1):
            if abs(n) < 1e-12:
                term = f'{_fmt_num(b)} 乘以 {_fmt_num(beta - alpha)} 再乘以 {_fmt_num(math.cos(ps))}'
                res.append(f'{tag} 余弦第{j}项为常数项 贡献 等于 {term}')
            else:
                term = f'{_fmt_num(b)} 乘以 ({_fmt_num(math.sin(n*beta+ps))} 减 {_fmt_num(math.sin(n*alpha+ps))}) 再除以 {_fmt_num(n)}'
                res.append(f'{tag} 余弦第{j}项贡献 等于 {term}')
        return ' '.join(res) if len(res) > 0 else f'{tag} 角向因子数值为 0'
    ang1_num = ang_num(alpha, beta, a1_list, n1_sin_list, phi1_list, b1_list, n1_cos_list, psi1_list, '组A')
    ang2_num = ang_num(alpha, beta, a2_list, n2_sin_list, phi2_list, b2_list, n2_cos_list, psi2_list, '组B')
    substituted = (
        f'代入数值 m 等于 {_fmt_num(m)} p 等于 {_fmt_num(p)} α 等于 {_fmt_num(alpha)} β 等于 {_fmt_num(beta)} '
        f'R1 等于 {_fmt_num(R1)} R2 等于 {_fmt_num(R2)} c1 等于 {_fmt_num(c1)} c2 等于 {_fmt_num(c2)} '
        f'得到 径向A 等于 {r1_num} 径向B 等于 {r2_num} 角向各项如下 {ang1_num} {ang2_num}'
    )
    return f'{general} 另外 {substituted}'

def build_formula_hint():
    """
    简要公式提示文本（不含英文引号与花括号，供题面直接展示）。
    """
    return (
        '公式提示 一 径向因子 积分变量为 r 若指数记为 e 则从 R1 到 R2 的积分 '
        '等于 R2 的 e 加 2 次幂 减去 R1 的 e 加 2 次幂 再除以 e 加 2 '
        '当 e 加 2 等于 0 时取 ln R2 除以 R1 且 R1 必须为正 '
        '二 角向因子 每条正弦项 a 乘以 sin nθ 加 φ 的积分 '
        '等于 a 乘以 cos nα 加 φ 减 cos nβ 加 φ 再除以 n 当 n 等于 0 时该项为 0 '
        '每条余弦项 b 乘以 cos nθ 加 ψ 的积分 等于 b 乘以 sin nβ 加 ψ 减 sin nα 加 ψ 再除以 n '
        '当 n 等于 0 时该项为 β 减 α 乘以 cos ψ'
    )

# -------------------------------
# 统计与校验
# -------------------------------
def compute_total_terms2(a1_list, b1_list, a2_list, b2_list):
    cnt = 0
    try:
        for _ in a1_list:
            cnt += 1
    except Exception:
        pass
    try:
        for _ in b1_list:
            cnt += 1
    except Exception:
        pass
    try:
        for _ in a2_list:
            cnt += 1
    except Exception:
        pass
    try:
        for _ in b2_list:
            cnt += 1
    except Exception:
        pass
    return cnt

def check_answer_valid(val):
    try:
        v = float(val)
        return (val is not None) and (not math.isnan(v)) and (math.isfinite(v))
    except Exception:
        return False

def check_instance_valid2(m, p, alpha, beta, R1, R2,
                          a1_list, b1_list, n1_sin_list, n1_cos_list, phi1_list, psi1_list, c1,
                          a2_list, b2_list, n2_sin_list, n2_cos_list, phi2_list, psi2_list, c2,
                          value):
    """
    实例有效性校验：
    - 对数情形时 R1 正
    - 角向两个因子不同时近零
    - 至少一个分量贡献显著，最终值不近零
    - 数值有限
    """
    if not check_answer_valid(value):
        return False
    if abs(m + 2.0) < 1e-12 and R1 <= 0.0:
        return False
    if abs(p + 2.0) < 1e-12 and R1 <= 0.0:
        return False
    try:
        r1, r2 = compute_radials(m, p, R1, R2)
        ang1, ang2 = compute_angulars(alpha, beta,
                                      a1_list, n1_sin_list, phi1_list,
                                      b1_list, n1_cos_list, psi1_list,
                                      a2_list, n2_sin_list, phi2_list,
                                      b2_list, n2_cos_list, psi2_list)
        if abs(ang1) < 1e-8 and abs(ang2) < 1e-8:
            return False
        comp1 = float(c1) * float(r1) * float(ang1)
        comp2 = float(c2) * float(r2) * float(ang2)
        if max(abs(comp1), abs(comp2)) < 1e-8:
            return False
        if abs(float(value)) < 1e-8:
            return False
    except Exception:
        return False
    return True