# operation_23_0.py
from typing import List, Sequence
import random
from math import gcd

def random_int_matrix(rows: int, cols: int, lo: int, hi: int) -> List[List[int]]:
    """
    生成 rows x cols 的整数矩阵，元素均匀采样自闭区间 [lo, hi]。
    若 lo > hi 则交换，确保区间有效。
    """
    if rows <= 0 or cols <= 0:
        raise ValueError('rows and cols must be positive integers')
    if lo > hi:
        lo, hi = hi, lo
    return [[random.randint(lo, hi) for _ in range(cols)] for _ in range(rows)]

def _check_same_shape(A: List[List[int]], B: List[List[int]]) -> None:
    if not isinstance(A, list) or not isinstance(B, list):
        raise ValueError('Inputs must be 2D lists')
    if len(A) == 0 or len(B) == 0:
        raise ValueError('Matrices must be non-empty')
    if len(A) != len(B):
        raise ValueError('Matrices must have the same number of rows')
    for r1, r2 in zip(A, B):
        if not isinstance(r1, list) or not isinstance(r2, list):
            raise ValueError('Each row must be a list')
        if len(r1) != len(r2):
            raise ValueError('Matrices must have the same number of columns per row')

def elementwise_pow(A: List[List[int]], B: List[List[int]]) -> List[List[int]]:
    """
    元素级幂运算：C[i][j] = A[i][j] ** B[i][j]。
    约定 0**0 记为 1（Python 本身如此）。
    """
    _check_same_shape(A, B)
    C: List[List[int]] = []
    for rA, rB in zip(A, B):
        row = []
        for a, b in zip(rA, rB):
            row.append(a ** b)
        C.append(row)
    return C

def _elementwise_op(X: List[List[int]], B: List[List[int]], op: str) -> List[List[int]]:
    """
    对两个同型矩阵按元素执行单步操作：
    - 'pow': X ** B
    - 'mul': X * B
    - 'add': X + B
    - 'sub': X - B
    """
    _check_same_shape(X, B)
    C: List[List[int]] = []
    if op == 'pow':
        return elementwise_pow(X, B)
    for rX, rB in zip(X, B):
        row = []
        for x, b in zip(rX, rB):
            if op == 'mul':
                row.append(x * b)
            elif op == 'add':
                row.append(x + b)
            elif op == 'sub':
                row.append(x - b)
            else:
                raise ValueError('Unsupported op: ' + str(op))
        C.append(row)
    return C

def gen_ops_sequence(step_num: int) -> List[str]:
    """
    生成长度为 step_num 的操作序列，来自 {'pow','mul','add','sub'}。
    约束：
    - 相邻操作不相同；
    - 'pow' 最多一次；
    - 生成后确保至少包含两种不同操作；
    - 至少包含 'mul' 或 'pow' 中的一种。
    """
    if step_num <= 0:
        raise ValueError('step_num must be positive')
    pool = ['pow', 'mul', 'add', 'sub']
    weights = {'pow': 0.35, 'mul': 0.25, 'add': 0.2, 'sub': 0.2}
    seq: List[str] = []
    used_pow = False
    for i in range(step_num):
        candidates = []
        cand_weights = []
        for op in pool:
            if i > 0 and op == seq[-1]:
                continue
            if op == 'pow' and used_pow:
                continue
            candidates.append(op)
            cand_weights.append(weights[op])
        total = sum(cand_weights)
        r = random.random() * total
        acc = 0.0
        choice = candidates[-1]
        for c, w in zip(candidates, cand_weights):
            acc += w
            if r <= acc:
                choice = c
                break
        seq.append(choice)
        if choice == 'pow':
            used_pow = True
    # 修正多样性与有效性
    if len(set(seq)) < 2:
        for alt in ['mul', 'add', 'sub', 'pow']:
            if alt != seq[-1] and not (alt == 'pow' and used_pow):
                seq[-1] = alt
                break
    if all(op not in seq for op in ['mul', 'pow']):
        idx = min(1, len(seq) - 1)
        if 'mul' != seq[idx]:
            seq[idx] = 'mul'
    return seq

