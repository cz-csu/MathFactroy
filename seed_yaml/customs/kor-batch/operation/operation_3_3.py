# operation_3_7.py
from typing import List, Tuple, Optional
import random

def gen_c_candidates(c_min: int, c_max: int, size: int) -> List[int]:
    """
    生成 c 的候选集合：闭区间 [c_min, c_max] 中随机抽取 size 个整数，去重并排序。
    若 size 超过区间容量则返回完整区间；自动修正 c_min > c_max 的情况。
    """
    if c_min > c_max:
        c_min, c_max = c_max, c_min
    universe = list(range(c_min, c_max + 1))
    if size <= 0:
        size = 1
    if size >= len(universe):
        res = universe
    else:
        res = random.sample(universe, size)
    res = sorted(set(res))
    return res

def list_to_str(xs: List[int]) -> str:
    """
    将整数列表转为逗号分隔的字符串。
    """
    return ', '.join(str(x) for x in xs)

def make_a_rule_text(a_rule_type: int,
                     a_divisor: int,
                     a_mod: int,
                     a_remainder: int,
                     a_lower: int,
                     a_upper: int) -> str:
    """
    生成 a 的规则文本说明。
    """
    if a_rule_type == 0:
        return f"a 必须是 {a_divisor} 的倍数"
    elif a_rule_type == 1:
        return f"a 在模 {a_mod} 意义下与余数 {a_remainder} 同余"
    else:
        return f"a 必须位于区间 [{a_lower}, {a_upper}]"

def make_b_rule_text(b_rule_type: int,
                     b_lower: int,
                     b_upper: int,
                     b_mod: int,
                     b_remainder: int) -> str:
    """
    生成 b 的规则文本说明。
    """
    if b_rule_type == 0:
        return f"b 位于区间 [{b_lower}, {b_upper}] 且在模 {b_mod} 意义下与余数 {b_remainder} 同余"
    elif b_rule_type == 1:
        return f"b 位于区间 [{b_lower}, {b_upper}]"
    else:
        return f"b 在模 {b_mod} 意义下与余数 {b_remainder} 同余"

def make_c_rule_text(link_type: int, c_mod: int, c_remainder: int) -> str:
    """
    生成 c 的同余耦合规则描述：
      0 -> c 在模 {c_mod} 下与余数 {c_remainder} 同余
      1 -> c 在模 {c_mod} 下与 a 同余
      2 -> c 在模 {c_mod} 下与 b 同余
    """
    if link_type == 0:
        return f"c 在模 {c_mod} 意义下与余数 {c_remainder} 同余"
    elif link_type == 1:
        return f"c 在模 {c_mod} 意义下与 a 同余"
    else:
        return f"c 在模 {c_mod} 意义下与 b 同余"

def make_parity_rule_text(parity_couple_type: int) -> str:
    """
    生成 a 与 b 的奇偶耦合规则描述：
      0 -> 无额外奇偶性耦合要求
      1 -> a 与 b 必须具有相同奇偶性
      2 -> a 与 b 必须具有不同奇偶性
    """
    if parity_couple_type == 0:
        return "无额外奇偶性耦合要求"
    elif parity_couple_type == 1:
        return "a 与 b 必须具有相同奇偶性"
    else:
        return "a 与 b 必须具有不同奇偶性"

def make_obj_text(w_a: int, w_b: int, w_c: int, d_value: int) -> str:
    """
    生成加权目标函数的可读文本。
    """
    return f"目标为 {w_a}×a + {w_b}×b + {w_c}×c + d"

def _fmt_offset(off: int) -> str:
    """
    将偏移项格式化为 ' + k' 或 ' - k'。
    """
    return f" + {off}" if off >= 0 else f" - {abs(off)}"

def make_ab_linear_text(p_lin_a: int, p_lin_b: int, lin_low: int, lin_high: int) -> str:
    """
    生成联合线性约束文本：p_lin_a×a + p_lin_b×b 位于区间 [lin_low, lin_high]
    """
    return f"{p_lin_a}×a + {p_lin_b}×b 位于区间 [{lin_low}, {lin_high}]"

def make_ab_mod_text(alpha_ab_mod: int, beta_ab_mod: int, ab_mod_m: int, ab_mod_r: int) -> str:
    """
    生成联合同余约束文本：alpha_ab_mod×a + beta_ab_mod×b 在模 ab_mod_m 意义下与余数 ab_mod_r 同余
    """
    return f"{alpha_ab_mod}×a + {beta_ab_mod}×b 在模 {ab_mod_m} 意义下与余数 {ab_mod_r} 同余"

def make_c_bounds_text(alpha_c_lb: int, beta_c_lb: int, t_lb: int, c_lb_offset: int,
                       alpha_c_ub: int, beta_c_ub: int, t_ub: int, c_ub_offset: int) -> str:
    """
    生成 c 的由 a b 决定的上下界文本：
    c ≥ floor((alpha_c_lb×a + beta_c_lb×b)/t_lb) + c_lb_offset 且
    c ≤ floor((alpha_c_ub×a + beta_c_ub×b)/t_ub) + c_ub_offset
    采用带符号格式避免出现 '+ -k'。
    """
    lb_str = _fmt_offset(c_lb_offset)
    ub_str = _fmt_offset(c_ub_offset)
    return (f"c 同时满足 c ≥ floor(({alpha_c_lb}×a + {beta_c_lb}×b)/{t_lb}){lb_str} "
            f"且 c ≤ floor(({alpha_c_ub}×a + {beta_c_ub}×b)/{t_ub}){ub_str}")

