# operation_24_0.py
import random
import re
from typing import List, Tuple, Union, Dict, Any

# ---------------------
# 基础工具与检查
# ---------------------
def _check_2x2(M: List[List[int]]) -> None:
    if not (isinstance(M, list) and len(M) == 2 and all(isinstance(r, list) and len(r) == 2 for r in M)):
        raise ValueError("matrix must be 2x2")
    for r in M:
        for x in r:
            if not isinstance(x, int):
                raise ValueError("matrix entries must be integers")

def rand_int_list(n: int, lo: int, hi: int) -> List[int]:
    if lo > hi:
        lo, hi = hi, lo
    return [random.randint(lo, hi) for _ in range(n)]

def list_to_2x2(values: List[int]) -> List[List[int]]:
    if len(values) != 4:
        raise ValueError("list_to_2x2 expects exactly 4 values")
    return [[values[0], values[1]], [values[2], values[3]]]

def tuple2x2_str(M: List[List[int]]) -> str:
    _check_2x2(M)
    a, b = M[0][0], M[0][1]
    c, d = M[1][0], M[1][1]
    # 展示用字符串，与答案格式无关
    return f"(({a}, {b}), ({c}, {d}))"

def rand_choice(seq: List[Union[int, str]]) -> Union[int, str]:
    if not seq:
        raise ValueError("rand_choice expects a non-empty sequence")
    return random.choice(seq)

# ---------------------
# 2x2 基本算子
# ---------------------
def rotate_2x2(M: List[List[int]], deg: int) -> List[List[int]]:
    _check_2x2(M)
    dd = deg % 360
    if dd == 0:
        return [[M[0][0], M[0][1]], [M[1][0], M[1][1]]]
    elif dd == 90:
        return [[M[1][0], M[0][0]], [M[1][1], M[0][1]]]
    elif dd == 180:
        return [[M[1][1], M[1][0]], [M[0][1], M[0][0]]]
    elif dd == 270:
        return [[M[0][1], M[1][1]], [M[0][0], M[1][0]]]
    else:
        raise ValueError("rotate_2x2 expects deg in {0, 90, 180, 270}")

def add_to_diag_2x2(M: List[List[int]], k: int) -> List[List[int]]:
    _check_2x2(M)
    return [[M[0][0] + k, M[0][1]], [M[1][0], M[1][1] + k]]

def add_const_2x2(M: List[List[int]], t: int) -> List[List[int]]:
    _check_2x2(M)
    return [[M[0][0] + t, M[0][1] + t], [M[1][0] + t, M[1][1] + t]]

def adjust_antidiag_2x2(M: List[List[int]], mode: str, m: int) -> List[List[int]]:
    _check_2x2(M)
    if mode not in ('add_antidiag', 'sub_antidiag'):
        raise ValueError("mode must be 'add_antidiag' or 'sub_antidiag'")
    out = [[M[0][0], M[0][1]], [M[1][0], M[1][1]]]
    if mode == 'add_antidiag':
        out[0][1] = M[0][1] + m
        out[1][0] = M[1][0] + m
    else:
        out[0][1] = M[0][1] - m
        out[1][0] = M[1][0] - m
    return out

def flip_lr_2x2(M: List[List[int]]) -> List[List[int]]:
    _check_2x2(M)
    return [[M[0][1], M[0][0]], [M[1][1], M[1][0]]]

def flip_ud_2x2(M: List[List[int]]) -> List[List[int]]:
    _check_2x2(M)
    return [[M[1][0], M[1][1]], [M[0][0], M[0][1]]]

def swap_rows_2x2(M: List[List[int]]) -> List[List[int]]:
    # 与 flip_ud_2x2 等价，保留兼容
    _check_2x2(M)
    return [[M[1][0], M[1][1]], [M[0][0], M[0][1]]]

def swap_cols_2x2(M: List[List[int]]) -> List[List[int]]:
    # 与 flip_lr_2x2 等价，保留兼容
    _check_2x2(M)
    return [[M[0][1], M[0][0]], [M[1][1], M[1][0]]]

