# operation_3_6.py
# 自定义算子：用于生成一致的整数解、随机化权重与附加条件，并生成题面描述片段

import random

def pick_weight_set():
    """
    从 {3,5,7,11} 随机打乱得到四个权重，按顺序对应 a,b,c,d 的权重。
    返回列表 [w1, w2, w3, w4]，其中 w1 作用于 a 或 x，w2 作用于 b 或 y。
    """
    weights = [3, 5, 7, 11]
    random.shuffle(weights)
    return weights

def gen_consistent_sum_target(delta, w_x, w_y, low=2, high=80, tries=120):
    """
    使得 (w_y * S + delta) 被 (w_x + w_y) 整除，从而确保
        x = (w_y*S + delta)/(w_x + w_y),
        y = (w_x*S - delta)/(w_x + w_y)
    都为整数。
    随机在 [low, high] 中尝试，若未命中，则按同余构造法返回一个可行 S。
    """
    denom = w_x + w_y
    for _ in range(tries):
        S = random.randint(low, high)
        if (w_y * S + delta) % denom == 0:
            return S

    # 构造：令 w_y*S ≡ -delta (mod denom)
    need_mod = (-delta) % denom
    base = low
    best = None
    for t in range(denom):
        candidate = base + t
        if candidate > high:
            break
        if (w_y * candidate) % denom == need_mod:
            best = candidate
            break
    if best is not None:
        return best
    return low

def compute_xy_from_SK(delta, w_x, w_y, S):
    """
    由 w_x*x - w_y*y = delta 与 x + y = S 推出唯一整数解。
    假设 S 已由 gen_consistent_sum_target 设置为可整除。
    """
    denom = w_x + w_y
    x = (w_y * S + delta) // denom
    y = (w_x * S - delta) // denom
    return x, y

def choose_type_code():
    """
    随机选择附加约束类型：
    0 -> 不等式约束
    1 -> 取值范围约束
    3 -> 线性同余约束
    注：不再生成 2 差值型与 4 线性锚定型，避免显见线索。
    """
    return random.choice([0, 1, 3])

def choose_ineq_dir():
    """
    不等式方向：
    返回 1 表示 x < y；返回 0 表示 x > y
    """
    return random.choice([0, 1])

def make_ranges(x, y, slack_min=0, slack_max=6):
    """
    生成包含 x,y 的取值范围，带随机冗余：
    Lx ≤ x ≤ Hx, Ly ≤ y ≤ Hy
    """
    sx = random.randint(slack_min, slack_max)
    sy = random.randint(slack_min, slack_max)
    tx = random.randint(slack_min, slack_max)
    ty = random.randint(slack_min, slack_max)
    Lx = x - sx
    Hx = x + tx
    Ly = y - sy
    Hy = y + ty
    if Lx > Hx:
        Lx, Hx = Hx, Lx
    if Ly > Hy:
        Ly, Hy = Hy, Ly
    return Lx, Hx, Ly, Hy

def choose_mod_params(x, y):
    """
    选择线性同余约束参数：
    返回 (alpha, beta, mod_m, mod_r) 使得 alpha*x + beta*y ≡ mod_r (mod mod_m)
    其中 alpha, beta ∈ [1,6]，mod_m ∈ [4,12]
    """
    alpha = random.randint(1, 6)
    beta = random.randint(1, 6)
    mod_m = random.randint(4, 12)
    mod_r = (alpha * x + beta * y) % mod_m
    return alpha, beta, mod_m, mod_r

def format_extra_desc(type_code, x, y, Lx, Hx, Ly, Hy, ineq_lt, 
                      alpha=None, beta=None, mod_m=None, mod_r=None):
    """
    根据附加约束类型与参数生成中文描述片段。
    不使用英文引号，统一为简体中文表述。
    """
    if type_code == 0:
        return 'x小于y' if ineq_lt == 1 else 'x大于y'
    elif type_code == 1:
        return f'x在{Lx}到{Hx}之间且y在{Ly}到{Hy}之间'
    else:
        # type_code == 3
        return f'{alpha}倍x加{beta}倍y对{mod_m}取模的余数为{mod_r}'