# ============================
# 可行性与唯一性辅助：内部枚举与修复
# ============================

def _enumerate_feasible_ab_general(sum_target: int,
                                  a_rule_type: int,
                                  a_divisor: int,
                                  a_mod: int,
                                  a_remainder: int,
                                  a_lower: int,
                                  a_upper: int,
                                  b_rule_type: int,
                                  b_lower: int,
                                  b_upper: int,
                                  b_mod: int,
                                  b_remainder: int,
                                  parity_couple_type: int,
                                  p_lin_a: int,
                                  p_lin_b: int,
                                  lin_low: int,
                                  lin_high: int,
                                  alpha_ab_mod: int,
                                  beta_ab_mod: int,
                                  ab_mod_m: int,
                                  ab_mod_r: int) -> List[Tuple[int, int]]:
    """
    枚举所有满足下列规则的 (a, b)：
    - a, b 为非负整数，且 a + b = sum_target
    - a 的规则由 a_rule_type 决定：
        0: a % a_divisor == 0
        1: a % a_mod == a_remainder
        2: a_lower <= a <= a_upper
    - b 的规则由 b_rule_type 决定：
        0: b_lower <= b <= b_upper 且 b % b_mod == b_remainder
        1: b_lower <= b <= b_upper
        2: b % b_mod == b_remainder
    - 奇偶耦合：
        0: 无
        1: a%2 == b%2
        2: a%2 != b%2
    - 联合线性约束：p_lin_a*a + p_lin_b*b 位于 [lin_low, lin_high]
    - 联合同余约束：(alpha_ab_mod*a + beta_ab_mod*b) % ab_mod_m == ab_mod_r
    """
    feas: List[Tuple[int, int]] = []
    if sum_target < 0:
        return feas
    # 修正参数边界
    if a_divisor <= 0:
        a_divisor = 1
    if a_mod <= 0:
        a_mod = 1
    a_remainder = a_remainder % a_mod

    if b_mod <= 0:
        b_mod = 1
    b_remainder = b_remainder % b_mod

    if ab_mod_m <= 0:
        ab_mod_m = 1
    ab_mod_r = ab_mod_r % ab_mod_m

    a_lower_eff = max(0, a_lower)
    a_upper_eff = min(sum_target, a_upper)

    # 遍历所有 a
    for a in range(0, sum_target + 1):
        # 先检查 a 规则
        if a_rule_type == 0:
            ok_a = (a % a_divisor == 0)
        elif a_rule_type == 1:
            ok_a = (a % a_mod == a_remainder)
        else:
            ok_a = (a_lower_eff <= a <= a_upper_eff)
        if not ok_a:
            continue

        b = sum_target - a
        if b < 0:
            continue

        # 再检查 b 规则
        if b_rule_type == 0:
            ok_b = (b_lower <= b <= b_upper) and (b % b_mod == b_remainder)
        elif b_rule_type == 1:
            ok_b = (b_lower <= b <= b_upper)
        else:
            ok_b = (b >= 0) and (b % b_mod == b_remainder)
        if not ok_b:
            continue

        # 奇偶耦合
        if parity_couple_type == 1 and (a % 2 != b % 2):
            continue
        if parity_couple_type == 2 and (a % 2 == b % 2):
            continue

        # 联合线性约束
        lin_val = p_lin_a * a + p_lin_b * b
        if not (lin_low <= lin_val <= lin_high):
            continue

        # 联合同余约束
        if (alpha_ab_mod * a + beta_ab_mod * b) % ab_mod_m != ab_mod_r:
            continue

        feas.append((a, b))
    return feas

def _valid_c_values_for_ab(a: int,
                           b: int,
                           c_candidates: List[int],
                           c_mod: int,
                           link_type: int,
                           c_remainder: int,
                           alpha_c_lb: int,
                           beta_c_lb: int,
                           t_lb: int,
                           c_lb_offset: int,
                           alpha_c_ub: int,
                           beta_c_ub: int,
                           t_ub: int,
                           c_ub_offset: int) -> List[int]:
    """
    根据 c 的耦合规则过滤 c_candidates：
      - 同余耦合：
        link_type == 0: c % c_mod == c_remainder
        link_type == 1: c % c_mod == a % c_mod
        link_type == 2: c % c_mod == b % c_mod
      - 动态上下界：
        c ≥ floor((alpha_c_lb*a + beta_c_lb*b)/t_lb) + c_lb_offset
        c ≤ floor((alpha_c_ub*a + beta_c_ub*b)/t_ub) + c_ub_offset
    """
    if c_mod <= 0:
        c_mod = 1
    if t_lb <= 0:
        t_lb = 1
    if t_ub <= 0:
        t_ub = 1

    if link_type == 0:
        target_rem = c_remainder % c_mod
    elif link_type == 1:
        target_rem = a % c_mod
    else:
        target_rem = b % c_mod

    lower_bound = (alpha_c_lb * a + beta_c_lb * b) // t_lb + c_lb_offset
    upper_bound = (alpha_c_ub * a + beta_c_ub * b) // t_ub + c_ub_offset

    filtered = []
    for c in c_candidates:
        if c % c_mod != target_rem:
            continue
        if c < lower_bound or c > upper_bound:
            continue
        filtered.append(c)
    return filtered

