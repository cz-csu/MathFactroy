# operation_8_0.py
import math
import time
import random

# -----------------------------
# 基础工具：根式化简与判平方
# -----------------------------
def _simplify_sqrt(n: int):
    """
    将 sqrt(n) 化简为 k * sqrt(m)，其中 k^2 | n 且 m 为平方因子化简后的剩余部分。
    返回 (k, m)；当 m == 1 时，sqrt(n) 为整数 k。
    要求 n 为非负整数。
    """
    if n < 0:
        raise ValueError("n must be non-negative for square root.")
    if n == 0:
        return 0, 1
    r = int(math.isqrt(n))
    for i in range(r, 0, -1):
        sq = i * i
        if n % sq == 0:
            k = i
            m = n // sq
            return k, m
    return 1, n

def _is_perfect_square(n: int) -> bool:
    if n < 0:
        return False
    r = int(math.isqrt(n))
    return r * r == n

def _is_square_free(m: int) -> bool:
    if m < 1:
        return False
    r = int(math.isqrt(m))
    for i in range(2, r + 1):
        if m % (i * i) == 0:
            return False
    return True

# -----------------------------
# 生成用工具：按模式选取 b1，避免显见线索与完全平方
# -----------------------------
def gen_b1(sqrt_a1: int, op1_type: int, k1: int = 2) -> int:
    """
    生成 b1：
    - 若 op1_type == 3（①为 sqrt(A) - B^2），保证 B>=1，B^2 <= sqrt_a1，
      且尽量避免 sqrt_a1 - B^2 为完全平方。
    - 若 op1_type == 1：①为 sqrt(A) + B^2，尽量避免成为完全平方；b1 ∈ [1, 9]。
    - 若 op1_type == 2：①为 sqrt(A) + k1 * B，尽量避免成为完全平方；b1 ∈ [1, 9]。
    """
    sa = sqrt_a1  # sqrt(A) 的数值
    candidates = []
    if op1_type == 3:
        ub = int(math.isqrt(int(sqrt_a1)))
        ub = max(1, min(9, ub))
        for b in range(1, ub + 1):
            val_after_1 = sa - b * b
            if val_after_1 >= 0 and not _is_perfect_square(val_after_1):
                candidates.append(b)
        if not candidates:
            return random.randint(1, ub)
        return random.choice(candidates)

    if op1_type == 1:
        for b in range(1, 10):
            val_after_1 = sa + b * b
            if not _is_perfect_square(val_after_1):
                candidates.append(b)
        if not candidates:
            return random.randint(1, 9)
        return random.choice(candidates)

    # op1_type == 2
    for b in range(1, 10):
        val_after_1 = sa + k1 * b
        if not _is_perfect_square(val_after_1):
            candidates.append(b)
    if not candidates:
        return random.randint(1, 9)
    return random.choice(candidates)

# -----------------------------
# 生成用工具：按模式选取 b2，优先确保 gcd(k, m) >= 2
# -----------------------------
def gen_b2(a1: int, b1: int, op1_type: int, k1: int, op2_type: int) -> int:
    """
    生成 b2：
    - 若 op2_type == 1：②为 sqrt(b2 * ①结果)，优先选择使最终 (k, m) 满足 gcd(k, m) >= 2；
      同时避免 b2 * ① 为完全平方。
    - 若 op2_type == 0：②为 sqrt(①) * b2，b2 在 [2, 12] 选取（本题中默认不使用该模式）。
    """
    sa = int(math.isqrt(a1))
    # ①
    if op1_type == 1:
        val_after_1 = sa + b1 * b1
    elif op1_type == 2:
        val_after_1 = sa + k1 * b1
    else:
        val_after_1 = sa - b1 * b1
    if val_after_1 < 0:
        val_after_1 = 0

    if op2_type == 0:
        return random.randint(2, 12)

    # op2_type == 1，优先选择使 gcd(k, m) >= 2
    candidates = []
    safe_pool = []
    for b2 in range(2, 21):  # 略微扩大上限，提高可选空间
        prod = b2 * val_after_1
        if _is_perfect_square(prod):
            continue
        # 计算最终(k, m)
        k, m = _simplify_sqrt(prod)
        if m < 2 or not _is_square_free(m):
            continue
        g = math.gcd(k, m)
        if g >= 2:
            candidates.append(b2)
        else:
            safe_pool.append(b2)
    if candidates:
        return random.choice(candidates)
    # 若无 gcd>=2 候选，退而求其次保证非完全平方与 m>=2
    if safe_pool:
        return random.choice(safe_pool)
    # 最后兜底
    return random.randint(2, 12)

