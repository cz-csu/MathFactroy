# operation_5_0.py
# Custom operators for the generalized ⊙ operation puzzle with multi-step inference support.

import random
from typing import List, Tuple


# -------------------------
# 随机与格式相关工具
# -------------------------
def choose_from_list(items: List):
    """
    从给定列表随机选择一个元素。
    """
    if not isinstance(items, list) or len(items) == 0:
        raise ValueError("items must be a non-empty list")
    return random.choice(items)


def gen_rand_list(n: int, low: int, high: int) -> List[int]:
    """
    生成长度为 n 的正整数列表，元素范围在 [low, high] 闭区间。
    """
    if not all(isinstance(x, int) for x in [n, low, high]):
        raise TypeError("n, low, high must be integers")
    if n <= 0 or low <= 0 or high < low:
        raise ValueError("invalid parameters for gen_rand_list")
    return [random.randint(low, high) for _ in range(n)]


def format_list(lst: List[int]) -> str:
    """
    将整数列表格式化为严格字符串 [[a,b,c]]（无空格）。
    """
    if not isinstance(lst, list) or any(not isinstance(x, int) for x in lst):
        raise ValueError("Input must be a list of integers")
    return "[[" + ",".join(str(x) for x in lst) + "]]"


def render_pairs(A: List[int], B: List[int], op_symbol: str) -> str:
    """
    将两组同长整数列表配对渲染为字符串：a1⊙b1；a2⊙b2；…，便于在题面展示。
    """
    if not isinstance(A, list) or not isinstance(B, list) or len(A) != len(B):
        raise ValueError("A and B must be lists of the same length")
    for x in A + B:
        if not isinstance(x, int) or x <= 0:
            raise ValueError("All elements in A and B must be positive integers")
    if not isinstance(op_symbol, str) or len(op_symbol) == 0:
        raise ValueError("op_symbol must be a non-empty string")
    return "；".join([f"{A[i]}{op_symbol}{B[i]}" for i in range(len(A))])


# -------------------------
# 基本与扩展运算
# -------------------------
def inf_op(a: int, b: int) -> int:
    """
    基本自定义运算：a∞b = a^2 + b^2（保留以兼容旧版本）
    """
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("a and b must be integers")
    if a <= 0 or b <= 0:
        raise ValueError("a and b must be positive integers")
    return a * a + b * b


def scaled_inf_op(a: int, b: int, lam: int) -> int:
    """
    泛化运算：a⊙b = lam * (a^2 + b^2)
    """
    if not all(isinstance(x, int) for x in [a, b, lam]):
        raise TypeError("a, b, lam must be integers")
    if a <= 0 or b <= 0 or lam <= 0:
        raise ValueError("a, b, lam must be positive integers")
    return lam * (a * a + b * b)


def pair_op_list(A: List[int], B: List[int], lam: int) -> List[int]:
    """
    对等长整数列表 A 与 B，逐对计算 scaled_inf_op(A[i], B[i], lam)。
    """
    if not isinstance(A, list) or not isinstance(B, list) or len(A) != len(B):
        raise ValueError("A and B must be lists of the same length")
    for x in A + B:
        if not isinstance(x, int) or x <= 0:
            raise ValueError("All elements in A and B must be positive integers")
    if not isinstance(lam, int) or lam <= 0:
        raise ValueError("lam must be a positive integer")
    return [scaled_inf_op(A[i], B[i], lam) for i in range(len(A))]


# -------------------------
# 求解与校验基础（含系数 λ）
# -------------------------
def _is_perfect_square(n: int) -> bool:
    if n < 0:
        return False
    r = int(n ** 0.5)
    return r * r == n


def solve_x_from_k_T(T: int, k: int) -> int:
    """
    旧版：给定 X∞k = T，解 X（兼容旧版本）
    """
    if not isinstance(T, int) or not isinstance(k, int):
        raise TypeError("T and k must be integers")
    if k <= 0:
        raise ValueError("k must be a positive integer")
    d = T - k * k
    if d < 0:
        raise ValueError("No real solution because T - k^2 < 0")
    s = int(d ** 0.5)
    if s * s != d:
        raise ValueError("No integer solution for X because T - k^2 is not a perfect square")
    if s <= 0:
        raise ValueError("X must be a positive integer")
    return s


def solve_x_from_k_T_scaled(T: int, k: int, lam: int) -> int:
    """
    给定 X⊙k = T 且 ⊙ 为 lam * (x^2 + k^2)，解正整数 X。
    条件：T 必须能被 lam 整除，且 T/lam - k^2 为完全平方。
    """
    if not all(isinstance(x, int) for x in [T, k, lam]):
        raise TypeError("T, k, lam must be integers")
    if k <= 0 or lam <= 0:
        raise ValueError("k and lam must be positive integers")
    if T % lam != 0:
        raise ValueError("No integer solution because T is not divisible by lam")
    d = T // lam - k * k
    if d < 0:
        raise ValueError("No real solution because T/lam - k^2 < 0")
    s = int(d ** 0.5)
    if s * s != d:
        raise ValueError("No integer solution for X because T/lam - k^2 is not a perfect square")
    if s <= 0:
        raise ValueError("X must be a positive integer")
    return s


