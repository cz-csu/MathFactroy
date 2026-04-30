# operation_22_6.py
import math
import random

# -------------------------
# 基础格式化与取整
# -------------------------
def format_float(val: float) -> str:
    """
    将浮点数格式化为严格的六位小数字符串，规范负零。
    """
    s = f"{val:.6f}"
    return "0.000000" if s == "-0.000000" else s

def round6(val: float) -> float:
    """
    将浮点数四舍五入到六位小数并返回浮点值，避免题面与计算不一致。
    """
    return float(f"{val:.6f}")

def _equal6(a: float, b: float, tol: float = 5e-7) -> bool:
    """
    比较两数在六位小数层面的相等性，考虑到题面统一以六位小数给出。
    """
    return abs(round6(a) - round6(b)) <= tol

# -------------------------
# 结构随机与位读取
# -------------------------
def choose_mask(min_active: int, max_active: int) -> int:
    """
    在 3 位掩码空间内随机选择一个拥有给定区间内活跃位数量的掩码。
    有效位为 bit0, bit1, bit2。返回值范围 1..7。
    """
    if min_active < 1:
        min_active = 1
    if max_active > 3:
        max_active = 3
    k = random.randint(min_active, max_active)
    all_masks = [m for m in range(1, 8) if bin(m).count("1") == k]
    return random.choice(all_masks)

def get_bit(mask: int, idx: int) -> bool:
    """
    读取掩码的第 idx 位，返回布尔值。
    """
    return ((mask >> idx) & 1) == 1

# -------------------------
# 生成 ln 线索点，避免行列式过小
# -------------------------
def gen_ln_points():
    """
    拒绝采样生成两对 ln 线索点 (xL1, yL1), (xL2, yL2)，
    在六位小数层面保证 |xL1*yL2 - xL2*yL1| 足够大，提升反解稳定性。
    返回列表 [xL1, yL1, xL2, yL2]。
    """
    for _ in range(10000):
        xL1 = random.uniform(0.5, 2.5)
        yL1 = random.uniform(0.5, 2.5)
        xL2 = random.uniform(0.7, 2.7)
        yL2 = random.uniform(0.3, 2.3)
        # 用六位小数近似评估行列式稳定性
        x1r, y1r, x2r, y2r = round6(xL1), round6(yL1), round6(xL2), round6(yL2)
        det = x1r * y2r - x2r * y1r
        if abs(det) >= 0.1:
            return [x1r, y1r, x2r, y2r]
    # 兜底：退回到固定一组相对稳健的点（极低概率用到）
    return [1.000000, 1.000000, 2.000000, 0.700000]

# -------------------------
# f, g, h 数值计算
# -------------------------
def compute_f_value(
    a: int,
    p: int,
    q: int,
    n_pow: int,
    m_pow: int,
    u: int,
    t: int,
    x: float,
    y: float,
    use_ln_f: bool,
    use_poly_f: bool,
    use_exp_f: bool,
    exp_on_x_f: bool,
) -> float:
    """
    计算 f(x, y)：
      若 use_ln_f 为真，含 ln(p*x + q*y)
      若 use_poly_f 为真，含 a * x^n_pow * y^m_pow
      若 use_exp_f 为真，含 u * exp(-t * var)，其中 var 为 x 或 y 由 exp_on_x_f 决定
    """
    val = 0.0
    if use_ln_f:
        arg = p * x + q * y
        if arg <= 0:
            raise ValueError("ln 项的自变量必须为正：p*x + q*y > 0")
        val += math.log(arg)
    if use_poly_f:
        val += a * (x ** n_pow) * (y ** m_pow)
    if use_exp_f:
        var = x if exp_on_x_f else y
        val += u * math.exp(-t * var)
    return val

def compute_g_value(
    b: int,
    c: int,
    x: float,
    y: float,
    use_cos: bool,
    include_exp_g: bool,
    exp_on_x_g: bool,
) -> float:
    """
    计算 g(x, y)：
      三角部分：cos(c*y) 或 sin(c*y) 由 use_cos 决定（自变量为弧度）
      指数部分：若 include_exp_g 为真，乘以 exp(-b * var)，var 由 exp_on_x_g 决定为 x 或 y
    """
    trig_val = math.cos(c * y) if use_cos else math.sin(c * y)
    if include_exp_g:
        var = x if exp_on_x_g else y
        return math.exp(-b * var) * trig_val
    else:
        return trig_val