def elementwise_max(A: List[List[int]], B: List[List[int]]) -> List[List[int]]:
    _check_2x2(A); _check_2x2(B)
    return [
        [A[0][0] if A[0][0] >= B[0][0] else B[0][0], A[0][1] if A[0][1] >= B[0][1] else B[0][1]],
        [A[1][0] if A[1][0] >= B[1][0] else B[1][0], A[1][1] if A[1][1] >= B[1][1] else B[1][1]],
    ]

def format_ans_tuple2x2(M: List[List[int]]) -> str:
    _check_2x2(M)
    a, b = M[0][0], M[0][1]
    c, d = M[1][0], M[1][1]
    # 严格无空格格式
    return f"[[(({a},{b}),({c},{d}))]]"

# ---------------------
# 扩展：操作计划生成与执行
# ---------------------
def apply_step_2x2(M: List[List[int]], step: Tuple[Any, ...]) -> List[List[int]]:
    op = step[0]
    if op == 'add_diag':
        return add_to_diag_2x2(M, int(step[1]))
    elif op == 'add_all':
        return add_const_2x2(M, int(step[1]))
    elif op == 'rotate':
        return rotate_2x2(M, int(step[1]))
    elif op == 'adjust_antidiag':
        return adjust_antidiag_2x2(M, str(step[1]), int(step[2]))
    elif op == 'flip_lr':
        return flip_lr_2x2(M)
    elif op == 'flip_ud':
        return flip_ud_2x2(M)
    elif op == 'swap_rows':
        return swap_rows_2x2(M)
    elif op == 'swap_cols':
        return swap_cols_2x2(M)
    else:
        raise ValueError(f"unknown op {op}")

def apply_plan_to_matrix(M: List[List[int]], plan: List[Tuple[Any, ...]]) -> List[List[int]]:
    _check_2x2(M)
    cur = [[M[0][0], M[0][1]], [M[1][0], M[1][1]]]
    for step in plan:
        cur = apply_step_2x2(cur, step)
    return cur

def apply_ops_and_max(A: List[List[int]], B: List[List[int]], rot_deg: int, k: int,
                      b_adjust_type: str, m: int) -> List[List[int]]:
    _check_2x2(A); _check_2x2(B)
    A_mod = add_to_diag_2x2(A, k)
    B_rot = rotate_2x2(B, rot_deg)
    if b_adjust_type == 'none':
        B_mod = B_rot
    else:
        mode = 'add_antidiag' if b_adjust_type == 'add_antidiag' else 'sub_antidiag'
        B_mod = adjust_antidiag_2x2(B_rot, mode, m)
    return elementwise_max(A_mod, B_mod)

def sums_of_matrix(M: List[List[int]]) -> int:
    _check_2x2(M)
    return M[0][0] + M[0][1] + M[1][0] + M[1][1]

def apply_plan_and_max(A: List[List[int]], B: List[List[int]], ops_plan: Dict[str, List[Tuple[Any, ...]]]) -> List[List[int]]:
    _check_2x2(A); _check_2x2(B)
    planA = ops_plan.get('A', [])
    planB = ops_plan.get('B', [])
    A_mod = apply_plan_to_matrix(A, planA)
    B_mod = apply_plan_to_matrix(B, planB)
    return elementwise_max(A_mod, B_mod)

def apply_plan_and_max_with_post(A: List[List[int]], B: List[List[int]], ops_plan: Dict[str, List[Tuple[Any, ...]]]) -> List[List[int]]:
    _check_2x2(A); _check_2x2(B)
    planA = ops_plan.get('A', [])
    planB = ops_plan.get('B', [])
    A_mod = apply_plan_to_matrix(A, planA)
    B_mod = apply_plan_to_matrix(B, planB)
    C0 = elementwise_max(A_mod, B_mod)
    SA = sums_of_matrix(A_mod)
    SB = sums_of_matrix(B_mod)
    if SA > SB:
        C = rotate_2x2(C0, 90)
    elif SA < SB:
        C = rotate_2x2(C0, 270)
    else:
        C = flip_lr_2x2(C0)
    return C

def _avoid_consecutive_same_flip(prev_op: Tuple[Any, ...], candidate: str) -> bool:
    if prev_op is None:
        return True
    if candidate == 'flip_lr' and prev_op[0] == 'flip_lr':
        return False
    if candidate == 'flip_ud' and prev_op[0] == 'flip_ud':
        return False
    return True

