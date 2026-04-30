# operation_22_5.py
import random

def _fmt_no_space(s: str) -> str:
    """Remove spaces for a compact canonical math expression."""
    return s.replace(' ', '')

def build_example_text():
    """
    返回一个不含空格的标准表达式示例，便于说明答案格式。
    示例仅使用 x y 数字 四则运算 幂运算 与 ln exp sin cos。
    """
    samples = [
        'exp(x)+y*cos(x*y)+(2*x*y)/(1+x**2*y)-sin(x)',
        'ln(1+x*y)+2*x+sin(3*x)-cos(x*y)',
        'exp(x/y)+y**2*sin(x)-cos(x)',
        'ln(1+2*x*y)+x**2+y**2',
        'exp(x)+x*y+cos(x)-sin(x*y)'
    ]
    return random.choice(samples)

def validate_format(ans: str) -> bool:
    """
    校验答案字符串格式：
    1) 字符串类型
    2) 不含空格
    3) 仅由允许的字符组成：数字、x、y、()+-*/、逗号、小数点，以及函数名字符 e,x,p,s,i,n,c,o,l
       允许使用 ** 幂符号 与 ln exp sin cos
    4) 至少包含变量 x 或 y
    """
    if not isinstance(ans, str):
        return False
    if ' ' in ans:
        return False
    allowed_chars = set('0123456789xy+-*/().,expsincoln')
    if any(ch not in allowed_chars for ch in ans):
        return False
    if ('x' not in ans) and ('y' not in ans):
        return False
    return True

def _rand_style(choices):
    """随机选择一个句式，提升题面多样性。"""
    return random.choice(choices)

# -----------------------------
# Canonical f, g expressions
# -----------------------------
def _f_expr(f_form, a, b, c, p, r) -> str:
    if f_form == 1:
        # f = a*y*exp(x/(c*y)) + sin(b*x*y) + r*x**2
        return f"{a}*y*exp(x/({c}*y))+sin({b}*x*y)+{r}*x**2"
    elif f_form == 2:
        # f = a*exp(p*x) + y**2*sin(b*x)
        return f"{a}*exp({p}*x)+y**2*sin({b}*x)"
    elif f_form == 3:
        # f = y*exp(x/(c*y)) + sin(b*(x+y)) + r*x*y
        return f"y*exp(x/({c}*y))+sin({b}*(x+y))+{r}*x*y"
    elif f_form == 4:
        # f = ln(1 + a*x*y) + y*cos(b*x) + p*x
        return f"ln(1+{a}*x*y)+y*cos({b}*x)+{p}*x"
    elif f_form == 5:
        # f = x**2*y**2 + a*exp(x) + sin(b*(x - y))
        return f"x**2*y**2+{a}*exp(x)+sin({b}*(x-y))"
    else:
        raise ValueError("f_form must be 1..5")

def _g_expr(g_form, d, e, q, s, t) -> str:
    if g_form == 1:
        # g = ln(1 + d*x**2*y) + cos(e*x) + q*y
        return f"ln(1+{d}*x**2*y)+cos({e}*x)+{q}*y"
    elif g_form == 2:
        # g = ln(1 + d*x*y) + cos(e*(x+y)) + q*x*y
        return f"ln(1+{d}*x*y)+cos({e}*(x+y))+{q}*x*y"
    elif g_form == 3:
        # g = ln(1 + d*x**2) + y*cos(e*x) + q*x
        return f"ln(1+{d}*x**2)+y*cos({e}*x)+{q}*x"
    elif g_form == 4:
        # g = t*cos(d*x*y) + ln(1 + e*x) + s*y**2
        return f"{t}*cos({d}*x*y)+ln(1+{e}*x)+{s}*y**2"
    elif g_form == 5:
        # g = sin(d*x) + ln(1 + e*x*y) + s*x**2
        return f"sin({d}*x)+ln(1+{e}*x*y)+{s}*x**2"
    else:
        raise ValueError("g_form must be 1..5")

