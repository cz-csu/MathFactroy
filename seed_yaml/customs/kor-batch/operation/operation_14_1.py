# operation_14_5.py

from typing import List, Tuple

def _apply_conj(x: int, y: int, flag: int) -> Tuple[int, int]:
    """
    If flag == 1, return conjugate (x, -y); else return (x, y).
    """
    if flag == 1:
        return x, -y
    return x, y

def _apply_i_pow(x: int, y: int, p: int) -> Tuple[int, int]:
    """
    Multiply (x, y) by i^p, with p reduced modulo 4.
      p % 4 == 0: ( x,  y)
      p % 4 == 1: (-y,  x)
      p % 4 == 2: (-x, -y)
      p % 4 == 3: ( y, -x)
    """
    r = p % 4
    if r == 0:
        return x, y
    elif r == 1:
        return -y, x
    elif r == 2:
        return -x, -y
    else:
        return y, -x

def _apply_pipeline_once(x: int, y: int, coeff: int, sign: int, conj_flag: int, i_pow: int, pipeline_id: int) -> Tuple[int, int]:
    """
    Apply a single term's transformations according to pipeline_id.
    pipeline_id == 0: conj -> i^p -> coeff -> sign
    pipeline_id == 1: i^p -> conj -> coeff -> sign
    """
    if pipeline_id == 0:
        x, y = _apply_conj(x, y, conj_flag)
        x, y = _apply_i_pow(x, y, i_pow)
        x *= coeff
        y *= coeff
        s = 1 if sign >= 0 else -1
        return s * x, s * y
    else:
        x, y = _apply_i_pow(x, y, i_pow)
        x, y = _apply_conj(x, y, conj_flag)
        x *= coeff
        y *= coeff
        s = 1 if sign >= 0 else -1
        return s * x, s * y

def _apply_global(x: int, y: int, g_conj_flag: int, g_i_pow: int, g_pipeline_id: int) -> Tuple[int, int]:
    """
    Apply the global pipeline on the final sum S.
    g_pipeline_id == 0: conj -> i^g
    g_pipeline_id == 1: i^g -> conj
    """
    if g_pipeline_id == 0:
        x, y = _apply_conj(x, y, g_conj_flag)
        x, y = _apply_i_pow(x, y, g_i_pow)
    else:
        x, y = _apply_i_pow(x, y, g_i_pow)
        x, y = _apply_conj(x, y, g_conj_flag)
    return x, y

def compute_expression(t_num: int,
                       re_list: List[int],
                       im_list: List[int],
                       coeffs: List[int],
                       signs: List[int],
                       conj_flags: List[int],
                       i_pows: List[int],
                       pipeline_id: int,
                       g_i_pow: int,
                       g_conj_flag: int,
                       g_pipeline_id: int) -> Tuple[int, int]:
    """
    Compute sum over k=0..t_num-1 of the transformed terms using the chosen pipeline,
    then apply a global pipeline on the final sum.
    Returns the final (x, y) integers.
    """
    rx, ry = 0, 0
    for k in range(t_num):
        vx, vy = re_list[k], im_list[k]
        tx, ty = _apply_pipeline_once(vx, vy, coeffs[k], signs[k], conj_flags[k], i_pows[k], pipeline_id)
        rx += tx
        ry += ty
    rx, ry = _apply_global(rx, ry, g_conj_flag, g_i_pow, g_pipeline_id)
    return rx, ry

def compute_expression_alt(t_num: int,
                           re_list: List[int],
                           im_list: List[int],
                           coeffs: List[int],
                           signs: List[int],
                           conj_flags: List[int],
                           i_pows: List[int],
                           pipeline_id: int,
                           g_i_pow: int,
                           g_conj_flag: int,
                           g_pipeline_id: int) -> Tuple[int, int]:
    """
    Alternative computation path using Python complex arithmetic for cross-check.
    """
    def ipow_to_complex(p: int) -> complex:
        r = p % 4
        if r == 0: return 1+0j
        if r == 1: return 0+1j
        if r == 2: return -1+0j
        return 0-1j

    total = 0+0j
    for k in range(t_num):
        z = complex(re_list[k], im_list[k])
        if pipeline_id == 0:
            # conj -> i^p -> coeff -> sign
            if conj_flags[k] == 1:
                z = complex(z.real, -z.imag)
            z = ipow_to_complex(i_pows[k]) * z
            z = coeffs[k] * z
            z = (1 if signs[k] >= 0 else -1) * z
        else:
            # i^p -> conj -> coeff -> sign
            z = ipow_to_complex(i_pows[k]) * z
            if conj_flags[k] == 1:
                z = complex(z.real, -z.imag)
            z = coeffs[k] * z
            z = (1 if signs[k] >= 0 else -1) * z
        total += z

    # global pipeline
    if g_pipeline_id == 0:
        # conj -> i^g
        if g_conj_flag == 1:
            total = complex(total.real, -total.imag)
        total = ipow_to_complex(g_i_pow) * total
    else:
        # i^g -> conj
        total = ipow_to_complex(g_i_pow) * total
        if g_conj_flag == 1:
            total = complex(total.real, -total.imag)

    return int(round(total.real)), int(round(total.imag))

