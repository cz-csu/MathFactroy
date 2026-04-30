# operation_8_7.py
import random
import time
from typing import List, Union, Dict, Any, Optional

Number = Union[int, float]


def _apply_op(x: Number, y: Number, op: str) -> Number:
    """
    Apply a binary operation between x and y.
    Supported ops: '+', '-', '*', '/'.
    """
    if op == '+':
        return x + y
    if op == '-':
        return x - y
    if op == '*':
        return x * y
    if op == '/':
        if y == 0:
            raise ValueError('Division by zero in _apply_op')
        return x / y
    raise ValueError(f'Unsupported operator: {op}')


def choose_num_ops(min_len: int = 2, max_len: int = 4) -> int:
    """
    Choose the number of operators in the pipeline.
    """
    if min_len > max_len:
        min_len, max_len = max_len, min_len
    return random.randint(min_len, max_len)


def pick_op_sequence(n: int) -> List[str]:
    """
    Pick a sequence of n operators from ['+', '-', '*', '/'], with light compatibility rules:
    - Avoid having two consecutive '/' to reduce degeneracy.
    """
    ops_pool = ['+', '-', '*', '/']
    seq: List[str] = []
    for i in range(n):
        candidates = ops_pool[:]
        if i > 0 and seq[-1] == '/':
            candidates = ['+', '-', '*']  # avoid consecutive '/'
        seq.append(random.choice(candidates))
    return seq


def sample_params_for_ops(ops: List[str], lo: float = 0.5, hi: float = 12.0) -> List[float]:
    """
    Sample a positive float for each operator.
    For division, ensure strictly > 0 to avoid zero division.
    All parameters are kept positive for clarity.
    """
    params: List[float] = []
    for op in ops:
        val = random.uniform(lo, hi)
        # positivity guarantee
        if val <= 0:
            val = lo if lo > 0 else 0.5
        # division safe guard
        if op == '/' and val == 0.0:
            val = lo if lo > 0 else 1.0
        params.append(round(val, 4))
    return params


def sample_params_for_ops_int(ops: List[str], lo: int = 1, hi: int = 12) -> List[int]:
    """
    Sample a positive integer for each operator from a discrete grid [lo, hi].
    This supports efficient uniqueness verification via enumeration.
    """
    if lo < 1:
        lo = 1
    if hi < lo:
        hi = lo
    return [random.randint(lo, hi) for _ in ops]


def format_param_names(n: int) -> List[str]:
    """
    Provide n Greek-like parameter names for display.
    """
    greek = ['α', 'β', 'γ', 'δ', 'ε', 'ζ', 'η', 'θ', 'κ', 'λ', 'μ', 'ν', 'ξ', 'ρ', 'σ', 'τ', 'φ', 'χ', 'ψ', 'ω']
    if n <= len(greek):
        return greek[:n]
    # Fallback: extend with indexed names
    out = greek[:]
    k = 1
    while len(out) < n:
        out.append(f'θ{k}')
        k += 1
    return out[:n]


def choose_variant(n_params: int) -> str:
    """
    Choose parameter usage variant:
    - 'static': use the same parameter list every iteration
    - 'cycling': rotate parameters by iteration index
    """
    return random.choice(['static', 'cycling'])


def format_ops(ops: List[str]) -> str:
    """
    Human-readable operator sequence string.
    """
    return ' '.join(ops)


def format_param_pairs(names: List[str], params: List[float]) -> str:
    """
    Produce 'α=1.2, β=3.4, γ=...' style text.
    """
    pairs = [f'{n}={p}' for n, p in zip(names, params)]
    return ', '.join(pairs)