def gen_ops_plan(a_steps: int, b_steps: int, max_entry: int) -> Dict[str, List[Tuple[Any, ...]]]:
    # 合理的参数上界，随 max_entry 调整
    k_max = max(1, (max_entry + 2) // 3)
    t_max = max(0, (max_entry + 1) // 4)
    m_max = max(0, (max_entry + 1) // 4)

    # A 的算子集合：加入 rotate（最多一次），并避免连续相同翻转；剔除无效加 0
    A_ops_all = ['add_diag', 'flip_lr', 'flip_ud', 'rotate']
    if t_max >= 1:
        A_ops_all.append('add_all')

    # B 的算子集合：旋转 + 副对角线调整 + 平移 + 翻转；剔除无效旋转 / 无效加 0 / 无效调整 0
    B_ops_all = ['flip_lr', 'flip_ud', 'rotate']
    if t_max >= 1:
        B_ops_all.append('add_all')
    if m_max >= 1:
        B_ops_all.append('adjust_antidiag')

    # 生成 A 计划：限制 rotate 至多出现一次，避免连续相同翻转
    planA: List[Tuple[Any, ...]] = []
    prevA: Tuple[Any, ...] = None
    used_rotate_A = False
    for _ in range(max(0, a_steps)):
        avail = [op for op in A_ops_all if _avoid_consecutive_same_flip(prevA, op)]
        if used_rotate_A and 'rotate' in avail:
            avail = [op for op in avail if op != 'rotate']
        op = random.choice(avail) if avail else random.choice(A_ops_all)
        if op == 'rotate':
            deg = random.choice([90, 180, 270])
            step = ('rotate', deg)
            used_rotate_A = True
        elif op == 'add_diag':
            k = random.randint(1, k_max)
            step = ('add_diag', k)
        elif op == 'add_all':
            t = random.randint(1, t_max)
            step = ('add_all', t)
        elif op == 'flip_lr':
            step = ('flip_lr',)
        elif op == 'flip_ud':
            step = ('flip_ud',)
        else:
            step = ('flip_lr',)
        planA.append(step)
        prevA = step

    # 生成 B 计划：限制 rotate 至多出现一次，避免连续相同翻转
    planB: List[Tuple[Any, ...]] = []
    prevB: Tuple[Any, ...] = None
    used_rotate = False
    for _ in range(max(0, b_steps)):
        avail = [op for op in B_ops_all if _avoid_consecutive_same_flip(prevB, op)]
        if used_rotate and 'rotate' in avail:
            avail = [op for op in avail if op != 'rotate']
        op = random.choice(avail) if avail else random.choice(B_ops_all)
        if op == 'rotate':
            deg = random.choice([90, 180, 270])
            step = ('rotate', deg)
            used_rotate = True
        elif op == 'adjust_antidiag':
            mode = random.choice(['add_antidiag', 'sub_antidiag'])
            m = random.randint(1, m_max)
            step = ('adjust_antidiag', mode, m)
        elif op == 'add_all':
            t = random.randint(1, t_max)
            step = ('add_all', t)
        elif op == 'flip_lr':
            step = ('flip_lr',)
        elif op == 'flip_ud':
            step = ('flip_ud',)
        else:
            step = ('flip_lr',)
        planB.append(step)
        prevB = step

    return {'A': planA, 'B': planB}

def _step_to_chinese(step: Tuple[Any, ...]) -> str:
    op = step[0]
    if op == 'add_diag':
        return f"主对角线每个元素加上 {int(step[1])}"
    elif op == 'add_all':
        return f"每个元素加上 {int(step[1])}"
    elif op == 'rotate':
        return f"顺时针旋转 {int(step[1])} 度"
    elif op == 'adjust_antidiag':
        mode = str(step[1]); m = int(step[2])
        if mode == 'add_antidiag':
            return f"将副对角线每个元素加上 {m}"
        else:
            return f"将副对角线每个元素减去 {m}"
    elif op == 'flip_lr':
        return "左右翻转"
    elif op == 'flip_ud':
        return "上下翻转"
    elif op == 'swap_rows':
        return "交换两行"
    elif op == 'swap_cols':
        return "交换两列"
    else:
        return "未知操作"

def build_plan_desc(ops_plan: Dict[str, List[Tuple[Any, ...]]], which: str) -> str:
    steps = ops_plan.get(which, [])
    if not steps:
        return "不进行额外处理"
    parts = [f"{i + 1}) " + _step_to_chinese(st) for i, st in enumerate(steps)]
    return "；".join(parts)

def build_adjust_desc(b_adjust_type: str, m: int) -> str:
    # 兼容旧接口（若在 YAML 中仍被引用）
    if b_adjust_type == 'none':
        return "然后对 B 不再进行副对角线调整"
    elif b_adjust_type == 'add_antidiag':
        return f"然后在此基础上将 B 的副对角线每个元素加上常数 {m}"
    elif b_adjust_type == 'sub_antidiag':
        return f"然后在此基础上将 B 的副对角线每个元素减去常数 {m}"
    else:
        return "然后对 B 的副对角线调整方式未知"

# ---------------------
# 唯一性与格式校验（确定性题：保证可计算且答案格式正确）
# ---------------------
_ANS_PATTERN = re.compile(r'^\[\[\(\(\d+,\d+\),\(\d+,\d+\)\)\]\]$')

def assert_unique(A: List[List[int]], B: List[List[int]], rot_deg: int, k: int,
                  b_adjust_type: str, m: int) -> bool:
    try:
        _check_2x2(A); _check_2x2(B)
        if rot_deg not in (0, 90, 180, 270):
            return False
        if b_adjust_type not in ('none', 'add_antidiag', 'sub_antidiag'):
            return False
        C = apply_ops_and_max(A, B, rot_deg, k, b_adjust_type, m)
        s = format_ans_tuple2x2(C)
        return bool(_ANS_PATTERN.fullmatch(s))
    except Exception:
        return False

def assert_unique_plan(A: List[List[int]], B: List[List[int]], ops_plan: Dict[str, List[Tuple[Any, ...]]]) -> bool:
    try:
        _check_2x2(A); _check_2x2(B)
        if not isinstance(ops_plan, dict) or 'A' not in ops_plan or 'B' not in ops_plan:
            return False
        C = apply_plan_and_max(A, B, ops_plan)
        s = format_ans_tuple2x2(C)
        return bool(_ANS_PATTERN.fullmatch(s))
    except Exception:
        return False

def assert_unique_plan_post(A: List[List[int]], B: List[List[int]], ops_plan: Dict[str, List[Tuple[Any, ...]]]) -> bool:
    try:
        _check_2x2(A); _check_2x2(B)
        if not isinstance(ops_plan, dict) or 'A' not in ops_plan or 'B' not in ops_plan:
            return False
        C = apply_plan_and_max_with_post(A, B, ops_plan)
        s = format_ans_tuple2x2(C)
        # 严格格式校验：完全匹配，无空格
        return bool(_ANS_PATTERN.fullmatch(s))
    except Exception:
        return False

def assert_nontrivial_plan(A: List[List[int]], B: List[List[int]], ops_plan: Dict[str, List[Tuple[Any, ...]]]) -> bool:
    """
    至少一个矩阵在执行计划后发生变化，避免退化计划。
    """
    try:
        _check_2x2(A); _check_2x2(B)
        if not isinstance(ops_plan, dict):
            return False
        planA = ops_plan.get('A', [])
        planB = ops_plan.get('B', [])
        if not (isinstance(planA, list) and isinstance(planB, list)):
            return False
        A_mod = apply_plan_to_matrix(A, planA)
        B_mod = apply_plan_to_matrix(B, planB)
        changed_A = (A_mod[0][0] != A[0][0] or A_mod[0][1] != A[0][1] or A_mod[1][0] != A[1][0] or A_mod[1][1] != A[1][1])
        changed_B = (B_mod[0][0] != B[0][0] or B_mod[0][1] != B[0][1] or B_mod[1][0] != B[1][0] or B_mod[1][1] != B[1][1])
        return changed_A or changed_B
    except Exception:
        return False