# -----------------------------
# Derivatives
# -----------------------------
def _df_dx(f_form, a, b, c, p, r):
    if f_form == 1:
        return f"({a}/{c})*exp(x/({c}*y))+{b}*y*cos({b}*x*y)+{2*r}*x"
    elif f_form == 2:
        return f"{a}*{p}*exp({p}*x)+{b}*y**2*cos({b}*x)"
    elif f_form == 3:
        return f"(1/{c})*exp(x/({c}*y))+{b}*cos({b}*(x+y))+{r}*y"
    elif f_form == 4:
        return f"({a}*y)/(1+{a}*x*y)-{b}*y*sin({b}*x)+{p}"
    elif f_form == 5:
        return f"2*x*y**2+{a}*exp(x)+{b}*cos({b}*(x-y))"
    else:
        raise ValueError("f_form must be 1..5")

def _df_dy(f_form, a, b, c, p, r):
    if f_form == 1:
        # a*y*exp(x/(c*y)) + sin(b*x*y) + r*x**2
        return f"{a}*exp(x/({c}*y))-({a}*x/({c}*y))*exp(x/({c}*y))+{b}*x*cos({b}*x*y)"
    elif f_form == 2:
        # a*exp(p*x) + y**2*sin(b*x)
        return f"2*y*sin({b}*x)"
    elif f_form == 3:
        # y*exp(x/(c*y)) + sin(b*(x+y)) + r*x*y
        return f"exp(x/({c}*y))-(x/({c}*y))*exp(x/({c}*y))+{b}*cos({b}*(x+y))+{r}*x"
    elif f_form == 4:
        # ln(1 + a*x*y) + y*cos(b*x) + p*x
        return f"({a}*x)/(1+{a}*x*y)+cos({b}*x)"
    elif f_form == 5:
        # x**2*y**2 + a*exp(x) + sin(b*(x - y))
        return f"2*x**2*y-{b}*cos({b}*(x-y))"
    else:
        raise ValueError("f_form must be 1..5")

def _dg_dx(g_form, d, e, q, s, t):
    if g_form == 1:
        return f"(2*{d}*x*y)/(1+{d}*x**2*y)-{e}*sin({e}*x)"
    elif g_form == 2:
        return f"({d}*y)/(1+{d}*x*y)-{e}*sin({e}*(x+y))+{q}*y"
    elif g_form == 3:
        return f"(2*{d}*x)/(1+{d}*x**2)-y*{e}*sin({e}*x)+{q}"
    elif g_form == 4:
        return f"-{t}*{d}*y*sin({d}*x*y)+{e}/(1+{e}*x)"
    elif g_form == 5:
        return f"{d}*cos({d}*x)+({e}*y)/(1+{e}*x*y)+{2*s}*x"
    else:
        raise ValueError("g_form must be 1..5")

def _dg_dy(g_form, d, e, q, s, t):
    if g_form == 1:
        # ln(1 + d*x**2*y) + cos(e*x) + q*y
        return f"({d}*x**2)/(1+{d}*x**2*y)+{q}"
    elif g_form == 2:
        # ln(1 + d*x*y) + cos(e*(x+y)) + q*x*y
        return f"({d}*x)/(1+{d}*x*y)-{e}*sin({e}*(x+y))+{q}*x"
    elif g_form == 3:
        # ln(1 + d*x**2) + y*cos(e*x) + q*x
        return f"cos({e}*x)"
    elif g_form == 4:
        # t*cos(d*x*y) + ln(1 + e*x) + s*y**2
        return f"-{t}*{d}*x*sin({d}*x*y)+{2*s}*y"
    elif g_form == 5:
        # sin(d*x) + ln(1 + e*x*y) + s*x**2
        return f"({e}*x)/(1+{e}*x*y)"
    else:
        raise ValueError("g_form must be 1..5")