def gen_mask(A: List[List[int]], B: List[List[int]], mode: str) -> List[List[int]]:
    _check_same_shape(A, B)
    R, C = len(A), len(A[0])
    M: List[List[int]] = [[0]*C for _ in range(R)]
    if mode == 'A_neg':
        for i in range(R):
            for j in range(C):
                M[i][j] = 1 if A[i][j] < 0 else 0
    elif mode == 'B_odd':
        for i in range(R):
            for j in range(C):
                M[i][j] = 1 if (B[i][j] & 1) == 1 else 0
    elif mode == 'A_le_rowavg':
        for i in range(R):
            thr = sum(A[i]) // C
            for j in range(C):
                M[i][j] = 1 if A[i][j] <= thr else 0
    elif mode == 'checker':
        for i in range(R):
            for j in range(C):
                M[i][j] = 1 if ((i + j) % 2 == 0) else 0
    else:
        raise ValueError('Unsupported mask mode: ' + str(mode))
    return M

def choose_mask_mode(A: List[List[int]], B: List[List[int]]) -> str:
    """
    基于 A 与 B 选择掩码模式，优先保证掩码既不全0也不全1：
    候选：'A_neg', 'B_odd', 'A_le_rowavg', 'checker'
    """
    modes = ['A_neg', 'B_odd', 'A_le_rowavg', 'checker']
    random.shuffle(modes)
    for mode in modes:
        M = gen_mask(A, B, mode)
        ones = sum(sum(row) for row in M)
        total = len(M) * (len(M[0]) if M else 0)
        if total > 0 and 0 < ones < total:
            return mode
    return 'checker'

def _gcd_list_abs(row: List[int]) -> int:
    g = 0
    for x in row:
        g = gcd(g, abs(int(x)))
    return g if g != 0 else 1

def _signed_mod(x: int, T: int) -> int:
    if T <= 0:
        return x
    if x >= 0:
        return x % T
    return -((-x) % T)

def compute_cap(A: List[List[int]], B: List[List[int]]) -> int:
    """
    定义参数 T = 1 + sum(B全部元素) + A中负元素的个数。
    """
    sB = sum(sum(row) for row in B)
    negA = sum(1 for row in A for v in row if v < 0)
    return 1 + sB + negA

