# operation_22_2.py

import random
import re
from typing import Tuple, Any, Dict
from sympy import symbols, sympify, diff, latex, Integer, Rational, simplify
from sympy import expand, nsimplify
from sympy.core.expr import Expr

# 符号
x, y = symbols('x y', real=True)

# ---------------- 基础随机与表达式生成 ----------------
def _rand_coef(coef_abs_max: int) -> int:
    """返回非零整数系数，范围 [-coef_abs_max, coef_abs_max]。"""
    assert coef_abs_max >= 1
    while True:
        c = random.randint(-coef_abs_max, coef_abs_max)
        if c != 0:
            return c

def _rand_nonneg_int(max_v: int) -> int:
    """返回 [0, max_v] 的非负整数。"""
    return random.randint(0, max_v)

def _gen_poly(num_terms: int, dx_max: int, dy_max: int, coef_abs_max: int) -> Expr:
    """生成给定项数与次数上界的二元多项式。"""
    terms = []
    for _ in range(num_terms):
        ax = _rand_nonneg_int(dx_max)
        ay = _rand_nonneg_int(dy_max)
        c = _rand_coef(coef_abs_max)
        term = c * (x ** ax) * (y ** ay)
        terms.append(term)
    poly = sum(terms)
    return expand(poly)

def _gen_rational_in_y(numer: Expr, y_pow_min: int, y_pow_max: int, coef_abs_max: int) -> Expr:
    """构造 numer/(d*y^q)，分母仅依赖 y。避免空区间。"""
    lo = max(1, y_pow_min)
    hi = max(1, y_pow_max)
    if lo > hi:
        lo, hi = hi, lo
    q = random.randint(lo, hi)
    d = abs(_rand_coef(coef_abs_max))
    return numer / (Integer(d) * (y ** q))

def generate_expr_pair(
    deg_x_f: int, deg_y_f: int,
    deg_x_g: int, deg_y_g: int,
    terms_f: int, terms_g: int,
    coef_abs_max: int,
    has_rational_f: bool, has_rational_g: bool,
    y_pow_q_min: int, y_pow_q_max: int
) -> Tuple[str, str]:
    """
    生成 (f_expr_str, g_expr_str)。每个为可被 sympy 解析的 ASCII 表达式字符串。
    f、g 为多项式与可选仅含 y 的分母的有理项之和。
    """
    f_poly = _gen_poly(terms_f, deg_x_f, deg_y_f, coef_abs_max)
    g_poly = _gen_poly(terms_g, deg_x_g, deg_y_g, coef_abs_max)

    f_rational = Integer(0)
    g_rational = Integer(0)
    if has_rational_f:
        ax_f = random.randint(0, max(1, deg_x_f))
        ay_f = random.randint(0, max(1, deg_y_f))
        cf = _rand_coef(coef_abs_max)
        f_num = cf * (x ** ax_f) * (y ** ay_f)
        f_rational = _gen_rational_in_y(f_num, y_pow_q_min, y_pow_q_max, coef_abs_max)

    if has_rational_g:
        ax_g = random.randint(0, max(1, deg_x_g))
        ay_g = random.randint(0, max(1, deg_y_g))
        cg = _rand_coef(coef_abs_max)
        g_num = cg * (x ** ax_g) * (y ** ay_g)
        g_rational = _gen_rational_in_y(g_num, y_pow_q_min, y_pow_q_max, coef_abs_max)

    f_expr = simplify(f_poly + f_rational)
    g_expr = simplify(g_poly + g_rational)
    return (str(f_expr).replace(' ', ''), str(g_expr).replace(' ', ''))

def expr_to_ascii(expr_str: Any) -> str:
    """规范化表达式字符串为无空格 ASCII 形式，便于在题面中展示。"""
    e = sympify(str(expr_str), locals={'x': x, 'y': y})
    return str(e).replace(' ', '')

