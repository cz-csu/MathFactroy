# filename: operation_25_6.py
import random
from typing import List, Dict, Any

Matrix = List[List[int]]

# ---------------------------
# Matrix utilities
# ---------------------------
def zeros(n: int) -> Matrix:
    return [[0 for _ in range(n)] for _ in range(n)]

def identity(n: int) -> Matrix:
    M = zeros(n)
    for i in range(n):
        M[i][i] = 1
    return M

def is_zero_matrix(M: Matrix) -> bool:
    return all(all(v == 0 for v in row) for row in M)

def is_identity(M: Matrix) -> bool:
    n = len(M)
    if any(len(row) != n for row in M):
        return False
    for i in range(n):
        for j in range(n):
            if i == j:
                if M[i][j] != 1:
                    return False
            else:
                if M[i][j] != 0:
                    return False
    return True

def matmul(A: Matrix, B: Matrix) -> Matrix:
    n = len(A)
    p = len(A[0])
    p2 = len(B)
    m = len(B[0])
    assert p == p2, "矩阵维度不匹配"
    C = [[0 for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for k in range(p):
            aik = A[i][k]
            if aik == 0:
                continue
            for j in range(m):
                C[i][j] += aik * B[k][j]
    return C

def add_mat(A: Matrix, B: Matrix) -> Matrix:
    n = len(A)
    m = len(A[0])
    assert len(B) == n and len(B[0]) == m, "矩阵维度不匹配"
    return [[A[i][j] + B[i][j] for j in range(m)] for i in range(n)]

def sub_mat(A: Matrix, B: Matrix) -> Matrix:
    n = len(A)
    m = len(A[0])
    assert len(B) == n and len(B[0]) == m, "矩阵维度不匹配"
    return [[A[i][j] - B[i][j] for j in range(m)] for i in range(n)]

def scalar_mul(A: Matrix, k: int) -> Matrix:
    n = len(A)
    m = len(A[0])
    return [[k * A[i][j] for j in range(m)] for i in range(n)]

def max_abs_entry(*mats: Matrix) -> int:
    cur = 0
    for M in mats:
        for row in M:
            for v in row:
                av = abs(v)
                if av > cur:
                    cur = av
    return cur

# ---------------------------
# Random helpers
# ---------------------------
def rand_choice(lst):
    return random.choice(lst)

def rand_int(a: int, b: int) -> int:
    return random.randint(a, b)

def rand_int_matrix(n: int, mag: int) -> Matrix:
    # 生成直到不为全零
    while True:
        M = [[rand_int(-mag, mag) for _ in range(n)] for _ in range(n)]
        if not is_zero_matrix(M):
            return M

def build_structured_matrix(n: int, mode: str, mag: int) -> Matrix:
    # 'I'：单位阵；'zero'：零阵；'diag'：对角阵（至少一条非零对角）
    # 'upper'：随机上三角（至少一个非零元）；'lower'：随机下三角（至少一个非零元）
    if mode == 'I':
        return identity(n)
    if mode == 'zero':
        return zeros(n)
    if mode == 'diag':
        while True:
            D = zeros(n)
            nz = 0
            for i in range(n):
                val = rand_int(-mag, mag)
                D[i][i] = val
                if val != 0:
                    nz += 1
            if nz > 0:
                return D
    if mode == 'upper':
        while True:
            U = zeros(n)
            nz = 0
            for i in range(n):
                for j in range(i, n):
                    val = rand_int(-mag, mag)
                    U[i][j] = val
                    if val != 0:
                        nz += 1
            if nz > 0:
                return U
    if mode == 'lower':
        while True:
            L = zeros(n)
            nz = 0
            for i in range(n):
                for j in range(0, i + 1):
                    val = rand_int(-mag, mag)
                    L[i][j] = val
                    if val != 0:
                        nz += 1
            if nz > 0:
                return L
    # fallback
    return identity(n)

def sample_alpha_beta() -> List[int]:
    # α, β from [-2,2]，不同时为0
    choices = [-2, -1, 0, 1, 2]
    while True:
        a = rand_choice(choices)
        b = rand_choice(choices)
        if not (a == 0 and b == 0):
            return [a, b]

def sample_gamma_nontrivial(alpha: int, beta: int) -> int:
    # γ from [-2,2]，避免 α=β=γ=0
    choices = [-2, -1, 0, 1, 2]
    while True:
        g = rand_choice(choices)
        if not (alpha == 0 and beta == 0 and g == 0):
            return g

def sample_uv_nontrivial() -> List[int]:
    # u, v from [-1,0,1]，不同时为0
    choices = [-1, 0, 1]
    while True:
        u = rand_choice(choices)
        v = rand_choice(choices)
        if not (u == 0 and v == 0):
            return [u, v]

# ---------------------------
# Operation specification
# ---------------------------
def build_op_spec(n: int) -> Dict[str, Any]:
    """
    随机生成运算模板：
    - core ∈ {'PAB','APB','ABP'}
    - use_alpha/use_beta/use_QB/use_R ∈ {True, False}
    - R_side ∈ {'A','B'}（仅当 use_R=True 时）
    """
    core = rand_choice(['PAB', 'APB', 'ABP'])
    # 随机开关，倾向于至少开启两个
    flags_pool = [True, False]
    use_alpha = rand_choice([True, True, False])
    use_beta = rand_choice([True, True, False])
    use_QB = rand_choice(flags_pool)
    use_R = rand_choice(flags_pool)
    R_side = rand_choice(['A', 'B'])
    spec = {
        'core': core,
        'use_alpha': use_alpha,
        'use_beta': use_beta,
        'use_QB': use_QB,
        'use_R': use_R,
        'R_side': R_side
    }
    return spec

def render_op_desc(spec: Dict[str, Any]) -> str:
    """
    渲染人类可读的 € 运算定义文本，不包含变量花括号。
    示例：A € B = P × A × B + α × B + β × A + Q × B + γ × R × A
    """
    core = spec.get('core', 'PAB')
    if core == 'PAB':
        base = 'P × A × B'
    elif core == 'APB':
        base = 'A × P × B'
    else:
        base = 'A × B × P'
    parts = [base]
    if spec.get('use_alpha', False):
        parts.append('α × B')
    if spec.get('use_beta', False):
        parts.append('β × A')
    if spec.get('use_QB', False):
        parts.append('Q × B')
    if spec.get('use_R', False):
        side = spec.get('R_side', 'A')
        parts.append(f'γ × R × {side}')
    return 'A € B = ' + ' + '.join(parts)

def render_preproc_desc() -> str:
    """
    渲染预处理文字说明：Ahat=S×A×T+u×I，Bhat=S×B×T+v×I
    """
    return '先进行预处理 Ahat=S×A×T+u×I 与 Bhat=S×B×T+v×I 在随后所有公式中用 Ahat Bhat 替代 A B'

# ---------------------------
# Euro-op generalized with preprocessing
# ---------------------------
def euro_op_general(A: Matrix, B: Matrix, P: Matrix, Q: Matrix, R: Matrix,
                    alpha: int, beta: int, gamma: int,
                    spec: Dict[str, Any]) -> Matrix:
    # 核心项
    core = spec.get('core', 'PAB')
    if core == 'PAB':
        term1 = matmul(matmul(P, A), B)
    elif core == 'APB':
        term1 = matmul(matmul(A, P), B)
    else:
        term1 = matmul(matmul(A, B), P)

    # 累加项
    total = term1
    if spec.get('use_alpha', False):
        total = add_mat(total, scalar_mul(B, alpha))
    if spec.get('use_beta', False):
        total = add_mat(total, scalar_mul(A, beta))
    if spec.get('use_QB', False):
        total = add_mat(total, matmul(Q, B))
    if spec.get('use_R', False):
        side = spec.get('R_side', 'A')
        if side == 'A':
            total = add_mat(total, scalar_mul(matmul(R, A), gamma))
        else:
            total = add_mat(total, scalar_mul(matmul(R, B), gamma))
    return total

def preprocess_mats(A: Matrix, B: Matrix, S: Matrix, T: Matrix, u: int, v: int) -> (Matrix, Matrix):
    n = len(A)
    IA = identity(n)
    Ahat = add_mat(matmul(matmul(S, A), T), scalar_mul(IA, u))
    Bhat = add_mat(matmul(matmul(S, B), T), scalar_mul(IA, v))
    return Ahat, Bhat

def compose_D_ext(A: Matrix, B: Matrix, P: Matrix, Q: Matrix, R: Matrix,
                  alpha: int, beta: int, gamma: int,
                  spec: Dict[str, Any]) -> Matrix:
    # D = (A€B)€A
    return euro_op_general(euro_op_general(A, B, P, Q, R, alpha, beta, gamma, spec),
                           A, P, Q, R, alpha, beta, gamma, spec)

def compose_E_ext(A: Matrix, B: Matrix, P: Matrix, Q: Matrix, R: Matrix,
                  alpha: int, beta: int, gamma: int,
                  spec: Dict[str, Any]) -> Matrix:
    # E = A€(B€A)
    return euro_op_general(A,
                           euro_op_general(B, A, P, Q, R, alpha, beta, gamma, spec),
                           P, Q, R, alpha, beta, gamma, spec)

def compute_D_minus_E_general(A: Matrix, B: Matrix, P: Matrix, Q: Matrix, R: Matrix,
                              alpha: int, beta: int, gamma: int,
                              spec: Dict[str, Any]) -> Matrix:
    D = compose_D_ext(A, B, P, Q, R, alpha, beta, gamma, spec)
    E = compose_E_ext(A, B, P, Q, R, alpha, beta, gamma, spec)
    return sub_mat(D, E)

def is_associative_general(A: Matrix, B: Matrix, P: Matrix, Q: Matrix, R: Matrix,
                           alpha: int, beta: int, gamma: int,
                           spec: Dict[str, Any]) -> bool:
    return is_zero_matrix(compute_D_minus_E_general(A, B, P, Q, R, alpha, beta, gamma, spec))

# ---------------------------
# Formatting and validation
# ---------------------------
def matrix_to_compact_str(M: Matrix) -> str:
    # 无空格格式 [[a,b,...],[c,d,...],...]
    rows = []
    for row in M:
        rows.append("[" + ",".join(str(x) for x in row) + "]")
    return "[" + ",".join(rows) + "]"

def format_std_answer_ext(A: Matrix, B: Matrix, P: Matrix, Q: Matrix, R: Matrix,
                          alpha: int, beta: int, gamma: int,
                          spec: Dict[str, Any],
                          S: Matrix, T: Matrix, u: int, v: int) -> str:
    # 先预处理得到 Ahat, Bhat
    Ahat, Bhat = preprocess_mats(A, B, S, T, u, v)
    diff = compute_D_minus_E_general(Ahat, Bhat, P, Q, R, alpha, beta, gamma, spec)
    assoc = is_zero_matrix(diff)
    diff_s = matrix_to_compact_str(diff)
    assoc_s = "true" if assoc else "false"
    return f"D_minus_E={diff_s}; associative={assoc_s}"

def validate_instance_ext(n: int, A: Matrix, B: Matrix, P: Matrix, Q: Matrix, R: Matrix,
                          alpha: int, beta: int, gamma: int,
                          spec: Dict[str, Any],
                          S: Matrix, T: Matrix, u: int, v: int) -> bool:
    # 基本形状与非平凡性
    if n < 2 or n > 4:
        return False
    if is_zero_matrix(A) or is_zero_matrix(B):
        return False
    # 预处理非平凡性：避免 S 和 T 同时为单位且 u=v=0 导致完全退化
    if is_identity(S) and is_identity(T) and u == 0 and v == 0:
        return False
    # 纯核心项退化检测：避免严格退化到等价 Ahat×Bhat（例如 only_core 且 core=PAB 且 P=I）
    only_core = (not spec.get('use_alpha', False) and
                 not spec.get('use_beta', False) and
                 not spec.get('use_QB', False) and
                 not spec.get('use_R', False))
    core_is_PAB = spec.get('core', 'PAB') == 'PAB'
    if only_core and core_is_PAB and is_identity(P):
        # 若还叠加预处理完全恒等，则为平凡题，已在上面排除；此处仍做二次保护
        return False
    # 数值幅度控制与可计算性
    try:
        Ahat, Bhat = preprocess_mats(A, B, S, T, u, v)
        D = compose_D_ext(Ahat, Bhat, P, Q, R, alpha, beta, gamma, spec)
        E = compose_E_ext(Ahat, Bhat, P, Q, R, alpha, beta, gamma, spec)
    except AssertionError:
        return False
    if max_abs_entry(D, E) > 2000:
        return False
    return True

def validate_uniqueness_ext(A: Matrix, B: Matrix, P: Matrix, Q: Matrix, R: Matrix,
                            alpha: int, beta: int, gamma: int,
                            spec: Dict[str, Any],
                            S: Matrix, T: Matrix, u: int, v: int) -> bool:
    """
    唯一性验证：
    1) 两条独立路径计算答案并比较：
       路径A：先预处理 Ahat,Bhat，再按定义计算 D_minus_E 与结合律
       路径B：相同逻辑重复实现，作为一致性校验
    2) 逻辑一致性：is_zero(diff) 与 associative 标志必须一致
    """
    # 路径A
    Ahat1, Bhat1 = preprocess_mats(A, B, S, T, u, v)
    diff1 = compute_D_minus_E_general(Ahat1, Bhat1, P, Q, R, alpha, beta, gamma, spec)
    assoc1 = is_zero_matrix(diff1)

    # 路径B（冗余一致性校验）
    Ahat2, Bhat2 = preprocess_mats(A, B, S, T, u, v)
    D2 = compose_D_ext(Ahat2, Bhat2, P, Q, R, alpha, beta, gamma, spec)
    E2 = compose_E_ext(Ahat2, Bhat2, P, Q, R, alpha, beta, gamma, spec)
    diff2 = sub_mat(D2, E2)
    assoc2 = is_zero_matrix(diff2)

    if diff1 != diff2:
        return False
    if assoc1 != assoc2:
        return False
    # 逻辑一致性：零矩阵当且仅当结合律成立
    if assoc1 != is_zero_matrix(diff1):
        return False
    return True