def solve_squares_from_sums(Sab: int, Sbc: int, Sac: int) -> Tuple[int, int, int]:
    """
    旧版：从 Sab, Sbc, Sac 反推出 a^2, b^2, c^2（兼容旧版本）
    """
    for val in (Sab, Sbc, Sac):
        if not isinstance(val, int):
            raise TypeError("Sab, Sbc, Sac must be integers")
        if val <= 0:
            raise ValueError("Sab, Sbc, Sac must be positive integers")

    a2 = Sab + Sac - Sbc
    b2 = Sab + Sbc - Sac
    c2 = Sbc + Sac - Sab

    if (a2 % 2) != 0 or (b2 % 2) != 0 or (c2 % 2) != 0:
        raise ValueError("Squares are not integers due to parity mismatch")

    a2 //= 2
    b2 //= 2
    c2 //= 2

    if a2 <= 0 or b2 <= 0 or c2 <= 0:
        raise ValueError("Squares must be positive")
    return a2, b2, c2


def solve_squares_from_sums_scaled(Sab: int, Sbc: int, Sac: int, lam: int) -> Tuple[int, int, int]:
    """
    从 Sab = lam(a^2 + b^2), Sbc = lam(b^2 + c^2), Sac = lam(a^2 + c^2)
    反推出 a^2, b^2, c^2：
      a^2 = (Sab + Sac - Sbc) / (2*lam)
      b^2 = (Sab + Sbc - Sac) / (2*lam)
      c^2 = (Sbc + Sac - Sab) / (2*lam)
    校验可整除性与正性。
    """
    if not all(isinstance(x, int) for x in [Sab, Sbc, Sac, lam]):
        raise TypeError("Sab, Sbc, Sac, lam must be integers")
    if lam <= 0:
        raise ValueError("lam must be positive")

    a2_num = Sab + Sac - Sbc
    b2_num = Sab + Sbc - Sac
    c2_num = Sbc + Sac - Sab
    denom = 2 * lam

    if any(num % denom != 0 for num in [a2_num, b2_num, c2_num]):
        raise ValueError("Squares are not integers due to divisibility mismatch by 2*lam")

    a2 = a2_num // denom
    b2 = b2_num // denom
    c2 = c2_num // denom

    if a2 <= 0 or b2 <= 0 or c2 <= 0:
        raise ValueError("Squares must be positive")
    return a2, b2, c2


def solve_triple_from_sums(Sab: int, Sbc: int, Sac: int) -> List[int]:
    """
    旧版：由 Sab, Sbc, Sac 解出正整数三元组 [a,b,c]（兼容旧版本）
    """
    a2, b2, c2 = solve_squares_from_sums(Sab, Sbc, Sac)
    if not (_is_perfect_square(a2) and _is_perfect_square(b2) and _is_perfect_square(c2)):
        raise ValueError("No integer solution because one of a^2, b^2, c^2 is not a perfect square")
    a = int(a2 ** 0.5)
    b = int(b2 ** 0.5)
    c = int(c2 ** 0.5)
    if a <= 0 or b <= 0 or c <= 0:
        raise ValueError("a, b, c must be positive integers")
    return [a, b, c]


def solve_triple_from_sums_scaled(Sab: int, Sbc: int, Sac: int, lam: int) -> List[int]:
    """
    由 Sab, Sbc, Sac 解出正整数三元组 [a,b,c]，对应 a⊙b = lam(a^2 + b^2)。
    """
    a2, b2, c2 = solve_squares_from_sums_scaled(Sab, Sbc, Sac, lam)
    if not (_is_perfect_square(a2) and _is_perfect_square(b2) and _is_perfect_square(c2)):
        raise ValueError("No integer solution because one of a^2, b^2, c^2 is not a perfect square")
    a = int(a2 ** 0.5)
    b = int(b2 ** 0.5)
    c = int(c2 ** 0.5)
    if a <= 0 or b <= 0 or c <= 0:
        raise ValueError("a, b, c must be positive integers")
    return [a, b, c]


def validate_triple_sums(triple: List[int], Sab: int, Sbc: int, Sac: int) -> bool:
    """
    旧版校验：检查 triple 与给定的 Sab, Sbc, Sac 一致（兼容旧版本）
    """
    if not isinstance(triple, list) or len(triple) != 3:
        raise ValueError("Answer must be a list of three integers [a,b,c]")
    a, b, c = triple
    for x in (a, b, c):
        if not isinstance(x, int) or x <= 0:
            raise ValueError("Triple entries must be positive integers")
    if inf_op(a, b) != Sab or inf_op(b, c) != Sbc or inf_op(a, c) != Sac:
        raise ValueError("Triple does not match the given sums")
    return True


