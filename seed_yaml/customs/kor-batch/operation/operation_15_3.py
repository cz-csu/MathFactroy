# operation_15_9.py
# 自定义算子文件：为 YAML 中的 custom_operator 提供实现，支持随机规则、前置變換與偏置線索
import random

# ------------------------------
# 基础函数：g 与系数计算
# ------------------------------
def g_value(x, alpha, beta, gamma, deg):
    """
    统一计算 g(x) = alpha * x^deg + beta * x + gamma
    deg ∈ {1, 2}
    """
    return alpha * (x ** deg) + beta * x + gamma

def _is_A_branch(y, rule):
    """
    依据 rule 判定 y 属于 A 分支还是 B 分支
    rule = {'type': 'sign_thresh', 'T': int} 或 {'type': 'parity'}
    返回 True 表示 A 分支，False 表示 B 分支
    """
    t = rule['type']
    if t == 'sign_thresh':
        T = rule['T']
        return y >= T
    elif t == 'parity':
        # 偶数归 A，奇数归 B
        return (y % 2 == 0)
    # 默认使用阈值 0
    return y >= 0

def _coeff_value(y, is_A, kA, pA, kB, pB, r_k1, r_k0):
    """
    按分支计算 h 的线性系数（不含 a 或 b），返回整数。
    先应用前置變換 r(y)=r_k1*y+r_k0，再取 |r(y)|^p。
    A 分支: kA * |r(y)|^pA
    B 分支: kB * |r(y)|^pB
    """
    ry = r_k1 * y + r_k0
    absy = abs(ry)
    if is_A:
        return kA * (absy ** pA)
    else:
        return kB * (absy ** pB)

def _clue_terms_coeffs(y_list, terms, rule, kA, pA, kB, pB, r_k1, r_k0):
    """
    对给定的一组线索项构造二元一次方程的系数 (A, B)：
    terms: 列表 [(idx, weight, sign)], sign ∈ {'+', '-'}
           idx ∈ {0,1,2} 对应 y1,y2,y3
    基于每个 y 的分支与前置變換 r(y) 计算系数，考虑符号为 '+' 或 '-'：
      若 y 属 A 分支 -> 加权贡献到 A 系数
      若 y 属 B 分支 -> 加权贡献到 B 系数
    返回 (A, B)
    """
    A, B = 0, 0
    for (idx, w, sgn) in terms:
        y = y_list[idx]
        isA = _is_A_branch(y, rule)
        base = _coeff_value(y, isA, kA, pA, kB, pB, r_k1, r_k0)
        mul = w if sgn == '+' else -w
        if isA:
            A += mul * base
        else:
            B += mul * base
    return A, B

def _clue_anchor_offset(y_list, terms, rule, u_anchor, v_anchor):
    """
    计算线索的偏置量：countA * u_anchor - countB * v_anchor
    对每个线索项，依据原始 y 的分支判定 A 或 B，符号与权重不影响偏置计数。
    """
    countA, countB = 0, 0
    for (idx, _w, _sgn) in terms:
        y = y_list[idx]
        if _is_A_branch(y, rule):
            countA += 1
        else:
            countB += 1
    return countA * u_anchor - countB * v_anchor

def _solve_ab_from_equations(A1, B1, A2, B2, S1_adj, S2_adj):
    """
    二元一次方程组（已将偏置量从右端 S 中扣除）：
      A1*a + B1*b = S1_adj
      A2*a + B2*b = S2_adj
    行列式 det = A1*B2 - A2*B1
    det != 0 且整除时唯一解为整数：
      a = (S1_adj*B2 - S2_adj*B1) / det
      b = (A1*S2_adj - A2*S1_adj) / det
    返回 (a, b, det)
    """
    det = A1 * B2 - A2 * B1
    if det == 0:
        return None, None, 0
    num_a = S1_adj * B2 - S2_adj * B1
    num_b = A1 * S2_adj - A2 * S1_adj
    if num_a % det != 0 or num_b % det != 0:
        return None, None, det
    a = num_a // det
    b = num_b // det
    return a, b, det

