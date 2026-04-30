# filename: operation_2_0.py
import random
from typing import List, Tuple

# -----------------------------
# 基础规则：mul_add
# -----------------------------
def op(a: int, b: int, p: int, q: int) -> int:
    """
    基础规则族 mul_add:
        A ○ B = (A + p*B) * (A + q*B)
    """
    return (a + p * b) * (a + q * b)

def nested_op_seq(seq: List[int], p: int, q: int) -> int:
    """
    左结合：((a ○ b) ○ c) ○ ...
    规则使用 mul_add
    """
    if not isinstance(seq, list) or len(seq) < 2:
        raise ValueError("Sequence must contain at least two integers.")
    res = seq[0]
    for i in range(1, len(seq)):
        res = op(res, seq[i], p, q)
    return res

# -----------------------------
# 规则族与结合方向扩展
# -----------------------------
def choose_rule_q1() -> str:
    """
    第一问规则族随机选择，加入权重降低爆炸增长概率：
      - affine_sum 权重更高（线性增长）
      - mul_add、mul_diff 权重较低（乘法增长）
    """
    return random.choices(
        population=['mul_add', 'mul_diff', 'affine_sum'],
        weights=[2, 2, 6],
        k=1
    )[0]

def choose_assoc() -> str:
    """
    随机选择结合方向：'left' 或 'right'
    """
    return random.choice(['left', 'right'])

def rule_desc(rule_type: str, p: int, q: int) -> str:
    """
    返回规则的自然语言描述（不包含引号）
    """
    if rule_type == 'mul_add':
        return f'A ○ B = (A + {p}B) × (A + {q}B)'
    elif rule_type == 'mul_diff':
        return f'A ○ B = (A + {p}B) × (A - {q}B)'
    elif rule_type == 'affine_sum':
        return f'A ○ B = ({p}A + {q}B) + (A - B)'
    else:
        return 'A ○ B = 未定义规则'

def assoc_desc(assoc: str) -> str:
    """
    返回结合方向的友好描述文本
    """
    if assoc == 'left':
        return '按左结合顺序'
    return '按右结合顺序'

def _apply_once(a: int, b: int, p: int, q: int, rule_type: str) -> int:
    """
    单次规则应用
    """
    if rule_type == 'mul_add':
        return (a + p * b) * (a + q * b)
    elif rule_type == 'mul_diff':
        return (a + p * b) * (a - q * b)
    elif rule_type == 'affine_sum':
        return (p * a + q * b) + (a - b)
    else:
        raise ValueError('Unknown rule_type')

def nested_op_seq_variant(seq: List[int], p: int, q: int, rule_type: str, assoc: str) -> int:
    """
    按指定规则族与结合方向对序列进行嵌套计算
    seq: 序列
    p, q: 规则参数
    rule_type: 'mul_add' | 'mul_diff' | 'affine_sum'
    assoc: 'left' | 'right'
    """
    if not isinstance(seq, list) or len(seq) < 2:
        raise ValueError("Sequence must contain at least two integers.")
    if assoc == 'left':
        res = seq[0]
        for i in range(1, len(seq)):
            res = _apply_once(res, seq[i], p, q, rule_type)
        return res
    else:
        # 右结合：a ○ (b ○ (c ○ ...))
        res = seq[-1]
        for i in range(len(seq) - 2, -1, -1):
            res = _apply_once(seq[i], res, p, q, rule_type)
        return res

def fmt_op_chain(seq: List[int]) -> str:
    """
    渲染 a ○ b ○ c 或 a ○ b ○ c ○ d（无括号版）
    """
    return ' ○ '.join(str(x) for x in seq)

def fmt_op_chain_assoc(seq: List[int], assoc: str) -> str:
    """
    按结合方向渲染带括号的序列表达式：
    - left: ((a ○ b) ○ c) ○ d
    - right: a ○ (b ○ (c ○ d))
    """
    if not isinstance(seq, list) or len(seq) < 2:
        raise ValueError("Sequence must contain at least two integers.")
    n = len(seq)
    if assoc == 'left':
        expr = str(seq[0])
        for i in range(1, n):
            expr = f'({expr} ○ {seq[i]})'
        return expr
    else:
        expr = str(seq[-1])
        for i in range(n - 2, -1, -1):
            expr = f'({seq[i]} ○ {expr})'
        return expr

# -----------------------------
# 问题二：求 X 的解（使用 sqrt(...) 表示根式）
# -----------------------------
def _order_radical_solutions(sols: List[str]) -> List[str]:
    """
    将根式解按 '+sqrt(' 在前、'-sqrt(' 在后排序，保证稳定输出
    """
    def key(s: str) -> Tuple[int, str]:
        return (0 if '+sqrt(' in s else 1, s)
    return sorted(sols, key=key)