# -----------------------------
# 规则文本生成：说明①②的精确定义与位置对应
# -----------------------------
def rule_text_q1(op1_type: int, k1: int, op2_type: int) -> str:
    """
    在表达式 A①B 和 (A①B)②C 中，所有开方均指算术平方根：
    - ①模式三选一（本题已确定其一）：
      1: ①表示先对A开方再加上B的平方，即 sqrt(A) + B^2
      2: ①表示先对A开方再加上k乘以B，其中k为整数，本题取值为k1，即 sqrt(A) + k * B
      3: ①表示先对A开方再减去B的平方，即 sqrt(A) - B^2
    - ②模式二选一（本题已确定其一）：
      0: ②表示对①的结果先开方再乘以C，即 sqrt(①) * C
      1: ②表示将C乘入被开方数，即对 C * ① 开方
    其中A B C分别对应题面中从左到右的三个数。
    """
    if op1_type == 1:
        p1 = '①表示先对A开方再加上B的平方'
    elif op1_type == 2:
        p1 = f'①表示先对A开方再加上k乘以B其中k为整数本题取值为{k1}'
    else:
        p1 = '①表示先对A开方再减去B的平方'
    if op2_type == 0:
        p2 = '②表示对①的结果先开方再乘以C'
    else:
        p2 = '②表示将C乘入被开方数即对C乘以①结果开方'
    p0 = '在表达式 A①B 和 (A①B)②C 中所有开方均指算术平方根'
    return f'{p0}；{p1}；{p2}；其中A B C依次对应题面中的三个数'

def rule_text_q2(q2_op1_type: int, q2_mul_s: int, src_mode: str = 'm') -> str:
    """
    第二问规则说明文本：
    - ①模式二选一：
      0: 表示开方X加上给定整数的平方，即 sqrt(X) + d^2
      1: 表示开方X加上给定整数，即 sqrt(X) + d
    - ②固定为用根号c乘以上一步结果并再乘以整数因子s（本题取值为q2_mul_s）
    给定整数来源（src_mode）：
      'm'   -> 给定整数来自第一问答案中的m
      'gcd' -> 给定整数等于第一问答案中k与m的最大公约数
      其他  -> 给定整数为题干给定的数值
    约定：所有开方均为算术平方根，X为非负整数。
    """
    if q2_op1_type == 0:
        p1 = '①表示开方X加上给定整数的平方'
    else:
        p1 = '①表示开方X加上给定整数'
    p2 = f'②表示用根号c乘以上一步结果并再乘以整数因子s其中s为正整数本题取值为{q2_mul_s}'
    if src_mode == 'gcd':
        p3 = '给定整数等于第一问答案中k与m的最大公约数'
    elif src_mode == 'm':
        p3 = '给定整数来自第一问答案中的m'
    else:
        p3 = '给定整数为题干给定的数值'
    p4 = '所有开方均为算术平方根且X为非负整数'
    return f'{p1}；{p2}；{p3}；{p4}'

# -----------------------------
# 从(k, m)派生给定整数d的工具
# -----------------------------
def derive_d_from_km(k: int, m: int, mode: str = 'm') -> int:
    """
    根据第一问结果(k, m)派生第二问需要的给定整数d：
      mode == 'm'   -> 返回 m
      mode == 'gcd' -> 返回 gcd(k, m)
      其他           -> 返回 m
    """
    if mode == 'gcd':
        return math.gcd(int(k), int(m))
    return int(m)

