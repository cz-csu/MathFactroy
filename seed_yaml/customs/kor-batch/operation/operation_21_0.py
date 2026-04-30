# operation_21_0.py
import math
import re
from typing import List


def _integral_trig_sum_over_x(
    a_x: List[int],
    type_x: List[str],
    k_x: List[int],
    phi_x_num: List[int],
    x_lower: float,
    x_upper: float,
    denom_x: int
) -> float:
    """
    计算 ∫_{x_lower}^{x_upper} sum_i a_i * trig_i(k_i * x + φ_i) dx,
    其中 trig_i ∈ {'sin','cos'}, φ_i = phi_x_num[i] * π / denom_x
    """
    total = 0.0
    for i in range(len(a_x)):
        a = a_x[i]
        t = type_x[i]
        k = k_x[i]
        phi = (phi_x_num[i] * math.pi) / denom_x
        if k == 0:
            continue
        if t == 'sin':
            # ∫ sin(kx + φ) dx = -cos(kx + φ)/k
            val = (-math.cos(k * x_upper + phi) + math.cos(k * x_lower + phi)) / k
        else:
            # ∫ cos(kx + φ) dx = sin(kx + φ)/k
            val = (math.sin(k * x_upper + phi) - math.sin(k * x_lower + phi)) / k
        total += a * val
    return total


def _integral_trig_sum_over_y(
    b_y: List[int],
    type_y: List[str],
    k_y: List[int],
    phi_y_num: List[int],
    y_lower: float,
    y_upper: float,
    denom_y: int
) -> float:
    """
    计算 ∫_{y_lower}^{y_upper} sum_j b_j * trig_j(k_j * y + ψ_j) dy,
    其中 trig_j ∈ {'sin','cos'}, ψ_j = phi_y_num[j] * π / denom_y
    """
    total = 0.0
    for j in range(len(b_y)):
        b = b_y[j]
        t = type_y[j]
        k = k_y[j]
        psi = (phi_y_num[j] * math.pi) / denom_y
        if k == 0:
            continue
        if t == 'sin':
            # ∫ sin(ky + ψ) dy = -cos(ky + ψ)/k
            val = (-math.cos(k * y_upper + psi) + math.cos(k * y_lower + psi)) / k
        else:
            # ∫ cos(ky + ψ) dy = sin(ky + ψ)/k
            val = (math.sin(k * y_upper + psi) - math.sin(k * y_lower + psi)) / k
        total += b * val
    return total


def _eval_trig_sum_x(
    a_x: List[int],
    type_x: List[str],
    k_x: List[int],
    phi_x_num: List[int],
    x: float,
    denom_x: int
) -> float:
    """计算单点 x 处的一元三角和 Σ a_i trig_i(k_i x + φ_i)"""
    s = 0.0
    for i in range(len(a_x)):
        a = a_x[i]
        t = type_x[i]
        k = k_x[i]
        phi = (phi_x_num[i] * math.pi) / denom_x
        if t == 'sin':
            s += a * math.sin(k * x + phi)
        else:
            s += a * math.cos(k * x + phi)
    return s


def _eval_trig_sum_y(
    b_y: List[int],
    type_y: List[str],
    k_y: List[int],
    phi_y_num: List[int],
    y: float,
    denom_y: int
) -> float:
    """计算单点 y 处的一元三角和 Σ b_j trig_j(k_j y + ψ_j)"""
    s = 0.0
    for j in range(len(b_y)):
        b = b_y[j]
        t = type_y[j]
        k = k_y[j]
        psi = (phi_y_num[j] * math.pi) / denom_y
        if t == 'sin':
            s += b * math.sin(k * y + psi)
        else:
            s += b * math.cos(k * y + psi)
    return s


def _grid_midpoint_double_integral(
    denom_x: int,
    denom_y: int,
    x_num_lower: int,
    x_num_upper: int,
    y_num_lower: int,
    y_num_upper: int,
    c_list: List[int],
    a_x_list: List[List[int]],
    type_x_list: List[List[str]],
    k_x_list: List[List[int]],
    phi_x_num_list: List[List[int]],
    b_y_list: List[List[int]],
    type_y_list: List[List[str]],
    k_y_list: List[List[int]],
    phi_y_num_list: List[List[int]],
    nx: int = 64,
    ny: int = 64
) -> float:
    """
    使用中点矩形法对二重积分进行快速数值估计，仅用于唯一性校验。
    默认网格 64x64。如需更高精度可在外层函数中触发二次校验提高到 96x96。
    """
    x_lower = (x_num_lower * math.pi) / denom_x
    x_upper = (x_num_upper * math.pi) / denom_x
    y_lower = (y_num_lower * math.pi) / denom_y
    y_upper = (y_num_upper * math.pi) / denom_y

    hx = (x_upper - x_lower) / nx
    hy = (y_upper - y_lower) / ny

    total = 0.0
    comp_num = len(c_list)

    for ix in range(nx):
        x = x_lower + (ix + 0.5) * hx
        gx_vals = [
            _eval_trig_sum_x(a_x_list[m], type_x_list[m], k_x_list[m], phi_x_num_list[m], x, denom_x)
            for m in range(comp_num)
        ]
        for iy in range(ny):
            y = y_lower + (iy + 0.5) * hy
            hy_vals = [
                _eval_trig_sum_y(b_y_list[m], type_y_list[m], k_y_list[m], phi_y_num_list[m], y, denom_y)
                for m in range(comp_num)
            ]
            fxy = 0.0
            for m in range(comp_num):
                fxy += c_list[m] * gx_vals[m] * hy_vals[m]
            total += fxy

    return total * hx * hy