def random_nonzero(low: int, high: int) -> int:
    """返回区间内非零整数，若区间为空则回退为 1。"""
    if low > high:
        low, high = high, low
    candidates = [v for v in range(low, high + 1) if v != 0]
    if not candidates:
        return 1
    return random.choice(candidates)

# ---------------- 运算符生成与描述（S、T、W 线性组合） ----------------
def generate_operator(coef_w_max: int) -> Dict[str, Any]:
    """
    随机生成算子配置：
    f■g = α·S + β·T + γ·W
    其中 S = fx + gy, T = fy + gx, W = fx*gy - fy*gx。
    约束：α、β 为非零整数，γ 可为零或非零。
    """
    alpha = _rand_coef(coef_w_max)
    beta = _rand_coef(coef_w_max)
    # γ 可为 0 或非零，提升多样性
    gamma = random.choice([0, _rand_coef(coef_w_max)])
    return {'alpha': alpha, 'beta': beta, 'gamma': gamma}

def _fmt_coeff(c: int) -> str:
    """系数转中文描述，保留符号与数值。"""
    return f'{c} 倍'

def render_operator_desc(op: Dict[str, Any]) -> str:
    """
    将算子配置渲染为中文描述：α 倍的 S 加 β 倍的 T（若 γ>0 再加 γ 倍的 W；若 γ<0 则减 |γ| 倍的 W）。
    生成自然语言友好的表达，避免“加 -k 倍”的不自然表述。
    """
    alpha = int(op.get('alpha', 0))
    beta = int(op.get('beta', 0))
    gamma = int(op.get('gamma', 0))
    base = f'{_fmt_coeff(alpha)}的 S 加 {_fmt_coeff(beta)}的 T'
    if gamma > 0:
        return f'{base} 加 {_fmt_coeff(gamma)}的 W'
    elif gamma < 0:
        return f'{base} 减 {_fmt_coeff(abs(gamma))}的 W'
    else:
        return base

# ---------------- 运算表达式与求值（按 S、T、W 构造） ----------------
def _build_operator_expr(f: Expr, g: Expr, op: Dict[str, Any]) -> Expr:
    """根据 op 配置构造符号表达式：α·S + β·T + γ·W。"""
    fx = diff(f, x)
    fy = diff(f, y)
    gx = diff(g, x)
    gy = diff(g, y)

    S = fx + gy
    T = fy + gx
    W = fx * gy - fy * gx

    alpha = Integer(op.get('alpha', 0))
    beta = Integer(op.get('beta', 0))
    gamma = Integer(op.get('gamma', 0))
    expr = alpha * S + beta * T + gamma * W
    return simplify(expr)

def compute_operator_expr(f_expr: Any, g_expr: Any, op: Dict[str, Any]) -> str:
    """计算 f■g 的 LaTeX（无空格），不含外层 [[ ]]。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    result = _build_operator_expr(f, g, op)
    return latex(result).replace(' ', '')

def compute_operator_expr_ascii(f_expr: Any, g_expr: Any, op: Dict[str, Any]) -> str:
    """计算 f■g 的 ASCII 表达式（无空格），不含外层 [[ ]]。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    result = _build_operator_expr(f, g, op)
    return str(result).replace(' ', '')

def _to_num_str(val: Any) -> str:
    """将 sympy 值转为整数或最简分数字符串。"""
    v = nsimplify(val)
    if isinstance(v, Integer):
        return str(int(v))
    if isinstance(v, Rational):
        num = int(v.p)
        den = int(v.q)
        if den < 0:
            num = -num
            den = -den
        return f'{num}/{den}'
    v2 = nsimplify(v, rational=True)
    if isinstance(v2, Integer):
        return str(int(v2))
    if isinstance(v2, Rational):
        num = int(v2.p)
        den = int(v2.q)
        if den < 0:
            num = -num
            den = -den
        return f'{num}/{den}'
    raise ValueError('Non-rational result')

