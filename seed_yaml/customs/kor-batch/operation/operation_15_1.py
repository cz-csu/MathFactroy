# operation_15_5.py
import math
import random

# ---------- 随机模板选择与参数采样 ----------
def choose_g_template():
    """
    随机选择 G 的模板（关于中间变量 u=p(t) 的基函数）：
      - 'exp_minus_1': G(u) = e^{k u} - 1
      - 'sin':          G(u) = sin(k u)
      - 'tanh':         G(u) = tanh(k u)
      - 'linear':       G(u) = k u
      - 'poly2':        G(u) = k u + c u^2
    """
    return random.choice(['exp_minus_1', 'sin', 'tanh', 'linear', 'poly2'])

def sample_c():
    """
    采样 c 参数（整数），用于 poly2 模板。
    """
    return random.randint(-6, 6)

def sample_s():
    """
    采样 s，排除 0，提升题目非平庸性。
    """
    candidates = [i for i in range(-3, 4) if i != 0]
    return random.choice(candidates)

def sample_k_nonzero():
    """
    采样 k，排除 0，降低 h1=0 的平庸概率，增强多样性。
    """
    candidates = [i for i in range(-10, 11) if i != 0]
    return random.choice(candidates)

# ---------- 基模板 G 在 u=0 处的导数 ----------
def _G_derivatives_at_zero(template, k, c):
    """
    返回 G'_u(0) 与 G''_u(0)（对 u 求导）：
      - exp_minus_1: G'(0) = k,   G''(0) = k^2
      - sin:         G'(0) = k,   G''(0) = 0
      - tanh:        G'(0) = k,   G''(0) = 0
      - linear:      G'(0) = k,   G''(0) = 0
      - poly2:       G'(0) = k,   G''(0) = 2c
    """
    if template == 'exp_minus_1':
        g1 = float(k)
        g2 = float(k * k)
    elif template == 'sin':
        g1 = float(k)
        g2 = 0.0
    elif template == 'tanh':
        g1 = float(k)
        g2 = 0.0
    elif template == 'linear':
        g1 = float(k)
        g2 = 0.0
    elif template == 'poly2':
        g1 = float(k)
        g2 = float(2 * c)
    else:
        g1 = float(k)
        g2 = 0.0
    return g1, g2

# ---------- 复合 g(t)=s·G(p(t)) 的 0 点导数 ----------
def g_effective_derivatives_at_zero(template, k, c, s, r):
    """
    令 p(t)=t+rt^2，u=p(t)，g(t)=s·G(u)。
    则：
      u'(0)=1, u''(0)=2r
      g'(0)=s·G'_u(0)
      g''(0)=s·(G''_u(0) + G'_u(0)·2r)
    """
    G1, G2 = _G_derivatives_at_zero(template, k, c)
    g1 = float(s) * G1
    g2 = float(s) * (G2 + 2.0 * r * G1)
    if abs(g1) < 1e-12:
        g1 = 0.0
    if abs(g2) < 1e-12:
        g2 = 0.0
    return g1, g2

# ---------- f 与 h 的 0 点值/导数 ----------
def fg_value_at_zero_general(a, b, k, template, c, s, r):
    """
    计算 h(0) = f(g(0))，其中 f(T)=ln(1+aT+bT^2)，且 g(0)=0 恒成立。
    由于 ln(1)=0，因此 h(0)=0。
    """
    g0 = 0.0
    h0 = math.log(1.0 + a * g0 + b * (g0 ** 2))
    return 0.0 if abs(h0) < 1e-12 else float(h0)

def derivatives_at_zero_general(a, b, k, template, c, s, r):
    """
    返回 h'(0)、h''(0) 的通式：
      f'(0) = a
      f''(0) = 2b - a^2
      g'(0) = s·G'(0)
      g''(0) = s·(G''(0) + 2r·G'(0))
      h'(0) = a · g'(0)
      h''(0) = (2b - a^2) · [g'(0)]^2 + a · g''(0)
    """
    g1, g2 = g_effective_derivatives_at_zero(template, k, c, s, r)
    f1_0 = float(a)
    f2_0 = float(2 * b - a * a)
    h1 = float(f1_0 * g1)
    h2 = float(f2_0 * (g1 ** 2) + f1_0 * g2)
    if abs(h1) < 1e-12:
        h1 = 0.0
    if abs(h2) < 1e-12:
        h2 = 0.0
    return h1, h2