def _format_fixed_decimal(value: float, decimals: int = 6) -> str:
    """
    将数值格式化为固定小数位字符串，避免 -0.000000 形式。
    """
    fmt = f"{{:.{decimals}f}}"
    s = fmt.format(value)
    if s.startswith("-0."):
        s = s.replace("-0.", "0.")
    return s


def _compute_value_core(
    denom_x: int,
    denom_y: int,
    x_num_lower: int,
    x_num_upper: int,
    y_num_lower: int,
    y_num_upper: int,
    c_list: List[int],
    a_x_list: List[List[int]],
    type_x_list: List[List[str]],
    k_x_list: List[List[int]],
    phi_x_num_list: List[List[int]],
    b_y_list: List[List[int]],
    type_y_list: List[List[str]],
    k_y_list: List[List[int]],
    phi_y_num_list: List[List[int]]
) -> float:
    """
    主计算：⊚ ∬ f = Σ_m c_m (∫ G_m dx) (∫ H_m dy) 并进行数值交叉校验。
    返回浮点数值。
    """
    x_lower = (x_num_lower * math.pi) / denom_x
    x_upper = (x_num_upper * math.pi) / denom_x
    y_lower = (y_num_lower * math.pi) / denom_y
    y_upper = (y_num_upper * math.pi) / denom_y

    comp_num = len(a_x_list)
    total = 0.0
    for m in range(comp_num):
        int_x = _integral_trig_sum_over_x(
            a_x_list[m], type_x_list[m], k_x_list[m], phi_x_num_list[m],
            x_lower, x_upper, denom_x
        )
        int_y = _integral_trig_sum_over_y(
            b_y_list[m], type_y_list[m], k_y_list[m], phi_y_num_list[m],
            y_lower, y_upper, denom_y
        )
        total += c_list[m] * int_x * int_y

    est = _grid_midpoint_double_integral(
        denom_x, denom_y,
        x_num_lower, x_num_upper,
        y_num_lower, y_num_upper,
        c_list,
        a_x_list, type_x_list, k_x_list, phi_x_num_list,
        b_y_list, type_y_list, k_y_list, phi_y_num_list,
        nx=64, ny=64
    )
    base_tol = 1e-3
    rel_tol = 2e-3
    tol = base_tol + rel_tol * abs(total)

    if abs(est - total) > tol:
        est2 = _grid_midpoint_double_integral(
            denom_x, denom_y,
            x_num_lower, x_num_upper,
            y_num_lower, y_num_upper,
            c_list,
            a_x_list, type_x_list, k_x_list, phi_x_num_list,
            b_y_list, type_y_list, k_y_list, phi_y_num_list,
            nx=96, ny=96
        )
        if abs(est2 - total) > tol:
            raise ValueError(f"Integral cross-check failed: diff={abs(est2 - total)}, tol={tol}")

    return total


def compute_double_integral_sum_of_products_value(
    denom_x: int,
    denom_y: int,
    x_num_lower: int,
    x_num_upper: int,
    y_num_lower: int,
    y_num_upper: int,
    c_list: List[int],
    a_x_list: List[List[int]],
    type_x_list: List[List[str]],
    k_x_list: List[List[int]],
    phi_x_num_list: List[List[int]],
    b_y_list: List[List[int]],
    type_y_list: List[List[str]],
    k_y_list: List[List[int]],
    phi_y_num_list: List[List[int]]
) -> float:
    """
    返回二重积分数值（浮点数）。
    """
    return _compute_value_core(
        denom_x, denom_y,
        x_num_lower, x_num_upper, y_num_lower, y_num_upper,
        c_list,
        a_x_list, type_x_list, k_x_list, phi_x_num_list,
        b_y_list, type_y_list, k_y_list, phi_y_num_list
    )


