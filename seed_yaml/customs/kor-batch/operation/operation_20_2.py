# operation_20_6.py
# 多模板随机化：单位元与逆元问题的参数生成与直接计算（强化唯一性验证与输出格式统一）
import random
from math import gcd

# ---------------------------
# 随机模板与参数生成
# ---------------------------

def pick_template_id(level: int = 1) -> int:
    """
    根据难度环境等级选择模板：
      - level=1：三模板均匀
      - level=2：略偏向 T2（分母为 k-1）
      - level>=3：略偏向 T3（分母为 2k-1）
    """
    if level <= 1:
        return random.choice([1, 2, 3])
    elif level == 2:
        pool = [1, 2, 2, 3]  # T2 权重稍高
        return random.choice(pool)
    else:
        pool = [1, 2, 3, 3]  # T3 权重稍高
        return random.choice(pool)

def gen_k_by_template(template_id: int) -> int:
    """
    生成整数 k，排除 k=1；覆盖负数与正数，避免极端退化。
    """
    candidates = [-9, -8, -7, -6, -5, -4, -3, -2, 0] + list(range(2, 16))
    k = random.choice(candidates)
    if k == 1:
        k = 2
    return k

def gen_c_by_template(k: int, template_id: int) -> int:
    """
    依据模板约束生成整数 c，保证单位元 e 为整数：
      - T1：c 为 k-1 的倍数
      - T2：c 为 k-1 的倍数
      - T3：c 为 2k-1 的倍数
    倍数 t∈[1, 40]，随机正负号。
    """
    if template_id == 1:
        d = k - 1
    elif template_id == 2:
        d = k - 1
    else:
        d = 2 * k - 1
    if d == 0:
        d = 1
    t = random.randint(1, 40)
    s = random.choice([-1, 1])
    return s * d * t

# ---------------------------
# 题面辅助描述
# ---------------------------

def get_star_human_desc(template_id: int) -> str:
    """
    返回 a★b 运算定义的等式形式（不含英文引号）。
    """
    if template_id == 1:
        return 'a★b = ∫_a^b f(x) dx + k·a + c'
    elif template_id == 2:
        return 'a★b = ∫_a^b f(x) dx + k·b + c'
    else:
        return 'a★b = ∫_a^b f(x) dx + k·(a+b) + c'

# ---------------------------
# 工具：分数最简与核验
# ---------------------------

def _frac_simplify(n: int, d: int) -> str:
    """
    返回约分后的分数字符串 'p/q'，分母恒正。
    """
    if d == 0:
        return 'NaN'
    g = gcd(n, d)
    n //= g
    d //= g
    if d < 0:
        n = -n
        d = -d
    return f'{n}/{d}'

def _sample_as() -> list:
    """
    返回用于唯一性检验的少量 a 采样点，覆盖负值、零、正值。
    """
    base = [-3, -1, 0, 1, 2, 5]
    extra = [random.randint(-7, 7), random.randint(-7, 7)]
    return base + extra

# ---------------------------
# 积分内核：f 与 F
# ---------------------------

def _F_primitive(x: float, alpha: int, beta: int, gamma: int) -> float:
    # 原函数：α x^3/3 + β x^2/2 + γ x
    return (alpha * (x ** 3)) / 3.0 + (beta * (x ** 2)) / 2.0 + (gamma * x)

def _integral_a_to_b(a: float, b: float, alpha: int, beta: int, gamma: int) -> float:
    return _F_primitive(b, alpha, beta, gamma) - _F_primitive(a, alpha, beta, gamma)

# ---------------------------
# 单位元与系数条件
# ---------------------------

def compute_identity_e(k: int, const_c: int, template_id: int) -> int:
    """
    计算右单位元 e：
      - T1：e = -c/(k-1)
      - T2：e = -c/(k-1)
      - T3：e = -c/(2k-1)
   （生成阶段已保证分母整除）
    """
    if template_id == 1:
        m = k - 1
        return -const_c // m
    elif template_id == 2:
        d = (k - 1)
        return -const_c // d
    else:
        d = (2 * k - 1)
        return -const_c // d

def get_coeff_conditions_tuple(k: int, template_id: int):
    """
    返回使右单位元存在的系数三元组 (α,β,γ)：
      - T1/T3：γ = k-1 ⇒ (0,0,k-1)
      - T2：γ = -1 ⇒ (0,0,-1)
    """
    if template_id == 2:
        return (0, 0, -1)
    else:
        return (0, 0, k - 1)

# ---------------------------
# 逆元一般形式
# ---------------------------