# ---------- 标签与判定 ----------
def _sign_tag_from_value(x):
    if x > 0:
        return 'positive'
    elif x < 0:
        return 'negative'
    else:
        return 'zero'

def _monotonic_right_tag(h1, h2):
    if h1 > 0.0:
        return 'increasing'
    elif h1 < 0.0:
        return 'decreasing'
    else:
        if h2 > 0.0:
            return 'increasing'
        elif h2 < 0.0:
            return 'decreasing'
        else:
            return 'flat'

def _monotonic_left_tag(h1, h2):
    if h1 > 0.0:
        return 'increasing'
    elif h1 < 0.0:
        return 'decreasing'
    else:
        if h2 > 0.0:
            return 'decreasing'
        elif h2 < 0.0:
            return 'increasing'
        else:
            return 'flat'

def _convexity_tag_from_h2(h2):
    if h2 > 0:
        return 'convex'
    elif h2 < 0:
        return 'concave'
    else:
        return 'flat'

def _reason_tag(h1, h2, a, k, s):
    """
    生成简明原因标签：
      - ask>0 / ask<0  对应 h1 ≠ 0 的情形（其中 ask = a*s*k）
      - h1=0,h2>0 / h1=0,h2<0
      - h1=h2=0
    """
    if h1 != 0.0:
        prod = a * s * k
        return 'ask>0' if prod > 0 else 'ask<0'
    else:
        if h2 > 0.0:
            return 'h1=0,h2>0'
        elif h2 < 0.0:
            return 'h1=0,h2<0'
        else:
            return 'h1=h2=0'

# ---------- 近零正性辅助检查 ----------
def _ln_arg_positive_near_zero(a, b, g1, g2, t0=1e-3):
    """
    使用二阶近似 g(t) ≈ g1*t + 0.5*g2*t^2，
    在 t0 与 -t0 两侧检查 1 + a*g(t) + b*g(t)^2 > 0。
    """
    def ln_arg_at(t):
        gt = g1 * t + 0.5 * g2 * t * t
        return 1.0 + a * gt + b * (gt ** 2)
    right_ok = ln_arg_at(t0) > 0.0
    left_ok = ln_arg_at(-t0) > 0.0
    return right_ok and left_ok

# ---------- 构建答案 ----------
def build_answer_general(a, b, k, template, c, s, r):
    """
    返回固定键结构的字典：
      - h0, h1, h2（数值）
      - sign_right, sign_left（右、左近 0 的符号）
      - monotonic_left, monotonic_right（左右侧单调性）
      - convexity_at_0（0 处的凸凹性）
      - reason（简明标签）
    """
    h0 = fg_value_at_zero_general(a, b, k, template, c, s, r)
    h1, h2 = derivatives_at_zero_general(a, b, k, template, c, s, r)

    if h1 != 0.0:
        sign_right = _sign_tag_from_value(h1)
        sign_left = _sign_tag_from_value(-h1)
    else:
        sign_right = _sign_tag_from_value(h2)
        sign_left = _sign_tag_from_value(h2)

    monotonic_right = _monotonic_right_tag(h1, h2)
    monotonic_left = _monotonic_left_tag(h1, h2)
    convexity = _convexity_tag_from_h2(h2)
    reason = _reason_tag(h1, h2, a, k, s)

    return {
        'h0': float(h0),
        'h1': float(h1),
        'h2': float(h2),
        'sign_right': sign_right,
        'sign_left': sign_left,
        'monotonic_left': monotonic_left,
        'monotonic_right': monotonic_right,
        'convexity_at_0': convexity,
        'reason': reason
    }

def build_answer_str_general(a, b, k, template, c, s, r):
    """
    返回固定格式的单行字符串：
      h0=<float>; h1=<float>; h2=<float>; sign_right=<...>; sign_left=<...>; monotonic_left=<...>; monotonic_right=<...>; convexity_at_0=<...>; reason=<tag>
    浮点数格式为一位小数。
    """
    d = build_answer_general(a, b, k, template, c, s, r)
    h0 = 0.0 if abs(d['h0']) < 1e-12 else d['h0']
    h1 = 0.0 if abs(d['h1']) < 1e-12 else d['h1']
    h2 = 0.0 if abs(d['h2']) < 1e-12 else d['h2']
    return (
        f"h0={h0:.1f}; h1={h1:.1f}; h2={h2:.1f}; "
        f"sign_right={d['sign_right']}; sign_left={d['sign_left']}; "
        f"monotonic_left={d['monotonic_left']}; monotonic_right={d['monotonic_right']}; "
        f"convexity_at_0={d['convexity_at_0']}; reason={d['reason']}"
    )

