# operation_2_5.py
import random
from math import gcd

def circle_op(a: int, b: int, k: int, m: int, op_type: int) -> int:
    """
    通用化的自定义操作符 ○
    定义根据 op_type 选择：
      1) (A + k*B) * (A + m*B)
      2) (A - k*B) * (A + m*B)
      3) (A + k*B) * (A - m*B)
    """
    if op_type == 1:
        return (a + k * b) * (a + m * b)
    elif op_type == 2:
        return (a - k * b) * (a + m * b)
    elif op_type == 3:
        return (a + k * b) * (a - m * b)
    else:
        raise ValueError("op_type 必须是 1, 2 或 3")

def _adjust_between_rounds(x: int, c: int, d: int, adjust_type: int, h: int, adj_mod: int) -> int:
    """
    轮间调整规则族：
      adjust_type = 1: 奇偶规则
        - 若 x 为偶数，返回 x + c
        - 若 x 为奇数，返回 x - d
      adjust_type = 2: 阈值规则
        - 若 x > h，返回 x + c
        - 否则返回 x - d
      adjust_type = 3: 取模规则
        - 若 adj_mod != 0 且 x % adj_mod == 0，返回 x + c
        - 否则返回 x - d
    """
    if adjust_type == 1:
        return x + c if x % 2 == 0 else x - d
    elif adjust_type == 2:
        return x + c if x > h else x - d
    elif adjust_type == 3:
        if adj_mod == 0:
            raise ValueError("adj_mod 不能为 0")
        return x + c if (x % adj_mod == 0) else x - d
    else:
        raise ValueError("adjust_type 必须是 1, 2 或 3")

def _digit_sum(n: int) -> int:
    """返回 n 的各位数字之和（对绝对值取位）。"""
    s = abs(n)
    total = 0
    if s == 0:
        return 0
    while s > 0:
        total += s % 10
        s //= 10
    return total

def _shadow_base(b_list: list) -> int:
    """
    影子基数 shadow：
      定义为：操作数平方和 + 正数操作数和 + 负数操作数绝对值之和
    """
    pos_sum = sum(x for x in b_list if x > 0)
    neg_abs_sum = sum(-x for x in b_list if x < 0)
    sq_sum = sum(x * x for x in b_list)
    return sq_sum + pos_sum + neg_abs_sum

def _mod_nonneg(x: int, M: int) -> int:
    """
    返回对 M 的非负余数（0 <= r < M），M > 1。
    Python 在 M 为正时本就保证非负，这里显式封装以与题面语义保持一致。
    """
    if M is None or M <= 1:
        raise ValueError("cap_mod 必须大于 1")
    return x % M

def make_ops_list(rounds: int) -> list:
    """
    生成操作数序列（长度=rounds），满足：
      - 至少包含一个正数与一个负数
      - 不全为 0
      - 每项取值范围为 [-4, 4]
    """
    if rounds <= 0:
        raise ValueError("rounds 必须为正整数")
    vals = [random.randint(-4, 4) for _ in range(rounds)]
    # 至少一正一负
    if not any(x > 0 for x in vals):
        idx = random.randrange(rounds)
        vals[idx] = random.randint(1, 4)
    if not any(x < 0 for x in vals):
        idx_candidates = [i for i in range(rounds) if vals[i] > 0]
        idx = random.choice(idx_candidates) if idx_candidates else random.randrange(rounds)
        vals[idx] = -random.randint(1, 4)
    # 不全为 0（防御）
    if all(x == 0 for x in vals):
        if rounds == 1:
            vals[0] = 1
        else:
            vals[0] = 1
            vals[1] = -1
    return vals

def sample_coprime_p(adj_mod: int) -> int:
    """
    在区间 [3, 9] 内采样一个与 adj_mod 互质的 p。
    """
    candidates = [x for x in range(3, 10) if gcd(x, adj_mod) == 1]
    if not candidates:
        raise ValueError("未找到与 adj_mod 互质的 p")
    return random.choice(candidates)

