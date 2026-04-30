# operation_14_0.py

from typing import Tuple
from random import randint

def complex_to_str(real: int, imag: int) -> str:
    """
    Format complex number as x+yi or x-yi; if imag == 0, return just x.
    """
    if imag == 0:
        return str(real)
    sign = '+' if imag >= 0 else '-'
    return f"{real}{sign}{abs(imag)}i"

def format_uv(u: int, v: int) -> str:
    """
    Format constant u + v i in canonical form: c+di or c-di without redundant signs.
    """
    if v == 0:
        return f"{u}"
    sign = '+' if v > 0 else '-'
    return f"{u}{sign}{abs(v)}i"

def apply_real_parity_shift(real: int, a: int, b: int, parity_mode: int, t: int) -> int:
    """
    Apply optional real-part parity shift after squaring and adding constants:
      parity_mode = 0: no shift
      parity_mode = 1: if (a + b) is even, add t
      parity_mode = 2: if (a + b) is odd, add t
    """
    if parity_mode == 1:
        if (a + b) % 2 == 0:
            return real + t
        return real
    elif parity_mode == 2:
        if (a + b) % 2 == 1:
            return real + t
        return real
    else:
        return real

def op_general(a: int, b: int, alpha: int, beta: int, u: int, v: int, parity_mode: int, t: int) -> Tuple[int, int]:
    """
    Compute a◎b = (alpha*a + beta*b i)^2 + (u + v i),
    then (if triggered) add t to the real part according to parity rule.
    Returns (real, imag).
    """
    A = alpha * a
    B = beta * b
    real = A * A - B * B + u
    imag = 2 * A * B + v
    real = apply_real_parity_shift(real, a, b, parity_mode, t)
    return real, imag

def compute_part1_general(a1: int, b1: int, a2: int, b2: int,
                          alpha: int, beta: int, u: int, v: int,
                          parity_mode: int, t: int) -> str:
    """
    Compute (a1◎b1) + (a2◎b2) and return a formatted complex string.
    """
    r1, i1 = op_general(a1, b1, alpha, beta, u, v, parity_mode, t)
    r2, i2 = op_general(a2, b2, alpha, beta, u, v, parity_mode, t)
    real = r1 + r2
    imag = i1 + i2
    return complex_to_str(real, imag)

def gen_target_real_general(a3: int, b3: int, k: int, b_unknown: int, x0: int,
                            alpha: int, beta: int, u: int, v: int,
                            parity_mode: int, t: int) -> int:
    """
    Generate target_real for Q2 via inverse construction using hidden x0:
      target_real = real(a3◎b3) + k * real(x0◎b_unknown)
    """
    r_fixed, _ = op_general(a3, b3, alpha, beta, u, v, parity_mode, t)
    r_x0, _ = op_general(x0, b_unknown, alpha, beta, u, v, parity_mode, t)
    return r_fixed + k * r_x0

def gen_target_imag_general(a3: int, b3: int, k: int, b_unknown: int, x0: int,
                            alpha: int, beta: int, u: int, v: int,
                            parity_mode: int, t: int) -> int:
    """
    Generate target_imag for Q2 via inverse construction using hidden x0:
      target_imag = imag(a3◎b3) + k * imag(x0◎b_unknown)
    """
    _, i_fixed = op_general(a3, b3, alpha, beta, u, v, parity_mode, t)
    _, i_x0 = op_general(x0, b_unknown, alpha, beta, u, v, parity_mode, t)
    return i_fixed + k * i_x0

def gen_target2_real_general(a4: int, b4: int, m: int, n: int,
                             b_unknown: int, y_unknown: int, x0: int, y0: int,
                             alpha: int, beta: int, u: int, v: int,
                             parity_mode: int, t: int) -> int:
    """
    Generate second target real part:
      target2_real = real(a4◎b4) + m * real(x0◎b_unknown) + n * real(y0◎y_unknown)
    """
    r_fixed2, _ = op_general(a4, b4, alpha, beta, u, v, parity_mode, t)
    r_x0, _ = op_general(x0, b_unknown, alpha, beta, u, v, parity_mode, t)
    r_y0, _ = op_general(y0, y_unknown, alpha, beta, u, v, parity_mode, t)
    return r_fixed2 + m * r_x0 + n * r_y0