# -----------------------------
# Text builders
# -----------------------------
def build_f_text(f_form: int, a: int, b: int, c: int, p: int, r: int) -> str:
    """
    生成 f(x,y) 的中文描述，不含英文引号。多套句式随机切换。
    """
    if f_form == 1:
        styles = [
            f"f x y 等于 {a} 乘 y 乘 exp 括号 x 除以 {c} 乘 y 括号 加上 sin 括号 {b} 乘 x 乘 y 括号 再加 {r} 乘 x 的平方",
            f"将 f 定义为 {a} 乘 y 乘 exp 括号 x 除以 {c} 乘 y 括号 与 sin 括号 {b} 乘 x 乘 y 括号 之和 再加上 {r} 乘 x 的平方"
        ]
    elif f_form == 2:
        styles = [
            f"f x y 等于 {a} 乘 exp 括号 {p} 乘 x 括号 加上 y 的平方 乘以 sin 括号 {b} 乘 x 括号",
            f"令 f 等于 {a} 乘 exp 括号 {p} 乘 x 括号 与 y 的平方 乘 sin 括号 {b} 乘 x 括号 的和"
        ]
    elif f_form == 3:
        styles = [
            f"f x y 等于 y 乘 exp 括号 x 除以 {c} 乘 y 括号 加上 sin 括号 {b} 乘括号 x 加 y 括号 再加 {r} 乘 x 乘 y",
            f"令 f 为 y 乘 exp 括号 x 除以 {c} 乘 y 括号 与 sin 括号 {b} 乘括号 x 加 y 括号 及 {r} 乘 x 乘 y 的和"
        ]
    elif f_form == 4:
        styles = [
            f"f x y 等于 ln 括号 1 加 {a} 乘 x 乘 y 括号 加上 y 乘 cos 括号 {b} 乘 x 括号 再加 {p} 乘 x",
            f"定义 f 为 ln 括号 1 加 {a} 乘 x 乘 y 括号 与 y 乘 cos 括号 {b} 乘 x 括号 以及 {p} 乘 x 之和"
        ]
    elif f_form == 5:
        styles = [
            f"f x y 等于 x 的平方 乘 y 的平方 加上 {a} 乘 exp 括号 x 括号 再加 sin 括号 {b} 乘括号 x 减 y 括号",
            f"令 f 为 x 的平方 乘 y 的平方 与 {a} 乘 exp 括号 x 括号 以及 sin 括号 {b} 乘括号 x 减 y 括号 的和"
        ]
    else:
        return "f 形式错误"
    return _rand_style(styles)

def build_g_text(g_form: int, d: int, e: int, q: int, s: int, t: int) -> str:
    """
    生成 g(x,y) 的中文描述，不含英文引号。多套句式随机切换。
    """
    if g_form == 1:
        styles = [
            f"g x y 等于 ln 括号 1 加 {d} 乘 x 的平方乘以 y 括号 加上 cos 括号 {e} 乘 x 括号 再加 {q} 乘 y",
            f"令 g 为 ln 括号 1 加 {d} 乘 x 的平方乘以 y 括号 与 cos 括号 {e} 乘 x 括号 及 {q} 乘 y 的和"
        ]
    elif g_form == 2:
        styles = [
            f"g x y 等于 ln 括号 1 加 {d} 乘 x 乘 y 括号 加上 cos 括号 {e} 乘括号 x 加 y 括号 再加 {q} 乘 x 乘 y",
            f"定义 g 为 ln 括号 1 加 {d} 乘 x 乘 y 括号 与 cos 括号 {e} 乘括号 x 加 y 括号 以及 {q} 乘 x 乘 y 之和"
        ]
    elif g_form == 3:
        styles = [
            f"g x y 等于 ln 括号 1 加 {d} 乘 x 的平方 括号 加上 y 乘 cos 括号 {e} 乘 x 括号 再加 {q} 乘 x",
            f"令 g 为 ln 括号 1 加 {d} 乘 x 的平方 括号 与 y 乘 cos 括号 {e} 乘 x 括号 以及 {q} 乘 x 的和"
        ]
    elif g_form == 4:
        styles = [
            f"g x y 等于 {t} 乘 cos 括号 {d} 乘 x 乘 y 括号 加上 ln 括号 1 加 {e} 乘 x 括号 再加 {s} 乘 y 的平方",
            f"定义 g 为 {t} 乘 cos 括号 {d} 乘 x 乘 y 括号 与 ln 括号 1 加 {e} 乘 x 括号 及 {s} 乘 y 的平方 之和"
        ]
    elif g_form == 5:
        styles = [
            f"g x y 等于 sin 括号 {d} 乘 x 括号 加上 ln 括号 1 加 {e} 乘 x 乘 y 括号 再加 {s} 乘 x 的平方",
            f"令 g 为 sin 括号 {d} 乘 x 括号 与 ln 括号 1 加 {e} 乘 x 乘 y 括号 以及 {s} 乘 x 的平方 的和"
        ]
    else:
        return "g 形式错误"
    return _rand_style(styles)

