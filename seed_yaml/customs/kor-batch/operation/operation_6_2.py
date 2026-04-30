# operation_6_6.py
import random
import re
from math import gcd, ceil

# ---------------------------
# 基础随机生成工具
# ---------------------------
def rand_int(low: int, high: int) -> int:
    """返回区间 [low, high] 的均匀随机整数"""
    if low > high:
        low, high = high, low
    return random.randint(low, high)

def rand_bool_weighted(p_true: float = 0.5) -> bool:
    """以概率 p_true 返回 True"""
    return random.random() < max(0.0, min(1.0, p_true))

# ---------------------------
# 题面特殊运算 (保留乘积'$' 与 § 的两种含义)
# ---------------------------
def dollar_op(a: int, x: int) -> int:
    """
    特殊运算 '$'：乘积
    返回 a * x
    """
    return a * x

def section_op(c: int, d: int) -> int:
    """
    特殊运算 '§'：最大公约数（原始版本保留接口）
    返回 gcd(c, d)
    """
    return gcd(c, d)

# 最小公倍数
def lcm(x: int, y: int) -> int:
    x, y = int(x), int(y)
    if x == 0 or y == 0:
        return 0
    g = gcd(x, y)
    return abs(x // g * y)

def section_value(c: int, d: int, use_lcm_flag: bool) -> int:
    """
    根据 use_lcm_flag 返回 gcd(c, d) 或 lcm(c, d)
    """
    return lcm(c, d) if use_lcm_flag else gcd(c, d)

# ---------------------------
# 结构化参数生成（与原版保持兼容）
# ---------------------------
def rand_d_with_gcd(c: int, low: int = 10, high: int = 200) -> int:
    """
    给定 c，生成区间 [low, high] 内的 d。
    以较高概率生成与 c 有非 1 公因子的 d；
    仍保留一定概率生成互质情形。
    """
    if rand_bool_weighted(0.7):
        factors = []
        for x in range(2, abs(c) + 1):
            if c % x == 0:
                factors.append(x)
        if factors:
            for _ in range(200):
                f = random.choice(factors)
                max_t = high // f
                min_t = (low + f - 1) // f
                if max_t >= min_t and max_t >= 1:
                    t = rand_int(max(1, min_t), max_t)
                    d = f * t
                    if low <= d <= high:
                        return d
    return rand_int(low, high)

def pick_goal_type() -> str:
    """
    随机选择目标类型：'at_least' 或 'at_most'
    """
    return 'at_most' if rand_bool_weighted(0.5) else 'at_least'

def section_name(use_lcm_flag: bool) -> str:
    """
    返回中文描述：'最大公约数' 或 '最小公倍数'
    """
    return '最小公倍数' if use_lcm_flag else '最大公约数'

def goal_phrase(goal_type: str) -> str:
    """
    返回中文目标短语：'至少' 或 '至多'
    """
    return '至多' if goal_type == 'at_most' else '至少'

def goal_sentence(goal_type: str) -> str:
    """
    返回完整语句片段：'至少为' 或 '不超过'
    """
    return '不超过' if goal_type == 'at_most' else '至少为'

def comp_symbol(goal_type: str) -> str:
    """
    返回比较符号：'≤' 或 '≥'
    """
    return '≤' if goal_type == 'at_most' else '≥'

def constraint_desc(require_multiple_flag: bool, m: int) -> str:
    """
    返回额外约束描述。若不需要倍数约束，返回空串。
    """
    if require_multiple_flag and m > 1:
        return f'额外约束：X必须是m的倍数（m={m}）。'
    return ''

def pick_m(require_multiple_flag: bool) -> int:
    """
    若需要倍数约束，返回 2..10 的随机 m；否则返回 1。
    """
    if require_multiple_flag:
        return rand_int(2, 10)
    return 1

def gen_bound_value(m: int) -> int:
    """
    生成预设边界值（答案中的数值）。若有倍数约束，则为 m 的倍数。
    """
    base = rand_int(1, 80)
    return base * max(1, m)

# ---------------------------
# 原先的直达 target 构造（保留以兼容旧题型）
# ---------------------------
def build_target_general(a: int, c: int, d: int, goal_type: str, use_lcm_flag: bool,
                         bound_value: int, exact_flag: bool, m: int) -> int:
    """
    原版：不含包装层的 target 构造（兼容保留）。
    """
    s = section_value(c, d, use_lcm_flag)
    coef = a * s
    if coef <= 0:
        coef = abs(coef) if coef != 0 else 1

    if goal_type == 'at_least':
        if bound_value < 1:
            bound_value = 1
        if exact_flag:
            return coef * bound_value
        r = rand_int(1, max(1, coef - 1))
        return coef * (bound_value - 1) + r

    # at_most
    if bound_value < 0:
        bound_value = 0
    if exact_flag:
        return coef * bound_value
    upper_inclusive = coef * (bound_value + 1) - 1
    return rand_int(coef * bound_value, upper_inclusive)

# ---------------------------
# 包装规则描述文本
# ---------------------------
def packaging_desc(pack_mode_flag: bool, pack_size: int, preload: int) -> str:
    """
    返回包装与预置规则的中文描述。
    pack_mode_flag=True 表示补齐计数（ceil），False 表示满装计数（floor）
    """
    mode = '补齐计数（不足一整单位也计为一单位）' if pack_mode_flag else '满装计数（仅统计装满的单位）'
    return f'包装规则：每个包装单位容量为{pack_size}件；计数方式为{mode}；统计前先加入预置件数{preload}。'

# ---------------------------
# 包装参数生成：从给定边界 bound_value 逆向构造 (pack_size, preload, req_units, mode)
# ---------------------------
def gen_pack_params(a: int, c: int, d: int, goal_type: str, use_lcm_flag: bool,
                    bound_value: int, m: int):
    """
    返回 dict：
    {
      'pack_mode_flag': bool,   # True: ceil 模式；False: floor 模式
      'pack_size': int,         # 每单位容量
      'preload': int,           # 预置件数
      'req_units': int          # 目标包装单位数
    }
    构造满足：最终推导出的 X 边界恰为 bound_value（已考虑倍数约束之后的标准答案边界）。
    """
    s = section_value(c, d, use_lcm_flag)
    coef = a * s
    if coef <= 0:
        coef = abs(coef) if coef != 0 else 1
    K = int(bound_value)

    for _ in range(600):
        pack_mode_flag = rand_bool_weighted(0.5)  # True->ceil, False->floor
        p = rand_int(2, 15)
        preload = rand_int(0, p * 2)

        if goal_type == 'at_least':
            # 希望最小可行 X 为 K
            if pack_mode_flag:
                # ceil 模式：ceil((coef*X + preload)/p) ≥ T <=> coef*X + preload ≥ p*(T-1) + 1
                lower = coef * (K - 1) + preload + 1
                upper = coef * K + preload
                if lower > upper:
                    continue
                thr = rand_int(lower, upper)
                T = (thr + p - 1) // p  # ceil(thr/p)
                if T < 0:
                    continue
                return {'pack_mode_flag': pack_mode_flag, 'pack_size': p, 'preload': preload, 'req_units': T}
            else:
                # floor 模式：floor((coef*X + preload)/p) ≥ T <=> coef*X + preload ≥ p*T
                # 选择 p*T ∈ (coef*(K-1)+preload, coef*K+preload]
                lower = coef * (K - 1) + preload + 1
                upper = coef * K + preload
                if lower > upper:
                    continue
                # 选择一个阈值并上取整到 p 的倍数
                candidate = rand_int(lower, upper)
                T = (candidate + p - 1) // p  # 最小 T 使 p*T ≥ candidate
                if p * T <= upper and T >= 0:
                    return {'pack_mode_flag': pack_mode_flag, 'pack_size': p, 'preload': preload, 'req_units': T}
                # 否则尝试直接在合法区间内找 T
                t_min = (lower + p - 1) // p
                t_max = upper // p
                if t_min <= t_max:
                    T = rand_int(t_min, t_max)
                    return {'pack_mode_flag': pack_mode_flag, 'pack_size': p, 'preload': preload, 'req_units': T}

        else:
            # at_most：希望最大可行 X 为 K
            lower = coef * K + preload
            upper = coef * (K + 1) + preload - 1
            if lower > upper:
                continue
            if pack_mode_flag:
                # ceil 模式：ceil((coef*X + preload)/p) ≤ T <=> coef*X + preload ≤ p*T
                t_min = (lower + p - 1) // p  # ceil(lower/p)
                t_max = upper // p            # floor(upper/p)
                if t_min <= t_max:
                    T = rand_int(t_min, t_max)
                    return {'pack_mode_flag': pack_mode_flag, 'pack_size': p, 'preload': preload, 'req_units': T}
            else:
                # floor 模式：floor((coef*X + preload)/p) ≤ T <=> coef*X + preload ≤ p*T + (p-1)
                # 需求：p*T + (p-1) ∈ [lower, upper]
                t_min = (lower - (p - 1) + p - 1) // p  # ceil((lower-(p-1))/p)
                t_max = (upper - (p - 1)) // p          # floor((upper-(p-1))/p)
                if t_min <= t_max:
                    T = rand_int(t_min, t_max)
                    return {'pack_mode_flag': False, 'pack_size': p, 'preload': preload, 'req_units': T}

    # 兜底（极少发生）：构造一个简单可行值，使用 ceil 模式，preload=0，p=2
    pack_mode_flag = True
    p = 2
    preload = 0
    if goal_type == 'at_least':
        # 使最小 X 为 K
        thr = coef * (K - 1) + preload + 1
        T = (thr + p - 1) // p
    else:
        # 使最大 X 为 K
        lower = coef * K + preload
        T = (lower + p - 1) // p
    return {'pack_mode_flag': pack_mode_flag, 'pack_size': p, 'preload': preload, 'req_units': T}

# ---------------------------
# 结果计算与解析（兼容原版 + 新包装层）
# ---------------------------
def extract_ans(ans_str: str):
    """
    提取答案中的比较符与边界值。
    返回 (comp, val)，其中 comp ∈ {'≥', '≤'}，val 为整数。
    """
    s = ans_str.strip().replace("　", "")
    m = re.fullmatch(r"\[\[X\s*(≥|≤)\s*(-?\d+)\]\]", s)
    if not m:
        raise ValueError("答案格式不匹配，应为 [[X ≥ k]] 或 [[X ≤ k]]")
    return m.group(1), int(m.group(2))

def extract_bound(ans_str: str) -> int:
    """提取答案中的整数边界值"""
    return extract_ans(ans_str)[1]

def extract_comp(ans_str: str) -> str:
    """提取答案中的比较符号（'≥' 或 '≤'）"""
    return extract_ans(ans_str)[0]

# 原版答案计算（保留）
def compute_x_inequality(a: int, c: int, d: int, target: int) -> str:
    """
    原始版本：固定为至少、§ 为 gcd、无倍数约束，返回 [[X ≥ k]]
    """
    g = section_op(c, d)
    coef = a * g
    if coef <= 0:
        coef = abs(coef) if coef != 0 else 1
    k = ceil(target / coef)
    if k < 0:
        k = 0
    return f'[[X ≥ {k}]]'

# 现版：考虑包装与预置、多重模式与倍数约束
def compute_x_inequality_packed(a: int, c: int, d: int, goal_type: str, use_lcm_flag: bool,
                                require_multiple_flag: bool, m: int,
                                pack_mode_flag: bool, pack_size: int, preload: int, req_units: int) -> str:
    """
    计算最终标准答案：
    - 令 coef = a * section_value(c, d, use_lcm_flag)
    - 令 Z = coef*X + preload
    - 若 pack_mode_flag=True（补齐计数）：units = ceil(Z/pack_size)
      若 pack_mode_flag=False（满装计数）：units = floor(Z/pack_size)
    - 目标：units {≥ or ≤} req_units
    推导出 X 的边界，并结合倍数约束（向上/向下取到 m 的倍数）。
    """
    s = section_value(c, d, use_lcm_flag)
    coef = a * s
    if coef <= 0:
        coef = abs(coef) if coef != 0 else 1
    p = max(1, int(pack_size))
    T = int(req_units)
    pre = int(preload)

    def round_up_to_multiple(x, base):
        if base <= 1:
            return x
        t = (x + base - 1) // base
        return t * base

    def round_down_to_multiple(x, base):
        if base <= 1:
            return x
        t = x // base
        return t * base

    if goal_type == 'at_least':
        if pack_mode_flag:
            # ceil(Z/p) ≥ T <=> Z ≥ p*(T-1)+1
            rhs = p * (T - 1) + 1 - pre
            bound = ceil(rhs / coef) if rhs > 0 else 0
            if require_multiple_flag and m > 1:
                bound = round_up_to_multiple(bound, m)
            if bound < 0:
                bound = 0
            return f'[[X ≥ {bound}]]'
        else:
            # floor(Z/p) ≥ T <=> Z ≥ p*T
            rhs = p * T - pre
            bound = ceil(rhs / coef) if rhs > 0 else 0
            if require_multiple_flag and m > 1:
                bound = round_up_to_multiple(bound, m)
            if bound < 0:
                bound = 0
            return f'[[X ≥ {bound}]]'

    # at_most
    if pack_mode_flag:
        # ceil(Z/p) ≤ T <=> Z ≤ p*T
        rhs = p * T - pre
        bound = rhs // coef if rhs >= 0 else -1
        if require_multiple_flag and m > 1:
            bound = round_down_to_multiple(bound, m)
        if bound < 0:
            bound = 0
        return f'[[X ≤ {bound}]]'
    else:
        # floor(Z/p) ≤ T <=> Z ≤ p*T + (p-1)
        rhs = p * T + (p - 1) - pre
        bound = rhs // coef if rhs >= 0 else -1
        if require_multiple_flag and m > 1:
            bound = round_down_to_multiple(bound, m)
        if bound < 0:
            bound = 0
        return f'[[X ≤ {bound}]]'

def compute_x_inequality_general(a: int, c: int, d: int, target: int,
                                 goal_type: str, use_lcm_flag: bool,
                                 require_multiple_flag: bool, m: int) -> str:
    """
    兼容保留：无包装层时的通用版本。
    """
    s = section_value(c, d, use_lcm_flag)
    coef = a * s
    if coef <= 0:
        coef = abs(coef) if coef != 0 else 1

    if goal_type == 'at_least':
        base_k = ceil(target / coef)
        if base_k < 0:
            base_k = 0
        if require_multiple_flag and m > 1:
            t = (base_k + m - 1) // m
            bound = t * m
        else:
            bound = base_k
        return f'[[X ≥ {bound}]]'

    base_u = target // coef
    if base_u < 0:
        base_u = 0
    if require_multiple_flag and m > 1:
        t = base_u // m
        bound = t * m
    else:
        bound = base_u
    return f'[[X ≤ {bound}]]'

# ---------------------------
# 校验与唯一性验证
# ---------------------------
def validate_instance_general(a: int, c: int, d: int, target: int, ans_str: str,
                              goal_type: str, use_lcm_flag: bool,
                              require_multiple_flag: bool, m: int) -> bool:
    """
    旧版校验（保留）
    """
    try:
        expected = compute_x_inequality_general(a, c, d, target, goal_type, use_lcm_flag, require_multiple_flag, m)
        return ans_str.strip() == expected.strip()
    except Exception:
        return False

def validate_instance_packed(a: int, c: int, d: int, ans_str: str,
                             goal_type: str, use_lcm_flag: bool,
                             require_multiple_flag: bool, m: int,
                             pack_mode_flag: bool, pack_size: int, preload: int, req_units: int) -> bool:
    """
    对包含包装与预置的新题型进行严格校验：与标准计算结果完全一致
    """
    try:
        expected = compute_x_inequality_packed(a, c, d, goal_type, use_lcm_flag,
                                               require_multiple_flag, m,
                                               pack_mode_flag, pack_size, preload, req_units)
        return ans_str.strip() == expected.strip()
    except Exception:
        return False

def _holds_inequality(a: int, c: int, d: int,
                      goal_type: str, use_lcm_flag: bool,
                      pack_mode_flag: bool, pack_size: int, preload: int, req_units: int,
                      X: int) -> bool:
    """判断给定 X 是否满足题目条件（内部用于唯一性验证）"""
    if X < 0:
        return False
    s = section_value(c, d, use_lcm_flag)
    coef = a * s
    if coef <= 0:
        coef = abs(coef) if coef != 0 else 1
    Z = coef * X + preload
    p = max(1, int(pack_size))
    if pack_mode_flag:
        units = (Z + p - 1) // p if Z > 0 else 0
    else:
        units = Z // p if Z >= 0 else -1  # 非负限定下，负值不计
    if goal_type == 'at_least':
        return units >= req_units
    return units <= req_units

def check_uniqueness_packed(a: int, c: int, d: int, ans_str: str,
                            goal_type: str, use_lcm_flag: bool,
                            require_multiple_flag: bool, m: int,
                            pack_mode_flag: bool, pack_size: int, preload: int, req_units: int) -> bool:
    """
    唯一性验证：
    - at_least: 检查 X=K 满足且 X=K-δ 不满足（δ=1 或 m）
    - at_most:  检查 X=K 满足且 X=K+δ 不满足（δ=1 或 m）
    """
    try:
        comp, K = extract_ans(ans_str)
        # comp 与 goal_type 应一致
        if goal_type == 'at_least' and comp != '≥':
            return False
        if goal_type == 'at_most' and comp != '≤':
            return False

        delta = m if (require_multiple_flag and m > 1) else 1
        # 检查边界点满足
        if not _holds_inequality(a, c, d, goal_type, use_lcm_flag,
                                 pack_mode_flag, pack_size, preload, req_units, K):
            return False

        if goal_type == 'at_least':
            prev_x = max(0, K - delta)
            # 若 prev_x == K（例如 K=0 且 delta=0），则选择更小的可行点
            if prev_x == K and K > 0:
                prev_x = K - 1
            return not _holds_inequality(a, c, d, goal_type, use_lcm_flag,
                                         pack_mode_flag, pack_size, preload, req_units, prev_x)
        else:
            next_x = K + delta
            return not _holds_inequality(a, c, d, goal_type, use_lcm_flag,
                                         pack_mode_flag, pack_size, preload, req_units, next_x)
    except Exception:
        return False