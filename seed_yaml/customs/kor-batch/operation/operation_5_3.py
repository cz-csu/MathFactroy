# operation_5_7.py
# 多阶段循环递推（异或/加法/循环左移混合）的直接计算与校验工具函数

from typing import List

def make_ops(num_phases: int) -> List[int]:
    """
    生成长度为 num_phases 的操作序列列表，元素取值：
      0 表示按位异或（阶段 j 使用 t_j）
      1 表示模 2^bit_width 的加法（阶段 j 使用 d_j）
      2 表示按位循环左移 r 位（r 由 t 与 d 推出）
    约束：
      - 当 num_phases == 2：保证包含 0 与 1 两类操作
      - 当 num_phases == 3：保证包含 0、1、2 三类操作（随机打乱）
    """
    import random
    if num_phases <= 0:
        raise ValueError("num_phases 必须为正整数")
    if num_phases == 2:
        ops = [0, 1]
        random.shuffle(ops)
        return ops
    if num_phases == 3:
        ops = [0, 1, 2]
        random.shuffle(ops)
        return ops
    # 兜底（虽然当前生成范围为2或3）
    base = [0, 1, 2]
    ops = []
    while len(ops) < num_phases:
        ops.append(random.choice(base))
    random.shuffle(ops)
    # 保证至少包含两类
    if len(set(ops)) == 1 and num_phases >= 2:
        ops[0] = 0
        ops[1] = 1
    return ops[:num_phases]

def make_lengths(num_phases: int) -> List[int]:
    """
    为每个阶段生成步长，取值在 [1, 4]。
    """
    import random
    if num_phases <= 0:
        raise ValueError("num_phases 必须为正整数")
    return [random.randint(1, 4) for _ in range(num_phases)]

def _rol(x: int, r: int, width: int) -> int:
    if width <= 0:
        return x
    r %= width
    mask = (1 << width) - 1
    return ((x << r) & mask) | (x >> (width - r))

def _step_once(value: int, bit_width: int, op: int, phase_idx: int, t: int, d: int, alpha: int, beta: int) -> int:
    """
    执行一步递推：
    - op == 0: value = value XOR t_j，其中 t_j = (t + alpha * phase_idx) mod 2^bit_width
    - op == 1: value = (value + d_j) mod 2^bit_width，其中 d_j = (d + beta * phase_idx) mod 2^bit_width
    - op == 2: value = ROL(value, r)，其中 r = ((t XOR d) mod bit_width)，若 r == 0 则取 1
    说明：phase_idx 为阶段索引 j。
    """
    if bit_width <= 0:
        raise ValueError("bit_width 必须为正整数")
    mod = 1 << bit_width
    if op == 0:
        tj = (t + alpha * phase_idx) % mod
        return value ^ tj
    elif op == 1:
        dj = (d + beta * phase_idx) % mod
        return (value + dj) % mod
    elif op == 2:
        r = (t ^ d) % bit_width
        if r == 0:
            r = 1
        return _rol(value, r, bit_width)
    else:
        raise ValueError("op 必须为 0、1 或 2")

def compute_sn_general(S0: int, bit_width: int, ops: List[int], lengths: List[int],
                       t: int, d: int, alpha: int, beta: int, n: int) -> int:
    """
    计算一般多阶段循环递推下的 S_n。
    阶段序列 ops 与长度序列 lengths 循环执行；从 S_0 开始，进行 n 次更新得到 S_n。
    异或与加法的盐值在阶段 j 线性漂移：t_j = (t + alpha * j) mod 2^bit_width, d_j = (d + beta * j) mod 2^bit_width。
    循环左移操作的位数 r 由 r = ((t XOR d) mod bit_width)，若为 0 则取 1。
    """
    if n < 0:
        raise ValueError("n 必须为非负整数")
    if len(ops) != len(lengths) or len(ops) == 0:
        raise ValueError("ops 与 lengths 必须非空且长度一致")
    M = sum(lengths)
    if M <= 0:
        raise ValueError("总周期长度 M 必须为正整数")
    if bit_width <= 0:
        raise ValueError("bit_width 必须为正整数")

    cur = S0
    phase_idx = 0
    within_phase = 0
    for _ in range(n):
        cur = _step_once(cur, bit_width, ops[phase_idx], phase_idx, t, d, alpha, beta)
        within_phase += 1
        if within_phase == lengths[phase_idx]:
            phase_idx = (phase_idx + 1) % len(ops)
            within_phase = 0
    return cur

def xor_two_general(S0: int, bit_width: int, ops: List[int], lengths: List[int],
                    t: int, d: int, alpha: int, beta: int, k1: int, k2: int) -> int:
    """
    计算 S_{k1} 与 S_{k2} 的按位异或值。
    """
    a = compute_sn_general(S0, bit_width, ops, lengths, t, d, alpha, beta, k1)
    b = compute_sn_general(S0, bit_width, ops, lengths, t, d, alpha, beta, k2)
    return a ^ b