def build_op_text(op_mode: int, alpha: int, beta: int, gamma: int = 1) -> str:
    """
    生成运算规则 f■g 的中文描述（口语化说明，与模板表达式一致）。
    1: ∂f/∂x + ∂g/∂x
    2: ∂f/∂x − ∂g/∂x
    3: ∂/∂x (f*g)
    4: ∂f/∂x + ∂g/∂y
    5: α∂f/∂x + β∂g/∂x
    6: α∂f/∂x + β∂g/∂y + γ∂(f*g)/∂x
    7: ∂/∂x ( f + γ ln(1 + g) )
    """
    if op_mode == 1:
        return "运算规则规定 f■g 等于对 x 的偏导之和 即 对 f 与 g 分别求对 x 的偏导后相加"
    elif op_mode == 2:
        return "运算规则规定 f■g 等于对 x 的偏导之差 即 用 ∂f 除以 ∂x 减去 ∂g 除以 ∂x"
    elif op_mode == 3:
        return "运算规则规定 f■g 等于对 f 与 g 的乘积关于 x 求偏导"
    elif op_mode == 4:
        return "运算规则规定 f■g 等于对 f 求 x 的偏导 与对 g 求 y 的偏导 这两者相加"
    elif op_mode == 5:
        return f"运算规则规定 f■g 等于 {alpha} 倍的对 f 的 x 偏导 加上 {beta} 倍的对 g 的 x 偏导"
    elif op_mode == 6:
        return f"运算规则规定 f■g 等于 {alpha} 倍的对 f 的 x 偏导 加上 {beta} 倍的对 g 的 y 偏导 再加 {gamma} 倍的对 f 乘 g 的 x 偏导"
    elif op_mode == 7:
        return f"运算规则规定 f■g 等于对 f 与 {gamma} 乘以 ln 括号 1 加 g 括号 之和关于 x 求偏导"
    else:
        return "运算规则未定义"

# 新增：将精确的 f,g 表达式和规则模板暴露给 YAML 用于题面展示
def f_expr_str(f_form: int, a: int, b: int, c: int, p: int, r: int) -> str:
    return _fmt_no_space(_f_expr(f_form, a, b, c, p, r))

def g_expr_str(g_form: int, d: int, e: int, q: int, s: int, t: int) -> str:
    return _fmt_no_space(_g_expr(g_form, d, e, q, s, t))

def op_rule_template(op_mode: int, alpha: int, beta: int, gamma: int) -> str:
    """
    返回规则的模板表达式（非解题思路，只是规范的定义重述）：
    dfdx, dgdx, dgdy, f, g 为占位符，便于玩家理解规则，不包含具体函数系数。
    """
    if op_mode == 1:
        return "dfdx+dgdx"
    elif op_mode == 2:
        return "dfdx-(dgdx)"
    elif op_mode == 3:
        return "(dfdx)*g+f*(dgdx)"
    elif op_mode == 4:
        return "dfdx+dgdy"
    elif op_mode == 5:
        return f"{alpha}*(dfdx)+{beta}*(dgdx)"
    elif op_mode == 6:
        return f"{alpha}*(dfdx)+{beta}*(dgdy)+{gamma}*((dfdx)*g+f*(dgdx))"
    elif op_mode == 7:
        return f"dfdx+{gamma}*(dgdx/(1+g))"
    else:
        return "undefined"

