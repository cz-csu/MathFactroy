# operation_20_7.py
import math
import random
from typing import Dict

# ------------------------------
# 全局上下文：函数族与锚定策略（由 gen_params 写入，其他函数只读）
# ------------------------------
_CTX = {
    'func': 'ln1mx',       # 'ln1mx' 或 'atan_mx'
    'anchor': 'same_upper' # 'same_upper' 或 'same_lower'
}

# ------------------------------
# 原函数集合：支持两类 f(x)
# L: f(x) = ln(1 + m x), 要求 1 + m x > 0
# A: f(x) = arctan(m x), 实数域皆可
# ------------------------------
def _F_ln1mx(m: float, x: float) -> float:
    """
    ∫ ln(1 + m t) dt 的一个原函数：
    F(x) = (1/m) * ((1 + m x) * ln(1 + m x) - (1 + m x)), m != 0
    要求：1 + m x > 0。
    """
    if m == 0.0:
        return 0.0
    val = 1.0 + m * x
    if val <= 0.0:
        raise ValueError('Domain violation: 1 + m x must be > 0.')
    return (1.0 / m) * (val * math.log(val) - val)

def _F_atan_mx(m: float, x: float) -> float:
    """
    ∫ arctan(m t) dt 的一个原函数：
    F(x) = x * arctan(m x) - (1 / (2 m)) * ln(1 + m^2 x^2), m != 0
    """
    if m == 0.0:
        return 0.0
    return x * math.atan(m * x) - (1.0 / (2.0 * m)) * math.log(1.0 + (m * m) * (x * x))

def _F_primitive(func: str, m: float, x: float) -> float:
    if func == 'ln1mx':
        return _F_ln1mx(m, x)
    elif func == 'atan_mx':
        return _F_atan_mx(m, x)
    else:
        raise ValueError('Unknown function family.')

def _I(a: float, b: float, m: float, func: str) -> float:
    """ 定积分 ∫_a^b f(x) dx，要求 b >= a """
    if b < a:
        raise ValueError('Invalid interval: b < a.')
    return _F_primitive(func, m, b) - _F_primitive(func, m, a)