def validate_triple_sums_scaled(triple: List[int], Sab: int, Sbc: int, Sac: int, lam: int) -> bool:
    """
    校验：检查 triple 与含系数 lam 的 Sab, Sbc, Sac 一致。
    """
    if not isinstance(triple, list) or len(triple) != 3:
        raise ValueError("Answer must be a list of three integers [a,b,c]")
    a, b, c = triple
    for x in (a, b, c):
        if not isinstance(x, int) or x <= 0:
            raise ValueError("Triple entries must be positive integers")
    if scaled_inf_op(a, b, lam) != Sab or scaled_inf_op(b, c, lam) != Sbc or scaled_inf_op(a, c, lam) != Sac:
        raise ValueError("Triple does not match the given sums under lam")
    return True


# -------------------------
# 唯一性校验与扩展推理函数
# -------------------------
def assert_unique_x_scaled(T: int, k: int, lam: int) -> bool:
    """
    校验在正整数域中，X⊙k = T 的解唯一。
    分析：T/lam - k^2 = X^2，正整数根仅 X>0，另一个根为负数，故唯一。
    """
    x = solve_x_from_k_T_scaled(T, k, lam)
    return isinstance(x, int) and x > 0


def assert_unique_triple_scaled(Sab: int, Sbc: int, Sac: int, lam: int) -> bool:
    """
    校验三元组唯一：由三条线性方程唯一确定 a^2, b^2, c^2，
    再判每个为完全平方且取正根，即在正整数域中唯一。
    """
    a2, b2, c2 = solve_squares_from_sums_scaled(Sab, Sbc, Sac, lam)
    if not (_is_perfect_square(a2) and _is_perfect_square(b2) and _is_perfect_square(c2)):
        return False
    a = int(a2 ** 0.5)
    b = int(b2 ** 0.5)
    c = int(c2 ** 0.5)
    return a > 0 and b > 0 and c > 0


def derive_lam_from_pair(Sab: int, a: int, b: int) -> int:
    """
    由 Sab 与已知 a,b 反求 lam，要求 Sab 能整除 (a^2 + b^2)，且 lam > 0。
    """
    if not all(isinstance(x, int) for x in [Sab, a, b]):
        raise TypeError("Sab, a, b must be integers")
    if Sab <= 0 or a <= 0 or b <= 0:
        raise ValueError("Sab, a, b must be positive integers")
    base = a * a + b * b
    if base <= 0:
        raise ValueError("Invalid base for lam")
    if Sab % base != 0:
        raise ValueError("No integer lam because Sab is not divisible by a^2 + b^2")
    lam = Sab // base
    if lam <= 0:
        raise ValueError("lam must be positive")
    return lam


def assert_unique_lam_from_pair(Sab: int, a: int, b: int, lam_ans: int) -> bool:
    """
    校验 lam 唯一：由于 Sab = lam * (a^2 + b^2)，整除与正性保证唯一。
    """
    lam = derive_lam_from_pair(Sab, a, b)
    return lam_ans == lam


def solve_c_from_mix_hints_scaled(Sab: int, U2: int, a: int, b: int, lam: int) -> int:
    """
    已知 U1 = Sab = lam*(a^2+b^2)，U2 = lam*((a+c)^2 + (b+c)^2)
    令 s = a + b, t = (U2 - Sab) / lam，则 t = 2c(s + c)。
    正确判别式 D = s^2 + 2t，应为完全平方 (s + 2c)^2。
    解 c = (sqrt(D) - s) / 2，为正整数。
    """
    if not all(isinstance(x, int) for x in [Sab, U2, a, b, lam]):
        raise TypeError("Sab, U2, a, b, lam must be integers")
    if any(x <= 0 for x in [Sab, U2, a, b, lam]):
        raise ValueError("Sab, U2, a, b, lam must be positive integers")
    if U2 <= Sab:
        raise ValueError("U2 must be greater than Sab to have positive c")
    if (U2 - Sab) % lam != 0:
        raise ValueError("No integer solution because (U2 - Sab) is not divisible by lam")
    s = a + b
    t = (U2 - Sab) // lam
    D = s * s + 2 * t
    if not _is_perfect_square(D):
        raise ValueError("No integer solution because discriminant is not a perfect square")
    root = int(D ** 0.5)
    if (root - s) % 2 != 0:
        raise ValueError("No integer solution because (sqrt(D) - s) is not even")
    c = (root - s) // 2
    if c <= 0:
        raise ValueError("c must be a positive integer")
    return c


def assert_unique_c_solution(Sab: int, U2: int, a: int, b: int, lam: int, c_ans: int) -> bool:
    """
    校验 c 唯一：二次方程 c^2 + s*c - t/2 = 0 的两根分别为 c 与 -s - c，
    仅 c 为正整数，故唯一。
    """
    c = solve_c_from_mix_hints_scaled(Sab, U2, a, b, lam)
    return c_ans == c