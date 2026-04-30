# operation_17_0.py
import random
import math
from typing import List, Tuple, Dict

# -----------------------------
# 基础多项式与选择函数
# -----------------------------
def rand_poly_coeffs(deg: int, bound_abs: int) -> List[int]:
    """
    随机生成次数为 deg 的整系数多项式系数列表 [a0, a1, ..., adeg]，最高次系数非零，
    其余系数在 [-bound_abs, bound_abs] 内，可为 0。
    """
    if deg < 1:
        deg = 1
    if bound_abs < 1:
        bound_abs = 1
    coeffs = [random.randint(-bound_abs, bound_abs) for _ in range(deg)]
    lead = 0
    while lead == 0:
        lead = random.randint(-bound_abs, bound_abs)
    coeffs.append(lead)
    return coeffs  # a0 + a1 x + ... + adeg x^deg

def poly_derivative_coeffs(coeffs: List[int], m: int) -> List[float]:
    """
    计算多项式的 m 阶导的系数（仍按升幂顺序）。
    coeffs[i] 对应 x^i 的系数。
    """
    if m <= 0:
        return [float(c) for c in coeffs]
    cur = [float(c) for c in coeffs]
    for _ in range(m):
        if len(cur) <= 1:
            return [0.0]
        nxt = [(i + 1) * cur[i + 1] for i in range(len(cur) - 1)]
        cur = nxt
    return cur

def poly_value(coeffs: List[float], x: float) -> float:
    """
    计算多项式在 x 的值。coeffs[i] 为 x^i 的系数。
    """
    total = 0.0
    p = 1.0
    for i, c in enumerate(coeffs):
        if i > 0:
            p *= x
        total += c * p
    return total

def describe_poly(coeffs: List[int]) -> str:
    """
    生成 f(x)=... 的可读表达，不使用花括号。
    """
    terms = []
    deg = len(coeffs) - 1
    for i in range(deg, -1, -1):
        c = coeffs[i]
        if c == 0:
            continue
        power = i
        sign = '+' if c > 0 else '-'
        abs_c = abs(c)
        if power == 0:
            term_core = f'{abs_c}'
        elif power == 1:
            term_core = 'x' if abs_c == 1 else f'{abs_c}x'
        else:
            term_core = f'x^{power}' if abs_c == 1 else f'{abs_c}x^{power}'
        if not terms:
            if c < 0:
                terms.append(f'-{term_core}')
            else:
                terms.append(f'{term_core}')
        else:
            terms.append(f' {sign} {term_core}')
    expr = '0' if not terms else ''.join(terms)
    return f'f(x)={expr}'

# -----------------------------
# g 的选择与描述
# -----------------------------
def choose_g_type() -> str:
    return random.choice(['exp', 'sin', 'cos'])

def choose_k(k_abs_max: int) -> int:
    if k_abs_max < 1:
        k_abs_max = 1
    pool = list(range(1, k_abs_max + 1)) + list(range(-k_abs_max, 0))
    return random.choice(pool)

def describe_g(g_type: str, k: int) -> str:
    """
    生成 g(x)=... 的文本，无花括号。
    exp 使用 e^(k x)；sin, cos 使用 sin(kx), cos(kx)。
    """
    if g_type == 'exp':
        if k == 1:
            return 'g(x)=e^(x)'
        elif k == -1:
            return 'g(x)=e^(-x)'
        else:
            return f'g(x)=e^({k}x)'
    elif g_type == 'sin':
        if k == 1:
            return 'g(x)=sin(x)'
        elif k == -1:
            return 'g(x)=sin(-x)'
        else:
            return f'g(x)=sin({k}x)'
    elif g_type == 'cos':
        if k == 1:
            return 'g(x)=cos(x)'
        elif k == -1:
            return 'g(x)=cos(-x)'
        else:
            return f'g(x)=cos({k}x)'
    else:
        return 'g(x)=e^(x)'

def choose_op_symbol() -> str:
    return random.choice(['▽', '⊙', '◇', '★'])

def choose_term_count() -> int:
    return random.randint(2, 4)

def choose_term_roles(term_count: int) -> List[str]:
    """
    返回长度为 term_count 的角色列表，每项为 'f' 或 'g'。
    保证至少包含一个 'f' 和一个 'g'。
    """
    if term_count < 2:
        term_count = 2
    roles = ['f', 'g']
    for _ in range(term_count - 2):
        roles.append(random.choice(['f', 'g']))
    random.shuffle(roles)
    return roles