# ------------------------------
# 参数生成：多样化函数族与锚定策略，拒绝硬编码
# ------------------------------
def gen_params() -> Dict[str, float]:
    """
    随机生成参数，保证：
      - 选择函数族 func ∈ {'ln1mx','atan_mx'}
      - 锚定策略 anchor ∈ {'same_upper','same_lower'}
      - 端点非负且满足 b≥a，确保区间内积分与单调性分析有效
      - m0 > 0
      - c 为整数
      - 提供第三问区间 [a3, b3]，与前两区间共享端点但不与其重合，使第五问比率 R ∈ (0, 1)
    返回键：
      {'a1','a2','b1','b2','a3','b3','c','star1','star2','func','anchor',
       'fx_text','domain_text','env_text','anchor_text','star_def_text','primitive_text','pure_text'}
    """
    func = random.choice(['ln1mx', 'atan_mx'])
    anchor = random.choice(['same_upper', 'same_lower'])

    # 非负端点与锚定策略，确保第三对区间与前两对共享端点但不重合
    if anchor == 'same_upper':
        a1 = float(random.randint(0, 6))
        a2 = float(int(a1) + random.randint(2, 6))
        b  = float(max(int(a2) + 1, int(a1) + 2) + random.randint(0, 6))
        if int(a2) - int(a1) >= 2:
            a3_int = random.randint(int(a1) + 1, int(a2) - 1)
            a3 = float(a3_int)
        else:
            a3 = float((a1 + a2) / 2.0)
        b3 = b
        b1 = b
        b2 = b
        anchor_text = '已知的两个区间共享相同的上端点'
        pure_text = f'从 {a1} 到 {a2}'
    else:
        a  = float(random.randint(0, 6))
        b1 = float(int(a) + random.randint(2, 6))
        b2 = float(int(b1) + random.randint(2, 6))
        if int(b2) - int(b1) >= 2:
            b3_int = random.randint(int(b1) + 1, int(b2) - 1)
            b3 = float(b3_int)
        else:
            b3 = float((b1 + b2) / 2.0)
        a1 = a
        a2 = a
        a3 = a
        anchor_text = '已知的两个区间共享相同的下端点'
        pure_text = f'从 {b1} 到 {b2}'

    # 隐含真值与偏移
    m0 = random.uniform(0.15, 3.5)   # 正数
    c  = float(random.randint(1, 18))# 整数，转为 float 存储

    # 文本片段
    if func == 'ln1mx':
        fx_text = '函数 f(x)=ln(1+mx)'
        domain_text = '若取对数形式则仅讨论满足 1+mx>0 的 x'
        primitive_text = '当取对数形式时 一个原函数为 F(x)=(1/m)·((1+mx)·ln(1+mx)-(1+mx))'
    else:
        fx_text = '函数 f(x)=arctan(mx)'
        domain_text = '若取反正切形式则定义域为全体实数'
        primitive_text = '当取反正切形式时 一个原函数为 F(x)=x·arctan(mx)-(1/(2m))·ln(1+m^2x^2)'
    env_text = '取 m 为正实数；常数 c 为整数；所有区间的端点为非负实数且满足下端点不大于上端点'
    star_def_text = '星运算 a★b 等于从 a 到 b 的 f(x) 的定积分加上常数 c'

    # 计算星值
    star1 = _I(a1, b1, m0, func) + c
    star2 = _I(a2, b2, m0, func) + c

    # 写入全局上下文
    _CTX['func'] = func
    _CTX['anchor'] = anchor

    return {
        'a1': a1,
        'a2': a2,
        'b1': b1,
        'b2': b2,
        'a3': a3,
        'b3': b3,
        'c': c,
        'star1': float(star1),
        'star2': float(star2),
        'func': func,
        'anchor': anchor,
        'fx_text': fx_text,
        'domain_text': domain_text,
        'env_text': env_text,
        'anchor_text': anchor_text,
        'star_def_text': star_def_text,
        'primitive_text': primitive_text,
        'pure_text': pure_text,
    }

# ------------------------------
# 求解 m：基于单调性的稳健二分（化简为固定子区间积分方程）
# ------------------------------
def solve_m(a1: float, b1: float, a2: float, b2: float, star1: float, star2: float) -> float:
    """
    基于锚定策略化简：
      - same_upper: ∫_{a1}^{a2} f(x) dx = star1 - star2
      - same_lower: ∫_{b1}^{b2} f(x) dx = -(star1 - star2)
    在端点非负下，上式关于 m 单调递增，采用二分法稳健求解。
    """
    func = _CTX.get('func', 'ln1mx')

    same_upper = abs(b1 - b2) <= 1e-9 and (a2 > a1 >= 0.0) and b1 >= 0.0
    same_lower = abs(a1 - a2) <= 1e-9 and (b2 > b1 >= 0.0) and a1 >= 0.0
    if not (same_upper or same_lower):
        raise ValueError('Unsupported anchors for solving m (need same_upper or same_lower with nonnegative endpoints).')

    if same_upper:
        left, right = a1, a2
        target = float(star1) - float(star2)
    else:
        left, right = b1, b2
        target = - (float(star1) - float(star2))

    def H(m: float) -> float:
        if m <= 0.0:
            return float('nan')
        try:
            return _I(left, right, m, func)
        except ValueError:
            return float('nan')

    lo = 1e-12
    hi = 8.0
    h_hi = H(hi)
    tries = 0
    while (math.isnan(h_hi) or h_hi < target) and tries < 60:
        hi *= 2.0
        h_hi = H(hi)
        tries += 1
    if math.isnan(h_hi) or h_hi < target:
        for _ in range(40):
            hi *= 2.0
            h_hi = H(hi)
            if not math.isnan(h_hi) and h_hi >= target:
                break
    if math.isnan(h_hi) or h_hi < target:
        return hi

    for _ in range(200):
        mid = 0.5 * (lo + hi)
        h_mid = H(mid)
        if math.isnan(h_mid):
            lo = mid
            continue
        if abs(h_mid - target) < 1e-12:
            lo = hi = mid
            break
        if h_mid > target:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)