def solve_x_target(p: int, q: int, a0: int, c: int, target: int) -> str:
    """
    求实数 X，使得：
        a0 ○ (X ○ c) = target
    规则固定为 mul_add：
        A ○ B = (A + pB)(A + qB)

    推导：
        t = X ○ c = (X + p c)(X + q c) = X^2 + (p+q)c X + pq c^2
        (a0 + p t)(a0 + q t) = target
        => pq t^2 + a0(p+q)t + (a0^2 - target) = 0
    先解 t，再解 X。生成时保证 p+q 为偶数。输出：
        -α+sqrt(k)or-α-sqrt(k) 或者仅一个解
    其中 α = ((p+q)c)/2
    """
    a = p * q
    b = a0 * (p + q)
    Dt = b * b - 4 * a * (a0 * a0 - target)
    if Dt < 0:
        raise ValueError("No real t solutions.")
    sqrtDt = int(Dt ** 0.5)
    if sqrtDt * sqrtDt != Dt:
        raise ValueError("Target chosen should yield perfect square discriminant for t.")

    denom = 2 * a
    t_candidates = [(-b + sqrtDt) / denom, (-b - sqrtDt) / denom]

    alpha_half = ((p + q) * c) // 2  # p+q 偶数保证整数

    def solve_X_for_t(tval: float) -> List[str]:
        DX = ((p + q) * c) ** 2 - 4 * (p * q * c * c - tval)
        if DX < 0:
            return []
        k = DX / 4.0
        sols = []
        # 仅当 k 为整数时按约定输出根式
        if abs(k - round(k)) < 1e-9:
            k_int = int(round(k))
            if k_int == 0:
                # 退化为唯一实解 X = -α
                sols.append(f'-{alpha_half}')
            else:
                sols.append(f'-{alpha_half}+sqrt({k_int})')
                sols.append(f'-{alpha_half}-sqrt({k_int})')
        return sols

    sols: List[str] = []
    for tval in t_candidates:
        sols.extend(solve_X_for_t(tval))

    # 去重并稳定排序
    unique = list(dict.fromkeys(sols))
    if not unique:
        raise ValueError("No real solutions in the required format.")
    # 若为单一常数解，则直接返回；否则按规定排序并用 or 连接
    if len(unique) == 1:
        return unique[0]
    ordered = _order_radical_solutions(unique)
    return "or".join(ordered)

# -----------------------------
# 问题三：解 x, y 的整解（唯一性保障）
# -----------------------------
def solve_xy_from_constraints(r: int, A1: int, B1: int, V1: int,
                              A2: int, B2: int, V2: int) -> Tuple[int, int]:
    """
    在规则：
      A ○ B = (A + rB) * (xA + yB)
    下，给定：
      (A1 + r*B1) * (x*A1 + y*B1) = V1
      (A2 + r*B2) * (x*A2 + y*B2) = V2
    返回唯一整解 (x, y)，若不可整解或不唯一则抛出异常。
    """
    c1 = A1 + r * B1
    c2 = A2 + r * B2
    if c1 == 0 or c2 == 0:
        raise ValueError("Invalid coefficients.")
    if V1 % c1 != 0 or V2 % c2 != 0:
        raise ValueError("Inconsistent constraints; division not integral.")
    rhs1 = V1 // c1  # A1*x + B1*y
    rhs2 = V2 // c2  # A2*x + B2*y

    det = A1 * B2 - A2 * B1
    if det == 0:
        raise ValueError("Determinant zero; not a unique solution.")

    num_x = rhs1 * B2 - rhs2 * B1
    num_y = A1 * rhs2 - A2 * rhs1
    if num_x % det != 0 or num_y % det != 0:
        raise ValueError("x or y not integral.")
    x = num_x // det
    y = num_y // det
    return (x, y)

# -----------------------------
# 随机生成辅助
# -----------------------------
def gen_op_coeffs() -> Tuple[int, int]:
    """
    生成 (p, q)，在 [1, 4]，且 p+q 为偶数，降低乘法型放大效应
    """
    p = random.randint(1, 4)
    parity = p % 2
    candidates = [x for x in range(1, 5) if x % 2 == parity]
    q = random.choice(candidates)
    return (p, q)

def gen_seq(n: int, low: int, high: int) -> List[int]:
    """
    生成长度为 n 的整数序列，范围 [low, high]，保证至少两数不同
    """
    if n < 2:
        n = 2
    if low > high:
        low, high = high, low
    seq = [random.randint(low, high) for _ in range(n)]
    if len(set(seq)) < 2:
        # 若全相同，强制修改一个元素使其不同
        idx = random.randrange(n)
        cand = seq[idx]
        pool = [x for x in range(low, high + 1) if x != cand]
        if pool:
            seq[idx] = random.choice(pool)
        else:
            seq[idx] = cand + 1
    return seq