def choose_orders(roles: List[str], deg_f: int, n_max: int) -> List[int]:
    """
    对每个 term 选择导数阶：
    - 角色 'f'：0..deg_f
    - 角色 'g'：0..n_max
    """
    if deg_f < 0:
        deg_f = 0
    if n_max < 0:
        n_max = 0
    orders = []
    for r in roles:
        if r == 'f':
            orders.append(random.randint(0, deg_f))
        else:
            orders.append(random.randint(0, n_max))
    return orders

def choose_coeff_list(c_abs_max: int, term_count: int) -> List[int]:
    """
    为每项选择非零整数系数，绝对值不超过 c_abs_max。
    """
    if c_abs_max < 1:
        c_abs_max = 1
    coeffs = []
    for _ in range(term_count):
        v = 0
        while v == 0:
            v = random.choice(list(range(1, c_abs_max + 1)) + list(range(-c_abs_max, 0)))
        coeffs.append(v)
    return coeffs

def _ordinal(n: int) -> str:
    if 10 <= (n % 100) <= 20:
        suf = 'th'
    else:
        suf = {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f'{n}{suf}'

def build_rule_text_general(op_symbol: str, roles: List[str], orders: List[int], coeffs: List[int]) -> str:
    """
    生成通用操作规则文本，不含花括号，按标准加减号排版，避免出现 '+ -c'。
    """
    left = f'(f{op_symbol}g)(x)'
    parts = []
    for r, o, c in zip(roles, orders, coeffs):
        tgt = 'f' if r == 'f' else 'g'
        abs_c = abs(c)
        core = f'{abs_c}*D^{o}{tgt}(x)'
        parts.append((1 if c >= 0 else -1, core))
    if not parts:
        rule = f'{left}=0'
    else:
        # 首项不带显式 '+'
        first_sign, first_core = parts[0]
        expr = f'{first_core}' if first_sign >= 0 else f'-{first_core}'
        for sgn, core in parts[1:]:
            if sgn >= 0:
                expr += f'+{core}'
            else:
                expr += f'-{core}'
        rule = f'{left}=' + expr

    m_list = sorted(set([o for r, o in zip(roles, orders) if r == 'f']))
    n_list = sorted(set([o for r, o in zip(roles, orders) if r == 'g']))
    if m_list and n_list:
        m_note = ', '.join([_ordinal(m) for m in m_list])
        n_note = ', '.join([_ordinal(n) for n in n_list])
        note = f' where D^{m_list[0]}f(x), D^{n_list[0]}g(x) denote derivatives; for this problem, f uses {m_note} derivatives and g uses {n_note} derivatives'
    elif m_list:
        m_note = ', '.join([_ordinal(m) for m in m_list])
        note = f' where D^{m_list[0]}f(x) denotes the derivative of f; for this problem, f uses {m_note} derivatives'
    else:
        n_note = ', '.join([_ordinal(n) for n in n_list])
        note = f' where D^{n_list[0]}g(x) denotes the derivative of g; for this problem, g uses {n_note} derivatives'
    return f'The operation {op_symbol} is defined by {rule}{note}.'

# -----------------------------
# 高阶规则：Wronskian 校正与奇偶翻转
# -----------------------------
def choose_c_w() -> int:
    """
    选择 Wronskian 修正系数，非零小整数。
    """
    pool = list(range(1, 4)) + list(range(-3, 0))
    return random.choice(pool)

def choose_flip_rule() -> str:
    """
    随机选择奇偶翻转规则类型：
    - 'even_sum_flip': 若 S=sum(coeffs_f) 为偶数，则翻转 L 部分符号；否则不翻转。
    - 'none': 不进行奇偶翻转。
    """
    return random.choice(['even_sum_flip', 'none'])

def build_rule_text_advanced(
    op_symbol: str,
    roles: List[str],
    orders: List[int],
    coeffs: List[int],
    c_w: int,
    flip_rule: str
) -> str:
    """
    基于通用文字，加入 Wronskian 修正与奇偶翻转说明。无花括号。
    """
    base = build_rule_text_general(op_symbol, roles, orders, coeffs)
    wr_txt = f' we denote the sum on the right as L(x). The final value is L(x) plus a correction term {c_w}*W(f,g)(x), where W(f,g)(x)=f(x)*D^1 g(x)-D^1 f(x)*g(x)'
    if flip_rule == 'even_sum_flip':
        flip_txt = ' and apply the parity flip rule to L only as follows: let S be the sum of all coefficients of f(x); if S is even, negate only the g part inside L; otherwise keep L unchanged. The correction term is not affected by this flip'
    else:
        flip_txt = ' and no parity flip is applied to L'
    return f'{base}{wr_txt}{flip_txt}.'

# -----------------------------
# 表达式构造与数值计算（通用多项随机项）
# -----------------------------
def _format_int_or_float(v: float) -> str:
    if abs(v - round(v)) < 1e-12:
        return str(int(round(v)))
    return str(v)

def _combine_numeric_and_term(A: float, term: str) -> str:
    """
    将数值 A 与符号项 term 合并为 A+term 或 A-term 或仅 term 或仅 A。
    term 为已规范化的串；若以 '-' 开头，自动连接为 A-term。
    """
    A0 = abs(A) < 1e-12
    if A0 and (term is None or term == ''):
        return '0'
    if A0:
        return term
    if term is None or term == '':
        return _format_int_or_float(A)
    A_str = _format_int_or_float(A)
    if term[0] == '-':
        return f'{A_str}{term}'
    else:
        return f'{A_str}+{term}'

def _trig_after_n_derivatives(base: str, n: int) -> Tuple[str, int]:
    """
    给出 sin 或 cos 在 n 阶导后得到的函数类型与符号因子。
    返回 (func, sgn)，其中 func in {'sin','cos'}，sgn 为 +1 或 -1。
    """
    r = n % 4
    if base == 'sin':
        if r == 0:
            return ('sin', 1)
        elif r == 1:
            return ('cos', 1)
        elif r == 2:
            return ('sin', -1)
        else:
            return ('cos', -1)
    else:  # base == 'cos'
        if r == 0:
            return ('cos', 1)
        elif r == 1:
            return ('sin', -1)
        elif r == 2:
            return ('cos', -1)
        else:
            return ('sin', 1)

def _add_item(agg: Dict[Tuple[str, int], float], key: Tuple[str, int], coeff: float, A_acc: List[float]):
    """
    将项加入聚合，处理特殊点（arg==0）的数值并累加到 A_acc[0]。
    需要传入跨调用共享的 A_acc 列表作为可变容器。
    """
    func, arg = key
    c_eff = coeff
    if func == 'exp':
        if arg == 0:
            A_acc[0] += c_eff  # e^(0)=1
        else:
            agg[key] = agg.get(key, 0.0) + c_eff
    elif func == 'sin':
        if arg == 0:
            return  # sin(0)=0
        else:
            agg[key] = agg.get(key, 0.0) + c_eff
    else:  # cos
        if arg == 0:
            A_acc[0] += c_eff  # cos(0)=1
        else:
            agg[key] = agg.get(key, 0.0) + c_eff

def compute_general_op_value(
    coeffs_f: List[int],
    g_type: str,
    k: int,
    roles: List[str],
    orders: List[int],
    coeffs: List[int],
    x0: int
) -> float:
    """
    返回近似数值，便于外部检验或备用。
    """
    A = 0.0
    # f 数值部分
    for r, o, c in zip(roles, orders, coeffs):
        if r == 'f':
            dcoeffs = poly_derivative_coeffs(coeffs_f, o)
            f_val = poly_value(dcoeffs, x0)
            A += c * f_val
    # g 数值部分
    for r, o, c in zip(roles, orders, coeffs):
        if r != 'g':
            continue
        if g_type == 'exp':
            val = (k ** o) * math.exp(k * x0)
        elif g_type == 'sin':
            func, sgn = _trig_after_n_derivatives('sin', o)
            base = k * x0
            if func == 'sin':
                val = sgn * (k ** o) * math.sin(base)
            else:
                val = sgn * (k ** o) * math.cos(base)
        elif g_type == 'cos':
            func, sgn = _trig_after_n_derivatives('cos', o)
            base = k * x0
            if func == 'sin':
                val = sgn * (k ** o) * math.sin(base)
            else:
                val = sgn * (k ** o) * math.cos(base)
        else:
            val = (k ** o) * math.exp(k * x0)
        A += c * val
    return A

# -----------------------------
# 高阶版：加入 Wronskian 与奇偶翻转，仅翻转 L 部分 g 项
# -----------------------------
def compute_advanced_op_str(
    coeffs_f: List[int],
    g_type: str,
    k: int,
    roles: List[str],
    orders: List[int],
    coeffs: List[int],
    c_w: int,
    flip_rule: str,
    x0: int
) -> str:
    """
    计算 (f⊙g)(x0) 的规范符号字符串：
    - 常数项置前；
    - 然后依次为 e^(t)、sin(t)、cos(t) 分组，分组内按 t 升序；
    - 对三角函数，若 t<0 则用奇偶性化简到 t>=0；指数项保留原 t（可为负）；
    - 合并同类项；系数 1 省略、系数 -1 用前缀负号；
    - 若总和为 0 则输出 '0'。
    """
    # 共享常数累加容器
    A_acc = [0.0]
    # L 部分：f 数值项
    for r, o, c in zip(roles, orders, coeffs):
        if r == 'f':
            dcoeffs = poly_derivative_coeffs(coeffs_f, o)
            f_val = poly_value(dcoeffs, x0)
            A_acc[0] += c * f_val

    # L 部分：g 符号项
    agg: Dict[Tuple[str, int], float] = {}
    for r, o, c in zip(roles, orders, coeffs):
        if r != 'g':
            continue
        if g_type == 'exp':
            factor = (k ** o)
            arg = k * x0
            coeff_eff = c * factor
            key = ('exp', arg)
            _add_item(agg, key, coeff_eff, A_acc)
        elif g_type == 'sin':
            func, sgn = _trig_after_n_derivatives('sin', o)
            factor = (k ** o)
            arg = k * x0
            coeff_eff = c * sgn * factor
            if func == 'sin' and arg < 0:
                coeff_eff = -coeff_eff
                arg = -arg
            elif func == 'cos' and arg < 0:
                arg = -arg
            key = (func, arg)
            _add_item(agg, key, coeff_eff, A_acc)
        elif g_type == 'cos':
            func, sgn = _trig_after_n_derivatives('cos', o)
            factor = (k ** o)
            arg = k * x0
            coeff_eff = c * sgn * factor
            if func == 'sin' and arg < 0:
                coeff_eff = -coeff_eff
                arg = -arg
            elif func == 'cos' and arg < 0:
                arg = -arg
            key = (func, arg)
            _add_item(agg, key, coeff_eff, A_acc)
        else:
            factor = (k ** o)
            arg = k * x0
            coeff_eff = c * factor
            key = ('exp', arg)
            _add_item(agg, key, coeff_eff, A_acc)

    # 奇偶翻转仅作用于 L 的 g 项
    S = sum(coeffs_f)
    sigma = -1 if (flip_rule == 'even_sum_flip' and S % 2 == 0) else 1
    if sigma == -1:
        for key in list(agg.keys()):
            agg[key] = -agg[key]

    # W 部分：c_w * (f*g' - f'*g)
    f0 = poly_value([float(c) for c in coeffs_f], x0)
    f1 = poly_value(poly_derivative_coeffs(coeffs_f, 1), x0)
    if g_type == 'exp':
        arg = k * x0
        key = ('exp', arg)
        _add_item(agg, key, c_w * (f0 * k - f1), A_acc)
    elif g_type == 'sin':
        arg = k * x0
        cos_coeff = c_w * f0 * k
        sin_coeff = -c_w * f1
        _add_item(agg, ('cos', abs(arg)), cos_coeff, A_acc)
        if arg < 0:
            sin_coeff = -sin_coeff
        _add_item(agg, ('sin', abs(arg)), sin_coeff, A_acc)
    elif g_type == 'cos':
        arg = k * x0
        sin_coeff = -c_w * f0 * k
        cos_coeff = -c_w * f1
        if arg < 0:
            sin_coeff = -sin_coeff
        _add_item(agg, ('sin', abs(arg)), sin_coeff, A_acc)
        _add_item(agg, ('cos', abs(arg)), cos_coeff, A_acc)
    else:
        arg = k * x0
        key = ('exp', arg)
        _add_item(agg, key, c_w * (f0 * k - f1), A_acc)

    # 组装符号项：按 e, sin, cos 排序，再按 arg 升序
    items = list(agg.items())

    def sort_key(item):
        (func, arg), coeff = item
        rank = {'exp': 0, 'sin': 1, 'cos': 2}.get(func, 3)
        return (rank, func, arg)

    items.sort(key=sort_key)

    parts = []
    for (func, arg), coeff in items:
        if abs(coeff) < 1e-12:
            continue
        base = 'e^({})'.format(arg) if func == 'exp' else f'{func}({arg})'
        c_int = int(round(coeff))
        if abs(coeff - c_int) < 1e-12:
            coeff = c_int
        if coeff == 1:
            parts.append(base)
        elif coeff == -1:
            parts.append(f'-{base}')
        else:
            parts.append(f'{coeff}*{base}')
    term = ''
    if parts:
        s = parts[0]
        for p in parts[1:]:
            if p.startswith('-'):
                s += p
            else:
                s += f'+{p}'
        term = s
    A = A_acc[0]
    return _combine_numeric_and_term(A, term)

def compute_advanced_op_value(
    coeffs_f: List[int],
    g_type: str,
    k: int,
    roles: List[str],
    orders: List[int],
    coeffs: List[int],
    c_w: int,
    flip_rule: str,
    x0: int
) -> float:
    """
    数值近似计算高级操作的值，用于唯一性验证等。
    """
    # L 数值部分（f）
    A = 0.0
    for r, o, c in zip(roles, orders, coeffs):
        if r == 'f':
            dcoeffs = poly_derivative_coeffs(coeffs_f, o)
            f_val = poly_value(dcoeffs, x0)
            A += c * f_val
    # L 符号部分（g），数值计算
    S = sum(coeffs_f)
    sigma = -1 if (flip_rule == 'even_sum_flip' and S % 2 == 0) else 1
    for r, o, c in zip(roles, orders, coeffs):
        if r != 'g':
            continue
        c_eff = c * (k ** o)
        if g_type == 'exp':
            A += sigma * c_eff * math.exp(k * x0)
        elif g_type == 'sin':
            func, sgn = _trig_after_n_derivatives('sin', o)
            base = k * x0
            if func == 'sin':
                A += sigma * sgn * c_eff * math.sin(base)
            else:
                A += sigma * sgn * c_eff * math.cos(base)
        elif g_type == 'cos':
            func, sgn = _trig_after_n_derivatives('cos', o)
            base = k * x0
            if func == 'sin':
                A += sigma * sgn * c_eff * math.sin(base)
            else:
                A += sigma * sgn * c_eff * math.cos(base)
        else:
            A += sigma * c_eff * math.exp(k * x0)
    # W 部分：c_w * (f*g' - f'*g)
    f0 = poly_value([float(c) for c in coeffs_f], x0)
    f1 = poly_value(poly_derivative_coeffs(coeffs_f, 1), x0)
    if g_type == 'exp':
        A += c_w * (f0 * k - f1) * math.exp(k * x0)
    elif g_type == 'sin':
        A += c_w * (f0 * k * math.cos(k * x0) - f1 * math.sin(k * x0))
    elif g_type == 'cos':
        A += c_w * (-f0 * k * math.sin(k * x0) - f1 * math.cos(k * x0))
    else:
        A += c_w * (f0 * k - f1) * math.exp(k * x0)
    return A

# -----------------------------
# 唯一性验证模块（快速一致性检查）
# -----------------------------
def verify_unique_op(
    coeffs_f: List[int],
    g_type: str,
    k: int,
    roles: List[str],
    orders: List[int],
    coeffs: List[int],
    c_w: int,
    flip_rule: str,
    x0: int
) -> bool:
    """
    快速一致性与非退化检查：
    - 表达式生成幂等性：多次生成应一致；
    - 生成的规范字符串与数值近似在零值判别上一致（字符串为 '0' 则数值近似也接近 0）。
    """
    s1 = compute_advanced_op_str(coeffs_f, g_type, k, roles, orders, coeffs, c_w, flip_rule, x0)
    s2 = compute_advanced_op_str(coeffs_f, g_type, k, roles, orders, coeffs, c_w, flip_rule, x0)
    if s1 != s2:
        return False
    v = compute_advanced_op_value(coeffs_f, g_type, k, roles, orders, coeffs, c_w, flip_rule, x0)
    is_zero_str = (s1.strip() == '0')
    is_zero_val = (abs(v) < 1e-9)
    return is_zero_str == is_zero_val

# -----------------------------
# 答案包装：返回 [[...]] 格式文本
# -----------------------------
def compute_answer_text(
    coeffs_f: List[int],
    g_type: str,
    k: int,
    roles: List[str],
    orders: List[int],
    coeffs: List[int],
    c_w: int,
    flip_rule: str,
    x0: int
) -> str:
    """
    计算最终表达式并包装为 [[...]]，与题面格式要求严格对齐。
    """
    core = compute_advanced_op_str(coeffs_f, g_type, k, roles, orders, coeffs, c_w, flip_rule, x0)
    return f'[[{core}]]'