def gen_target2_imag_general(a4: int, b4: int, m: int, n: int,
                             b_unknown: int, y_unknown: int, x0: int, y0: int,
                             alpha: int, beta: int, u: int, v: int,
                             parity_mode: int, t: int) -> int:
    """
    Generate second target imaginary part:
      target2_imag = imag(a4◎b4) + m * imag(x0◎b_unknown) + n * imag(y0◎y_unknown)
    """
    _, i_fixed2 = op_general(a4, b4, alpha, beta, u, v, parity_mode, t)
    _, i_x0 = op_general(x0, b_unknown, alpha, beta, u, v, parity_mode, t)
    _, i_y0 = op_general(y0, y_unknown, alpha, beta, u, v, parity_mode, t)
    return i_fixed2 + m * i_x0 + n * i_y0

def solve_for_X_general(a3: int, b3: int, k: int,
                        target_real: int, target_imag: int, b_unknown: int,
                        alpha: int, beta: int, u: int, v: int,
                        parity_mode: int, t: int) -> int:
    """
    Solve for integer X in:
      (a3◎b3) + k * (X◎b_unknown) = target_real + target_imag i
    Return integer X if consistent for both parts; raise ValueError otherwise.
    """
    r_fixed, i_fixed = op_general(a3, b3, alpha, beta, u, v, parity_mode, t)

    denom = 2 * k * alpha * beta * b_unknown
    if denom == 0:
        raise ValueError("Invalid parameters: denominator is zero.")

    # Imaginary part is linear in X:
    # i_fixed + k * (2*alpha*beta*b_unknown*X + v) = target_imag
    num = target_imag - i_fixed - k * v
    if num % denom != 0:
        raise ValueError("Imaginary part does not yield an integer X.")
    X = num // denom

    # Verify real part consistency:
    r_X, _ = op_general(X, b_unknown, alpha, beta, u, v, parity_mode, t)
    real_check = r_fixed + k * r_X
    if real_check != target_real:
        raise ValueError("Imaginary-derived X does not satisfy the real equation.")
    return X

def solve_for_XY_general(a3: int, b3: int, k: int,
                         target_real: int, target_imag: int, b_unknown: int,
                         a4: int, b4: int, m: int, n: int,
                         target2_real: int, target2_imag: int, y_unknown: int,
                         alpha: int, beta: int, u: int, v: int,
                         parity_mode: int, t: int) -> Tuple[int, int]:
    """
    Solve X from the first equation, then solve Y from the second equation:
      (a3◎b3) + k * (X◎b_unknown) = target_real + target_imag i
      (a4◎b4) + m * (X◎b_unknown) + n * (Y◎y_unknown) = target2_real + target2_imag i
    Ensure both real-part checks hold. Return (X, Y).
    """
    X = solve_for_X_general(a3, b3, k, target_real, target_imag, b_unknown,
                            alpha, beta, u, v, parity_mode, t)

    r_fixed2, i_fixed2 = op_general(a4, b4, alpha, beta, u, v, parity_mode, t)
    # Imaginary second equation:
    # i_fixed2 + m*(2*alpha*beta*b_unknown*X + v) + n*(2*alpha*beta*y_unknown*Y + v) = target2_imag
    cX = 2 * alpha * beta * b_unknown
    cY = 2 * alpha * beta * y_unknown
    denomY = n * cY
    if denomY == 0:
        raise ValueError("Invalid parameters: second denominator is zero.")
    numY = target2_imag - i_fixed2 - m * (cX * X + v) - n * v
    if numY % denomY != 0:
        raise ValueError("Imaginary part does not yield an integer Y.")
    Y = numY // denomY

    # Real-part consistency check:
    r_X, _ = op_general(X, b_unknown, alpha, beta, u, v, parity_mode, t)
    r_Y, _ = op_general(Y, y_unknown, alpha, beta, u, v, parity_mode, t)
    real_check2 = r_fixed2 + m * r_X + n * r_Y
    if real_check2 != target2_real:
        raise ValueError("Imaginary-derived Y does not satisfy the real equation.")
    return X, Y