def _count_unique_solutions(A1, B1, A2, B2, S1, S2, offset1, offset2, a_upper, b_upper):
    """
    在正整数范围 1..a_upper 与 1..b_upper 内枚举，统计满足两方程的解个数。
    需按偏置调整右端：
      A1*a + B1*b = S1 - offset1
      A2*a + B2*b = S2 - offset2
    """
    S1_adj = S1 - offset1
    S2_adj = S2 - offset2
    cnt = 0
    for a in range(1, a_upper + 1):
        lhs1 = S1_adj - A1 * a
        if B1 == 0:
            if lhs1 != 0:
                continue
            for b in range(1, b_upper + 1):
                if A2 * a + B2 * b == S2_adj:
                    cnt += 1
        else:
            if lhs1 % B1 != 0:
                continue
            b = lhs1 // B1
            if 1 <= b <= b_upper and (A2 * a + B2 * b == S2_adj):
                cnt += 1
    return cnt

# ------------------------------
# 文本生成辅助
# ------------------------------
def _format_term_text(xval, weight, sign):
    """
    生成单项文本，如：
      '+' 且 weight=1 -> "h(x)"
      '+' 且 weight=2 -> "2⋅h(x)"
      '-' 且 weight=1 -> "減 h(x)"
      '-' 且 weight=2 -> "減 2⋅h(x)"
    注意：不使用英文引号与花括号
    """
    base = f"{weight}⋅h({xval})" if weight != 1 else f"h({xval})"
    if sign == '+':
        return base
    else:
        return f"減 {base}"

def _join_terms_text(terms_text):
    """
    将多项用 ' 加 ' 连接，并将内部已带 '減' 的项直接拼接。
    例如：["h(3)", "2⋅h(-1)", "減 h(5)"] -> "h(3) 加 2⋅h(-1) 減 h(5)"
    """
    if not terms_text:
        return ""
    res = []
    for i, t in enumerate(terms_text):
        if i == 0:
            res.append(t)
        else:
            if t.startswith("減 "):
                res.append(t)
            else:
                res.append(f"加 {t}")
    return " ".join(res)

def _fmt_plus_minus(val):
    """
    返回 "+ c" 或 "- c"，c 为正整数的文本
    """
    if val >= 0:
        return f"+ {val}"
    else:
        return f"- {abs(val)}"

def _rule_text(rule, kA, pA, kB, pB, r_k1, r_k0, u_anchor, v_anchor):
    """
    生成 f 的规则说明文本，清楚说明分支、前置變換与偏置：
    """
    if rule['type'] == 'sign_thresh':
        T = rule['T']
        head = f"分支規則 當 y 大於等於 {T} 時屬於 A 分支 當 y 小於 {T} 時屬於 B 分支"
    else:
        head = "分支規則 當 y 為偶數時屬於 A 分支 當 y 為奇數時屬於 B 分支"
    r_tail = _fmt_plus_minus(r_k0)
    tail = (
        f"前置變換 r(y)={r_k1}⋅y {r_tail} A 分支計算 f(y)=a⋅{kA}⋅|r(y)|^{pA} "
        f"B 分支計算 f(y)=b⋅{kB}⋅|r(y)|^{pB} "
        f"偏置規則 偏置量等於 A 分支項個數乘以 {u_anchor} 減去 B 分支項個數乘以 {v_anchor}"
    )
    return f"{head} {tail}"

def _g_text(alpha, beta, gamma, deg):
    """
    生成 g 的显示文本，按符号美化：
      例如：g(x)= 2⋅x^2 - 3⋅x + 1
    若某项系数为 0 则省略该项。deg=1 显示為 alpha⋅x
    """
    parts = []
    if alpha != 0:
        if deg == 2:
            parts.append(f"{alpha}⋅x^2")
        else:
            parts.append(f"{alpha}⋅x")
    if beta != 0:
        if not parts:
            parts.append(f"{beta}⋅x")
        else:
            parts.append(f"{'+ ' + str(beta) + '⋅x' if beta > 0 else '- ' + str(abs(beta)) + '⋅x'}")
    if gamma != 0:
        if not parts:
            parts.append(f"{gamma}")
        else:
            parts.append(f"{'+ ' + str(gamma) if gamma > 0 else '- ' + str(abs(gamma))}")
    if not parts:
        parts = ["0"]
    return "g(x)=" + " ".join(parts)