def evaluate_operator_at(f_expr: Any, g_expr: Any, op: Dict[str, Any], x0: int, y0: int) -> str:
    """在 (x0, y0) 处对 f■g 取值，返回最简整数或分数字符串。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    result = _build_operator_expr(f, g, op)
    val = result.subs({x: Integer(x0), y: Integer(y0)})
    return _to_num_str(val)

# 计算 S = fx + gy 在点处的数值
def evaluate_fx_plus_gy_at(f_expr: Any, g_expr: Any, x0: int, y0: int) -> str:
    """计算 S = fx + gy 在 (x0, y0) 处的值，返回最简整数或分数字符串。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    fx = diff(f, x)
    gy = diff(g, y)
    val = nsimplify(fx.subs({x: Integer(x0), y: Integer(y0)}) + gy.subs({x: Integer(x0), y: Integer(y0)}), rational=True)
    return _to_num_str(val)

# 计算 T = fy + gx 在点处的数值
def evaluate_fy_plus_gx_at(f_expr: Any, g_expr: Any, x0: int, y0: int) -> str:
    """计算 T = fy + gx 在 (x0, y0) 处的值，返回最简整数或分数字符串。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    fy = diff(f, y)
    gx = diff(g, x)
    val = nsimplify(fy.subs({x: Integer(x0), y: Integer(y0)}) + gx.subs({x: Integer(x0), y: Integer(y0)}), rational=True)
    return _to_num_str(val)

# ---------------- 新增校验工具 ----------------
def operator_has_f_and_g_first(op: Dict[str, Any]) -> bool:
    """检查算子是否至少包含 S 或 T 的非零系数（即一阶项同时涉及 f 与 g 的偏导组合）。"""
    try:
        alpha = int(op.get('alpha', 0))
        beta = int(op.get('beta', 0))
        return (alpha != 0) or (beta != 0)
    except Exception:
        return False

def expr_depends_on_xy(f_expr: Any, g_expr: Any, op: Dict[str, Any]) -> bool:
    """检查算子结果是否依赖 x 或 y（避免常数或对变量不敏感的表达式）。"""
    try:
        f = sympify(str(f_expr), locals={'x': x, 'y': y})
        g = sympify(str(g_expr), locals={'x': x, 'y': y})
        total = _build_operator_expr(f, g, op)
        syms = total.free_symbols
        return (x in syms) or (y in syms)
    except Exception:
        return False

# ---------------- 隐式辅助量与唯一性校验 ----------------
def compute_hidden_invariant(f_expr: Any, g_expr: Any, x0: int, y0: int) -> str:
    """计算隐式不变量 W = fx*gy - fy*gx 在 (x0, y0) 处的值，返回整数或最简分数字符串。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    fx = diff(f, x)
    fy = diff(f, y)
    gx = diff(g, x)
    gy = diff(g, y)
    W = fx * gy - fy * gx
    Wv = W.subs({x: Integer(x0), y: Integer(y0)})
    return _to_num_str(Wv)

def check_ratio_defined(f_expr: Any, g_expr: Any, x0: int, y0: int) -> bool:
    """检查 R = (fx + gy) / (fy + gx) 在 (x0, y0) 处的分母非零且结果为有理数。"""
    try:
        f = sympify(str(f_expr), locals={'x': x, 'y': y})
        g = sympify(str(g_expr), locals={'x': x, 'y': y})
        fx = diff(f, x)
        fy = diff(f, y)
        gx = diff(g, x)
        gy = diff(g, y)
        num = fx + gy
        den = fy + gx
        num_v = nsimplify(num.subs({x: Integer(x0), y: Integer(y0)}))
        den_v = nsimplify(den.subs({x: Integer(x0), y: Integer(y0)}))
        bad = ['zoo', 'nan', 'oo', '-oo']
        if any(b in str(den_v) for b in bad):
            return False
        den_is_zero = False
        try:
            den_is_zero = bool(nsimplify(den_v) == 0)
        except Exception:
            pass
        if den_is_zero:
            return False
        v = nsimplify(num_v / den_v, rational=True)
        return isinstance(v, (Integer, Rational))
    except Exception:
        return False