def validate_unique_x_general(a3: int, b3: int, k: int,
                              b_unknown: int, target_real: int, target_imag: int,
                              alpha: int, beta: int, u: int, v: int,
                              parity_mode: int, t: int) -> bool:
    """
    Validate that the constructed target has a unique integer solution X.
    Imaginary eq determines a single X if divisible. We also check real-part consistency.
    """
    r_fixed, i_fixed = op_general(a3, b3, alpha, beta, u, v, parity_mode, t)
    denom = 2 * k * alpha * beta * b_unknown
    if denom == 0:
        return False
    num = target_imag - i_fixed - k * v
    if num % denom != 0:
        return False
    X = num // denom
    r_X, _ = op_general(X, b_unknown, alpha, beta, u, v, parity_mode, t)
    return (r_fixed + k * r_X) == target_real

def validate_unique_xy_general(a3: int, b3: int, k: int,
                               target_real: int, target_imag: int, b_unknown: int,
                               a4: int, b4: int, m: int, n: int,
                               target2_real: int, target2_imag: int, y_unknown: int,
                               alpha: int, beta: int, u: int, v: int,
                               parity_mode: int, t: int) -> bool:
    """
    Validate uniqueness and consistency for (X, Y) under both equations.
    """
    try:
        X, Y = solve_for_XY_general(a3, b3, k, target_real, target_imag, b_unknown,
                                    a4, b4, m, n, target2_real, target2_imag, y_unknown,
                                    alpha, beta, u, v, parity_mode, t)
    except Exception:
        return False
    return True

def real_part_of_Xop_general(a3: int, b3: int, k: int,
                             target_real: int, target_imag: int, b_unknown: int,
                             alpha: int, beta: int, u: int, v: int,
                             parity_mode: int, t: int) -> int:
    """
    Compute the real part of (X◎b_unknown) where X is solved from the first equation.
    """
    X = solve_for_X_general(a3, b3, k, target_real, target_imag, b_unknown,
                            alpha, beta, u, v, parity_mode, t)
    r_X, _ = op_general(X, b_unknown, alpha, beta, u, v, parity_mode, t)
    return r_X

def compute_sum_XY_general(a3: int, b3: int, k: int,
                           target_real: int, target_imag: int, b_unknown: int,
                           a4: int, b4: int, m: int, n: int,
                           target2_real: int, target2_imag: int, y_unknown: int,
                           alpha: int, beta: int, u: int, v: int,
                           parity_mode: int, t: int) -> str:
    """
    Compute (X◎b_unknown) + (Y◎y_unknown) as a formatted complex string,
    where (X, Y) are solved from the two equations.
    """
    X, Y = solve_for_XY_general(a3, b3, k, target_real, target_imag, b_unknown,
                                a4, b4, m, n, target2_real, target2_imag, y_unknown,
                                alpha, beta, u, v, parity_mode, t)
    r_X, i_X = op_general(X, b_unknown, alpha, beta, u, v, parity_mode, t)
    r_Y, i_Y = op_general(Y, y_unknown, alpha, beta, u, v, parity_mode, t)
    return complex_to_str(r_X + r_Y, i_X + i_Y)

def op_desc(alpha: int, beta: int, u: int, v: int, parity_mode: int, t: int) -> str:
    """
    Generate the natural language description of the general custom operation.
    Avoid English quotes; present u and v in canonical form; clarify parity timing.
    """
    const_txt = format_uv(u, v)
    base = f"自定义运算 a◎b 定义为 ({alpha}a+{beta}bi)^2 与 {const_txt} 相加 随后根据 a+b 的奇偶对结果的实部进行可选修正"
    if parity_mode == 0:
        return base + f" 本题不进行奇偶修正"
    elif parity_mode == 1:
        return base + f" 若 a+b 为偶数则将实部再加上 {t} 若为奇数则不加"
    else:
        return base + f" 若 a+b 为奇数则将实部再加上 {t} 若为偶数则不加"

def format_target_str_general(real: int, imag: int) -> str:
    """
    Format a target complex number for display in the stem, avoiding '+-' patterns.
    Returns x+yi, x-yi, or x for zero imaginary part.
    """
    return complex_to_str(real, imag)

def gen_t_by_parity(parity_mode: int) -> int:
    """
    Generate t depending on parity_mode:
      - if parity_mode == 0: return 0 (no shift case)
      - else: random integer in [1, 4] to ensure the shift is nontrivial
    """
    if parity_mode == 0:
        return 0
    return randint(1, 4)