def evaluate_max_general(sum_target: int,
                         d_value: int,
                         c_candidates: List[int],
                         a_rule_type: int,
                         a_divisor: int,
                         a_mod: int,
                         a_remainder: int,
                         a_lower: int,
                         a_upper: int,
                         b_rule_type: int,
                         b_lower: int,
                         b_upper: int,
                         b_mod: int,
                         b_remainder: int,
                         parity_couple_type: int,
                         c_mod: int,
                         link_type: int,
                         c_remainder: int,
                         w_a: int,
                         w_b: int,
                         w_c: int,
                         p_lin_a: int,
                         p_lin_b: int,
                         lin_low: int,
                         lin_high: int,
                         alpha_ab_mod: int,
                         beta_ab_mod: int,
                         ab_mod_m: int,
                         ab_mod_r: int,
                         alpha_c_lb: int,
                         beta_c_lb: int,
                         t_lb: int,
                         c_lb_offset: int,
                         alpha_c_ub: int,
                         beta_c_ub: int,
                         t_ub: int,
                         c_ub_offset: int) -> int:
    """
    计算加权目标 w_a*a + w_b*b + w_c*c + d 的最大值。
    若不存在可行三元组则返回一个很小的哨兵值。
    """
    feasible_ab = _enumerate_feasible_ab_general(
        sum_target, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        p_lin_a, p_lin_b, lin_low, lin_high, alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r
    )
    best_val: Optional[int] = None
    for a, b in feasible_ab:
        valids = _valid_c_values_for_ab(a, b, c_candidates, c_mod, link_type, c_remainder,
                                        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
                                        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset)
        if not valids:
            continue
        # w_c > 0 保证最大值对应最大 c
        c_best = max(valids)
        cur = w_a * a + w_b * b + w_c * c_best + d_value
        if best_val is None or cur > best_val:
            best_val = cur
    if best_val is None:
        return -10**9
    return best_val

def get_lexicographic_optimal_general(sum_target: int,
                                      d_value: int,
                                      c_candidates: List[int],
                                      a_rule_type: int,
                                      a_divisor: int,
                                      a_mod: int,
                                      a_remainder: int,
                                      a_lower: int,
                                      a_upper: int,
                                      b_rule_type: int,
                                      b_lower: int,
                                      b_upper: int,
                                      b_mod: int,
                                      b_remainder: int,
                                      parity_couple_type: int,
                                      c_mod: int,
                                      link_type: int,
                                      c_remainder: int,
                                      w_a: int,
                                      w_b: int,
                                      w_c: int,
                                      p_lin_a: int,
                                      p_lin_b: int,
                                      lin_low: int,
                                      lin_high: int,
                                      alpha_ab_mod: int,
                                      beta_ab_mod: int,
                                      ab_mod_m: int,
                                      ab_mod_r: int,
                                      alpha_c_lb: int,
                                      beta_c_lb: int,
                                      t_lb: int,
                                      c_lb_offset: int,
                                      alpha_c_ub: int,
                                      beta_c_ub: int,
                                      t_ub: int,
                                      c_ub_offset: int) -> List[int]:
    """
    返回所有最优解中的字典序最小的 [a, b, c]。
    若不存在可行解返回 []。
    """
    feasible_ab = _enumerate_feasible_ab_general(
        sum_target, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        p_lin_a, p_lin_b, lin_low, lin_high, alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r
    )
    best_val: Optional[int] = None
    best_triple: Optional[Tuple[int, int, int]] = None
    for a, b in feasible_ab:
        valids = _valid_c_values_for_ab(a, b, c_candidates, c_mod, link_type, c_remainder,
                                        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
                                        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset)
        if not valids:
            continue
        c_best = max(valids)  # w_c > 0
        cur = w_a * a + w_b * b + w_c * c_best + d_value
        if (best_val is None) or (cur > best_val):
            best_val = cur
            best_triple = (a, b, c_best)
        elif cur == best_val:
            candidate = (a, b, c_best)
            if best_triple is None or candidate < best_triple:
                best_triple = candidate
    if best_triple is None:
        return []
    return [best_triple[0], best_triple[1], best_triple[2]]

def count_optima_general(sum_target: int,
                         d_value: int,
                         c_candidates: List[int],
                         a_rule_type: int,
                         a_divisor: int,
                         a_mod: int,
                         a_remainder: int,
                         a_lower: int,
                         a_upper: int,
                         b_rule_type: int,
                         b_lower: int,
                         b_upper: int,
                         b_mod: int,
                         b_remainder: int,
                         parity_couple_type: int,
                         c_mod: int,
                         link_type: int,
                         c_remainder: int,
                         w_a: int,
                         w_b: int,
                         w_c: int,
                         p_lin_a: int,
                         p_lin_b: int,
                         lin_low: int,
                         lin_high: int,
                         alpha_ab_mod: int,
                         beta_ab_mod: int,
                         ab_mod_m: int,
                         ab_mod_r: int,
                         alpha_c_lb: int,
                         beta_c_lb: int,
                         t_lb: int,
                         c_lb_offset: int,
                         alpha_c_ub: int,
                         beta_c_ub: int,
                         t_ub: int,
                         c_ub_offset: int) -> int:
    """
    统计达到最大值的最优解三元组数量。
    """
    feasible_ab = _enumerate_feasible_ab_general(
        sum_target, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        p_lin_a, p_lin_b, lin_low, lin_high, alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r
    )
    best_val: Optional[int] = None
    count = 0
    for a, b in feasible_ab:
        valids = _valid_c_values_for_ab(a, b, c_candidates, c_mod, link_type, c_remainder,
                                        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
                                        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset)
        if not valids:
            continue
        c_best = max(valids)  # w_c > 0
        cur = w_a * a + w_b * b + w_c * c_best + d_value
        if (best_val is None) or (cur > best_val):
            best_val = cur
            count = 1
        elif cur == best_val:
            count += 1
    return 0 if best_val is None else count