# -----------------------------
# 计算函数：第一问（返回(k, m)元组）
# -----------------------------
def compute_q1_general(a1: int, b1: int, b2: int, op1_type: int, k1: int, op2_type: int):
    """
    计算 (a1①b1)②b2 的标准形式，并返回(k, m)：
    - ①模式：
      1: sqrt(a1) + b1^2
      2: sqrt(a1) + k1 * b1
      3: sqrt(a1) - b1^2
    - ②模式：
      0: sqrt(①结果) * b2
      1: sqrt(b2 * ①结果)
    输出(k, m)表示结果值等于 k * sqrt(m)，且 m 不含平方因子；若为整数则 m=1。
    """
    if a1 < 0 or b1 < 0 or b2 <= 0:
        raise ValueError("Invalid inputs: require a1>=0, b1>=0, b2>0.")
    sa = int(math.isqrt(a1))
    if sa * sa != a1:
        raise ValueError("a1 must be a perfect square.")
    # ①
    if op1_type == 1:
        val_after_1 = sa + b1 * b1
    elif op1_type == 2:
        val_after_1 = sa + k1 * b1
    else:
        val_after_1 = sa - b1 * b1
    if val_after_1 < 0:
        raise ValueError("Intermediate value under sqrt must be non-negative.")
    # ②
    if op2_type == 0:
        k, m = _simplify_sqrt(val_after_1)
        coef = k * b2
        return (coef, m)
    else:
        k, m = _simplify_sqrt(b2 * val_after_1)
        coef = k
        return (coef, m)

# -----------------------------
# 计算函数：第二问（解X，返回整数）
# -----------------------------
def solve_for_X_general(c: int, d: int, target: int, q2_op1_type: int, q2_mul_s: int) -> int:
    """
    解方程： sqrt(c) * (sqrt(X) + add_term) * q2_mul_s = target
    其中：
      add_term = d^2 （当 q2_op1_type==0） 或 d（当 q2_op1_type==1）
    要求：c 为完全平方，X 为非负整数。
    返回 X 的整数值。
    """
    start = time.monotonic()
    if c < 0 or d < 0 or q2_mul_s <= 0:
        raise ValueError("Invalid inputs: require c>=0, d>=0, s>0.")
    rc = int(math.isqrt(c))
    if rc * rc != c:
        raise ValueError("c must be a perfect square for exact solution.")
    add_term = d * d if q2_op1_type == 0 else d
    denom = rc * q2_mul_s
    sX = target / denom - add_term
    if sX < 0:
        raise ValueError("No real solution for X (sqrt(X) negative).")
    if time.monotonic() - start > 170.0:
        raise TimeoutError("Solving X exceeded time limit.")
    if abs(sX - round(sX)) > 1e-9:
        sX = round(sX)
    return int(sX * sX)

# -----------------------------
# 唯一性校验：第一问（加强：要求 m >= 2 且 gcd(k, m) >= 2）
# -----------------------------
def check_q1_unique(a1: int, b1: int, b2: int, op1_type: int, k1: int, op2_type: int) -> bool:
    """
    唯一性与有效性校验：
    - a1 为完全平方，b2>0
    - ① 的结果非负（模式3可能会小于0）
    - ② 两种模式下结果的 m 为平方自由数，且 m >= 2
    - 额外约束：gcd(k, m) >= 2，确保第二问的给定整数 d 不为 1
    """
    if a1 < 0 or b2 <= 0 or b1 < 0:
        return False
    sa = int(math.isqrt(a1))
    if sa * sa != a1:
        return False
    if op1_type == 1:
        val_after_1 = sa + b1 * b1
    elif op1_type == 2:
        val_after_1 = sa + k1 * b1
    else:
        val_after_1 = sa - b1 * b1
    if val_after_1 < 0:
        return False
    try:
        k, m = compute_q1_general(a1, b1, b2, op1_type, k1, op2_type)
    except Exception:
        return False
    if m < 2 or not _is_square_free(m):
        return False
    if math.gcd(int(k), int(m)) < 2:
        return False
    return True

# -----------------------------
# 唯一性校验：第二问
# -----------------------------
def check_q2_unique(c: int, d: int, target: int, q2_op1_type: int, q2_mul_s: int) -> bool:
    """
    唯一性与有效性校验：
    - c 为完全平方
    - sX = target / (sqrt(c) * s) - (d^2 或 d) 为非负整数
    - 显然 X = sX^2 唯一
    - 限时保护（无搜索基本不触发）
    """
    start = time.monotonic()
    if c < 0 or d < 0 or q2_op1_type not in (0, 1) or q2_mul_s <= 0:
        return False
    rc = int(math.isqrt(c))
    if rc * rc != c:
        return False
    add_term = d * d if q2_op1_type == 0 else d
    denom = rc * q2_mul_s
    sX = target / denom - add_term
    if sX < 0:
        return False
    if time.monotonic() - start > 170.0:
        return False
    return abs(sX - round(sX)) <= 1e-9