# ------------------------------
# h 值与 S 值计算
# ------------------------------
def _h_value(y, a, b, rule, kA, pA, kB, pB, r_k1, r_k0):
    """
    计算 h(y) = f(y) 的数值：
      若 y 属 A 分支: a * (kA * |r(y)|^pA)
      若 y 属 B 分支: b * (kB * |r(y)|^pB)
    """
    isA = _is_A_branch(y, rule)
    c = _coeff_value(y, isA, kA, pA, kB, pB, r_k1, r_k0)
    return (a * c) if isA else (b * c)

def _compute_S_from_terms(y_list, terms, a_true, b_true, rule, kA, pA, kB, pB, r_k1, r_k0, u_anchor, v_anchor):
    """
    按线索项计算 S 值：加权和考虑符号，并叠加偏置量。
    terms: [(idx, w, sgn)]
    """
    total = 0
    for (idx, w, sgn) in terms:
        val = _h_value(y_list[idx], a_true, b_true, rule, kA, pA, kB, pB, r_k1, r_k0)
        total += (w * val) if sgn == '+' else (-w * val)
    offset = _clue_anchor_offset(y_list, terms, rule, u_anchor, v_anchor)
    return total + offset

# ------------------------------
# 随机构造题目实例
# ------------------------------
def build_instance(a_upper, b_upper, coef_bound, x_bound):
    """
    随机构造题目实例，保证：
    - 至少两个分支均出现（依据所选规则）；
    - 两线索生成非奇异系数矩阵；
    - 在 1..a_upper 与 1..b_upper 范围内唯一正整数解；
    返回字典，包含：
      g_alpha, g_beta, g_gamma, g_deg,
      x1, x2, x3, xq,
      rule_type, T(若为阈值规则),
      kA, pA, kB, pB,
      r_k1, r_k0,
      u_anchor, v_anchor,
      clue1_terms, clue2_terms, clue_text1, clue_text2,
      S1, S2,
      a_true, b_true, a_upper, b_upper,
      f_text, g_text
    """
    assert a_upper >= 2 and b_upper >= 2 and coef_bound >= 1 and x_bound >= 2
    pool = [i for i in range(-x_bound, x_bound + 1) if i != 0]
    while True:
        deg = random.choice([1, 2])
        alpha = random.randint(0, coef_bound)
        beta = random.randint(-2 * coef_bound, 2 * coef_bound)
        gamma = random.randint(-2 * coef_bound, 2 * coef_bound)
        if alpha == 0 and beta == 0 and gamma == 0:
            continue

        x1, x2, x3 = random.sample(pool, 3)
        xq = random.choice([i for i in range(-x_bound, x_bound + 1)])

        y1 = g_value(x1, alpha, beta, gamma, deg)
        y2 = g_value(x2, alpha, beta, gamma, deg)
        y3 = g_value(x3, alpha, beta, gamma, deg)
        y_list = [y1, y2, y3]

        if random.random() < 0.5:
            T = random.randint(-coef_bound, coef_bound)
            rule = {'type': 'sign_thresh', 'T': T}
        else:
            rule = {'type': 'parity'}

        flags = [_is_A_branch(y, rule) for y in y_list]
        if not (any(flags) and not all(flags)):
            continue

        pA = random.choice([1, 2])
        pB = random.choice([1, 2])
        kA = random.randint(1, coef_bound)
        kB = random.randint(1, coef_bound)

        # 前置變換參數
        r_k1 = random.randint(1, coef_bound)  # 非零，避免退化
        r_k0 = random.randint(-coef_bound, coef_bound)

        # 偏置常數（至少一個非零）
        u_anchor = random.randint(0, coef_bound)
        v_anchor = random.randint(0, coef_bound)
        if (u_anchor + v_anchor) == 0:
            continue

        # 随机线索项（2~3项）
        def rand_terms():
            num = random.choice([2, 3])
            idxs = random.sample([0, 1, 2], num)
            terms = []
            for i in idxs:
                w = random.choice([1, 2])
                s = random.choice(['+', '-'])
                terms.append((i, w, s))
            return terms

        clue1_terms = rand_terms()
        clue2_terms = rand_terms()

        A1, B1 = _clue_terms_coeffs(y_list, clue1_terms, rule, kA, pA, kB, pB, r_k1, r_k0)
        A2, B2 = _clue_terms_coeffs(y_list, clue2_terms, rule, kA, pA, kB, pB, r_k1, r_k0)
        if (A1 == 0 and B1 == 0) or (A2 == 0 and B2 == 0):
            continue

        a_true = random.randint(1, a_upper)
        b_true = random.randint(1, b_upper)

        S1 = _compute_S_from_terms(y_list, clue1_terms, a_true, b_true, rule, kA, pA, kB, pB, r_k1, r_k0, u_anchor, v_anchor)
        S2 = _compute_S_from_terms(y_list, clue2_terms, a_true, b_true, rule, kA, pA, kB, pB, r_k1, r_k0, u_anchor, v_anchor)

        # 偏置修正后求解
        offset1 = _clue_anchor_offset(y_list, clue1_terms, rule, u_anchor, v_anchor)
        offset2 = _clue_anchor_offset(y_list, clue2_terms, rule, u_anchor, v_anchor)
        a_sol, b_sol, det = _solve_ab_from_equations(A1, B1, A2, B2, S1 - offset1, S2 - offset2)
        if det == 0:
            continue
        if a_sol is None or b_sol is None:
            continue

        uniq_cnt = _count_unique_solutions(A1, B1, A2, B2, S1, S2, offset1, offset2, a_upper, b_upper)
        if uniq_cnt != 1:
            continue
        if a_sol != a_true or b_sol != b_true:
            continue

        ftext = _rule_text(rule, kA, pA, kB, pB, r_k1, r_k0, u_anchor, v_anchor)
        gtext = _g_text(alpha, beta, gamma, deg)

        def terms_text(terms):
            ts = []
            for (idx, w, s) in terms:
                xv = [x1, x2, x3][idx]
                ts.append(_format_term_text(xv, w, s))
            return _join_terms_text(ts)

        clue_text1 = f"{terms_text(clue1_terms)} 等於 {S1}"
        clue_text2 = f"{terms_text(clue2_terms)} 等於 {S2}"

        d = {
            'g_alpha': alpha, 'g_beta': beta, 'g_gamma': gamma, 'g_deg': deg,
            'x1': x1, 'x2': x2, 'x3': x3, 'xq': xq,
            'S1': S1, 'S2': S2,
            'a_true': a_true, 'b_true': b_true,
            'a_upper': a_upper, 'b_upper': b_upper,
            'rule_type': rule['type'],
            'T': rule.get('T', 0),
            'kA': kA, 'pA': pA, 'kB': kB, 'pB': pB,
            'r_k1': r_k1, 'r_k0': r_k0,
            'u_anchor': u_anchor, 'v_anchor': v_anchor,
            'clue1_terms': clue1_terms,
            'clue2_terms': clue2_terms,
            'clue_text1': clue_text1,
            'clue_text2': clue_text2,
            'f_text': ftext,
            'g_text': gtext
        }
        return d