def compute_matrix(A: List[List[int]], B: List[List[int]], ops_seq: Sequence[str], mask_mode: str, adj_mode: str) -> List[List[int]]:
    """
    逐步计算流程（带掩码）：
    1. 由 A 和 B 生成掩码 M（0/1），仅对 M=1 的位置执行每一步操作；
    2. 以 X = A 为初始矩阵，依次对 (X,B) 按元素执行 ops_seq 中的操作，未被掩码选中的位置保持上一步的值；
    3. 掩码 M 在整个步骤中保持不变；
    4. 执行收尾调整 adj_mode，得到最终结果。
    """
    _check_same_shape(A, B)
    M = gen_mask(A, B, mask_mode)
    X = [row[:] for row in A]
    for op in ops_seq:
        if op == 'pow':
            Y = elementwise_pow(X, B)
        else:
            Y = _elementwise_op(X, B, op)
        tmp: List[List[int]] = []
        for i in range(len(X)):
            row = []
            for j in range(len(X[0])):
                row.append(Y[i][j] if M[i][j] == 1 else X[i][j])
            tmp.append(row)
        X = tmp
    # 收尾调整
    if adj_mode == 'none':
        return X
    elif adj_mode == 'add_row_sum_B':
        out = []
        for i in range(len(B)):
            s = sum(B[i])
            out.append([X[i][j] + s for j in range(len(B[0]))])
        return out
    elif adj_mode == 'sub_col_max_A':
        R = len(A)
        C = len(A[0])
        col_max = [max(A[i][j] for i in range(R)) for j in range(C)]
        out = []
        for i in range(R):
            out.append([X[i][j] - col_max[j] for j in range(C)])
        return out
    elif adj_mode == 'normalize_row_gcd':
        out = []
        for i in range(len(X)):
            g = _gcd_list_abs(X[i])
            out.append([v // g for v in X[i]])
        return out
    elif adj_mode == 'mod_cap_T':
        T = compute_cap(A, B)
        out = []
        for i in range(len(X)):
            out.append([_signed_mod(v, T) for v in X[i]])
        return out
    else:
        raise ValueError('Unsupported adj_mode: ' + str(adj_mode))

def pipeline_has_effect(A: List[List[int]], B: List[List[int]], ops_seq: Sequence[str], mask_mode: str) -> bool:
    """
    判断掩码+步骤对 A 是否产生变化（不含收尾调整）。
    """
    X0 = [row[:] for row in A]
    X = compute_matrix(A, B, ops_seq, mask_mode, 'none')
    return X != X0

def choose_adj_mode(A: List[List[int]], B: List[List[int]], mask_mode: str, ops_seq: Sequence[str]) -> str:
    """
    随机选择收尾调整模式，优先保证题目不平凡：
    - 若流水线无变化，则从非 none 模式中选；
    - 若有变化，则以较低概率选择 none。
    """
    modes = ['none', 'add_row_sum_B', 'sub_col_max_A', 'normalize_row_gcd', 'mod_cap_T']
    has_effect = pipeline_has_effect(A, B, ops_seq, mask_mode)
    if not has_effect:
        return random.choice(['add_row_sum_B', 'sub_col_max_A', 'normalize_row_gcd', 'mod_cap_T'])
    weights = {'none': 0.1, 'add_row_sum_B': 0.3, 'sub_col_max_A': 0.25, 'normalize_row_gcd': 0.2, 'mod_cap_T': 0.15}
    cum = []
    acc = 0.0
    for m in modes:
        acc += weights[m]
        cum.append((acc, m))
    r = random.random() * acc
    for c, m in cum:
        if r <= c:
            return m
    return 'add_row_sum_B'

def ops_sequence_text(ops_seq: Sequence[str]) -> str:
    """
    将操作序列转为中文说明，不含引号。
    """
    mapping = {'pow': '幂运算', 'mul': '乘法', 'add': '加法', 'sub': '减法'}
    if not ops_seq:
        return '不执行任何操作'
    parts = []
    for idx, op in enumerate(ops_seq):
        name = mapping.get(op, op)
        if idx == 0 and len(ops_seq) == 1:
            parts.append('执行' + name)
        elif idx == 0:
            parts.append('先执行' + name)
        elif idx == len(ops_seq) - 1:
            parts.append('最后执行' + name)
        else:
            parts.append('然后执行' + name)
    return ' '.join(parts)

def ops_def_text() -> str:
    """
    返回操作定义文本，不含引号。
    """
    return '操作定义 幂运算指按元素计算当前矩阵X的对应元素对矩阵B的对应元素的乘幂 乘法指按元素计算当前矩阵X的对应元素与矩阵B的对应元素的乘法 加法指按元素计算当前矩阵X的对应元素与矩阵B的对应元素的加法 减法指按元素计算当前矩阵X的对应元素与矩阵B的对应元素的减法'

def adj_mode_text(adj_mode: str) -> str:
    """
    将收尾调整模式转为中文说明，不含引号。
    """
    if adj_mode == 'none':
        return '不做额外调整'
    elif adj_mode == 'add_row_sum_B':
        return '将每一行的每个元素都加上该行在矩阵B中的元素之和'
    elif adj_mode == 'sub_col_max_A':
        return '将每一列的每个元素都减去该列在矩阵A中的最大值'
    elif adj_mode == 'normalize_row_gcd':
        return '将每一行同时除以该行绝对值的最大公约数 gcd(0,0,...,0)视为1'
    elif adj_mode == 'mod_cap_T':
        return '将每个元素替换为对参数T的带符号取模结果 参数T见题面'
    else:
        return '未知调整方式'

def mask_mode_text(mask_mode: str) -> str:
    """
    将掩码模式转为中文说明，不含引号。
    """
    if mask_mode == 'A_neg':
        return '掩码M按如下规则生成 当且仅当A的对应元素为负数时M取1否则取0'
    elif mask_mode == 'B_odd':
        return '掩码M按如下规则生成 当且仅当B的对应元素为奇数时M取1否则取0'
    elif mask_mode == 'A_le_rowavg':
        return '掩码M按如下规则生成 对A的每一行先计算该行元素和整除列数的商作为该行阈值 对于该行中不大于该阈值的元素M取1否则取0'
    elif mask_mode == 'checker':
        return '掩码M按如下规则生成 若行下标i与列下标j从0开始计数 当且仅当i加j为偶数时M取1否则取0'
    else:
        return '未知掩码方式'

def cap_text() -> str:
    """
    返回参数T的通用定义文本，不含引号。
    """
    return '参数T等于1加上矩阵B所有元素之和再加上矩阵A中负元素的个数'

def adj_block_text(adj_mode: str, A: List[List[int]], B: List[List[int]]) -> str:
    """
    始终输出参数T的定义文本：
    - 若 adj_mode 为 mod_cap_T：提示本题收尾调整使用参数T（不直接给出数值）。
    - 否则：提示本题的收尾调整不使用参数T（但依然给出T的定义，供小问3计算）。
    """
    base = cap_text()
    if adj_mode == 'mod_cap_T':
        return '参数T的定义为 ' + base + ' 本题收尾调整使用参数T'
    else:
        return '参数T的定义为 ' + base + ' 本题的收尾调整不使用参数T'

def matrix_to_str(M: List[List[int]]) -> str:
    """
    将矩阵按固定格式转为字符串：
    无空格，写作 [[((行1),(行2),...,(行r))]]
    每一行写作 (x1,x2,...,xC)
    示例两行三列：[[((1,2,3),(4,5,6))]]
    """
    if not isinstance(M, list) or not M or not isinstance(M[0], list):
        raise ValueError('M must be a non-empty 2D list')
    row_len = len(M[0])
    for row in M:
        if len(row) != row_len:
            raise ValueError('All rows must have the same length')
    row_strs = []
    for row in M:
        row_strs.append('(' + ','.join(str(x) for x in row) + ')')
    inner = ','.join(row_strs)
    return '[[(' + inner + ')]]'

def mask_to_str(A: List[List[int]], B: List[List[int]], mask_mode: str) -> str:
    """
    计算掩码并转为固定字符串格式。
    """
    M = gen_mask(A, B, mask_mode)
    return matrix_to_str(M)

def cap_to_str(A: List[List[int]], B: List[List[int]]) -> str:
    """
    将参数T转为纯数字字符串。
    """
    return str(compute_cap(A, B))

def verify_matrix_answer(A: List[List[int]], B: List[List[int]], ops_seq: Sequence[str], mask_mode: str, adj_mode: str, s: str) -> bool:
    """
    验证提供的字符串 s 与按题面规则计算得到的标准答案是否完全一致。
    """
    try:
        expected = matrix_to_str(compute_matrix(A, B, ops_seq, mask_mode, adj_mode))
        return s == expected
    except Exception:
        return False

def verify_mask_answer(A: List[List[int]], B: List[List[int]], mask_mode: str, s: str) -> bool:
    """
    验证掩码字符串答案。
    """
    try:
        expected = mask_to_str(A, B, mask_mode)
        return s == expected
    except Exception:
        return False

def verify_T_answer(A: List[List[int]], B: List[List[int]], s: str) -> bool:
    """
    验证参数T的字符串答案（纯整数）。
    """
    try:
        expected = cap_to_str(A, B)
        return s == expected
    except Exception:
        return False

def ensure_unique(A: List[List[int]], B: List[List[int]], ops_seq: Sequence[str], mask_mode: str, adj_mode: str) -> bool:
    """
    唯一性验证：该流水线完全确定性，给定(A,B,ops_seq,mask_mode,adj_mode)时结果唯一。
    """
    try:
        res1 = compute_matrix(A, B, ops_seq, mask_mode, adj_mode)
        res2 = compute_matrix(A, B, ops_seq, mask_mode, adj_mode)
        return res1 == res2
    except Exception:
        return False