def compute_sum_before_global(t_num: int,
                              re_list: List[int],
                              im_list: List[int],
                              coeffs: List[int],
                              signs: List[int],
                              conj_flags: List[int],
                              i_pows: List[int],
                              pipeline_id: int) -> Tuple[int, int]:
    """
    Compute the sum S before applying the global pipeline.
    Returns (x, y) of S.
    """
    rx, ry = 0, 0
    for k in range(t_num):
        vx, vy = re_list[k], im_list[k]
        tx, ty = _apply_pipeline_once(vx, vy, coeffs[k], signs[k], conj_flags[k], i_pows[k], pipeline_id)
        rx += tx
        ry += ty
    return rx, ry

def to_str_complex(pair: Tuple[int, int]) -> str:
    """
    Format a complex number (x, y) as [[x+yi]]; use [[x-{|y|}i]] when y < 0.
    No spaces.
    """
    x, y = pair
    if y >= 0:
        return f"[[{x}+{y}i]]"
    else:
        return f"[[{x}-{abs(y)}i]]"

def to_str_pair(pair: Tuple[int, int]) -> str:
    """
    Format (x, y) as [[x,y]]
    """
    x, y = pair
    return f"[[{x},{y}]]"

def modulus_sq(pair: Tuple[int, int]) -> int:
    """
    Return x^2 + y^2
    """
    x, y = pair
    return x * x + y * y

def _format_i_pow(p: int, i_notation: int) -> str:
    """
    i_notation == 0: 'i^p'
    i_notation == 1: 'i的p次方'
    """
    p_mod = p % 4
    if p_mod == 0:
        return ""
    if i_notation == 0:
        return f"i^{p_mod}"
    else:
        return f"i的{p_mod}次方"

def _conj_step_text(flag: int) -> str:
    return "共轭操作" if flag == 1 else "不取共轭操作"

def format_expression(t_num: int,
                      re_list: List[int],
                      im_list: List[int],
                      coeffs: List[int],
                      signs: List[int],
                      conj_flags: List[int],
                      i_pows: List[int],
                      pipeline_id: int,
                      allow_neg_first: int,
                      conj_label: str,
                      i_notation: int,
                      mul_sep: str,
                      g_i_pow: int,
                      g_conj_flag: int,
                      g_pipeline_id: int) -> str:
    """
    Build a readable expression that matches the computation exactly.
    改进：
      - 共轭渲染使用 conj_label
      - i^p 与系数乘法均以括号明确优先级：ip_str×(term)，coeff×(term)
      - 基础复数一律渲染为 (x◎y)
    """
    parts: List[str] = []
    for k in range(t_num):
        base = f"({re_list[k]}◎{im_list[k]})"
        term = base
        ip_str = _format_i_pow(i_pows[k], i_notation)

        # compose by pipeline (term-level)
        if pipeline_id == 0:
            # conj -> i^p -> coeff
            if conj_flags[k] == 1:
                term = f"{conj_label}({term})"
            if ip_str:
                term = f"{ip_str}{mul_sep}({term})"
        else:
            # i^p -> conj -> coeff
            if ip_str:
                term = f"{ip_str}{mul_sep}({term})"
            if conj_flags[k] == 1:
                term = f"{conj_label}({term})"

        # coefficient
        if coeffs[k] != 1:
            term = f"{coeffs[k]}{mul_sep}({term})"

        # signs when joining
        if k == 0:
            if allow_neg_first == 1 and signs[0] < 0:
                parts.append(f"- {term}")
            else:
                parts.append(term)
        else:
            if signs[k] >= 0:
                parts.append(f"+ {term}")
            else:
                parts.append(f"- {term}")

    expr_body = " ".join(parts)

    # global description snippet
    g_ip_str = _format_i_pow(g_i_pow, i_notation)
    if g_pipeline_id == 0:
        g_desc = f"先进行{_conj_step_text(g_conj_flag)} 再乘以{g_ip_str if g_ip_str else 'i的零次方不变'}"
    else:
        g_desc = f"先乘以{g_ip_str if g_ip_str else 'i的零次方不变'} 再进行{_conj_step_text(g_conj_flag)}"

    return f"{expr_body} 其和记为 S 随后对 S 进行全局处理 即{g_desc}"