# ---------- 一致性与唯一性验证 ----------
def _is_nontrivial(a, b, k, template, c, s, r):
    """
    过滤过于平庸或无意义的实例：
      - s 不能为 0
      - 至少满足 |h1| + |h2| > 0
    """
    if s == 0:
        return False
    h1, h2 = derivatives_at_zero_general(a, b, k, template, c, s, r)
    return (abs(h1) + abs(h2)) > 0.0

def validate_answer_general(a, b, k, template, c, s, r):
    """
    内部一致性与唯一性验证：
      - 非平庸性：_is_nontrivial
      - 近零正性：在 t0 与 -t0 的二阶近似下，ln 的自变量为正
      - h0 必须为 0
      - 左右侧单调性与 (h1,h2) 一致
      - convex 性与 h2 一致
      - sign_left 与 sign_right 的关系满足逻辑
      - reason 与分支一致（使用 ask=a*s*k）
    """
    if not _is_nontrivial(a, b, k, template, c, s, r):
        return False

    g1, g2 = g_effective_derivatives_at_zero(template, k, c, s, r)
    if not _ln_arg_positive_near_zero(a, b, g1, g2, t0=1e-3):
        return False

    d = build_answer_general(a, b, k, template, c, s, r)
    h0, h1, h2 = d['h0'], d['h1'], d['h2']

    if abs(h0) > 1e-9:
        return False

    if d['monotonic_right'] != _monotonic_right_tag(h1, h2):
        return False
    if d['monotonic_left'] != _monotonic_left_tag(h1, h2):
        return False

    if d['convexity_at_0'] != _convexity_tag_from_h2(h2):
        return False

    if h1 != 0.0:
        right_expected = _sign_tag_from_value(h1)
        left_expected = _sign_tag_from_value(-h1)
    else:
        right_expected = _sign_tag_from_value(h2)
        left_expected = _sign_tag_from_value(h2)

    if not (d['sign_right'] == right_expected and d['sign_left'] == left_expected):
        return False

    if d['reason'] != _reason_tag(h1, h2, a, k, s):
        return False

    return True

# ---------- g(t) 描述文本（不暴露生成逻辑，只给具体函数；避免花括号） ----------
def g_template_text(template, k, c, s, r):
    """
    返回用于题面渲染的 g(t) 描述文本（避免出现花括号）：
      使用复合结构 g(t)=s·G(t+rt^2)：
      - exp_minus_1: g(t)=s·(e^(k(t+rt^2)) - 1)
      - sin:         g(t)=s·sin(k(t+rt^2))
      - tanh:        g(t)=s·tanh(k(t+rt^2))
      - linear:      g(t)=s·k(t+rt^2)
      - poly2:       g(t)=s·(k(t+rt^2) + c(t+rt^2)^2)
    """
    if template == 'exp_minus_1':
        return f"g(t)=s·(e^(k(t+rt^2)) - 1) 其中 s={s}，k={k}，r={r}"
    elif template == 'sin':
        return f"g(t)=s·sin(k(t+rt^2)) 其中 s={s}，k={k}，r={r}"
    elif template == 'tanh':
        return f"g(t)=s·tanh(k(t+rt^2)) 其中 s={s}，k={k}，r={r}"
    elif template == 'linear':
        return f"g(t)=s·k(t+rt^2) 其中 s={s}，k={k}，r={r}"
    elif template == 'poly2':
        return f"g(t)=s·(k(t+rt^2) + c(t+rt^2)^2) 其中 s={s}，k={k}，c={c}，r={r}"
    else:
        return f"g(t)=s·k(t+rt^2) 其中 s={s}，k={k}，r={r}"

def g_derivatives_at_zero(template, k, c):
    return _G_derivatives_at_zero(template, k, c)