def gen_q2_case(p: int, q: int) -> Tuple[int, int, int]:
    """
    生成问题二的可解数据（稳定）：
      先选 c in [2, 9]、a0 in [4, 12]、X in [-12, 12]
      t = X^2 + (p+q)c X + pq c^2
      target = (a0 + p*t)*(a0 + q*t)
    返回 (a0, c, target)
    这样 solve_x_target 一定能得到根式解，且数值幅度可控。
    """
    c = random.randint(2, 9)
    a0 = random.randint(4, 12)
    X = random.randint(-12, 12)
    t = X * X + (p + q) * c * X + p * q * c * c
    target = (a0 + p * t) * (a0 + q * t)
    return (a0, c, target)

def gen_xy_case(p: int, q: int) -> Tuple[int, int, int, int, int, int, int]:
    """
    生成问题三的可解数据，规则：
      A ○ B = (A + rB) * (xA + yB)，其中 r 随机取 p 或 q
    步骤：
      - 选 A1,B1,A2, B2 in [1, 9]，且行列式 != 0
      - 选 x,y in [-5, 5]
      - 计算 c1 = A1 + r*B1, c2 = A2 + r*B2
      - 计算 V1,V2 = c*rhs
    返回 (r, A1, B1, V1, A2, B2, V2)
    """
    r = random.choice([p, q])
    while True:
        A1 = random.randint(1, 9)
        B1 = random.randint(1, 9)
        A2 = random.randint(1, 9)
        B2 = random.randint(1, 9)
        det = A1 * B2 - A2 * B1
        if det != 0:
            break
    x = random.randint(-5, 5)
    y = random.randint(-5, 5)
    c1 = A1 + r * B1
    c2 = A2 + r * B2
    rhs1 = A1 * x + B1 * y
    rhs2 = A2 * x + B2 * y
    V1 = c1 * rhs1
    V2 = c2 * rhs2
    return (r, A1, B1, V1, A2, B2, V2)

def rule3_desc(r: int) -> str:
    """
    第三问规则的文本描述：A ○ B = (A + {r}B) × (xA + yB)
    """
    return f'A ○ B = (A + {r}B) × (xA + yB)'

# -----------------------------
# 唯一解验证与安全阈值 + 答案格式校验
# -----------------------------
def _safe_bound(val: int, limit: int = 10**9) -> bool:
    """
    检查数值幅度是否在安全范围内，避免爆炸性增长
    """
    return -limit <= val <= limit

def validate_instance(p: int, q: int,
                      seq1: List[int], rule1_type: str, assoc1: str,
                      a0: int, c: int, target2: int,
                      r3: int, a1: int, b1: int, v1: int, a2: int, b2: int, v2: int) -> bool:
    """
    校验本题三问的可解性与（在指定答案格式下的）唯一性：
    - Q1：能计算且结果幅度在安全范围内；序列至少包含三个元素（以保证多步推演），且至少包含两个不同数值。
    - Q2：至少一个根式或常数解；若有两个解则以 '+sqrt(' 在前、'-sqrt(' 在后按 or 连接，或退化为唯一常数解；目标值幅度在安全范围内；答案字符串不含空格。
    - Q3：线性方程组有且仅有一个整数解，与生成时一致。
    若任一环节失败则抛出异常；全部通过返回 True。
    """
    # Q1 检查
    if len(seq1) < 3:
        raise ValueError("Q1: sequence must contain at least three integers for multi-step nesting.")
    if len(set(seq1)) < 2:
        raise ValueError("Q1: sequence must contain at least two distinct values.")
    ans1 = nested_op_seq_variant(seq1, p, q, rule1_type, assoc1)
    if not isinstance(ans1, int):
        raise ValueError("Q1: result must be integer.")
    if not _safe_bound(ans1, 10**9):
        raise ValueError("Q1: result out of safe bound.")

    # Q2 检查
    if not _safe_bound(target2, 10**12):
        raise ValueError("Q2: target out of safe bound.")
    ans2 = solve_x_target(p, q, a0, c, target2)
    if not isinstance(ans2, str) or len(ans2) == 0:
        raise ValueError("Q2: invalid answer string.")
    if ' ' in ans2:
        raise ValueError("Q2: answer string contains spaces.")

    # 根式或常数均可，但若为根式，需包含 'sqrt(' 且用 'or' 连接两个解
    if 'or' in ans2:
        parts = ans2.split('or')
        if len(parts) != 2:
            raise ValueError("Q2: answer must contain exactly two parts separated by 'or'.")
        if not all('sqrt(' in p for p in parts):
            raise ValueError("Q2: both parts must be radical forms containing 'sqrt('.")
    else:
        # 常数单解允许（形如 -α）
        pass

    # Q3 检查（唯一整数解）
    x, y = solve_xy_from_constraints(r3, a1, b1, v1, a2, b2, v2)
    # 验证代回
    c1 = a1 + r3 * b1
    c2 = a2 + r3 * b2
    if c1 == 0 or c2 == 0:
        raise ValueError("Q3: invalid coefficients.")
    if (c1 * (a1 * x + b1 * y)) != v1 or (c2 * (a2 * x + b2 * y)) != v2:
        raise ValueError("Q3: solution does not satisfy constraints.")
    return True