def period_length_general(S0: int, bit_width: int, ops: List[int], lengths: List[int],
                          t: int, d: int, alpha: int, beta: int) -> int:
    """
    返回序列的最小正周期 L。
    周期定义：存在最小正整数 L，使得状态（值与阶段偏移）重复至初始（S0, 偏移0）。
    状态空间有限：值空间大小为 2^bit_width，阶段偏移空间大小为 sum(lengths)，故必定循环。
    """
    if bit_width <= 0:
        raise ValueError("bit_width 必须为正整数")
    if len(ops) != len(lengths) or len(ops) == 0:
        raise ValueError("ops 与 lengths 必须非空且长度一致")
    M = sum(lengths)
    cur = S0
    phase_idx = 0
    within_phase = 0
    limit = (1 << bit_width) * M * 2
    steps = 0
    while True:
        steps += 1
        cur = _step_once(cur, bit_width, ops[phase_idx], phase_idx, t, d, alpha, beta)
        within_phase += 1
        if within_phase == lengths[phase_idx]:
            phase_idx = (phase_idx + 1) % len(ops)
            within_phase = 0
        if cur == S0 and phase_idx == 0 and within_phase == 0:
            return steps
        if steps > limit:
            return steps

def recurrence_and_closed_general(S0: int, bit_width: int, ops: List[int], lengths: List[int],
                                  t: int, d: int, alpha: int, beta: int) -> str:
    """
    返回递推公式与一般项的固定格式字符串：
    递推周期M等于{M} 阶段操作按[...] 长度按[...]
    一般项当n模M等于r时S_n等于v_r（为 r 从 0 到 M-1 的枚举）
    """
    if len(ops) != len(lengths) or len(ops) == 0:
        raise ValueError("ops 与 lengths 必须非空且长度一致")
    M = sum(lengths)
    r = (t ^ d) % bit_width if bit_width > 0 else 0
    if r == 0 and bit_width > 0:
        r = 1
    op_names = []
    for x in ops:
        if x == 0:
            op_names.append('异或')
        elif x == 1:
            op_names.append('加法')
        else:
            op_names.append(f'循环左移{r}位')
    op_part = '[' + '，'.join(op_names) + ']'
    len_part = '[' + '，'.join(str(x) for x in lengths) + ']'

    vals: List[int] = []
    cur = S0
    phase_idx = 0
    within_phase = 0
    vals.append(cur)  # S_0
    for _ in range(1, M):
        cur = _step_once(cur, bit_width, ops[phase_idx], phase_idx, t, d, alpha, beta)
        within_phase += 1
        if within_phase == lengths[phase_idx]:
            phase_idx = (phase_idx + 1) % len(ops)
            within_phase = 0
        vals.append(cur)

    parts = []
    for r_idx, v in enumerate(vals):
        parts.append(f"一般项当n模M等于{r_idx}时S_n等于{v}")
    general_str = ' '.join(parts)
    return f"递推周期M等于{M} 阶段操作按{op_part} 长度按{len_part} {general_str}"

def growth_order_general(S0: int, bit_width: int, ops: List[int], lengths: List[int],
                         t: int, d: int, alpha: int, beta: int) -> str:
    """
    返回以 n 为变量的增长阶固定格式字符串：
    序列值有界且周期性，故为常数阶。
    """
    return "常数阶Θ(1)"

def verify_unique_period(S0: int, bit_width: int, ops: List[int], lengths: List[int],
                         t: int, d: int, alpha: int, beta: int, L: int) -> bool:
    """
    验证最小正周期的唯一性：快速复算并比较。
    """
    if L <= 0:
        return False
    calc_L = period_length_general(S0, bit_width, ops, lengths, t, d, alpha, beta)
    return calc_L == L

def verify_closed_form(S0: int, bit_width: int, ops: List[int], lengths: List[int],
                       t: int, d: int, alpha: int, beta: int, txt: str) -> bool:
    """
    验证固定格式字符串唯一正确：重新生成并相等比较。
    """
    expected = recurrence_and_closed_general(S0, bit_width, ops, lengths, t, d, alpha, beta)
    return str(txt).strip() == expected.strip()

# 新增：将 YAML 中的内置函数调用迁移到自定义算子

def seq_cycle_len(lengths: List[int]) -> int:
    """
    返回周期长度 M = sum(lengths)
    """
    if not lengths or any(x <= 0 for x in lengths):
        raise ValueError("lengths 非空且每个长度为正整数")
    return sum(lengths)

def format_ops(ops: List[int], t: int, d: int, bit_width: int) -> str:
    """
    根据 ops 与 r 生成阶段操作的中文描述列表字符串，如：[异或，加法，循环左移r位]
    """
    if bit_width <= 0:
        raise ValueError("bit_width 必须为正整数")
    r = (t ^ d) % bit_width
    if r == 0:
        r = 1
    names = []
    for x in ops:
        if x == 0:
            names.append('异或')
        elif x == 1:
            names.append('加法')
        else:
            names.append(f'循环左移{r}位')
    return '[' + '，'.join(names) + ']'

def format_lengths(lengths: List[int]) -> str:
    """
    将阶段长度列表格式化为中文列表字符串，如：[1，3，2]
    """
    return '[' + '，'.join(str(x) for x in lengths) + ']'

def in_range(x: int, bit_width: int) -> bool:
    """
    检查整数结果是否处于 [0, 2^bit_width) 合法范围内。
    """
    if not isinstance(x, int):
        return False
    if bit_width <= 0:
        return False
    return 0 <= x < (1 << bit_width)

def verify_growth_text(txt: str) -> bool:
    """
    增长阶输出校验：必须严格等于 常数阶Θ(1)
    """
    return str(txt).strip() == "常数阶Θ(1)"