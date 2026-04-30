# operation_4_5.py
import random
from typing import Dict, List, Any

# ----------------------------
# 基础条件运算（不直接暴露内部生成）
# ----------------------------
def op_hash(a: int, b: int) -> int:
    # 偶奇规则：若 a 为偶数则 a+b，否则 a-b
    return a + b if a % 2 == 0 else a - b

def op_sign(a: int, b: int) -> int:
    # 正负规则：若 a 为非负则 a+b，否则 a-b
    return a + b if a >= 0 else a - b

def op_mod(a: int, b: int, k: int, t: int, sense: str) -> int:
    # 余数阈值规则：
    # sense == 'lt' ：若 a % k <  t 则 a+b，否则 a-b
    # sense == 'ge' ：若 a % k >= t 则 a+b，否则 a-b
    r = a % k
    cond = (r < t) if sense == 'lt' else (r >= t)
    return a + b if cond else a - b

# ----------------------------
# 左操作数校正与分支判定
# ----------------------------
def calibrate(a: int, T: int) -> int:
    # 校正规则：abs(a) 不小于 T 则 a-T，否则 a+T
    return a - T if abs(a) >= T else a + T

def apply_operator_with_calib(a: int, b: int, op: Dict[str, Any], T: int) -> int:
    # 以校正后的左操作数 a_cal 作为左值参与加减；分支判定亦基于 a_cal
    a_cal = calibrate(a, T)
    t = op['type']
    if t == 'evenodd':
        return a_cal + b if a_cal % 2 == 0 else a_cal - b
    elif t == 'sign':
        return a_cal + b if a_cal >= 0 else a_cal - b
    elif t == 'mod':
        r = a_cal % op['k']
        cond = (r < op['t']) if op['sense'] == 'lt' else (r >= op['t'])
        return a_cal + b if cond else a_cal - b
    # 默认偶奇
    return a_cal + b if a_cal % 2 == 0 else a_cal - b

def op_branch_is_plus(a: int, op: Dict[str, Any], T: int) -> bool:
    # 分支仅由校正后的左操作数决定
    a_cal = calibrate(a, T)
    t = op['type']
    if t == 'evenodd':
        return (a_cal % 2 == 0)
    elif t == 'sign':
        return (a_cal >= 0)
    elif t == 'mod':
        r = a_cal % op['k']
        return (r < op['t']) if op['sense'] == 'lt' else (r >= op['t'])
    # 默认偶奇
    return (a_cal % 2 == 0)

# ----------------------------
# 规则文本（不含引号与花括号）
# ----------------------------
def build_op_spec() -> Dict[str, Any]:
    kind = random.choice(['evenodd', 'sign', 'mod'])
    if kind == 'mod':
        k = random.randint(3, 8)
        t = random.randint(1, k - 1)
        sense = random.choice(['lt', 'ge'])
        return {'type': 'mod', 'k': k, 't': t, 'sense': sense}
    else:
        return {'type': kind}

def op_description(op: Dict[str, Any], label: str) -> str:
    # 统一明确以校正值作为左值参与加减
    if op['type'] == 'evenodd':
        return f'{label} 条件判定 偶奇 每次运算先将左操作数校正 并以校正值作为左值参与加减 若校正值为偶数则结果为左加右否则为左减右'
    elif op['type'] == 'sign':
        return f'{label} 条件判定 正负 每次运算先将左操作数校正 并以校正值作为左值参与加减 若校正值为非负则结果为左加右否则为左减右'
    elif op['type'] == 'mod':
        k = op['k']; t = op['t']; sense = op['sense']
        if sense == 'lt':
            return f'{label} 条件判定 余数阈值 每次运算先将左操作数校正 并以校正值作为左值参与加减 若校正值除以{k}的余数小于{t}则结果为左加右否则为左减右'
        else:
            return f'{label} 条件判定 余数阈值 每次运算先将左操作数校正 并以校正值作为左值参与加减 若校正值除以{k}的余数不小于{t}则结果为左加右否则为左减右'
    return f'{label} 条件判定 偶奇 每次运算先将左操作数校正 并以校正值作为左值参与加减 若校正值为偶数则结果为左加右否则为左减右'

def mirror_map(x: int, params: Dict[str, Any]) -> int:
    m = params['m']; u = params['u']; v = params['v']
    a1 = params['a1']; b1 = params['b1']
    a2 = params['a2']; b2 = params['b2']
    r = x % m
    if u <= r <= v:
        return a1 * x + b1
    else:
        return a2 * x + b2

def mirror_desc(params: Dict[str, Any]) -> str:
    m = params['m']; u = params['u']; v = params['v']
    a1 = params['a1']; b1 = params['b1']
    a2 = params['a2']; b2 = params['b2']
    return f'映射规则 定义 Y 由 X 经如下映射得到 若 X 除以{m}的余数落在从{u}到{v}的闭区间内则 Y 等于{a1}乘以X再加上{b1}否则 Y 等于{a2}乘以X再加上{b2}'