def gen_signs(t_num: int, allow_neg_first: int) -> List[int]:
    """
    Generate a list of signs in {-1, 1} of length t_num.
    If allow_neg_first == 0, force the first sign to be +1.
    """
    from random import randint
    res = []
    if allow_neg_first == 0:
        res.append(1)
    else:
        res.append(1 if randint(0, 1) == 1 else -1)
    for _ in range(t_num - 1):
        res.append(1 if randint(0, 1) == 1 else -1)
    return res

def gen_coeffs(t_num: int, coeff_max: int) -> List[int]:
    """
    Generate positive integer coefficients in [1, coeff_max].
    """
    from random import randint
    return [randint(1, coeff_max) for _ in range(t_num)]

def build_rule_text(pipeline_id: int,
                    coeff_max: int,
                    allow_neg_first: int,
                    conj_label: str,
                    i_notation: int,
                    mul_sep: str,
                    g_i_pow: int,
                    g_conj_flag: int,
                    g_pipeline_id: int) -> str:
    """
    Build a concise Chinese rule description aligned with the computation:
      - 定义 x◎y
      - 项级管线顺序（两种）
      - 记号 {conj_label}(z) 表示对 z 取共轭的含义
      - i^k 与共轭的作用规则
      - 乘号记法
      - 全局管线顺序（两种）
    """
    # pipeline description
    if pipeline_id == 0:
        pipe = f"每一项依次执行 {conj_label} → 乘以 i 的幂 → 乘以系数 → 按符号求和"
    else:
        pipe = f"每一项依次执行 乘以 i 的幂 → {conj_label} → 乘以系数 → 按符号求和"

    # i notation string
    i_note = "i^k" if i_notation == 0 else "i的k次方"
    zero_pow = "i^0" if i_notation == 0 else "i的零次方"
    one_pow  = "i^1" if i_notation == 0 else "i的1次方"
    two_pow  = "i^2" if i_notation == 0 else "i的2次方"
    three_pow= "i^3" if i_notation == 0 else "i的3次方"

    # global pipeline description
    def gi_desc(p: int) -> str:
        if p % 4 == 0:
            return zero_pow + "不变"
        return f"{'i^' + str(p % 4) if i_notation == 0 else 'i的' + str(p % 4) + '次方'}"

    if g_pipeline_id == 0:
        gpipe = f"对和 S 再进行全局处理 顺序为先进行{'共轭操作' if g_conj_flag == 1 else '不取共轭操作'} 再乘以{gi_desc(g_i_pow)}"
    else:
        gpipe = f"对和 S 再进行全局处理 顺序为先乘以{gi_desc(g_i_pow)} 再进行{'共轭操作' if g_conj_flag == 1 else '不取共轭操作'}"

    # explicit action rules
    action_rules = (
        f"记号 {conj_label}(z) 表示对 z 取共轭 未出现该记号时视为不取共轭 "
        f"{i_note} 的作用取 k 对 4 的余数计算 其中 "
        f"{zero_pow} 不变 "
        f"{one_pow} 使 x◎y 变为 -y◎x "
        f"{two_pow} 使 x◎y 变为 -x◎-y "
        f"{three_pow} 使 x◎y 变为 y◎-x"
    )

    text = (
        f"记 x◎y 表示复数 x 加 yi {pipe} 乘号记为 {mul_sep} "
        f"{action_rules} {gpipe}"
    )
    return text