def compute_h_value(
    a: int,
    b: int,
    p: int,
    q: int,
    c: int,
    n_pow: int,
    m_pow: int,
    u: int,
    t: int,
    x: float,
    y: float,
    use_ln_f: bool,
    use_poly_f: bool,
    use_exp_f: bool,
    exp_on_x_f: bool,
    use_cos: bool,
    include_exp_g: bool,
    exp_on_x_g: bool,
) -> float:
    """
    计算逐点乘积 h(x, y) = f(x, y) * g(x, y)
    """
    f_val = compute_f_value(a, p, q, n_pow, m_pow, u, t, x, y, use_ln_f, use_poly_f, use_exp_f, exp_on_x_f)
    g_val = compute_g_value(b, c, x, y, use_cos, include_exp_g, exp_on_x_g)
    return f_val * g_val

def compute_fg_value(
    a: int,
    b: int,
    p: int,
    q: int,
    c: int,
    n_pow: int,
    m_pow: int,
    u: int,
    t: int,
    x: float,
    y: float,
    use_ln_f: bool,
    use_poly_f: bool,
    use_exp_f: bool,
    exp_on_x_f: bool,
    use_cos: bool,
    include_exp_g: bool,
    exp_on_x_g: bool,
):
    """
    同时计算 f(x, y) 与 g(x, y)，用于外部合成脚本的依赖导入。
    返回值为二元组 (f_val, g_val)。
    """
    f_val = compute_f_value(a, p, q, n_pow, m_pow, u, t, x, y, use_ln_f, use_poly_f, use_exp_f, exp_on_x_f)
    g_val = compute_g_value(b, c, x, y, use_cos, include_exp_g, exp_on_x_g)
    return (f_val, g_val)

# -------------------------
# 线索用的基础计算
# -------------------------
def compute_ln_combo(p: int, q: int, x: float, y: float) -> float:
    """
    计算 p*x + q*y
    """
    return p * x + q * y

def compute_poly_val(a: int, x: float, y: float, n_pow: int, m_pow: int) -> float:
    """
    计算 a * x^n_pow * y^m_pow
    """
    return a * (x ** n_pow) * (y ** m_pow)

def compute_exp_term(u: int, t: int, v: float) -> float:
    """
    计算 u * exp(-t * v)
    """
    return u * math.exp(-t * v)

def compute_trig_val(c: int, y: float, use_cos: bool) -> float:
    """
    计算 cos(c*y) 或 sin(c*y)，自变量为弧度
    """
    return math.cos(c * y) if use_cos else math.sin(c * y)

def compute_g_ratio(b: int, v1: float, v2: float) -> float:
    """
    计算指数部分之比 g_ratio = exp(-b*v1) / exp(-b*v2)
    """
    return math.exp(-b * v1) / math.exp(-b * v2)

def compute_g_ratio_full(
    b: int,
    c: int,
    x: float,
    y1: float,
    y2: float,
    use_cos: bool,
    include_exp_g: bool,
    exp_on_x_g: bool,
) -> float:
    """
    按 g 的完整定义计算比值 g(x, y1) / g(x, y2)，用于题面展示的比值线索与唯一性反解一致。
    """
    g1 = compute_g_value(b, c, x, y1, use_cos, include_exp_g, exp_on_x_g)
    g2 = compute_g_value(b, c, x, y2, use_cos, include_exp_g, exp_on_x_g)
    return g1 / g2

# -------------------------
# 为 exp_on_x_g 为 False 时，构造两个 y 值
# -------------------------
def trig_equal_pair_y1(c: int, use_cos: bool) -> float:
    """
    返回第一对 y 值中的 y1，范围 (0.2, 0.8)，保证正数。
    """
    base = random.uniform(0.2, 0.8)
    return base

def trig_equal_pair_y2(c: int, use_cos: bool, y1: float) -> float:
    """
    给定 y1，返回另一 y2 值；适度偏移以增强分辨率。
    """
    delta = random.uniform(0.3, 0.9)
    return y1 + delta

# -------------------------
# 工具：中文序号
# -------------------------
def _cn_index(i: int) -> str:
    mapping = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八", 9: "九", 10: "十"}
    if i in mapping:
        return mapping[i]
    tens = i // 10
    ones = i % 10
    base = "十" if tens == 1 else f"{mapping.get(tens, str(tens))}十"
    return base if ones == 0 else f"{base}{mapping.get(ones, str(ones))}"

# -------------------------
# 结构性文本：f 与 g 的结构描述
# -------------------------
def build_f_structure(use_ln_f: bool, use_poly_f: bool, use_exp_f: bool, exp_on_x_f: bool, n_pow: int, m_pow: int) -> str:
    """
    根据结构开关生成 f 的中文结构描述，不含英文引号。
    """
    parts = []
    if use_ln_f:
        parts.append("包含 ln 项 其自变量为 p 乘以 x 加 q 乘以 y")
    if use_poly_f:
        parts.append(f"包含多项式项 形式为 a 乘以 x 的 {n_pow} 次幂 乘以 y 的 {m_pow} 次幂")
    if use_exp_f:
        var = "x" if exp_on_x_f else "y"
        parts.append(f"包含指数项 形式为 u 乘以 e 的负 t 乘以 {var}")
    if not parts:
        return "不包含任何项"
    return " 与 ".join(parts)

