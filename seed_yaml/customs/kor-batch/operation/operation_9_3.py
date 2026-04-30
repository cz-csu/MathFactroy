# operation_9_7.py
import random
from typing import List, Tuple, Dict

def diamond(a: int, b: int) -> int:
    """
    自定义二元运算：a◇b = a + b + a*b。
    其同构为 (a+1)*(b+1) - 1，满足结合与交换。
    """
    return a + b + a * b

def chain_value(consts: List[int], var: int) -> int:
    """
    计算左结合链式表达：((((var ◇ c1) ◇ c2) ◇ ...) ◇ ck) 的值。
    在 f(z)=z+1 空间，对应 (var+1)*∏(ci+1) - 1。
    """
    prod = var + 1
    for c in consts:
        prod *= (c + 1)
    return prod - 1

def _divisors_in_range(n: int, low_f: int, high_f: int) -> List[int]:
    """
    返回 n 的因子列表，限定在 [low_f, high_f]。
    """
    ds = []
    i = 1
    while i * i <= n:
        if n % i == 0:
            j = n // i
            if low_f <= i <= high_f:
                ds.append(i)
            if j != i and low_f <= j <= high_f:
                ds.append(j)
        i += 1
    ds = sorted(set(ds))
    return ds

def _pick_k_factors_in_range(n: int, k: int, low_f: int, high_f: int):
    """
    在 [low_f, high_f] 范围内为 n 选择 k 个因子，其乘积恰为 n。
    允许重复因子。回溯搜索。
    返回因子列表（长度 k），若无解则返回 None。
    """
    if k == 1:
        return [n] if (low_f <= n <= high_f) else None

    divs = _divisors_in_range(n, low_f, high_f)
    random.shuffle(divs)

    def backtrack(rem: int, kk: int, start_idx: int):
        if kk == 1:
            if low_f <= rem <= high_f:
                return [rem]
            return None
        for i in range(start_idx, len(divs)):
            d = divs[i]
            if rem % d != 0:
                continue
            nxt = backtrack(rem // d, kk - 1, i)  # 允许重复使用 d
            if nxt is not None:
                return [d] + nxt
        return None

    return backtrack(n, k, 0)

def compute_span(x_low: int, x_high: int, y_low: int, y_high: int) -> int:
    """
    难度估计：x 与 y 区间长度的较大者。
    """
    return max(x_high - x_low, y_high - y_low)

def _pick_op_symbol() -> str:
    """
    随机选择题面运算符号（仅用于渲染），内部计算仍使用 diamond。
    """
    return random.choice(['◇', '⊙', '★'])

def _format_chain_expr(var_name: str, consts: List[int], op_symbol: str, var_position: int) -> str:
    """
    以左结合括号格式化链式表达，变量插入位置由 var_position 指定：
      例：len(consts)=2, var_position=1 -> ( c0{op}var ){op}c1
    输出不包含英文引号。
    """
    seq: List[str] = []
    ci = 0
    total_len = len(consts) + 1
    for i in range(total_len):
        if i == var_position:
            seq.append(var_name)
        else:
            seq.append(str(consts[ci]))
            ci += 1
    expr = seq[0]
    for i in range(1, len(seq)):
        expr = f'( {expr}{op_symbol}{seq[i]} )'
    return expr

def build_texts(lhs_consts: List[int], rhs_consts: List[int],
                uni_is_x: bool, uni_consts: List[int],
                mix_x_consts: List[int], mix_y_consts: List[int],
                op_symbol: str, mod_alpha: int, mod_beta: int, mod_r: int, mod_val: int) -> Dict[str, str]:
    """
    基于随机变量位置与括号结构，生成题面表达：
      - cross_lhs: 涉及 x 的链式表达
      - cross_rhs: 涉及 y 的链式表达
      - uni:      单变量链式表达（约束 x 或 y）
      - mix_l:    混合差值的 x 链式
      - mix_r:    混合差值的 y 链式
      - mod:      线性同余约束的说明文本
    """
    var_pos_lhs = random.randint(0, len(lhs_consts))  # x 的位置
    var_pos_rhs = random.randint(0, len(rhs_consts))  # y 的位置
    var_pos_uni = random.randint(0, len(uni_consts))  # x 或 y 的位置
    var_pos_mx = random.randint(0, len(mix_x_consts))
    var_pos_my = random.randint(0, len(mix_y_consts))

    cross_lhs = _format_chain_expr('x', lhs_consts, op_symbol, var_pos_lhs)
    cross_rhs = _format_chain_expr('y', rhs_consts, op_symbol, var_pos_rhs)
    uni_var = 'x' if uni_is_x else 'y'
    uni_text = _format_chain_expr(uni_var, uni_consts, op_symbol, var_pos_uni)

    mix_l_text = _format_chain_expr('x', mix_x_consts, op_symbol, var_pos_mx)
    mix_r_text = _format_chain_expr('y', mix_y_consts, op_symbol, var_pos_my)

    mod_text = f'在线性表达 {mod_alpha}*(x+1)+{mod_beta}*(y+1) 上 以模 {mod_r} 取余 结果为 {mod_val}'

    return {
        'cross_lhs': cross_lhs,
        'cross_rhs': cross_rhs,
        'uni': uni_text,
        'mix_l': mix_l_text,
        'mix_r': mix_r_text,
        'mod': mod_text,
    }

def solve_pairs(lhs_consts: List[int], rhs_consts: List[int],
                uni_is_x: bool, uni_consts: List[int], t_val: int,
                mix_x_consts: List[int], mix_y_consts: List[int], mix_delta: int,
                mod_alpha: int, mod_beta: int, mod_r: int, mod_val: int,
                x_low: int, x_high: int, y_low: int, y_high: int) -> List[Tuple[int, int]]:
    """
    在范围内枚举所有满足四类约束的有序对 (x,y)：
      1) 单变量链式：chain_value(uni_consts, XorY) == t_val
      2) 交叉链乘积等式：∏(lhs_consts+1)*(x+1) = ∏(rhs_consts+1)*(y+1)
      3) 混合差值链：chain_value(mix_x_consts, x) - chain_value(mix_y_consts, y) == mix_delta
      4) 线性同余： (mod_alpha*(x+1) + mod_beta*(y+1)) % mod_r == mod_val
    剪枝策略：若 uni_is_x 为真 则枚举 x 并由 2) 唯一确定 y；否则枚举 y 并由 2) 确定 x。
    返回按 x 升序、y 升序的唯一解列表。
    """
    sols: List[Tuple[int, int]] = []

    lhs_prod = 1
    for c in lhs_consts:
        lhs_prod *= (c + 1)
    rhs_prod = 1
    for c in rhs_consts:
        rhs_prod *= (c + 1)

    if uni_is_x:
        for x in range(x_low, x_high + 1):
            # 1) 单变量链式
            if chain_value(uni_consts, x) != t_val:
                continue
            # 2) 交叉链乘积等式 -> 回推 y
            numer = lhs_prod * (x + 1)
            if numer % rhs_prod != 0:
                continue
            y = numer // rhs_prod - 1
            if not (y_low <= y <= y_high):
                continue
            # 3) 混合差值链
            if chain_value(mix_x_consts, x) - chain_value(mix_y_consts, y) != mix_delta:
                continue
            # 4) 线性同余
            if (mod_alpha * (x + 1) + mod_beta * (y + 1)) % mod_r != mod_val:
                continue
            sols.append((x, y))
    else:
        for y in range(y_low, y_high + 1):
            # 1) 单变量链式
            if chain_value(uni_consts, y) != t_val:
                continue
            # 2) 交叉链乘积等式 -> 回推 x
            numer = rhs_prod * (y + 1)
            if numer % lhs_prod != 0:
                continue
            x = numer // lhs_prod - 1
            if not (x_low <= x <= x_high):
                continue
            # 3) 混合差值链
            if chain_value(mix_x_consts, x) - chain_value(mix_y_consts, y) != mix_delta:
                continue
            # 4) 线性同余
            if (mod_alpha * (x + 1) + mod_beta * (y + 1)) % mod_r != mod_val:
                continue
            sols.append((x, y))

    sols = sorted(list(set(sols)))
    return sols

def format_pairs(pairs: List[Tuple[int, int]]) -> str:
    """
    标准化输出：严格无空格的列表字符串，例如 [(2,3)] 或 [(2,3),(4,5)]。
    """
    if not pairs:
        return '[]'
    inner = ','.join([f'({x},{y})' for (x, y) in pairs])
    return f'[{inner}]'

def gen_params(x_low: int, x_high: int, y_low: int, y_high: int,
               coef_min: int, coef_max: int, s_max: int) -> Dict[str, object]:
    """
    生成满足唯一解的参数集：
      - 选择 (x*, y*) ∈ [x_low, x_high] × [y_low, y_high]
      - 单变量链：长度 L ∈ {2,3}，uni_is_x ∈ {True, False}
      - 交叉链：左右常数数目分别 m,n ∈ {2,3}
      - 混合差值链：长度 px, py ∈ {1,2}
      - 线性同余：mod_r ∈ {7,11,13}，mod_alpha,mod_beta ∈ [1,5]
      - 系数均在 [coef_min, coef_max]
      - 文本运算符号 op_symbol 随机
    通过 solve_pairs 验证唯一解。
    """
    if x_low < 1 or y_low < 1:
        raise ValueError('x_low 与 y_low 必须为正整数下界')

    tries = 400
    for _ in range(tries):
        x_star = random.randint(x_low, x_high)
        y_star = random.randint(y_low, y_high)

        op_symbol = _pick_op_symbol()

        # 单变量链参数
        uni_is_x = random.choice([True, False])
        uni_len = random.choice([2, 3])
        uni_consts = [random.randint(coef_min, coef_max) for _ in range(uni_len)]
        t_val = chain_value(uni_consts, x_star if uni_is_x else y_star)

        # 交叉链参数（左右常数数目 m, n）
        m = random.choice([2, 3])
        n = random.choice([2, 3])

        s_candidates = list(range(1, max(1, s_max) + 1))
        random.shuffle(s_candidates)

        # 混合差值链参数
        px = random.choice([1, 2])
        py = random.choice([1, 2])
        mix_x_consts = [random.randint(coef_min, coef_max) for _ in range(px)]
        mix_y_consts = [random.randint(coef_min, coef_max) for _ in range(py)]
        mix_delta = chain_value(mix_x_consts, x_star) - chain_value(mix_y_consts, y_star)

        # 线性同余参数
        mod_r = random.choice([7, 11, 13])
        mod_alpha = random.randint(1, 5)
        mod_beta = random.randint(1, 5)
        mod_val = (mod_alpha * (x_star + 1) + mod_beta * (y_star + 1)) % mod_r

        found = False
        lhs_consts: List[int] = []
        rhs_consts: List[int] = []

        for s in s_candidates:
            # 目标乘积（因子在 +1 空间选择）
            A_target = s * (y_star + 1)  # 左侧常数乘积
            C_target = s * (x_star + 1)  # 右侧常数乘积

            # 在 (coef_min+1, coef_max+1) 范围内选择因子
            low_f = coef_min + 1
            high_f = coef_max + 1

            flhs = _pick_k_factors_in_range(A_target, m, low_f, high_f)
            frhs = _pick_k_factors_in_range(C_target, n, low_f, high_f)
            if flhs is None or frhs is None:
                continue

            lhs_tmp = [f - 1 for f in flhs]
            rhs_tmp = [f - 1 for f in frhs]

            # 基本边界检查
            if not all(coef_min <= a <= coef_max for a in lhs_tmp):
                continue
            if not all(coef_min <= a <= coef_max for a in rhs_tmp):
                continue

            # 验证唯一解：四类约束同时成立且仅有 (x_star, y_star) 一解
            sols = solve_pairs(lhs_tmp, rhs_tmp, uni_is_x, uni_consts, t_val,
                               mix_x_consts, mix_y_consts, mix_delta,
                               mod_alpha, mod_beta, mod_r, mod_val,
                               x_low, x_high, y_low, y_high)
            if len(sols) == 1 and sols[0] == (x_star, y_star):
                lhs_consts, rhs_consts = lhs_tmp, rhs_tmp
                found = True
                break

        if found:
            return {
                'lhs_consts': lhs_consts,
                'rhs_consts': rhs_consts,
                'uni_is_x': uni_is_x,
                'uni_consts': uni_consts,
                't_val': t_val,
                'op_symbol': op_symbol,
                'mix_x_consts': mix_x_consts,
                'mix_y_consts': mix_y_consts,
                'mix_delta': mix_delta,
                'mod_alpha': mod_alpha,
                'mod_beta': mod_beta,
                'mod_r': mod_r,
                'mod_val': mod_val,
            }

    raise RuntimeError('无法在给定参数范围与系数限制下生成唯一解实例 请扩大范围或调整限制')