def assert_valid_instance_general(sum_target: int,
                                  d_value: int,
                                  c_candidates: List[int],
                                  a_rule_type: int,
                                  a_divisor: int,
                                  a_mod: int,
                                  a_remainder: int,
                                  a_lower: int,
                                  a_upper: int,
                                  b_rule_type: int,
                                  b_lower: int,
                                  b_upper: int,
                                  b_mod: int,
                                  b_remainder: int,
                                  parity_couple_type: int,
                                  c_mod: int,
                                  link_type: int,
                                  c_remainder: int,
                                  w_a: int,
                                  w_b: int,
                                  w_c: int,
                                  p_lin_a: int,
                                  p_lin_b: int,
                                  lin_low: int,
                                  lin_high: int,
                                  alpha_ab_mod: int,
                                  beta_ab_mod: int,
                                  ab_mod_m: int,
                                  ab_mod_r: int,
                                  alpha_c_lb: int,
                                  beta_c_lb: int,
                                  t_lb: int,
                                  c_lb_offset: int,
                                  alpha_c_ub: int,
                                  beta_c_ub: int,
                                  t_ub: int,
                                  c_ub_offset: int) -> bool:
    """
    验证实例可解：至少存在一个最优解三元组。
    """
    cnt = count_optima_general(
        sum_target, d_value, c_candidates,
        a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod, link_type, c_remainder,
        w_a, w_b, w_c,
        p_lin_a, p_lin_b, lin_low, lin_high,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return cnt > 0

def assert_unique_opt_general(sum_target: int,
                              d_value: int,
                              c_candidates: List[int],
                              a_rule_type: int,
                              a_divisor: int,
                              a_mod: int,
                              a_remainder: int,
                              a_lower: int,
                              a_upper: int,
                              b_rule_type: int,
                              b_lower: int,
                              b_upper: int,
                              b_mod: int,
                              b_remainder: int,
                              parity_couple_type: int,
                              c_mod: int,
                              link_type: int,
                              c_remainder: int,
                              w_a: int,
                              w_b: int,
                              w_c: int,
                              p_lin_a: int,
                              p_lin_b: int,
                              lin_low: int,
                              lin_high: int,
                              alpha_ab_mod: int,
                              beta_ab_mod: int,
                              ab_mod_m: int,
                              ab_mod_r: int,
                              alpha_c_lb: int,
                              beta_c_lb: int,
                              t_lb: int,
                              c_lb_offset: int,
                              alpha_c_ub: int,
                              beta_c_ub: int,
                              t_ub: int,
                              c_ub_offset: int) -> bool:
    """
    验证实例具有唯一最优解：最优解三元组数量恰为 1。
    """
    cnt = count_optima_general(
        sum_target, d_value, c_candidates,
        a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod, link_type, c_remainder,
        w_a, w_b, w_c,
        p_lin_a, p_lin_b, lin_low, lin_high,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return cnt == 1

# ============================
# 新增：参数修复与唯一性增强的自定义操作符
# ============================

def calc_lin_low_eff(sum_target: int, p_lin_a: int, p_lin_b: int, lin_low: int, lin_high: int) -> int:
    """
    放宽联合线性约束的下界，使其不高于可达最小值。
    """
    # p_lin_a、p_lin_b 在 YAML 中已限制为正数
    min_val = min(p_lin_a, p_lin_b) * sum_target
    eff_low = min(lin_low, min_val)
    if eff_low < 0:
        eff_low = 0
    return eff_low

def calc_lin_high_eff(sum_target: int, p_lin_a: int, p_lin_b: int, lin_low: int, lin_high: int) -> int:
    """
    放宽联合线性约束的上界，使其不低于可达最大值。
    """
    max_val = max(p_lin_a, p_lin_b) * sum_target
    eff_high = max(lin_high, max_val)
    return eff_high

def calc_c_mod_eff(c_mod: int) -> int:
    """
    保证 c 的模参数至少为 2。
    """
    return max(2, c_mod)

def calc_c_remainder_eff(c_candidates: List[int], link_type: int, c_mod_eff: int, c_remainder: int) -> int:
    """
    若 link_type=0 且固定余数与候选集合不匹配，则改为集合中某个可匹配余数。
    其它情形返回归一化余数。
    """
    if c_mod_eff <= 0:
        c_mod_eff = 2
    if link_type == 0:
        rem_set = {c % c_mod_eff for c in c_candidates}
        cur = c_remainder % c_mod_eff
        if cur in rem_set:
            return cur
        # 选用候选集合中第一个余数
        chosen = next(iter(rem_set)) if rem_set else 0
        return chosen
    else:
        return c_remainder % c_mod_eff

def calc_ab_mod_r_eff(sum_target: int,
                      a_rule_type: int,
                      a_divisor: int,
                      a_mod: int,
                      a_remainder: int,
                      a_lower: int,
                      a_upper: int,
                      b_rule_type: int,
                      b_lower: int,
                      b_upper: int,
                      b_mod: int,
                      b_remainder: int,
                      parity_couple_type: int,
                      p_lin_a: int,
                      p_lin_b: int,
                      lin_low_eff: int,
                      lin_high_eff: int,
                      alpha_ab_mod: int,
                      beta_ab_mod: int,
                      ab_mod_m: int,
                      ab_mod_r: int) -> int:
    """
    基于放宽后的线性约束，先不考虑联合同余约束枚举可行 (a,b)，
    并将 ab_mod_r_eff 调整为某个可行 (a,b) 实际的模值，确保至少存在满足联合同余的解。
    若仍无可行 (a,b)，返回原余数的归一化值。
    """
    # 暂时取消联合同余约束判断，先找到一个 (a,b)
    feas_no_mod: List[Tuple[int, int]] = []
    if a_divisor <= 0:
        a_divisor = 1
    if a_mod <= 0:
        a_mod = 1
    a_remainder = a_remainder % a_mod
    if b_mod <= 0:
        b_mod = 1
    b_remainder = b_remainder % b_mod

    a_lower_eff = max(0, a_lower)
    a_upper_eff = min(sum_target, a_upper)

    for a in range(0, sum_target + 1):
        # a 规则
        if a_rule_type == 0:
            ok_a = (a % a_divisor == 0)
        elif a_rule_type == 1:
            ok_a = (a % a_mod == a_remainder)
        else:
            ok_a = (a_lower_eff <= a <= a_upper_eff)
        if not ok_a:
            continue
        b = sum_target - a
        if b < 0:
            continue
        # b 规则
        if b_rule_type == 0:
            ok_b = (b_lower <= b <= b_upper) and (b % b_mod == b_remainder)
        elif b_rule_type == 1:
            ok_b = (b_lower <= b <= b_upper)
        else:
            ok_b = (b >= 0) and (b % b_mod == b_remainder)
        if not ok_b:
            continue
        # 奇偶
        if parity_couple_type == 1 and (a % 2 != b % 2):
            continue
        if parity_couple_type == 2 and (a % 2 == b % 2):
            continue
        # 线性
        lin_val = p_lin_a * a + p_lin_b * b
        if not (lin_low_eff <= lin_val <= lin_high_eff):
            continue
        feas_no_mod.append((a, b))

    if not feas_no_mod or ab_mod_m <= 0:
        return ab_mod_r % (ab_mod_m if ab_mod_m > 0 else 1)
    # 选第一个可行对并设定余数
    a0, b0 = feas_no_mod[0]
    return (alpha_ab_mod * a0 + beta_ab_mod * b0) % ab_mod_m

def choose_unique_weights_general(sum_target: int,
                                  d_value: int,
                                  c_candidates: List[int],
                                  a_rule_type: int,
                                  a_divisor: int,
                                  a_mod: int,
                                  a_remainder: int,
                                  a_lower: int,
                                  a_upper: int,
                                  b_rule_type: int,
                                  b_lower: int,
                                  b_upper: int,
                                  b_mod: int,
                                  b_remainder: int,
                                  parity_couple_type: int,
                                  c_mod_eff: int,
                                  link_type: int,
                                  c_remainder_eff: int,
                                  w_a0: int,
                                  w_b0: int,
                                  w_c0: int,
                                  p_lin_a: int,
                                  p_lin_b: int,
                                  lin_low_eff: int,
                                  lin_high_eff: int,
                                  alpha_ab_mod: int,
                                  beta_ab_mod: int,
                                  ab_mod_m: int,
                                  ab_mod_r_eff: int,
                                  alpha_c_lb: int,
                                  beta_c_lb: int,
                                  t_lb: int,
                                  c_lb_offset: int,
                                  alpha_c_ub: int,
                                  beta_c_ub: int,
                                  t_ub: int,
                                  c_ub_offset: int) -> Tuple[int, int, int]:
    """
    搜索一组权重 (w_a, w_b) 使得最优解唯一；若原权重已唯一则不改动。
    保持 w_c 为正不变。
    """
    def count_for_weights(wa: int, wb: int) -> int:
        return count_optima_general(
            sum_target, d_value, c_candidates,
            a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
            b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
            c_mod_eff, link_type, c_remainder_eff,
            wa, wb, w_c0,
            p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
            alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff,
            alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
            alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
        )

    initial_cnt = count_for_weights(w_a0, w_b0)
    if initial_cnt == 1:
        return (w_a0, w_b0, w_c0)

    # 候选权重集合（覆盖原域 [-2, -1, 1, 2, 3, 4]）
    candidates = [-2, -1, 1, 2, 3, 4]
    # 将原权重优先放入
    wa_list = [w_a0] + [x for x in candidates if x != w_a0]
    wb_list = [w_b0] + [y for y in candidates if y != w_b0]

    for wa in wa_list:
        for wb in wb_list:
            cnt = count_for_weights(wa, wb)
            if cnt == 1:
                return (wa, wb, w_c0)
    # 未找到唯一解则返回原权重（让断言去判定是否丢弃该题）
    return (w_a0, w_b0, w_c0)

# —— 供 YAML 变量公式使用的包装函数 —— #

def repair_w_a_general(sum_target: int,
                       d_value: int,
                       c_candidates: List[int],
                       a_rule_type: int,
                       a_divisor: int,
                       a_mod: int,
                       a_remainder: int,
                       a_lower: int,
                       a_upper: int,
                       b_rule_type: int,
                       b_lower: int,
                       b_upper: int,
                       b_mod: int,
                       b_remainder: int,
                       parity_couple_type: int,
                       c_mod_eff: int,
                       link_type: int,
                       c_remainder_eff: int,
                       w_a0: int,
                       w_b0: int,
                       w_c0: int,
                       p_lin_a: int,
                       p_lin_b: int,
                       lin_low_eff: int,
                       lin_high_eff: int,
                       alpha_ab_mod: int,
                       beta_ab_mod: int,
                       ab_mod_m: int,
                       ab_mod_r_eff: int,
                       alpha_c_lb: int,
                       beta_c_lb: int,
                       t_lb: int,
                       c_lb_offset: int,
                       alpha_c_ub: int,
                       beta_c_ub: int,
                       t_ub: int,
                       c_ub_offset: int) -> int:
    wa, _, _ = choose_unique_weights_general(
        sum_target, d_value, c_candidates,
        a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod_eff, link_type, c_remainder_eff,
        w_a0, w_b0, w_c0,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return wa

def repair_w_b_general(sum_target: int,
                       d_value: int,
                       c_candidates: List[int],
                       a_rule_type: int,
                       a_divisor: int,
                       a_mod: int,
                       a_remainder: int,
                       a_lower: int,
                       a_upper: int,
                       b_rule_type: int,
                       b_lower: int,
                       b_upper: int,
                       b_mod: int,
                       b_remainder: int,
                       parity_couple_type: int,
                       c_mod_eff: int,
                       link_type: int,
                       c_remainder_eff: int,
                       w_a0: int,
                       w_b0: int,
                       w_c0: int,
                       p_lin_a: int,
                       p_lin_b: int,
                       lin_low_eff: int,
                       lin_high_eff: int,
                       alpha_ab_mod: int,
                       beta_ab_mod: int,
                       ab_mod_m: int,
                       ab_mod_r_eff: int,
                       alpha_c_lb: int,
                       beta_c_lb: int,
                       t_lb: int,
                       c_lb_offset: int,
                       alpha_c_ub: int,
                       beta_c_ub: int,
                       t_ub: int,
                       c_ub_offset: int) -> int:
    _, wb, _ = choose_unique_weights_general(
        sum_target, d_value, c_candidates,
        a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod_eff, link_type, c_remainder_eff,
        w_a0, w_b0, w_c0,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return wb

def repair_w_c_general(sum_target: int,
                       d_value: int,
                       c_candidates: List[int],
                       a_rule_type: int,
                       a_divisor: int,
                       a_mod: int,
                       a_remainder: int,
                       a_lower: int,
                       a_upper: int,
                       b_rule_type: int,
                       b_lower: int,
                       b_upper: int,
                       b_mod: int,
                       b_remainder: int,
                       parity_couple_type: int,
                       c_mod_eff: int,
                       link_type: int,
                       c_remainder_eff: int,
                       w_a0: int,
                       w_b0: int,
                       w_c0: int,
                       p_lin_a: int,
                       p_lin_b: int,
                       lin_low_eff: int,
                       lin_high_eff: int,
                       alpha_ab_mod: int,
                       beta_ab_mod: int,
                       ab_mod_m: int,
                       ab_mod_r_eff: int,
                       alpha_c_lb: int,
                       beta_c_lb: int,
                       t_lb: int,
                       c_lb_offset: int,
                       alpha_c_ub: int,
                       beta_c_ub: int,
                       t_ub: int,
                       c_ub_offset: int) -> int:
    # 保持 w_c 正数不变
    _, _, wc = choose_unique_weights_general(
        sum_target, d_value, c_candidates,
        a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod_eff, link_type, c_remainder_eff,
        w_a0, w_b0, w_c0,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return wc

# ============================
# 新增：c 的可行性兜底修复（核心）
# ============================

def _compute_c_eff_params(sum_target: int,
                          c_candidates: List[int],
                          a_rule_type: int,
                          a_divisor: int,
                          a_mod: int,
                          a_remainder: int,
                          a_lower: int,
                          a_upper: int,
                          b_rule_type: int,
                          b_lower: int,
                          b_upper: int,
                          b_mod: int,
                          b_remainder: int,
                          parity_couple_type: int,
                          c_mod_eff: int,
                          link_type: int,
                          c_remainder_eff: int,
                          p_lin_a: int,
                          p_lin_b: int,
                          lin_low_eff: int,
                          lin_high_eff: int,
                          alpha_ab_mod: int,
                          beta_ab_mod: int,
                          ab_mod_m: int,
                          ab_mod_r_eff: int,
                          alpha_c_lb: int,
                          beta_c_lb: int,
                          t_lb: int,
                          c_lb_offset: int,
                          alpha_c_ub: int,
                          beta_c_ub: int,
                          t_ub: int,
                          c_ub_offset: int) -> Tuple[int, int, int, int]:
    """
    统一计算 (link_type_eff, c_remainder_eff2, c_lb_offset_eff, c_ub_offset_eff)。
    策略：
      1) 若当前参数即存在可行 c，则保持不变；
      2) 若无，则尝试 link_type=0，选择能与 c_candidates 匹配的余数；
      3) 若仍无，则在 2) 的基础上，针对首个可行 (a,b) 选择一个 c_star，最小化调整偏移量以纳入 c_star；
      4) 若仍无，则将偏移量调整到覆盖 c_candidates 的 min/max 以保障至少一个可行 c。
    """
    # 先枚举带 ab_mod_r_eff 的 (a,b)
    ab_list = _enumerate_feasible_ab_general(
        sum_target, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff
    )
    if not ab_list:
        # 无可行 (a,b)，直接返回原参数
        return (link_type, c_remainder_eff, c_lb_offset, c_ub_offset)

    # Step 1: 检查原参数是否已有可行 c
    for a, b in ab_list:
        valids = _valid_c_values_for_ab(a, b, c_candidates, c_mod_eff, link_type, c_remainder_eff,
                                        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
                                        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset)
        if valids:
            return (link_type, c_remainder_eff, c_lb_offset, c_ub_offset)

    # 预备：候选余数集合（来自 c_candidates）
    residues = sorted({c % c_mod_eff for c in c_candidates}) if c_candidates else [0]

    # Step 2: 尝试将 link_type = 0，并搜索一个余数使某个 (a,b) 有可行 c（不改偏移）
    for rem in residues:
        for a, b in ab_list:
            valids = _valid_c_values_for_ab(a, b, c_candidates, c_mod_eff, 0, rem,
                                            alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
                                            alpha_c_ub, beta_c_ub, t_ub, c_ub_offset)
            if valids:
                return (0, rem, c_lb_offset, c_ub_offset)

    # Step 3: 仍无，则在 link_type = 0 下挑选一个 rem 和一个 c_star，最小化调整偏移量以纳入该 c_star
    # 选第一个 (a,b) 作为基准
    a0, b0 = ab_list[0]
    # 尝试每个余数 rem，若该余数下候选非空，则挑 c_star 并计算所需偏移
    for rem in residues:
        cand = [c for c in c_candidates if c % c_mod_eff == rem]
        if not cand:
            continue
        # 选取 c_star 为该余数类中最大的元素（与 w_c>0 对齐，也有利于减少上界调节）
        c_star = max(cand)
        # 计算 L、U
        L = (alpha_c_lb * a0 + beta_c_lb * b0) // (t_lb if t_lb > 0 else 1)
        U = (alpha_c_ub * a0 + beta_c_ub * b0) // (t_ub if t_ub > 0 else 1)
        # 需要满足：L + lb_off_eff <= c_star <= U + ub_off_eff
        # => lb_off_eff <= c_star - L；ub_off_eff >= c_star - U
        lb_need = c_star - L
        ub_need = c_star - U
        lb_eff = lb_need
        ub_eff = ub_need
        return (0, rem, lb_eff, ub_eff)

    # Step 4: 兜底，将偏移放宽至覆盖候选集合（基于首对 (a,b) 的 L、U）
    min_c = min(c_candidates) if c_candidates else 0
    max_c = max(c_candidates) if c_candidates else 0
    a0, b0 = ab_list[0]
    L = (alpha_c_lb * a0 + beta_c_lb * b0) // (t_lb if t_lb > 0 else 1)
    U = (alpha_c_ub * a0 + beta_c_ub * b0) // (t_ub if t_ub > 0 else 1)
    lb_eff = min_c - L
    ub_eff = max_c - U
    # rem 取候选最小值对应的余数
    rem = (min_c % c_mod_eff) if c_candidates else (c_remainder_eff % c_mod_eff)
    return (0, rem, lb_eff, ub_eff)

def get_link_type_eff_general(sum_target: int,
                              c_candidates: List[int],
                              a_rule_type: int,
                              a_divisor: int,
                              a_mod: int,
                              a_remainder: int,
                              a_lower: int,
                              a_upper: int,
                              b_rule_type: int,
                              b_lower: int,
                              b_upper: int,
                              b_mod: int,
                              b_remainder: int,
                              parity_couple_type: int,
                              c_mod_eff: int,
                              link_type: int,
                              c_remainder_eff: int,
                              p_lin_a: int,
                              p_lin_b: int,
                              lin_low_eff: int,
                              lin_high_eff: int,
                              alpha_ab_mod: int,
                              beta_ab_mod: int,
                              ab_mod_m: int,
                              ab_mod_r_eff: int,
                              alpha_c_lb: int,
                              beta_c_lb: int,
                              t_lb: int,
                              c_lb_offset: int,
                              alpha_c_ub: int,
                              beta_c_ub: int,
                              t_ub: int,
                              c_ub_offset: int) -> int:
    link_eff, _, _, _ = _compute_c_eff_params(
        sum_target, c_candidates, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod_eff, link_type, c_remainder_eff,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return link_eff

def get_c_remainder_eff2_general(sum_target: int,
                                 c_candidates: List[int],
                                 a_rule_type: int,
                                 a_divisor: int,
                                 a_mod: int,
                                 a_remainder: int,
                                 a_lower: int,
                                 a_upper: int,
                                 b_rule_type: int,
                                 b_lower: int,
                                 b_upper: int,
                                 b_mod: int,
                                 b_remainder: int,
                                 parity_couple_type: int,
                                 c_mod_eff: int,
                                 link_type: int,
                                 c_remainder_eff: int,
                                 p_lin_a: int,
                                 p_lin_b: int,
                                 lin_low_eff: int,
                                 lin_high_eff: int,
                                 alpha_ab_mod: int,
                                 beta_ab_mod: int,
                                 ab_mod_m: int,
                                 ab_mod_r_eff: int,
                                 alpha_c_lb: int,
                                 beta_c_lb: int,
                                 t_lb: int,
                                 c_lb_offset: int,
                                 alpha_c_ub: int,
                                 beta_c_ub: int,
                                 t_ub: int,
                                 c_ub_offset: int) -> int:
    _, rem_eff2, _, _ = _compute_c_eff_params(
        sum_target, c_candidates, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod_eff, link_type, c_remainder_eff,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return rem_eff2

def get_c_lb_offset_eff_general(sum_target: int,
                                c_candidates: List[int],
                                a_rule_type: int,
                                a_divisor: int,
                                a_mod: int,
                                a_remainder: int,
                                a_lower: int,
                                a_upper: int,
                                b_rule_type: int,
                                b_lower: int,
                                b_upper: int,
                                b_mod: int,
                                b_remainder: int,
                                parity_couple_type: int,
                                c_mod_eff: int,
                                link_type: int,
                                c_remainder_eff: int,
                                p_lin_a: int,
                                p_lin_b: int,
                                lin_low_eff: int,
                                lin_high_eff: int,
                                alpha_ab_mod: int,
                                beta_ab_mod: int,
                                ab_mod_m: int,
                                ab_mod_r_eff: int,
                                alpha_c_lb: int,
                                beta_c_lb: int,
                                t_lb: int,
                                c_lb_offset: int,
                                alpha_c_ub: int,
                                beta_c_ub: int,
                                t_ub: int,
                                c_ub_offset: int) -> int:
    _, _, lb_eff, _ = _compute_c_eff_params(
        sum_target, c_candidates, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod_eff, link_type, c_remainder_eff,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return lb_eff

def get_c_ub_offset_eff_general(sum_target: int,
                                c_candidates: List[int],
                                a_rule_type: int,
                                a_divisor: int,
                                a_mod: int,
                                a_remainder: int,
                                a_lower: int,
                                a_upper: int,
                                b_rule_type: int,
                                b_lower: int,
                                b_upper: int,
                                b_mod: int,
                                b_remainder: int,
                                parity_couple_type: int,
                                c_mod_eff: int,
                                link_type: int,
                                c_remainder_eff: int,
                                p_lin_a: int,
                                p_lin_b: int,
                                lin_low_eff: int,
                                lin_high_eff: int,
                                alpha_ab_mod: int,
                                beta_ab_mod: int,
                                ab_mod_m: int,
                                ab_mod_r_eff: int,
                                alpha_c_lb: int,
                                beta_c_lb: int,
                                t_lb: int,
                                c_lb_offset: int,
                                alpha_c_ub: int,
                                beta_c_ub: int,
                                t_ub: int,
                                c_ub_offset: int) -> int:
    _, _, _, ub_eff = _compute_c_eff_params(
        sum_target, c_candidates, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        c_mod_eff, link_type, c_remainder_eff,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff,
        alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
        alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
    )
    return ub_eff

# ============================
# 新增：奇偶耦合的自适应修复
# ============================

def choose_parity_eff_general(sum_target: int,
                              a_rule_type: int,
                              a_divisor: int,
                              a_mod: int,
                              a_remainder: int,
                              a_lower: int,
                              a_upper: int,
                              b_rule_type: int,
                              b_lower: int,
                              b_upper: int,
                              b_mod: int,
                              b_remainder: int,
                              parity_couple_type: int,
                              p_lin_a: int,
                              p_lin_b: int,
                              lin_low_eff: int,
                              lin_high_eff: int,
                              alpha_ab_mod: int,
                              beta_ab_mod: int,
                              ab_mod_m: int,
                              ab_mod_r_eff: int) -> int:
    """
    若原奇偶耦合下 (a,b) 不存在，则将有效奇偶耦合置为 0（无耦合），否则保留原值。
    """
    feas = _enumerate_feasible_ab_general(
        sum_target, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        p_lin_a, p_lin_b, lin_low_eff, lin_high_eff, alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r_eff
    )
    if feas:
        return parity_couple_type
    # 放宽为无奇偶耦合
    return 0

# ============================
# 新增：统计所有可行三元组数量
# ============================

def count_feasible_general(sum_target: int,
                           c_candidates: List[int],
                           a_rule_type: int,
                           a_divisor: int,
                           a_mod: int,
                           a_remainder: int,
                           a_lower: int,
                           a_upper: int,
                           b_rule_type: int,
                           b_lower: int,
                           b_upper: int,
                           b_mod: int,
                           b_remainder: int,
                           parity_couple_type: int,
                           c_mod: int,
                           link_type: int,
                           c_remainder: int,
                           p_lin_a: int,
                           p_lin_b: int,
                           lin_low: int,
                           lin_high: int,
                           alpha_ab_mod: int,
                           beta_ab_mod: int,
                           ab_mod_m: int,
                           ab_mod_r: int,
                           alpha_c_lb: int,
                           beta_c_lb: int,
                           t_lb: int,
                           c_lb_offset: int,
                           alpha_c_ub: int,
                           beta_c_ub: int,
                           t_ub: int,
                           c_ub_offset: int) -> int:
    """
    统计所有满足全部规则的可行三元组 (a,b,c) 的数量。
    """
    count = 0
    ab_list = _enumerate_feasible_ab_general(
        sum_target, a_rule_type, a_divisor, a_mod, a_remainder, a_lower, a_upper,
        b_rule_type, b_lower, b_upper, b_mod, b_remainder, parity_couple_type,
        p_lin_a, p_lin_b, lin_low, lin_high,
        alpha_ab_mod, beta_ab_mod, ab_mod_m, ab_mod_r
    )
    for a, b in ab_list:
        valids = _valid_c_values_for_ab(
            a, b, c_candidates, c_mod, link_type, c_remainder,
            alpha_c_lb, beta_c_lb, t_lb, c_lb_offset,
            alpha_c_ub, beta_c_ub, t_ub, c_ub_offset
        )
        count += len(valids)
    return count