# ------------------------------
# 通用字典取值
# ------------------------------
def get_field(d, key):
    return d[key]

# ------------------------------
# 解答函数：依据实例求 a,b 与 h(xq)
# ------------------------------
def solve_answer(instance):
    """
    依据题面条件（随机 g、分支規則、前置變換與偏置線索）还原 a、b，并计算 h(xq)。
    返回列表 [a, b, h_xq]
    """
    alpha = instance['g_alpha']
    beta  = instance['g_beta']
    gamma = instance['g_gamma']
    deg   = instance['g_deg']
    x1, x2, x3, xq = instance['x1'], instance['x2'], instance['x3'], instance['xq']
    S1, S2 = instance['S1'], instance['S2']
    rule = {'type': instance['rule_type']}
    if rule['type'] == 'sign_thresh':
        rule['T'] = instance['T']
    kA, pA = instance['kA'], instance['pA']
    kB, pB = instance['kB'], instance['pB']
    r_k1, r_k0 = instance['r_k1'], instance['r_k0']
    u_anchor, v_anchor = instance['u_anchor'], instance['v_anchor']
    clue1_terms = instance['clue1_terms']
    clue2_terms = instance['clue2_terms']

    y1 = g_value(x1, alpha, beta, gamma, deg)
    y2 = g_value(x2, alpha, beta, gamma, deg)
    y3 = g_value(x3, alpha, beta, gamma, deg)
    y_list = [y1, y2, y3]

    A1, B1 = _clue_terms_coeffs(y_list, clue1_terms, rule, kA, pA, kB, pB, r_k1, r_k0)
    A2, B2 = _clue_terms_coeffs(y_list, clue2_terms, rule, kA, pA, kB, pB, r_k1, r_k0)

    offset1 = _clue_anchor_offset(y_list, clue1_terms, rule, u_anchor, v_anchor)
    offset2 = _clue_anchor_offset(y_list, clue2_terms, rule, u_anchor, v_anchor)

    a_sol, b_sol, det = _solve_ab_from_equations(A1, B1, A2, B2, S1 - offset1, S2 - offset2)
    if det == 0 or a_sol is None or b_sol is None or a_sol <= 0 or b_sol <= 0:
        return [0, 0, 0]

    yq = g_value(xq, alpha, beta, gamma, deg)
    h_xq = _h_value(yq, a_sol, b_sol, rule, kA, pA, kB, pB, r_k1, r_k0)
    return [a_sol, b_sol, h_xq]