# -----------------------------
# Main expression builder
# -----------------------------
def compute_fg_expr(op_mode: int,
                    f_form: int, g_form: int,
                    a: int, b: int, c: int, p: int, r: int,
                    d: int, e: int, q: int, s: int, t: int,
                    alpha: int, beta: int, gamma: int) -> str:
    """
    计算 f■g 的不含空格标准表达式字符串，规则由 op_mode 决定：
      1) ∂f/∂x + ∂g/∂x
      2) ∂f/∂x - ∂g/∂x
      3) ∂/∂x (f*g) = df_dx*g + f*dg_dx
      4) ∂f/∂x + ∂g/∂y
      5) alpha*∂f/∂x + beta*∂g/∂x
      6) alpha*∂f/∂x + beta*∂g/∂y + gamma*∂/∂x(f*g)
      7) ∂/∂x ( f + gamma*ln(1 + g) ) = df_dx + gamma*(dg_dx/(1+g))
    """
    df_dx = _df_dx(f_form, a, b, c, p, r)
    df_dy = _df_dy(f_form, a, b, c, p, r)
    dg_dx = _dg_dx(g_form, d, e, q, s, t)
    dg_dy = _dg_dy(g_form, d, e, q, s, t)
    f_str = _f_expr(f_form, a, b, c, p, r)
    g_str = _g_expr(g_form, d, e, q, s, t)

    if op_mode == 1:
        expr = f"{df_dx}+{dg_dx}"
    elif op_mode == 2:
        expr = f"{df_dx}-({dg_dx})"
    elif op_mode == 3:
        # d/dx(f*g) = df_dx*g + f*dg_dx
        expr = f"({df_dx})*({g_str})+({f_str})*({dg_dx})"
    elif op_mode == 4:
        expr = f"{df_dx}+{dg_dy}"
    elif op_mode == 5:
        expr = f"{alpha}*({df_dx})+{beta}*({dg_dx})"
    elif op_mode == 6:
        # alpha*df_dx + beta*dg_dy + gamma*(d/dx(f*g))
        expr = f"{alpha}*({df_dx})+{beta}*({dg_dy})+{gamma}*(({df_dx})*({g_str})+({f_str})*({dg_dx}))"
    elif op_mode == 7:
        # d/dx( f + gamma*ln(1 + g) ) = df_dx + gamma*(dg_dx/(1+g))
        expr = f"{df_dx}+{gamma}*(({dg_dx})/(1+({g_str})))"
    else:
        raise ValueError("op_mode must be 1..7")

    return _fmt_no_space(expr)

# -----------------------------
# Uniqueness verifier
# -----------------------------
def ensure_uniqueness(op_mode: int,
                      f_form: int, g_form: int,
                      a: int, b: int, c: int, p: int, r: int,
                      d: int, e: int, q: int, s: int, t: int,
                      alpha: int, beta: int, gamma: int,
                      ans: str) -> bool:
    """
    验证唯一性：
    1) 校验格式并与计算结果一致
    2) 在所有 op_mode 中仅当前 op_mode 生成相同表达式
    """
    if not validate_format(ans):
        return False
    target = compute_fg_expr(op_mode, f_form, g_form, a, b, c, p, r, d, e, q, s, t, alpha, beta, gamma)
    if _fmt_no_space(ans) != _fmt_no_space(target):
        return False
    # Cross-mode collision check
    same_count = 0
    for m in range(1, 8):
        try:
            expr_m = compute_fg_expr(m, f_form, g_form, a, b, c, p, r, d, e, q, s, t, alpha, beta, gamma)
            if _fmt_no_space(expr_m) == _fmt_no_space(target):
                same_count += 1
        except Exception:
            continue
    return same_count == 1