def format_recipe_text(ops: List[str], names: List[str], variant: str) -> str:
    """
    Human-readable description of the update rule, avoiding braces to keep YAML desc simple.
    Explicitly states operand roles and cycling index origin.
    """
    base = '每轮迭代从 D_n 开始 按照左到右的顺序 依次进行若干二元运算 每次运算以当前值为左操作数 以对应参数为右操作数 采用实数四则运算 不进行取整'
    steps_desc = []
    for i, (op, nm) in enumerate(zip(ops, names), 1):
        steps_desc.append(f'第{i}次用运算 {op} 与参数 {nm}')
    seq_part = ' '.join(steps_desc)
    if variant == 'static':
        var_text = '参数使用模式为静态模式 即每一轮迭代都从第1个参数开始按上述顺序使用'
    else:
        var_text = '参数使用模式为循环模式 即第 t 次迭代从第 t 个参数开始使用 t 从0开始计数 索引对参数个数取模'
    return f'{base} {seq_part} {var_text}'


def _param_index_for_step(j: int, t: int, m: int, variant: str) -> int:
    """
    Resolve which parameter index is used on iteration t for the j-th operator application.
    """
    if variant == 'static':
        return j
    # cycling: offset by t with modulo
    return (j + t) % m


def compute_dn_general(d0: Number,
                       ops: List[str],
                       params: List[Number],
                       steps: int,
                       variant: str = 'static') -> float:
    """
    Compute D_steps for a general pipeline of operators and parameters.

    Iteration rule (left-to-right per iteration):
    tmp = D_n
    for j in range(m):
        idx = j if variant == 'static' else (j + n) % m
        tmp = tmp (ops[j]) params[idx]
    D_{n+1} = tmp

    Returns result rounded to 6 decimals for stable evaluation.
    """
    d = float(d0)
    m = len(ops)
    for t in range(int(steps)):
        tmp = d
        for j in range(m):
            p_idx = _param_index_for_step(j, t, m, variant)
            tmp = _apply_op(tmp, params[p_idx], ops[j])
        d = tmp
    return round(float(d), 6)


def sample_param_deltas(ops: List[str],
                        params: List[Number],
                        min_changes: int = 1,
                        max_changes: int = 3,
                        lo: float = -3.0,
                        hi: float = 3.0) -> List[float]:
    """
    Sample a list of deltas (same length as params). Unchanged parameters have delta 0.0.
    Ensure param + delta stays positive. For division, positivity is already required.
    """
    n = len(params)
    if n == 0:
        return []
    k = random.randint(min_changes, min(max_changes, n))
    idxs = random.sample(list(range(n)), k)
    deltas = [0.0] * n
    for i in idxs:
        # Try multiple times to find a delta keeping positivity
        found = False
        for _ in range(100):
            delta = random.uniform(lo, hi)
            newv = float(params[i]) + delta
            if newv > 0:
                deltas[i] = round(delta, 4)
                found = True
                break
        if not found:
            deltas[i] = 0.0001
    return deltas


def format_deltas_text(names: List[str], deltas: List[float]) -> str:
    """
    Human-readable text for deltas, like:
    将 α 改为 α 加 1.2 且 将 γ 改为 γ 加 -0.5 其余参数不变
    保证“其余参数不变”仅出现一次。
    """
    changes = []
    for nm, dv in zip(names, deltas):
        if abs(dv) > 0:
            changes.append(f'将 {nm} 改为 {nm} 加 {dv}')
    if not changes:
        return '所有参数不变'
    if len(changes) == 1:
        return f'{changes[0]} 其余参数不变'
    return ' 且 '.join(changes) + ' 其余参数不变'


def delta_dn_multi_param(d0: Number,
                         ops: List[str],
                         params: List[Number],
                         deltas: List[float],
                         steps: int,
                         variant: str = 'static') -> float:
    """
    Compute change in D_steps when multiple parameters shift:
    params[i] -> params[i] + deltas[i] for all i.
    Returns D'_steps - D_steps, rounded to 6 decimals.
    """
    base = compute_dn_general(d0, ops, params, steps, variant)
    shifted_params = []
    for p, dv in zip(params, deltas):
        nv = float(p) + dv
        if nv <= 0:
            nv = 1e-6  # keep positive to avoid division issues
        shifted_params.append(nv)
    shifted = compute_dn_general(d0, ops, shifted_params, steps, variant)
    return round(shifted - base, 6)