def build_g_structure(use_cos: bool, include_exp_g: bool, exp_on_x_g: bool) -> str:
    """
    根据结构开关生成 g 的中文结构描述，不含英文引号。
    """
    trig_name = "cos" if use_cos else "sin"
    base = f"三角部分为 {trig_name} c 乘以 y"
    if include_exp_g:
        var = "x" if exp_on_x_g else "y"
        return f"{base} 并乘以 e 的负 b 乘以 {var}"
    else:
        return f"{base} 不包含指数乘子"

# -------------------------
# 线索文本拼接（动态编号，统一六位小数）
# -------------------------
def build_clues_desc(
    use_ln_f: bool,
    use_poly_f: bool,
    use_exp_f: bool,
    use_cos: bool,
    include_exp_g: bool,
    exp_on_x_f: bool,
    exp_on_x_g: bool,
    # ln 线索（均为 fixed）
    xL1: float, yL1: float, s_ln1: float,
    xL2: float, yL2: float, s_ln2: float,
    # 多项式线索（fixed）
    xP1: float, yP1: float, poly_val1: float,
    # f 的指数线索（fixed）
    vE1: float, vE2: float, exp_f_val1: float, exp_f_val2: float,
    # 三角线索（fixed）
    yT1: float, yT2: float, trig_val1: float, trig_val2: float,
    # g 的比值线索（fixed）
    g_ratio: float,
    Yg: float, xg1: float, xg2: float, Xg_fix: float, yg1: float, yg2: float
) -> str:
    """
    按结构开关拼接可读的校准线索文本，动态编号，所有数值均按六位小数格式展示。
    """
    parts = []
    idx = 0

    # ln 线索
    if use_ln_f:
        idx += 1
        parts.append(f"线索{_cn_index(idx)} 在点 x 等于 {format_float(xL1)} y 等于 {format_float(yL1)} 时 p 乘以 x 加 q 乘以 y 的值为 {format_float(s_ln1)}")
        idx += 1
        parts.append(f"线索{_cn_index(idx)} 在点 x 等于 {format_float(xL2)} y 等于 {format_float(yL2)} 时 p 乘以 x 加 q 乘以 y 的值为 {format_float(s_ln2)}")

    # 多项式线索
    if use_poly_f:
        idx += 1
        parts.append(f"线索{_cn_index(idx)} 在点 x 等于 {format_float(xP1)} y 等于 {format_float(yP1)} 时单项式项的数值为 {format_float(poly_val1)}")

    # f 的指数线索
    if use_exp_f:
        var_txt = "x" if exp_on_x_f else "y"
        idx += 1
        parts.append(f"线索{_cn_index(idx)} 指数项以 {var_txt} 为自变量 在自变量取值为 {format_float(vE1)} 与 {format_float(vE2)} 时的数值分别为 {format_float(exp_f_val1)} 与 {format_float(exp_f_val2)}")

    # 三角线索（g 的三角部分始终存在）
    trig_name = "cos" if use_cos else "sin"
    idx += 1
    parts.append(f"线索{_cn_index(idx)} 三角部分为 {trig_name} c 乘以 y 在 y 等于 {format_float(yT1)} 与 y 等于 {format_float(yT2)} 时的数值分别为 {format_float(trig_val1)} 与 {format_float(trig_val2)}")

    # g 的比值线索（仅当包含指数乘子时提供）
    if include_exp_g:
        idx += 1
        if exp_on_x_g:
            parts.append(f"线索{_cn_index(idx)} 在 y 固定为 {format_float(Yg)} 时 g 在 x 等于 {format_float(xg1)} 与 x 等于 {format_float(xg2)} 的数值之比为 {format_float(g_ratio)}")
        else:
            parts.append(f"线索{_cn_index(idx)} 在 x 固定为 {format_float(Xg_fix)} 时 g 在 y 等于 {format_float(yg1)} 与 y 等于 {format_float(yg2)} 的数值之比为 {format_float(g_ratio)}")

    return " ".join(parts)

# -------------------------
# 参数范围说明文本
# -------------------------
def build_param_info() -> str:
    """
    返回参数范围与类型说明的固定文本，强调计算采用题面六位小数值。
    """
    return (
        "参数范围说明 所有系数与相关参数均为正整数 其中 a 取 1 到 6 p 与 q 取 1 到 3 "
        "u 取 1 到 4 t 取 1 到 3 b 取 1 到 4 c 取 1 到 3 "
        "题面所给的一切取值点均为正实数 "
        "所有计算以题面所示六位小数取值为准 "
        "三角函数自变量以弧度计 "
        "仅当相应结构包含在函数中时这些参数才会生效"
    )