def bias_desc(P: int, plus_on_odd: bool) -> str:
    if plus_on_odd:
        return f'终值修正规则 先将各次运算的结果相加得到基础和 若首个运算的结果为奇数则总和再加{P}否则总和再减{P}'
    else:
        return f'终值修正规则 先将各次运算的结果相加得到基础和 若首个运算的结果为奇数则总和再减{P}否则总和再加{P}'

# ----------------------------
# 反向求解与唯一性验证（核心工具）
# ----------------------------
def make_target_sum_general(scenario: Dict[str, Any], x_true: int) -> int:
    T = scenario['T']
    P = scenario['P']
    plus_on_odd = scenario['plus_on_odd']
    s = 0
    first_result = None

    for t in scenario['terms']:
        a = t['a']
        if t['use_x']:
            r = apply_operator_with_calib(a, x_true, t['op'], T)
            first_result = r
            s += r
        elif t['use_y']:
            y = mirror_map(x_true, scenario['mirror'])
            s += apply_operator_with_calib(a, y, t['op'], T)
        else:
            s += apply_operator_with_calib(a, t['b'], t['op'], T)

    # 终值修正
    if first_result is None:
        first_result = 0
    is_odd = (abs(first_result) % 2 == 1)
    if plus_on_odd:
        s_final = s + (P if is_odd else -P)
    else:
        s_final = s + (-P if is_odd else P)
    return s_final

def _compute_candidates(scenario: Dict[str, Any], target_sum: int) -> List[int]:
    T = scenario['T']
    P = scenario['P']
    plus_on_odd = scenario['plus_on_odd']
    mirror = scenario['mirror']
    m = mirror['m']; u = mirror['u']; v = mirror['v']
    a1 = mirror['a1']; b1 = mirror['b1']; a2 = mirror['a2']; b2 = mirror['b2']

    A = scenario['A']; B = scenario['B']; C = scenario['C']; D = scenario['D']
    a1p = calibrate(A, T)
    sign1 = 1 if op_branch_is_plus(A, scenario['terms'][0]['op'], T) else -1
    r2 = apply_operator_with_calib(B, C, scenario['terms'][1]['op'], T)

    has_third = (scenario['term_count'] == 3)
    if has_third:
        d1p = calibrate(D, T)
        sign3 = 1 if op_branch_is_plus(D, scenario['terms'][2]['op'], T) else -1
    else:
        d1p = 0
        sign3 = 0

    candidates: List[int] = []
    # 两类映射分支：in_interval 与 out_interval
    for in_interval in [True, False]:
        a_g, b_g = (a1, b1) if in_interval else (a2, b2)

        # 两类终值修正分支：首项奇或偶
        for first_is_odd in [True, False]:
            if plus_on_odd:
                bias = P if first_is_odd else -P
            else:
                bias = -P if first_is_odd else P
            base_sum = target_sum - bias

            const_part = a1p + r2 + (d1p + sign3 * b_g if has_third else 0)
            coeff = sign1 + (sign3 * a_g if has_third else 0)
            if coeff == 0:
                continue

            numerator = base_sum - const_part
            # 必须整除为整数解
            if numerator % coeff != 0:
                continue
            x = numerator // coeff

            # 分支一致性核验
            first_res = a1p + sign1 * x
            calc_first_is_odd = (abs(first_res) % 2 == 1)
            if calc_first_is_odd != first_is_odd:
                continue
            r = x % m
            cond_interval = (u <= r <= v)
            if cond_interval != in_interval:
                continue

            # 回代整体核验
            if make_target_sum_general(scenario, x) == target_sum:
                candidates.append(x)

    uniq = sorted(set(candidates))
    return uniq

def solve_x_general(scenario: Dict[str, Any], target_sum: int) -> int:
    cands = _compute_candidates(scenario, target_sum)
    if len(cands) >= 1:
        # 返回整数，确保与题面[[整数]]格式一致
        return int(cands[0])
    # 兜底（极少发生）：近似退化求法（最终会被唯一性断言拦截）
    T = scenario['T']
    A = scenario['A']; B = scenario['B']; C = scenario['C']
    r2 = apply_operator_with_calib(B, C, scenario['terms'][1]['op'], T)
    sign1 = 1 if op_branch_is_plus(A, scenario['terms'][0]['op'], T) else -1
    a1p = calibrate(A, T)
    approx = target_sum - r2 - a1p if sign1 == 1 else a1p + r2 - target_sum
    return int(approx)

def verify_unique_general(scenario: Dict[str, Any], target_sum: int, x: int) -> bool:
    cands = _compute_candidates(scenario, target_sum)
    return (len(cands) == 1) and (cands[0] == int(x))