def _median_lower(values: List[int]) -> int:
    s = sorted(values)
    m = len(s)
    return s[(m - 1) // 2]


def generate_param_clues(ops: List[str],
                         params: List[int],
                         d0: int,
                         steps: int,
                         variant: str,
                         grid_lo: int = 1,
                         grid_hi: int = 12) -> Dict[str, Any]:
    """
    Generate a set of aggregated numeric clues about parameters that uniquely determine them.
    The clues are designed to be solvable and verified unique within [grid_lo, grid_hi]^m.
    """
    m = len(params)
    # Core clues
    s = sum(params)
    sq = sum(p * p for p in params)
    fl = params[0] + params[-1]
    mm = max(params) - min(params)
    d1_static = compute_dn_general(d0, ops, params, 1, 'static')
    # First then last op applied on D0
    tmp = _apply_op(float(d0), float(params[0]), ops[0])
    partial_two = _apply_op(tmp, float(params[-1]), ops[-1])
    wsum = sum((i + 1) * params[i] for i in range(m))
    adj_sums = [params[i] + params[i + 1] for i in range(m - 1)]
    clues: Dict[str, Any] = {
        'sum': s,
        'sum_sq': sq,
        'first_last_sum': fl,
        'max_min_diff': mm,
        'd1_static': round(d1_static, 6),
        'partial_two': round(float(partial_two), 6),
        'weighted_sum': wsum,
        'adjacent_sums_sorted': sorted(adj_sums),
        'grid_lo': grid_lo,
        'grid_hi': grid_hi,
        'm': m,
        # include d0 so uniqueness check reproduces D1 correctly
        'd0_for_check': d0
    }
    # Median if m >= 3
    if m >= 3:
        clues['median_lower'] = _median_lower(params)
    # Verify uniqueness; raise if not unique
    ok = ensure_unique_clues(ops, params, clues, grid_lo, grid_hi, timeout_s=10.0)
    if not ok:
        raise ValueError('Clues are not unique for parameter identification; retry generation.')
    return clues


def ensure_unique_clues(ops: List[str],
                        true_params: List[int],
                        clues: Dict[str, Any],
                        grid_lo: Optional[int] = None,
                        grid_hi: Optional[int] = None,
                        timeout_s: float = 10.0) -> bool:
    """
    Enumerate the discrete grid [grid_lo, grid_hi]^m and count how many vectors satisfy all clues.
    Return True iff exactly 1 solution and it equals true_params.
    """
    start_t = time.time()
    m = clues.get('m', len(true_params))
    lo = grid_lo if grid_lo is not None else clues.get('grid_lo', 1)
    hi = grid_hi if grid_hi is not None else clues.get('grid_hi', 12)

    target_sum = clues['sum']
    target_sum_sq = clues['sum_sq']
    target_fl = clues['first_last_sum']
    target_mm = clues['max_min_diff']
    target_d1 = float(clues['d1_static'])
    target_partial_two = float(clues['partial_two'])
    target_wsum = clues['weighted_sum']
    target_adj_sorted = list(clues['adjacent_sums_sorted'])
    has_median = 'median_lower' in clues
    target_med = clues.get('median_lower', None)

    solutions: List[List[int]] = []

    # check d1 if d0 is provided
    d0_for_check = clues.get('d0_for_check', None)
    check_d1 = d0_for_check is not None

    cnt = 0

    def rec_build(idx: int, curr: List[int]) -> None:
        nonlocal cnt
        # timeout guard
        if (time.time() - start_t) > timeout_s:
            return
        if idx == m:
            cand = curr[:]
            # integer clues
            if sum(cand) != target_sum:
                return
            if sum(x * x for x in cand) != target_sum_sq:
                return
            if cand[0] + cand[-1] != target_fl:
                return
            if (max(cand) - min(cand)) != target_mm:
                return
            if has_median and _median_lower(cand) != target_med:
                return
            if sum((i + 1) * cand[i] for i in range(m)) != target_wsum:
                return
            adj = [cand[i] + cand[i + 1] for i in range(m - 1)]
            if sorted(adj) != target_adj_sorted:
                return
            # float clues
            if check_d1:
                d1 = compute_dn_general(d0_for_check, ops, cand, 1, 'static')
                if abs(d1 - target_d1) > 1e-6:
                    return
            # partial two-step check starting from d0_for_check (or 0.0 fallback)
            d0_local = d0_for_check if d0_for_check is not None else 0.0
            tmp_local = _apply_op(float(d0_local), float(cand[0]), ops[0])
            partial_two_local = _apply_op(tmp_local, float(cand[-1]), ops[-1])
            if abs(float(partial_two_local) - target_partial_two) > 1e-6:
                return

            cnt += 1
            solutions.append(cand)
            return
        else:
            # pruning by sum and sum of squares ranges
            for v in range(lo, hi + 1):
                curr.append(v)
                curr_sum = sum(curr)
                rem = m - len(curr)
                min_possible = curr_sum + rem * lo
                max_possible = curr_sum + rem * hi
                if not (min_possible <= target_sum <= max_possible):
                    curr.pop()
                    continue
                curr_sq = sum(x * x for x in curr)
                min_sq_possible = curr_sq + rem * (lo * lo)
                max_sq_possible = curr_sq + rem * (hi * hi)
                if not (min_sq_possible <= target_sum_sq <= max_sq_possible):
                    curr.pop()
                    continue

                rec_build(idx + 1, curr)
                curr.pop()

    rec_build(0, [])
    if cnt != 1:
        return False
    return solutions[0] == true_params


def format_clues_text(clues: Dict[str, Any],
                      param_names: Optional[List[str]] = None) -> str:
    """
    Human-readable text for clues. Avoid braces to keep YAML desc clean.
    """
    m = clues.get('m', 0)
    lines: List[str] = []
    lines.append(f'线索一 参数总和为 {clues["sum"]}')
    lines.append(f'线索二 参数平方和为 {clues["sum_sq"]}')
    lines.append(f'线索三 首尾参数之和为 {clues["first_last_sum"]}')
    lines.append(f'线索四 最大参数与最小参数的差为 {clues["max_min_diff"]}')
    lines.append(f'线索五 若采用静态模式 一次迭代后的值 D_1 为 {clues["d1_static"]}')
    lines.append(f'线索六 仅从初值依次进行首个运算再进行最后一个运算的结果为 {clues["partial_two"]}')
    lines.append(f'线索七 加权和 值为 1乘第一参数加2乘第二参数直至 {m} 乘第 {m} 个参数 的结果为 {clues["weighted_sum"]}')
    if 'median_lower' in clues:
        lines.append(f'线索八 参数按从小到大排列后的下中位数为 {clues["median_lower"]}')
    lines.append(f'线索九 相邻参数和的有序列表为 {", ".join(str(x) for x in clues["adjacent_sums_sorted"])}')
    lines.append(f'参数取值为正整数 并位于 {clues["grid_lo"]} 到 {clues["grid_hi"]} 的闭区间内')
    return '；'.join(lines)


def compute_static_minus_cycling(d0: Number,
                                 ops: List[str],
                                 params: List[Number],
                                 steps: int) -> float:
    """
    Helper for q4 to avoid inline quoted literals in YAML formulas.
    Returns D_static(steps) - D_cycling(steps), rounded to 6 decimals.
    """
    s = compute_dn_general(d0, ops, params, steps, 'static')
    c = compute_dn_general(d0, ops, params, steps, 'cycling')
    return round(s - c, 6)


def format_answer_num(x: Number, max_decimals: int = 6) -> str:
    """
    Format a number to a canonical string:
    - At most max_decimals decimals
    - Remove trailing zeros and trailing dot
    - Convert -0 to 0
    """
    try:
        xf = float(x)
    except Exception:
        return str(x)
    s = f"{xf:.{max_decimals}f}"
    s = s.rstrip('0').rstrip('.')
    if s == '-0':
        s = '0'
    return s