# -------------------------
# 唯一解校验模块（统一使用题面六位小数值）
# -------------------------
def ensure_unique(
    # 定义域参数（用于校验范围）
    a: int, b: int, p: int, q: int, c: int, n_pow: int, m_pow: int, u: int, t: int,
    use_ln_f: bool, use_poly_f: bool, use_exp_f: bool, use_cos: bool, include_exp_g: bool, exp_on_x_f: bool, exp_on_x_g: bool,
    # 目标点（fixed）
    x0: float, y0: float,
    # ln 线索（fixed）
    xL1: float, yL1: float, s_ln1: float,
    xL2: float, yL2: float, s_ln2: float,
    # 多项式线索（fixed）
    xP1: float, yP1: float, poly_val1: float,
    # f 指数线索（fixed）
    vE1: float, vE2: float, exp_f_val1: float, exp_f_val2: float,
    # 三角线索（fixed）
    yT1: float, yT2: float, trig_val1: float, trig_val2: float,
    # g 比值线索（fixed）
    g_ratio: float,
    Yg: float, xg1: float, xg2: float, Xg_fix: float, yg1: float, yg2: float
) -> bool:
    """
    使用线索的六位小数值反解参数并判定唯一性（完全使用六位小数一致性校验）。
    返回 True 当且仅当存在唯一一组整数参数与题内开关一致，且该组与实际生成参数相同。
    """
    # 1) 反解 p, q（六位小数枚举）
    if use_ln_f:
        pqs = []
        for P in range(1, 4):
            for Q in range(1, 4):
                s1 = round6(P * xL1 + Q * yL1)
                s2 = round6(P * xL2 + Q * yL2)
                if _equal6(s1, s_ln1) and _equal6(s2, s_ln2):
                    pqs.append((P, Q))
        if len(pqs) != 1:
            return False
        p_int, q_int = pqs[0]
        # 目标点 ln 自变量正性
        if p_int * x0 + q_int * y0 <= 0:
            return False
    else:
        p_int, q_int = p, q

    # 2) 反解 a（六位小数枚举）
    if use_poly_f:
        a_cands = []
        denom = (xP1 ** n_pow) * (yP1 ** m_pow)
        for A in range(1, 7):
            val = round6(A * denom)
            if _equal6(val, poly_val1):
                a_cands.append(A)
        if len(a_cands) != 1:
            return False
        a_int = a_cands[0]
    else:
        a_int = a

    # 3) 反解 t, u（六位小数枚举）
    if use_exp_f:
        tu_cands = []
        for T in range(1, 4):
            for U in range(1, 5):
                v1 = round6(U * math.exp(-T * vE1))
                v2 = round6(U * math.exp(-T * vE2))
                if _equal6(v1, exp_f_val1) and _equal6(v2, exp_f_val2):
                    tu_cands.append((T, U))
        if len(tu_cands) != 1:
            return False
        t_int, u_int = tu_cands[0]
    else:
        t_int, u_int = t, u

    # 4) 反解 c（六位小数枚举）
    c_cands = []
    for C in range(1, 4):
        v1 = compute_trig_val(C, yT1, use_cos)
        v2 = compute_trig_val(C, yT2, use_cos)
        if _equal6(round6(v1), trig_val1) and _equal6(round6(v2), trig_val2):
            c_cands.append(C)
    if len(c_cands) != 1:
        return False
    c_int = c_cands[0]

    # 5) 反解 b（六位小数枚举，仅当 include_exp_g 为真）
    if include_exp_g:
        b_cands = []
        for B in range(1, 5):
            if exp_on_x_g:
                r = round6(math.exp(-B * xg1) / math.exp(-B * xg2))
            else:
                g1 = compute_g_value(B, c_int, Xg_fix, yg1, use_cos, True, False)
                g2 = compute_g_value(B, c_int, Xg_fix, yg2, use_cos, True, False)
                # 避免零除
                if abs(g2) < 1e-12:
                    continue
                r = round6(g1 / g2)
            if _equal6(r, g_ratio):
                b_cands.append(B)
        if len(b_cands) != 1:
            return False
        b_int = b_cands[0]
    else:
        b_int = b

    # 6) 与题内实际参数一致性校验
    if use_ln_f and (p_int != p or q_int != q):
        return False
    if use_poly_f and (a_int != a):
        return False
    if use_exp_f and (t_int != t or u_int != u):
        return False
    if c_int != c:
        return False
    if include_exp_g and b_int != b:
        return False

    return True