# ------------------------------
# 唯一性验证
# ------------------------------
def verify_unique(instance, ans_list):
    """
    验证：
    - ans_list 为长度为 3 的列表；
    - 唯一性枚举检查通过（考虑偏置量修正）；
    - 与真值一致；
    - 方程等式成立（包含偏置量）；
    - 第三项等于依据求得 a、b 计算的 h(xq)。
    返回布尔值用于 YAML 的 ans_assertion。
    """
    if not isinstance(ans_list, list) or len(ans_list) != 3:
        return False
    a_sol, b_sol, h_xq_ans = ans_list
    if not isinstance(a_sol, int) or not isinstance(b_sol, int) or not isinstance(h_xq_ans, int):
        return False

    alpha = instance['g_alpha']
    beta  = instance['g_beta']
    gamma = instance['g_gamma']
    deg   = instance['g_deg']
    x1, x2, x3, xq = instance['x1'], instance['x2'], instance['x3'], instance['xq']
    S1, S2 = instance['S1'], instance['S2']
    a_upper, b_upper = instance['a_upper'], instance['b_upper']
    a_true, b_true = instance['a_true'], instance['b_true']
    rule = {'type': instance['rule_type']}
    if rule['type'] == 'sign_thresh':
        rule['T'] = instance['T']
    kA, pA = instance['kA'], instance['pA']
    kB, pB = instance['kB'], instance['pB']
    r_k1, r_k0 = instance['r_k1'], instance['r_k0']
    u_anchor, v_anchor = instance['u_anchor'], instance['v_anchor']
    clue1_terms = instance['clue1_terms']
    clue2_terms = instance['clue2_terms']

    y1 = g_value(x1, alpha, beta, gamma, deg)
    y2 = g_value(x2, alpha, beta, gamma, deg)
    y3 = g_value(x3, alpha, beta, gamma, deg)
    y_list = [y1, y2, y3]

    A1, B1 = _clue_terms_coeffs(y_list, clue1_terms, rule, kA, pA, kB, pB, r_k1, r_k0)
    A2, B2 = _clue_terms_coeffs(y_list, clue2_terms, rule, kA, pA, kB, pB, r_k1, r_k0)

    offset1 = _clue_anchor_offset(y_list, clue1_terms, rule, u_anchor, v_anchor)
    offset2 = _clue_anchor_offset(y_list, clue2_terms, rule, u_anchor, v_anchor)

    uniq_cnt = _count_unique_solutions(A1, B1, A2, B2, S1, S2, offset1, offset2, a_upper, b_upper)
    if uniq_cnt != 1:
        return False
    if a_sol != a_true or b_sol != b_true:
        return False
    # 方程验证（包含偏置量）
    if A1 * a_sol + B1 * b_sol + offset1 != S1:
        return False
    if A2 * a_sol + B2 * b_sol + offset2 != S2:
        return False
    # 验证第三项 h(xq)
    yq = g_value(xq, alpha, beta, gamma, deg)
    h_xq_true = _h_value(yq, a_sol, b_sol, rule, kA, pA, kB, pB, r_k1, r_k0)
    if h_xq_true != h_xq_ans:
        return False
    return True