def compute_final_score(
    s0: int,
    k: int,
    m: int,
    b_list: list,
    c: int,
    d: int,
    p: int,
    t: int,
    adjust_type: int,
    h: int,
    adj_mod: int,
    bonus_type: int,
    e: int,
    q: int,
    op_type: int,
    magic_mod: int,
    magic_target: int,
    warp_type: int,
    rounds: int,
    cap_mod: int
) -> int:
    """
    计算最终得分流程：
      1) 第1轮：S1 = s0 ○ b_list[0]，随后立刻对 cap_mod 取非负余数
      2) 对于后续每一轮 i = 2..rounds：
         先对上一轮 S_{i-1} 按 adjust_type 进行调整，记为 T，
         然后 Si = T ○ b_list[i-1]，随后立刻对 cap_mod 取非负余数
      3) 影子变换：
         令 ds = 各位数字之和（对绝对值取位）
         - warp_type = 1:
             若 ds % magic_mod == magic_target：
               s = s + 正数操作数和 * c - 负数操作数绝对值和 * d + shadow_base
             否则：
               s = s - shadow_base
         - warp_type = 2:
             若 ds % magic_mod == magic_target：
               s = s + (s % p) * c - (s % adj_mod) * d
             否则：
               s = s - (s % p) * c
      4) 收尾奖励：
         - 类型 1：若 s 可被 p 整除，加 t
         - 类型 2：若 s 的个位等于 e，加 t
         - 类型 3：若 s % p == q，加 t
      注意：仅在各轮计算后取模，影子变换与收尾奖励阶段不再取模。
    """
    if not isinstance(b_list, list) or len(b_list) == 0:
        raise ValueError("b_list 必须为非空列表")
    if rounds != len(b_list):
        raise ValueError("操作数序列长度必须等于轮数")
    if cap_mod is None or cap_mod <= 1:
        raise ValueError("cap_mod 必须大于 1")

    # 第1轮
    s = circle_op(s0, b_list[0], k, m, op_type)
    s = _mod_nonneg(s, cap_mod)

    # 后续轮次
    for i in range(1, rounds):
        adjusted = _adjust_between_rounds(s, c, d, adjust_type, h, adj_mod)
        s = circle_op(adjusted, b_list[i], k, m, op_type)
        s = _mod_nonneg(s, cap_mod)

    # 影子变换
    ds = _digit_sum(s)
    shadow = _shadow_base(b_list)
    if warp_type == 1:
        if ds % magic_mod == magic_target:
            pos_sum = sum(x for x in b_list if x > 0)
            neg_abs_sum = sum(-x for x in b_list if x < 0)
            s = s + pos_sum * c - neg_abs_sum * d + shadow
        else:
            s = s - shadow
    elif warp_type == 2:
        if ds % magic_mod == magic_target:
            adj_term = (s % adj_mod) if adj_mod != 0 else 0
            s = s + (s % p) * c - adj_term * d
        else:
            s = s - (s % p) * c
    else:
        raise ValueError("warp_type 必须是 1 或 2")

    # 收尾奖励
    if bonus_type == 1:
        if p != 0 and s % p == 0:
            s += t
    elif bonus_type == 2:
        if (abs(s) % 10) == e:
            s += t
    elif bonus_type == 3:
        if p != 0 and (s % p) == q:
            s += t
    else:
        raise ValueError("bonus_type 必须是 1, 2 或 3")
    return s

def verify_unique_final_score(
    s0: int,
    k: int,
    m: int,
    b_list: list,
    c: int,
    d: int,
    p: int,
    t: int,
    adjust_type: int,
    h: int,
    adj_mod: int,
    bonus_type: int,
    e: int,
    q: int,
    op_type: int,
    magic_mod: int,
    magic_target: int,
    warp_type: int,
    rounds: int,
    cap_mod: int
) -> bool:
    """
    唯一性与可计算性校验：
      - rounds 与 b_list 长度一致、且 b_list 至少一正一负、并非全0
      - p 与 adj_mod 必须互质，且 1 <= q < p
      - magic 参数合法：magic_mod > 1 且 0 <= magic_target < magic_mod
      - e 在 [0, 9]
      - op_type in {1,2,3}；adjust_type in {1,2,3}；warp_type in {1,2}
      - cap_mod > 1
      - 计算两次结果一致性（幂等），无异常则返回 True
    """
    # 基础检查
    if not isinstance(b_list, list) or rounds != len(b_list) or rounds <= 0:
        return False
    if not any(x > 0 for x in b_list):
        return False
    if not any(x < 0 for x in b_list):
        return False
    if all(x == 0 for x in b_list):
        return False
    if p <= 0 or adj_mod <= 0 or gcd(p, adj_mod) != 1:
        return False
    if not (1 <= q < p):
        return False
    if magic_mod <= 1 or not (0 <= magic_target < magic_mod):
        return False
    if not (0 <= e <= 9):
        return False
    if op_type not in (1, 2, 3):
        return False
    if adjust_type not in (1, 2, 3):
        return False
    if warp_type not in (1, 2):
        return False
    if cap_mod is None or cap_mod <= 1:
        return False

    # 可计算性与幂等性：跑两遍并比较
    try:
        r1 = compute_final_score(
            s0, k, m, b_list, c, d, p, t, adjust_type, h, adj_mod,
            bonus_type, e, q, op_type, magic_mod, magic_target, warp_type, rounds, cap_mod
        )
        r2 = compute_final_score(
            s0, k, m, b_list, c, d, p, t, adjust_type, h, adj_mod,
            bonus_type, e, q, op_type, magic_mod, magic_target, warp_type, rounds, cap_mod
        )
    except Exception:
        return False
    return isinstance(r1, int) and isinstance(r2, int) and (r1 == r2)