def get_inverse_info_struct(k: int, const_c: int, template_id: int):
    """
    返回逆元存在性与一般形式字典（右逆元，满足 a★x = e）：
      - key 'exists':1 表示存在；当分母退化则返回 {'exists':0,'form':'N/A'}
      - key 'A','B' 分别是 a 的系数与常数项，均以最简分数字符串表示
    推导：
      T1：x = -a/(k-1) - c·k/(k-1)^2
      T2：x = -a/(k-1) - c·k/(k-1)^2
      T3：x = -a/(2k-1) - (2c·k)/(2k-1)^2
    """
    if template_id == 1:
        m = k - 1
        if m == 0:
            return {'exists': 0, 'form': 'N/A'}
        A_str = _frac_simplify(-1, m)
        B_str = _frac_simplify(-(const_c * (k)), (m * m))
        return {'exists': 1, 'A': A_str, 'B': B_str}
    elif template_id == 2:
        d = (k - 1)
        if d == 0:
            return {'exists': 0, 'form': 'N/A'}
        A_str = _frac_simplify(-1, d)
        B_str = _frac_simplify(-(const_c * k), (d * d))
        return {'exists': 1, 'A': A_str, 'B': B_str}
    else:
        d = (2 * k - 1)
        if d == 0:
            return {'exists': 0, 'form': 'N/A'}
        A_str = _frac_simplify(-1, d)
        B_str = _frac_simplify(-(2 * const_c * k), (d * d))
        return {'exists': 1, 'A': A_str, 'B': B_str}

# ---------------------------
# 输出格式化（与题面格式严格一致）
# ---------------------------

def format_coeff_tuple(k: int, template_id: int) -> str:
    """
    返回不含空格的三元组字符串，如 (0,0,-1)
    """
    a, b, c = get_coeff_conditions_tuple(k, template_id)
    return f'({a},{b},{c})'

def format_inverse_info(k: int, const_c: int, template_id: int) -> str:
    """
    返回不带英文引号的字典字符串：
      存在：{exists:1,A:p/q,B:r/s}
      不存在：{exists:0}
    """
    info = get_inverse_info_struct(k, const_c, template_id)
    if info.get('exists', 0) != 1:
        return '{exists:0}'
    A = info['A']
    B = info['B']
    return f'{{exists:1,A:{A},B:{B}}}'

# ---------------------------
# 唯一性与有效性校验（强化版）
# ---------------------------

def _compute_star(a: float, b: float, k: int, c: int, tpl: int, alpha: int, beta: int, gamma: int) -> float:
    """
    计算 a★b，三模板统一实现。
    """
    integ = _integral_a_to_b(a, b, alpha, beta, gamma)
    if tpl == 1:
        return integ + k * a + c
    elif tpl == 2:
        return integ + k * b + c
    else:
        return integ + k * (a + b) + c

def check_unique(k: int, const_c: int, template_id: int) -> bool:
    """
    唯一性验证与有效性检查（多点检验版）：
      - 分母非零
      - c 满足对应整除关系，保证 e 为整数
      - 对若干采样 a 值校验 a★e == a（使用 (α,β,γ)）
      - 校验 e±Δ（Δ∈{1,2}）不满足，从而排除另一个整数解
      - 校验逆元存在时，a★(A·a+B) == e 对若干 a 成立
    """
    # 分母与整除性校验
    if template_id == 1:
        d = k - 1
    elif template_id == 2:
        d = k - 1
    else:
        d = 2 * k - 1
    if d == 0:
        return False
    if const_c % d != 0:
        return False

    # 计算 e 与系数三元组
    e = compute_identity_e(k, const_c, template_id)
    alpha, beta, gamma = get_coeff_conditions_tuple(k, template_id)

    # 多点检验 a★e == a
    samples = _sample_as()
    for a in samples:
        val = _compute_star(a, e, k, const_c, template_id, alpha, beta, gamma)
        if abs(val - a) > 1e-9:
            return False

    # 排除 e±Δ 的可行性（唯一性检验）
    for delta in [1, 2]:
        for cand in [e + delta, e - delta]:
            ok_all = True
            for a in samples:
                val = _compute_star(a, cand, k, const_c, template_id, alpha, beta, gamma)
                if abs(val - a) <= 1e-9:
                    continue
                else:
                    ok_all = False
                    break
            if ok_all:
                return False

    # 逆元一致性校验（若存在）
    inv_info = get_inverse_info_struct(k, const_c, template_id)
    if inv_info.get('exists', 0) == 1:
        def parse_frac(s: str):
            if s == 'NaN':
                return None
            p, q = s.split('/')
            return (int(p), int(q))

        A = parse_frac(inv_info['A'])
        B = parse_frac(inv_info['B'])
        if A is None or B is None:
            return False

        Ap, Aq = A
        Bp, Bq = B

        for a in samples:
            x_val = (Ap * a) / float(Aq) + (Bp / float(Bq))
            val = _compute_star(a, x_val, k, const_c, template_id, alpha, beta, gamma)
            if abs(val - e) > 1e-9:
                return False

    return True