def compute_mixed_ratio(f_expr: Any, g_expr: Any, x0: int, y0: int) -> str:
    """计算 R = (fx + gy) / (fy + gx) 在 (x0, y0) 处的值，返回整数或最简分数字符串。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    fx = diff(f, x)
    fy = diff(f, y)
    gx = diff(g, x)
    gy = diff(g, y)
    num = fx + gy
    den = fy + gx
    num_v = num.subs({x: Integer(x0), y: Integer(y0)})
    den_v = den.subs({x: Integer(x0), y: Integer(y0)})
    val = nsimplify(num_v / den_v, rational=True)
    return _to_num_str(val)

def check_instance_op(f_expr: Any, g_expr: Any, op: Dict[str, Any], x0: int, y0: int) -> bool:
    """校验在 (x0, y0) 处 f、g 与自定义运算值均可定义且有限。"""
    try:
        f = sympify(str(f_expr), locals={'x': x, 'y': y})
        g = sympify(str(g_expr), locals={'x': x, 'y': y})
        total = _build_operator_expr(f, g, op)

        fv = nsimplify(f.subs({x: Integer(x0), y: Integer(y0)}))
        gv = nsimplify(g.subs({x: Integer(x0), y: Integer(y0)}))
        tv = nsimplify(total.subs({x: Integer(x0), y: Integer(y0)}))

        bad = ['zoo', 'nan', 'oo', '-oo']
        for val in (fv, gv, tv):
            s = str(val)
            if any(b in s for b in bad):
                return False

        if isinstance(tv, (Integer, Rational)):
            return True
        tvr = nsimplify(tv, rational=True)
        return isinstance(tvr, (Integer, Rational))
    except Exception:
        return False

def verify_unique_instance(f_expr: Any, g_expr: Any, op: Dict[str, Any], x0: int, y0: int) -> bool:
    """
    唯一性与非平凡性快速校验（新结构）：
    - 算子表达式不恒为零；
    - 至少一个一阶组合系数（α 或 β）非零；
    - 算子结果依赖 x 或 y（非常数）；
    - 点处算子值为有理且非零；
    - 隐式不变量 W 在点处为有理且非零；
    - 混合比值 R 在点处定义且为有理，且不为 1 或 -1；
    - 基本实例合法。
    """
    try:
        f = sympify(str(f_expr), locals={'x': x, 'y': y})
        g = sympify(str(g_expr), locals={'x': x, 'y': y})
        total = _build_operator_expr(f, g, op)

        # 算子不恒为零
        if bool(total == 0):
            return False

        # 至少一个一阶组合系数非零
        if not operator_has_f_and_g_first(op):
            return False

        # 结果依赖 x 或 y
        if not expr_depends_on_xy(f_expr, g_expr, op):
            return False

        # 点处算子值为有理且非零
        tv = nsimplify(total.subs({x: Integer(x0), y: Integer(y0)}), rational=True)
        if isinstance(tv, (Integer, Rational)):
            if tv == 0:
                return False
        else:
            return False

        # W 为有理且非零
        fx = diff(f, x)
        fy = diff(f, y)
        gx = diff(g, x)
        gy = diff(g, y)
        W = fx * gy - fy * gx
        Wv = nsimplify(W.subs({x: Integer(x0), y: Integer(y0)}), rational=True)
        if isinstance(Wv, (Integer, Rational)):
            if Wv == 0:
                return False
        else:
            return False

        # R 定义且为有理，并且不为 1 或 -1
        if not check_ratio_defined(f_expr, g_expr, x0, y0):
            return False
        num = fx + gy
        den = fy + gx
        num_v = nsimplify(num.subs({x: Integer(x0), y: Integer(y0)}), rational=True)
        den_v = nsimplify(den.subs({x: Integer(x0), y: Integer(y0)}), rational=True)
        Rv = nsimplify(num_v / den_v, rational=True)
        if not isinstance(Rv, (Integer, Rational)):
            return False
        if Rv == 1 or Rv == -1:
            return False

        # 基本实例合法
        if not check_instance_op(f_expr, g_expr, op, x0, y0):
            return False

        return True
    except Exception:
        return False

# ---------------- 答案格式与难度 ----------------
def check_latex_expr(s: Any) -> bool:
    """检查 LaTeX 字符串基本合法性：非空、单行。"""
    try:
        t = str(s)
        if len(t) == 0:
            return False
        if '\n' in t or '\r' in t:
            return False
        return True
    except Exception:
        return False

def check_ascii_expr(s: Any) -> bool:
    """检查是否为可被Sympy解析的单行ASCII表达式（无语法错误）。"""
    try:
        t = str(s)
        if len(t) == 0:
            return False
        if '\n' in t or '\r' in t:
            return False
        _ = sympify(t, locals={'x': x, 'y': y})
        return True
    except Exception:
        return False

def check_numeric_str(s: Any) -> bool:
    """检查是否为整数或 a/b 形式且分母非零。"""
    try:
        t = str(s).strip()
        if re.fullmatch(r'-?\d+', t):
            return True
        if re.fullmatch(r'-?\d+/\d+', t):
            num_str, den_str = t.split('/')
            return den_str != '0'
        return False
    except Exception:
        return False

def _operator_complexity(op: Dict[str, Any]) -> int:
    """根据 α、β、γ 的非零情况计算复杂度分。"""
    cnt = sum(1 for k in ['alpha', 'beta', 'gamma'] if int(op.get(k, 0)) != 0)
    bonus = 0
    if int(op.get('gamma', 0)) != 0:
        bonus += 2
    return cnt + bonus

def compute_overall_difficulty(
    deg_x_f: int, deg_y_f: int,
    deg_x_g: int, deg_y_g: int,
    terms_f: int, terms_g: int,
    has_rational_f: bool, has_rational_g: bool,
    op: Dict[str, Any]
) -> int:
    """难度启发：表达式结构 + 算子复杂度。"""
    base = deg_x_f + deg_y_f + deg_x_g + deg_y_g + terms_f + terms_g
    rational_bonus = (3 if has_rational_f else 0) + (3 if has_rational_g else 0)
    op_c = _operator_complexity(op)
    return base + rational_bonus + op_c

# ---------------- 兼容旧接口（保留，不在本 YAML 中使用） ----------------
def compute_f_op_g(f_expr: Any, g_expr: Any) -> str:
    """旧接口：f■g = ∂f/∂x + ∂g/∂x（不用于本题）。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    result = simplify(diff(f, x) + diff(g, x))
    return latex(result).replace(' ', '')

def evaluate_f_op_g_at(f_expr: Any, g_expr: Any, x0: int, y0: int) -> str:
    """旧接口：在点代入 f■g 的值（不用于本题）。"""
    f = sympify(str(f_expr), locals={'x': x, 'y': y})
    g = sympify(str(g_expr), locals={'x': x, 'y': y})
    result = simplify(diff(f, x) + diff(g, x))
    val = result.subs({x: Integer(x0), y: Integer(y0)})
    val = nsimplify(val)
    if isinstance(val, Integer):
        return str(int(val))
    if isinstance(val, Rational):
        num = int(val.p)
        den = int(val.q)
        if den < 0:
            num = -num
            den = -den
        return f'{num}/{den}'
    val_rat = nsimplify(val, rational=True)
    if isinstance(val_rat, Integer):
        return str(int(val_rat))
    if isinstance(val_rat, Rational):
        num = int(val_rat.p)
        den = int(val_rat.q)
        if den < 0:
            num = -num
            den = -den
        return f'{num}/{den}'
    raise ValueError('Non-rational result at evaluation point')