# ----------------------------
# 场景生成（含非退化修正 + 唯一性预筛选）
# ----------------------------
def generate_scenario(term_count: int, x_true: int) -> Dict[str, Any]:
    # 允许多次采样以保证唯一解与非退化
    for _try in range(200):
        # 左操作数校正门限 T 与终值修正偏置 P
        T = random.randint(5, 20)
        P = random.randint(3, 12)
        plus_on_odd = random.choice([True, False])

        # 映射参数（用于第三次运算）
        m = random.randint(3, 7)
        u = random.randint(0, m - 2)
        v = random.randint(u, m - 1)
        a1 = random.choice([1, 2, 3])
        a2 = random.choice([1, 2, 3])
        b1 = random.randint(-5, 5)
        b2 = random.randint(-5, 5)
        mirror = {'m': m, 'u': u, 'v': v, 'a1': a1, 'b1': b1, 'a2': a2, 'b2': b2}

        # 三次运算的参数
        A = random.randint(-35, 35)
        B = random.randint(-35, 35)
        C = random.randint(-35, 35)
        D = random.randint(-35, 35)

        op1 = build_op_spec()
        op2 = build_op_spec()
        op3 = build_op_spec()

        # 非退化修正：避免 term_count=3 时两个映射分支均产生零系数
        if term_count == 3:
            sign1 = 1 if op_branch_is_plus(A, op1, T) else -1
            sign3 = 1 if op_branch_is_plus(D, op3, T) else -1
            if sign1 != sign3 and mirror['a1'] == 1 and mirror['a2'] == 1:
                if random.choice([True, False]):
                    mirror['a1'] = random.choice([2, 3])
                else:
                    mirror['a2'] = random.choice([2, 3])

        terms: List[Dict[str, Any]] = []
        # 运算一：A 与 X
        terms.append({'a': A, 'use_x': True, 'use_y': False, 'b': None, 'op': op1, 'label': '运算一'})
        # 运算二：B 与 C
        terms.append({'a': B, 'use_x': False, 'use_y': False, 'b': C, 'op': op2, 'label': '运算二'})
        # 可选运算三：D 与 Y
        if term_count == 3:
            terms.append({'a': D, 'use_x': False, 'use_y': True, 'b': None, 'op': op3, 'label': '运算三'})

        scenario = {
            'term_count': term_count,
            'terms': terms,
            'A': A, 'B': B, 'C': C, 'D': D,
            'T': T, 'P': P, 'plus_on_odd': plus_on_odd,
            'mirror': mirror
        }

        # 唯一性预筛选：确保以该场景与给定 X_true 计算的 target_sum 反推唯一且等于 X_true
        target = make_target_sum_general(scenario, x_true)
        cands = _compute_candidates(scenario, target)
        if len(cands) == 1 and cands[0] == int(x_true):
            return scenario

    # 若多次尝试仍未满足，返回最后一次采样（后续仍由 ans_assertion 二次拦截）
    return scenario

# ----------------------------
# 渲染文本（不含引号与花括号）
# ----------------------------
def render_desc(scenario: Dict[str, Any]) -> str:
    # 规则说明：明确“每次运算先校正左操作数 并以校正值作为左值参与加减”
    T = scenario['T']
    P = scenario['P']
    plus_on_odd = scenario['plus_on_odd']
    parts: List[str] = []
    parts.append(f'校正规则 若左操作数的绝对值不小于{T}则将其减去{T}否则加上{T} 每次运算先对左操作数进行校正 并将校正值作为左值与右操作数进行加减 分支判定与加减均只基于该校正值')
    for t in scenario['terms']:
        parts.append(op_description(t['op'], t['label']))
    if scenario['term_count'] == 3:
        parts.append(mirror_desc(scenario['mirror']))
    parts.append(bias_desc(P, plus_on_odd))
    text = ' '.join(parts)
    return text

def render_expr_text(scenario: Dict[str, Any], target_sum: int) -> str:
    A = scenario['A']; B = scenario['B']; C = scenario['C']; D = scenario['D']
    if scenario['term_count'] == 2:
        return f'表达式定义如下 R1 为将{A}校正后作为左操作数与X为右操作数按运算一计算得到的结果 R2 为将{B}校正后作为左操作数与{C}为右操作数按运算二计算得到的结果 将 R1 与 R2 相加得到基础和 再按终值修正规则得到的最终值等于 {target_sum}'
    else:
        return f'表达式定义如下 R1 为将{A}校正后作为左操作数与X为右操作数按运算一计算得到的结果 R2 为将{B}校正后作为左操作数与{C}为右操作数按运算二计算得到的结果 R3 为将{D}校正后作为左操作数与Y为右操作数按运算三计算得到的结果 其中 Y 由映射规则将 X 映射得到 将 R1 R2 R3 相加得到基础和 再按终值修正规则得到的最终值等于 {target_sum}'