def compute_double_integral_sum_of_products(
    denom_x: int,
    denom_y: int,
    x_num_lower: int,
    x_num_upper: int,
    y_num_lower: int,
    y_num_upper: int,
    c_list: List[int],
    a_x_list: List[List[int]],
    type_x_list: List[List[str]],
    k_x_list: List[List[int]],
    phi_x_num_list: List[List[int]],
    b_y_list: List[List[int]],
    type_y_list: List[List[str]],
    k_y_list: List[List[int]],
    phi_y_num_list: List[List[int]]
) -> str:
    """
    计算并返回带双中括号的固定六位小数字符串，例如 [[1.234000]]。
    """
    val = compute_double_integral_sum_of_products_value(
        denom_x, denom_y,
        x_num_lower, x_num_upper, y_num_lower, y_num_upper,
        c_list,
        a_x_list, type_x_list, k_x_list, phi_x_num_list,
        b_y_list, type_y_list, k_y_list, phi_y_num_list
    )
    s = _format_fixed_decimal(val, 6)
    return f"[[{s}]]"


def format_trig_sum(
    a_list: List[int],
    type_list: List[str],
    k_list: List[int],
    phi_num_list: List[int],
    var_name: str,
    denom: int
) -> str:
    """
    构造单变量三角和的可读文本，例如：
      (2 sin(3x + 5π/12) - 1 cos(x))
    外层总是用括号包裹。
    """
    terms = []
    for i in range(len(a_list)):
        a = a_list[i]
        t = type_list[i]
        k = k_list[i]
        phi_num = phi_num_list[i]

        angle_core = f"{var_name}" if k == 1 else f"{k}{var_name}"
        if phi_num % (2 * denom) == 0:
            angle = angle_core
        else:
            angle = f"{angle_core} + {phi_num}π/{denom}"

        mag = abs(a)
        trig_name = 'sin' if t == 'sin' else 'cos'
        piece = f"{mag} {trig_name}({angle})"

        if i == 0:
            term = f"- {piece}" if a < 0 else piece
        else:
            term = f" - {piece}" if a < 0 else f" + {piece}"
        terms.append(term)

    expr = ''.join(terms) if terms else "0"
    return f"({expr})"


def format_f_sum_of_products(
    c_list: List[int],
    a_x_list: List[List[int]],
    type_x_list: List[List[str]],
    k_x_list: List[List[int]],
    phi_x_num_list: List[List[int]],
    b_y_list: List[List[int]],
    type_y_list: List[List[str]],
    k_y_list: List[List[int]],
    phi_y_num_list: List[List[int]],
    denom_x: int,
    denom_y: int
) -> str:
    """
    构造 f(x,y) = Σ_m c_m * G_m(x) * H_m(y) 的可读文本，每个分量显示为：
      (+/- |c_m| × (G_m(x)) × (H_m(y)))
    并在分量间用 + 或 - 串接。
    """
    parts = []
    comp_num = len(a_x_list)
    for m in range(comp_num):
        gx = format_trig_sum(a_x_list[m], type_x_list[m], k_x_list[m], phi_x_num_list[m], "x", denom_x)
        hy = format_trig_sum(b_y_list[m], type_y_list[m], k_y_list[m], phi_y_num_list[m], "y", denom_y)
        c = c_list[m]
        mag = abs(c)
        piece = f"{mag} × {gx} × {hy}"
        if m == 0:
            out = f"- {piece}" if c < 0 else piece
        else:
            out = f" - {piece}" if c < 0 else f" + {piece}"
        parts.append(out)
    return ''.join(parts) if parts else "0"


def nontrivial_check(
    denom_x: int,
    denom_y: int,
    x_num_lower: int,
    x_num_upper: int,
    y_num_lower: int,
    y_num_upper: int,
    c_list: List[int],
    a_x_list: List[List[int]],
    type_x_list: List[List[str]],
    k_x_list: List[List[int]],
    phi_x_num_list: List[List[int]],
    b_y_list: List[List[int]],
    type_y_list: List[List[str]],
    k_y_list: List[List[int]],
    phi_y_num_list: List[List[int]]
) -> bool:
    """
    非平凡性断言：|答案| > 1e-3。
    在 Python 内完成，避免在 YAML 中使用内置函数。
    """
    val = compute_double_integral_sum_of_products_value(
        denom_x, denom_y,
        x_num_lower, x_num_upper, y_num_lower, y_num_upper,
        c_list,
        a_x_list, type_x_list, k_x_list, phi_x_num_list,
        b_y_list, type_y_list, k_y_list, phi_y_num_list
    )
    return abs(val) > 1e-3


def check_answer_format(s: str) -> bool:
    """
    检查答案是否严格符合 [[<固定六位小数>]] 的格式。
    例如 [[1.234000]]、[[0.000001]]、[[-2.500000]]
    """
    return bool(re.fullmatch(r"\[\[\-?\d+\.\d{6}\]\]", s))