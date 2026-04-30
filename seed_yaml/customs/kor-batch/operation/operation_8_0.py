# operation_8_0.py
import math
import re

def _largest_square_factor(n: int):
    """
    返回 (k, m)，使得 n = k^2 * m，m 为尽可能小的非平方因子部分。
    要求 n 为正整数。
    """
    if n <= 0:
        return 0, n
    root = int(math.isqrt(n))
    for t in range(root, 0, -1):
        sq = t * t
        if n % sq == 0:
            return t, n // sq
    return 1, n

def build_rule_text_v2(op1_coeff: int, op1_k: int, op1_mu: int, op3_gamma: int, op3_r: int) -> str:
    """
    生成规则文本说明，避免在 YAML 中调用内置函数。
    """
    return (
        '算子定义如下：① X①b 等于 根号(X 加上 t) 加上 ' + str(op1_coeff) + ' 倍的 b 的 ' + str(op1_k) + ' 次幂 再加上 ' + str(op1_mu) +
        '；② a②y 等于 根号a 乘以 y 并再乘以相应系数；③ y③d 等于 y 加上 ' + str(op3_gamma) + ' 倍的 d 的 ' + str(op3_r) + ' 次幂'
    )

def compute_expr1_latex_v2(a: int, b: int, c: int, d: int,
                           k_pow: int, coeff: int, scalar: int,
                           r_pow: int, gamma: int, mu: int, t_off: int) -> str:
    """
    计算 ((a①b)②(c③d)) 的 LaTeX 形式（不包含 [[ ]] 包裹）。
    规则：
      ①：X①b = sqrt(X + t_off) + coeff * b^k_pow + mu
      ②：x②y = sqrt(x) * y * scalar
      ③：y③d = y + gamma * d^r_pow

    对 ((a①b)②(c③d)):
      s1 = sqrt(a + t_off) + coeff * b^k_pow + mu           （生成时保证 sqrt(a + t_off) 为整数）
      y  = c + gamma * d^r_pow
      结果 = sqrt(s1) * y * scalar
    其中对 sqrt(s1) 作最大平方因子分解：令 s1 = K^2 * M，则 sqrt(s1) = K * sqrt(M)。
    若 M == 1 输出整数；否则输出 "coef\\sqrt{M}" 形式（coef、M 为正整数）。
    """
    # a + t_off 是完全平方，确保 ra 为整数
    ap = a + t_off
    if ap <= 0:
        return ''
    ra = math.isqrt(ap)
    s1 = ra + coeff * (b ** k_pow) + mu
    if s1 <= 0:
        # 不允许出现负数或 0 的被开方数（按构造应为正），防御处理
        return ''
    # 分解 s1
    K, M = _largest_square_factor(s1)
    y = c + gamma * (d ** r_pow)
    coef = K * y * scalar

    # 若整体系数为 0，结果直接为 0
    if coef == 0:
        return '0'

    if M == 1:
        return str(coef)
    if abs(coef) == 1:
        # 题面要求无显式的乘号，且不输出 1 的系数
        # 由于构造使 y>0、scalar>0，这里理论上 coef>0；保留健壮性
        sign = '-' if coef < 0 else ''
        return f'{sign}\\sqrt{{{M}}}'
    return f'{coef}\\sqrt{{{M}}}'

def solve_x_value_v2(a: int, b: int, d: int, result: int,
                     k_pow: int, coeff: int, scalar: int,
                     r_pow: int, gamma: int, mu: int, t_off: int) -> int:
    """
    已知：a②((X①b)③d) = result，解 X，且 X 为非负整数。
    规则：
      ①：X①b = sqrt(X + t_off) + coeff * b^k_pow + mu
      ②：a②y = sqrt(a) * y * scalar
      ③：y③d = y + gamma * d^r_pow

    推导（纯整数路径）：
      sqrt(a) * ( (sqrt(X + t_off) + coeff*b^k + mu) + gamma*d^r ) * scalar = result
      令 denom = sqrt(a) * scalar，需满足 result 能被 denom 整除
      则 s = result // denom - coeff*b^k - mu - gamma*d^r
      s >= 0 且为整数，X = s^2 - t_off
    返回整数 X（若不满足整除或 s < 0，返回 -1 以触发断言失败）。
    """
    if a <= 0:
        return -1
    sa_int = math.isqrt(a)  # a 是完全平方数
    denom = sa_int * scalar
    if denom == 0:
        return -1
    if result % denom != 0:
        return -1
    rhs0 = result // denom
    s = rhs0 - coeff * (b ** k_pow) - mu - gamma * (d ** r_pow)
    if s < 0:
        return -1
    X = s * s - t_off
    # 校验回代
    y_part = sa_int * (s + coeff * (b ** k_pow) + mu + gamma * (d ** r_pow)) * scalar
    if y_part != result:
        return -1
    return X

