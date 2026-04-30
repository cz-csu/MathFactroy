# filename: operation_16_0.py
from typing import Union
import random

def compute_op_value_latex(
    cf: int, n: int, b: int, a: int, x0: int,
    alpha: int, beta: int,
    alpha2: int, beta2: int,
    lam: int, mu: int,
    s: int, t: int
) -> str:
    """
    两阶段线性组合在 x0 处的数值表达：
      f(x) = cf * x^n           => f'(x0) = cf * n * x0^(n-1)
      g(x) = b * e^(a*x)        => g'(x0) = b * a * e^(a*x0)

    第一组 U1：
      I1 = alpha * f'(x0)            多项式导数的数值
      K1 = beta  * b * a             指数项的系数 对应 e^{a*x0}

    第二组 U2：
      I2 = alpha2 * f'(x0)
      K2 = beta2  * b * a

    变换 T 仅作用于第二组：
      T(U2) = (s * I2, t * K2)

    最终线性组合：
      I_final = lam * I1 + mu * s * I2
      K_final = lam * K1 + mu * t * K2
      p = a * x0

    规范无空格字符串：
      [[<I_final>+<K_final_opt>e^{<p>}]]
    若 K_final == 1 则省略系数写作 e^{p}
    """
    if n < 1:
        raise ValueError('n must be >= 1 within task scope.')
    if any(v <= 0 for v in [cf, b, a, x0, alpha, beta, alpha2, beta2, lam, mu, s, t]):
        raise ValueError('all parameters must be positive within task scope.')

    base_poly = cf * n * (x0 ** (n - 1))

    I1 = alpha * base_poly
    K1 = beta * b * a

    I2 = alpha2 * base_poly
    K2 = beta2 * b * a

    Ifinal = lam * I1 + mu * s * I2
    Kfinal = lam * K1 + mu * t * K2
    p = a * x0

    if Kfinal == 1:
        gterm = f"e^{{{p}}}"
    else:
        gterm = f"{Kfinal}e^{{{p}}}"

    return f"[[{Ifinal}+{gterm}]]"


def validate_latex_answer(
    ans: str,
    cf: int, n: int, b: int, a: int, x0: int,
    alpha: int, beta: int,
    alpha2: int, beta2: int,
    lam: int, mu: int,
    s: int, t: int
) -> bool:
    """
    答案校验：
      - 字符集严格限制为数字 加号 方括号 e ^ 大括号
      - 无空格
      - 以 [[ 开头 ]] 结尾
      - 仅一个加号
      - 右侧仅允许且必须出现一次 e^{...}
      - 左部为非负整数字符串 且无前导零（0 本身除外）
      - 右部为 e^{p} 或 ke^{p} 形式 p 为非负整数 k 为正整数 若 k 为 1 则省略 且无前导零
      - 与框架计算值完全一致
    """
    allowed = set('0123456789+[]e^{}')
    if any(ch not in allowed for ch in ans):
        return False

    if " " in ans:
        return False
    if not (ans.startswith("[[") and ans.endswith("]]")):
        return False
    if ans.count("+") != 1:
        return False

    body = ans[2:-2]
    left, right = body.split("+", 1)

    # 左部校验：数字且无前导零（除非是单独的 0）
    if not left.isdigit():
        return False
    if len(left) > 1 and left[0] == "0":
        return False

    # 右部结构校验：仅允许且必须出现一次 e^{...}
    if right.count("e^{") != 1:
        return False
    if "e^{" not in right or not right.endswith("}"):
        return False
    idx = right.find("e^{")
    coef_part = right[:idx]

    # 系数部分：允许空串（表示 1），否则为正整数且无前导零、不可为 0
    if coef_part != "":
        if not coef_part.isdigit():
            return False
        if coef_part == "0":
            return False
        if len(coef_part) > 1 and coef_part[0] == "0":
            return False

    # 指数部分：非负整数且无前导零（除非是单独的 0）
    exp_str = right[idx + 3:-1]
    if not exp_str.isdigit():
        return False
    if len(exp_str) > 1 and exp_str[0] == "0":
        return False

    # 与标准答案一致性
    try:
        expected = compute_op_value_latex(cf, n, b, a, x0, alpha, beta, alpha2, beta2, lam, mu, s, t)
    except Exception:
        return False
    return ans == expected


def build_rule_text(
    alpha: int, beta: int,
    alpha2: int, beta2: int,
    lam: int, mu: int,
    s: int, t: int,
    x0: int,
    cf: int, n: int, b: int, a: int
) -> str:
    """
    构造两阶段规则的中文描述 不含英文引号 与计算逻辑一一对应 且直接代入数值
    """
    openers = [
        f"我们规定 f□g 为在 x 等于 {x0} 处对 f 与 g 先求导再代入的两阶段线性组合",
        f"题目中的运算 f□g 表示在 x 等于 {x0} 处求导代入并按两阶段规则合并",
        f"本题将 f□g 定义为在 x 等于 {x0} 处取导并代入的两阶段线性组合"
    ]
    derivs = (
        f"其中在该点 f 的导数的数值等于 {cf} 乘以 {n} 再乘以 {x0} 的 {n} 减 1 次幂 "
        f"g 的导数在该点等于 {b} 乘以 {a} 再乘以 e 的 {a} 乘以 {x0} 次幂"
    )
    step1 = (
        f"第一阶段记 U1 其中 I1 为 {alpha} 倍 f 的导数的数值 K1 为 {beta} 倍 {b} 乘以 {a} "
        "指数项统一理解为系数乘以 e 的 a 乘以 x0 次幂 因此 U1 等于 I1 加 K1 乘以该指数项"
    )
    step2 = (
        f"第二阶段记 U2 其中 I2 为 {alpha2} 倍 f 的导数的数值 K2 为 {beta2} 倍 {b} 乘以 {a} "
        "同样指数项统一理解为系数乘以 e 的 a 乘以 x0 次幂"
    )
    stepT = (
        f"随后对 U2 施加线性变换 T 将 I2 乘以 {s} 将 K2 乘以 {t}"
    )
    stepF = (
        f"最终结果为 {lam} 倍 U1 加 {mu} 倍变换后的 U2 仅保留合并后的两部分 "
        "多项式导数的数值记为 Ifinal 指数项的系数记为 Kfinal "
        "指数项恒为 e 的 a 乘以 x0 次幂 若 Kfinal 等于 1 则指数项前省略该系数"
    )
    return f"{random.choice(openers)} {derivs} {step1} {step2} {stepT} {stepF}"