def validate_instance(t_num: int,
                      re_list: List[int],
                      im_list: List[int],
                      coeffs: List[int],
                      signs: List[int],
                      conj_flags: List[int],
                      i_pows: List[int],
                      pipeline_id: int,
                      g_i_pow: int,
                      g_conj_flag: int,
                      g_pipeline_id: int,
                      ans_pair: Tuple[int, int]) -> bool:
    """
    Quality checks to ensure a robust instance:
      - t_num in [3, 6]
      - At least two transformed terms contribute non-zero after all operations under the same pipeline
      - Result not excessively large in magnitude: |x|, |y| <= 300
      - Coefficients are positive and signs are ±1
      - List lengths match
      - Final result consistency check (including global)
    """
    if not (3 <= t_num <= 6):
        return False
    n = t_num
    if not (len(re_list) == len(im_list) == len(coeffs) == len(signs) == len(conj_flags) == len(i_pows) == n):
        return False
    for c in coeffs:
        if not isinstance(c, int) or c <= 0:
            return False
    for s in signs:
        if s not in (-1, 1):
            return False

    # Count non-zero contributing terms before global processing
    nonzero_terms = 0
    for k in range(n):
        vx, vy = re_list[k], im_list[k]
        tx, ty = _apply_pipeline_once(vx, vy, coeffs[k], signs[k], conj_flags[k], i_pows[k], pipeline_id)
        if tx != 0 or ty != 0:
            nonzero_terms += 1
    if nonzero_terms < 2:
        return False

    # Result bounds
    x, y = ans_pair
    if abs(x) > 300 or abs(y) > 300:
        return False

    # Quick recompute to ensure consistency with given params and global step
    rx, ry = 0, 0
    for k in range(n):
        vx, vy = re_list[k], im_list[k]
        tx, ty = _apply_pipeline_once(vx, vy, coeffs[k], signs[k], conj_flags[k], i_pows[k], pipeline_id)
        rx += tx
        ry += ty
    rx, ry = _apply_global(rx, ry, g_conj_flag, g_i_pow, g_pipeline_id)
    if (rx, ry) != (x, y):
        return False

    return True

def validate_pre_global(t_num: int,
                        re_list: List[int],
                        im_list: List[int],
                        coeffs: List[int],
                        signs: List[int],
                        conj_flags: List[int],
                        i_pows: List[int],
                        pipeline_id: int,
                        ans_pair: Tuple[int, int]) -> bool:
    """
    Validate the pre-global sum S:
      - t_num in [3, 6]
      - lists length match; coefficients positive; signs in {-1,1}
      - at least two non-zero contributing terms
      - |x|, |y| <= 400 (allow a bit more range before global)
      - recompute S and ensure equality
    """
    if not (3 <= t_num <= 6):
        return False
    n = t_num
    if not (len(re_list) == len(im_list) == len(coeffs) == len(signs) == len(conj_flags) == len(i_pows) == n):
        return False
    for c in coeffs:
        if not isinstance(c, int) or c <= 0:
            return False
    for s in signs:
        if s not in (-1, 1):
            return False

    nonzero_terms = 0
    rx, ry = 0, 0
    for k in range(n):
        vx, vy = re_list[k], im_list[k]
        tx, ty = _apply_pipeline_once(vx, vy, coeffs[k], signs[k], conj_flags[k], i_pows[k], pipeline_id)
        if tx != 0 or ty != 0:
            nonzero_terms += 1
        rx += tx
        ry += ty
    if nonzero_terms < 2:
        return False

    x, y = ans_pair
    if abs(x) > 400 or abs(y) > 400:
        return False

    if (rx, ry) != (x, y):
        return False

    return True

def validate_uniqueness(t_num: int,
                        re_list: List[int],
                        im_list: List[int],
                        coeffs: List[int],
                        signs: List[int],
                        conj_flags: List[int],
                        i_pows: List[int],
                        pipeline_id: int,
                        g_i_pow: int,
                        g_conj_flag: int,
                        g_pipeline_id: int,
                        ans_pair: Tuple[int, int]) -> bool:
    """
    Cross-check uniqueness and correctness by recomputing via an alternative path.
    The deterministic data fully determines a unique answer; we verify both paths match.
    """
    x1, y1 = compute_expression(t_num, re_list, im_list, coeffs, signs, conj_flags, i_pows,
                                pipeline_id, g_i_pow, g_conj_flag, g_pipeline_id)
    x2, y2 = compute_expression_alt(t_num, re_list, im_list, coeffs, signs, conj_flags, i_pows,
                                    pipeline_id, g_i_pow, g_conj_flag, g_pipeline_id)
    if (x1, y1) != (x2, y2):
        return False
    if (x1, y1) != ans_pair:
        return False
    return True