def compute_x1_value_v2(a: int, b: int, d: int, result: int,
                        k_pow: int, coeff: int, scalar: int,
                        r_pow: int, gamma: int, mu: int, t_off: int) -> int:
    """
    计算 (X①b)③d 的整数值，其中 X 由 solve_x_value_v2 解得。
      X①b = sqrt(X + t_off) + coeff*b^k + mu
      (X①b)③d = X①b + gamma*d^r
    若 X 不可得（返回 -1），则返回 -1 以便 ans_assertion 拒绝。
    """
    X = solve_x_value_v2(a, b, d, result, k_pow, coeff, scalar, r_pow, gamma, mu, t_off)
    if X < 0:
        return -1
    # 由构造保证 X + t_off 为完全平方
    sqrtX = math.isqrt(X + t_off)
    return sqrtX + coeff * (b ** k_pow) + mu + gamma * (d ** r_pow)

def is_unique_x_v2(a: int, b: int, d: int, result: int,
                   k_pow: int, coeff: int, scalar: int,
                   r_pow: int, gamma: int, mu: int, t_off: int) -> bool:
    """
    验证 X 的唯一性（纯整数路径）：
      denom = sqrt(a)*scalar，需 result % denom == 0
      s = result // denom - coeff*b^k - mu - gamma*d^r
      若 s >= 0，则候选 X0 = s^2 - t_off
      检查回代是否等于 result，并验证 s-1 与 s+1 不成立，从而唯一。
    """
    if a <= 0:
        return False
    sa_int = math.isqrt(a)
    denom = sa_int * scalar
    if denom == 0 or result % denom != 0:
        return False
    rhs0 = result // denom
    s = rhs0 - coeff * (b ** k_pow) - mu - gamma * (d ** r_pow)
    if s < 0:
        return False

    def lhs_from_s(s_local: int) -> int:
        return sa_int * (s_local + coeff * (b ** k_pow) + mu + gamma * (d ** r_pow)) * scalar

    # 主解检查
    f0 = lhs_from_s(s)
    if f0 != result:
        return False

    # 相邻检查
    for s_cand in (s - 1, s + 1):
        if s_cand >= 0:
            if lhs_from_s(s_cand) == result:
                return False
    return True

def format_is_valid_latex_v2(s: str) -> bool:
    """
    校验 Q1 的 LaTeX 答案格式合法性（内部内容，不含 [[ ]]）：
    - 允许两种形式：
      1) 纯整数：'123'
      2) 整数乘以根号：'123\\sqrt{456}' 或 '\\sqrt{456}'（系数为 1 的特殊情况）
    - 不允许英文引号（双引号/单引号）
    - 只允许数字、反斜杠、字母 sqrt、花括号以及乘法省略的格式
    """
    if s is None or not isinstance(s, str):
        return False
    # 禁止英文引号
    if ('"' in s) or ("'" in s):
        return False
    # 合法正则
    pattern_int = r'^[0-9]+$'
    pattern_sqrt = r'^\\sqrt\{[1-9][0-9]*\}$'
    pattern_coef_sqrt = r'^[1-9][0-9]*\\sqrt\{[1-9][0-9]*\}$'
    # 纯整数
    if re.fullmatch(pattern_int, s):
        return True
    # 根号类
    if re.fullmatch(pattern_sqrt, s):
        return True
    if re.fullmatch(pattern_coef_sqrt, s):
        return True
    return False

def wrap_brackets_v2(x) -> str:
    """
    将答案包装为 [[...]] 的字符串，内部不添加多余花括号或引号。
    """
    if isinstance(x, (int, float)):
        s = str(int(x)) if isinstance(x, int) or (isinstance(x, float) and x.is_integer()) else str(x)
    else:
        s = str(x)
    return f'[[{s}]]'

def strip_brackets_v2(s: str) -> str:
    """
    去除 [[...]] 的最外层包裹，若不符合包裹格式则原样返回。
    """
    if not isinstance(s, str):
        return s
    m = re.fullmatch(r'^\[\[([\s\S]*)\]\]$', s)
    if not m:
        return s
    return m.group(1)

def is_wrapped_v2(s: str) -> bool:
    """
    检查是否严格用 [[...]] 包裹。
    """
    if not isinstance(s, str):
        return False
    return re.fullmatch(r'^\[\[[\s\S]*\]\]$', s) is not None