# ------------------------------
# 求解 c：用任一等式回代（返回整数）
# ------------------------------
def solve_c(a1: float, b1: float, a2: float, b2: float, star1: float, star2: float, m: float) -> float:
    """
    由 star1 = ∫_a1^b1 f(x) dx + c 回代求 c；
    由于 c 本构造为整数，返回四舍五入至最近整数。
    """
    func = _CTX.get('func', 'ln1mx')
    val = float(star1) - _I(a1, b1, m, func)
    return float(int(round(val)))

# ------------------------------
# 星运算计算器：a★b
# ------------------------------
def compute_star(a: float, b: float, m: float, c: float) -> float:
    """
    计算 a★b = ∫_a^b f(x) dx + c
    """
    func = _CTX.get('func', 'ln1mx')
    return _I(a, b, m, func) + c

# ------------------------------
# 新增：共享端点对应的单边区间纯积分值 I
# same_upper: I = ∫_{a1}^{a2} f(x) dx
# same_lower: I = ∫_{b1}^{b2} f(x) dx
# ------------------------------
def compute_pure_integral(a1: float, b1: float, a2: float, b2: float, m: float) -> float:
    func = _CTX.get('func', 'ln1mx')
    anchor = _CTX.get('anchor', 'same_upper')
    if anchor == 'same_upper':
        return _I(a1, a2, m, func)
    else:
        return _I(b1, b2, m, func)

# ------------------------------
# 唯一性校验：基于结构的单调性保证 + 一致性回代
# ------------------------------
def check_unique(a1: float, b1: float, a2: float, b2: float, star1: float, star2: float) -> bool:
    same_upper = abs(b1 - b2) <= 1e-9 and (a2 > a1 >= 0.0) and b1 >= 0.0
    same_lower = abs(a1 - a2) <= 1e-9 and (b2 > b1 >= 0.0) and a1 >= 0.0
    if not (same_upper or same_lower):
        return False
    try:
        m_star = solve_m(a1, b1, a2, b2, star1, star2)
    except Exception:
        return False
    return verify_consistency(a1, b1, a2, b2, star1, star2, m_star)

# ------------------------------
# 端点严格单调性（非负端点区间上的方向性）
# ------------------------------
def is_strict_monotone_on_endpoints(m: float) -> bool:
    """
    判断在所有端点非负的区间上，a★b = ∫ f(x) dx + c 是否对上端点 b 严格递增且对下端点 a 严格递减。
    结论：当 m > 0 时，对两类函数成立。
    """
    return m > 0.0

# ------------------------------
# 归一化差值比率：跨区间一致性检验用
# ------------------------------
def compute_ratio(a1: float, b1: float, a2: float, b2: float, a3: float, b3: float, m: float, c: float) -> float:
    func = _CTX.get('func', 'ln1mx')
    s1 = _I(a1, b1, m, func) + c
    s2 = _I(a2, b2, m, func) + c
    s3 = _I(a3, b3, m, func) + c
    denom = (s2 - s1)
    if abs(denom) < 1e-12:
        return float('inf')
    r = (s3 - s1) / denom
    if abs(r) < 5e-13:
        r = 0.0
    if abs(r - 1.0) < 5e-13:
        r = 1.0
    return r

# ------------------------------
# 一致性校验
# ------------------------------
def verify_consistency(a1: float, b1: float, a2: float, b2: float, star1: float, star2: float, m: float) -> bool:
    func = _CTX.get('func', 'ln1mx')
    delta = (_I(a1, b1, m, func) - _I(a2, b2, m, func)) - (float(star1) - float(star2))
    return abs(delta) < 1e-7

# ------------------------------
# 统一字符串格式化：保留六位小数
# ------------------------------
def fmt6(x: float) -> str:
    return f'{x:.6f}'