# operation_20_1.py
import math
import random
from typing import List, Tuple

# =========================
# 基础格式化与数值工具
# =========================
def _format_num(x: float) -> str:
    """将数值格式化：接近整数则输出整数，否则保留必要小数位"""
    if isinstance(x, bool):
        return '1' if x else '0'
    if isinstance(x, int):
        return str(x)
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    s = f"{x:.12f}".rstrip('0').rstrip('.')
    if s == "-0":
        s = "0"
    return s

def format_num(x):
    """对数值进行题面友好格式化，用于 desc 中展示"""
    return _format_num(float(x))

def _is_close(a: float, b: float, eps: float = 1e-8) -> bool:
    return abs(a - b) <= eps

def _snap_nice(x: float) -> float:
    """
    将实数吸附到“友好集合”（整数、1/2、1/4、1/5、1/8、1/10 网格）上，若足够接近则返回该友好值，否则返回原值。
    """
    denoms = [1, 2, 4, 5, 8, 10]
    best_v = x
    best_d = abs(x - best_v)
    for d in denoms:
        v = round(x * d) / d
        diff = abs(x - v)
        if diff + 1e-15 < best_d:
            best_d = diff
            best_v = v
    # 仅在足够接近时才吸附
    if best_d <= 1e-8:
        return best_v
    return x

# =========================
# 题面随机元素
# =========================
def pick_op_symbol() -> str:
    """随机选择题目中的自定义运算符号样式"""
    return random.choice(['●', '★', '▲', '◆', '◯', '◇'])

def pick_sign_rule(deg: int) -> str:
    """
    随机选择符号约束：'same' 同号，'opposite' 异号，'none' 无符号约束。
    约束：m=deg+1 为偶数时禁用 'none' 以避免双根同时满足。
    """
    m = deg + 1
    if m % 2 == 0:
        return random.choice(['same', 'opposite'])
    return random.choice(['same', 'opposite', 'none'])

def pick_order_rule(sign_rule: str, deg: int, b: float) -> str:
    """
    随机选择大小/区间约束：'lt', 'gt', 'interval', 'none'
    - 若 sign_rule='opposite'，适当降低 'gt' 概率。
    """
    if sign_rule == 'opposite':
        choice = random.choices(['lt', 'interval', 'gt', 'none'], weights=[4, 4, 1, 2], k=1)[0]
    else:
        choice = random.choices(['lt', 'gt', 'interval', 'none'], weights=[3, 3, 3, 2], k=1)[0]
    return choice

def pick_distance_rule(sign_rule: str, deg: int, b: float) -> str:
    """
    距离约束：'near'（|a-b| 不超过阈值）、'far'（|a-b| 至少为阈值）、'none'
    - 若 m 偶并且 sign_rule='opposite'，更倾向于 'far' 以确保唯一解；
    - 其他情况三者混合。
    """
    m = deg + 1
    if m % 2 == 0 and sign_rule == 'opposite':
        return random.choices(['far', 'near', 'none'], weights=[4, 2, 2], k=1)[0]
    return random.choices(['near', 'far', 'none'], weights=[3, 3, 2], k=1)[0]

def gen_interval(b: float, sign_rule: str, order_rule: str) -> List[float]:
    """
    生成闭区间 [L, U]。
    - 当选择 interval 规则时，生成一个与符号约束一致且靠近 b 的区间，宽度在 [0.6, 3.0]。
    - 非 interval 规则时，返回宽广区间以忽略该约束。
    """
    if order_rule != 'interval':
        return [-1e9, 1e9]
    same = (sign_rule == 'same')
    base = (b if same else -b) * random.uniform(0.4, 1.2)
    width = random.uniform(0.6, 3.0)
    L = base - width
    U = base + width
    if L > U:
        L, U = U, L
    return [L, U]

def gen_gap_limit(b: float, sign_rule: str, order_rule: str, distance_rule: str) -> float:
    """
    生成距离阈值 gap_limit：
    - near：gap_limit 较小，鼓励 a 接近 b；
    - far：gap_limit 较大，鼓励 a 远离 b；
    - none：返回极小值以忽略该约束。
    """
    ab = abs(b)
    if distance_rule == 'near':
        return max(0.6, min(2.4, 0.5 + 0.3 * ab))
    if distance_rule == 'far':
        return max(2.0, min(8.0, 1.5 + 0.7 * ab))
    return 1e-9  # none

# =========================
# 逆向生成：优先友好数采样
# =========================
def _generate_nice_pool_around(b: float, order_rule: str, L: float, U: float) -> List[float]:
    """
    生成围绕 b（或区间）的友好候选集合：整数、1/2、1/4、1/5、1/8、1/10 网格。
    控制范围以避免极端大数导致目标值过大。
    """
    denoms = [1, 2, 4, 5, 8, 10]
    pool = set()
    if order_rule == 'interval':
        L0, U0 = max(L, -50.0), min(U, 50.0)
        for d in denoms:
            start = math.floor(L0 * d) - 1
            end = math.ceil(U0 * d) + 1
            for n in range(start, end + 1):
                v = n / d
                if L0 <= v <= U0:
                    pool.add(v)
    else:
        # 非区间：围绕 b 取一个有限窗口
        win = max(12.0, min(24.0, abs(b) + 8.0))
        L0 = b - win
        U0 = b + win
        for d in denoms:
            base = round(b * d)
            N = 36
            for off in range(-N, N + 1):
                v = (base + off) / d
                if L0 <= v <= U0:
                    pool.add(v)
    return sorted(pool)

def sample_a(deg: int, t: float, b: float, k: float,
             sign_rule: str, order_rule: str,
             L: float, U: float,
             distance_rule: str, gap_limit: float) -> float:
    """
    采样满足约束的 a，优先从友好集合（整数和有限小数）中选取。
    约束：
    - sign_rule：same=>a>0；opposite=>a<0；none=>不限符号
    - order_rule：lt=>a<b；gt=>a>b；interval=>a∈[L,U]；none=>无大小/区间约束
    - distance_rule：near=>|a-b|<=gap_limit；far=>|a-b|>=gap_limit；none=>不限制
    """
    pool = _generate_nice_pool_around(b, order_rule, L, U)

    def ok_all(v: float) -> bool:
        # 符号
        if sign_rule == 'same' and not (v > 0):
            return False
        if sign_rule == 'opposite' and not (v < 0):
            return False
        # 大小/区间
        if order_rule == 'lt' and not (v < b):
            return False
        if order_rule == 'gt' and not (v > b):
            return False
        if order_rule == 'interval' and not (L <= v <= U):
            return False
        # 距离
        if distance_rule == 'near' and not (abs(v - b) <= gap_limit):
            return False
        if distance_rule == 'far' and not (abs(v - b) >= gap_limit):
            return False
        return True

    candidates = [v for v in pool if ok_all(v)]
    if candidates:
        return random.choice(candidates)

    # 如果友好集合未命中，则退回到连续采样，再做友好化吸附
    attempts = 240
    for _ in range(attempts):
        # 初值
        if sign_rule == 'same':
            cand = random.choice([
                random.uniform(0.4, max(0.6, b - 0.1)),
                random.uniform(max(0.8, b + 0.2), max(1.2 * b, b + 4.0))
            ])
        elif sign_rule == 'opposite':
            cand = -random.uniform(0.8, max(1.6, abs(b) + 2.5))
        else:
            cand = random.choice([
                random.uniform(0.3, max(0.6, b - 0.1)),
                -random.uniform(0.8, max(1.8, abs(b) + 2.5))
            ])

        # 大小/区间
        ok = True
        if order_rule == 'lt':
            ok = cand < b
        elif order_rule == 'gt':
            ok = cand > b
        elif order_rule == 'interval':
            ok = (L <= cand <= U)
        if not ok:
            continue

        # 距离
        if distance_rule == 'near':
            if abs(cand - b) > gap_limit:
                sign = 1.0 if cand >= b else -1.0
                cand = b + sign * random.uniform(0.0, gap_limit)
        elif distance_rule == 'far':
            if abs(cand - b) < gap_limit:
                sign = 1.0 if cand >= b else -1.0
                cand = b + sign * random.uniform(gap_limit, max(gap_limit + 1.2, gap_limit * 1.5))

        # 终检
        if ok_all(cand):
            return _snap_nice(cand)

    # 兜底：构造一个可行 a 并友好化
    if sign_rule == 'same':
        safe_a = max(b + 1.0, 2.0) if order_rule == 'gt' else max(0.4, b - 1.0)
    elif sign_rule == 'opposite':
        safe_a = -max(1.6, abs(b) + 1.0)
    else:
        safe_a = max(0.4, b - 0.8)

    if order_rule == 'interval':
        safe_a = min(max(safe_a, L), U)
    elif order_rule == 'lt':
        if not (safe_a < b):
            safe_a = b - 0.5
    elif order_rule == 'gt':
        if not (safe_a > b):
            safe_a = b + 0.5

    if distance_rule == 'near':
        sign = 1.0 if safe_a >= b else -1.0
        safe_a = b + sign * min(abs(safe_a - b), gap_limit)
    elif distance_rule == 'far':
        if abs(safe_a - b) < gap_limit:
            sign = 1.0 if safe_a >= b else -1.0
            safe_a = b + sign * gap_limit

    return _snap_nice(safe_a)

# =========================
# 目标值
# =========================
def compute_target_by_a(deg: int, t: float, b: float, k: float, a: float) -> float:
    """
    由 a 反推 target：
      m = deg + 1，∫ x^deg dx = x^m / m
      a●b = t/m * (b^m - a^m) + k
    """
    m = deg + 1
    return (t / m) * (b**m - a**m) + k

# =========================
# 枚举并筛选解
# =========================
def _enumerate_final_solutions(deg: int, t: float, b: float, k: float, target: float,
                               sign_rule: str, order_rule: str,
                               L: float, U: float,
                               distance_rule: str, gap_limit: float) -> List[float]:
    """
    内部工具：按约束枚举所有候选解并筛选，返回最终解列表（去重排序）。
    """
    m = deg + 1
    rhs = (b**m) - (target - k) * m / t

    candidates: List[float] = []
    if m % 2 == 1:
        # 奇次根唯一实根（含负数情况）
        if rhs >= 0:
            root = rhs ** (1.0 / m)
        else:
            root = -((-rhs) ** (1.0 / m))
        candidates = [root]
    else:
        # 偶次根：两候选或无解
        if rhs < 0:
            candidates = []
        else:
            root = rhs ** (1.0 / m)
            candidates = [root, -root]

    # 筛选：符号约束
    filtered: List[float] = []
    for a in candidates:
        if sign_rule == 'same' and not (a > 0):
            continue
        if sign_rule == 'opposite' and not (a < 0):
            continue
        filtered.append(a)

    # 筛选：大小/区间约束 + 距离约束
    final: List[float] = []
    for a in filtered:
        ok = True
        if order_rule == 'lt':
            ok = a < b
        elif order_rule == 'gt':
            ok = a > b
        elif order_rule == 'interval':
            ok = (L <= a <= U)
        if not ok:
            continue

        if distance_rule == 'near':
            if abs(a - b) > gap_limit:
                continue
        elif distance_rule == 'far':
            if abs(a - b) < gap_limit:
                continue

        final.append(a)

    final = sorted(set(final))
    return final

def compute_a_solutions(deg: int, t: float, b: float, k: float, target: float,
                        sign_rule: str, order_rule: str,
                        L: float, U: float,
                        distance_rule: str, gap_limit: float) -> str:
    """
    求满足
      a{op}b = ∫_a^b t*x^deg dx + k = target
    的全部实数解，并按题面约束筛选（符号/大小或区间/距离三重约束）。
    输出：
      - 唯一解：[[a]]
      - 多解：[[a1ora2]]
      - 无解：[[None]]
    友好化：将最终解吸附至整数或有限小数（1/2、1/4、1/5、1/8、1/10）并复核方程。
    """
    finals = _enumerate_final_solutions(deg, t, b, k, target,
                                        sign_rule, order_rule, L, U,
                                        distance_rule, gap_limit)
    if not finals:
        return '[[None]]'

    nice_set = []
    seen = set()
    for a in finals:
        a2 = _snap_nice(a)
        # 复核：吸附后仍需满足方程与约束（容差）
        tgt2 = compute_target_by_a(deg, t, b, k, a2)
        if abs(tgt2 - target) <= 1e-6:
            ok = True
            if sign_rule == 'same' and not (a2 > 0):
                ok = False
            if sign_rule == 'opposite' and not (a2 < 0):
                ok = False
            if order_rule == 'lt' and not (a2 < b):
                ok = False
            if order_rule == 'gt' and not (a2 > b):
                ok = False
            if order_rule == 'interval' and not (L <= a2 <= U):
                ok = False
            if distance_rule == 'near' and not (abs(a2 - b) <= gap_limit):
                ok = False
            if distance_rule == 'far' and not (abs(a2 - b) >= gap_limit):
                ok = False
            if ok:
                key = _format_num(a2)
                if key not in seen:
                    seen.add(key)
                    nice_set.append(a2)
        else:
            # 无法吸附则保留原解
            key = _format_num(a)
            if key not in seen:
                seen.add(key)
                nice_set.append(a)

    if not nice_set:
        return '[[None]]'

    nice_set = sorted(nice_set)
    formatted = 'or'.join(_format_num(x) for x in nice_set)
    return f'[[{formatted}]]'

def verify_unique_solution(deg: int, t: float, b: float, k: float, target: float,
                           sign_rule: str, order_rule: str,
                           L: float, U: float,
                           distance_rule: str, gap_limit: float) -> bool:
    """
    验证最终解是否唯一且存在。
    """
    final = _enumerate_final_solutions(deg, t, b, k, target,
                                       sign_rule, order_rule, L, U,
                                       distance_rule, gap_limit)
    return len(final) == 1

def make_rule_text(sign_rule: str, order_rule: str,
                   L: float, U: float, b: float,
                   distance_rule: str, gap_limit: float) -> str:
    """
    生成题面规则文本：
    - 当无任何额外约束时返回“无额外约束”
    - 否则按“约束一；约束二；约束三”格式返回
    - 对距离约束补充“距离指绝对值 a 减 b”的定义
    """
    parts: List[str] = []
    if sign_rule == 'same':
        parts.append('a 与 b 同号')
    elif sign_rule == 'opposite':
        parts.append('a 与 b 异号')

    if order_rule == 'lt':
        parts.append('a 小于 b')
    elif order_rule == 'gt':
        parts.append('a 大于 b')
    elif order_rule == 'interval':
        parts.append(f'a 属于闭区间 [{_format_num(L)},{_format_num(U)}]')

    if distance_rule == 'near':
        parts.append(f'a 与 b 的距离不超过 {_format_num(gap_limit)}')
    elif distance_rule == 'far':
        parts.append(f'a 与 b 的距离至少为 {_format_num(gap_limit)}')

    if not parts:
        return '无额外约束'
    # 如果包含距离约束，补充一次定义
    has_dist = any('距离' in p for p in parts)
    if has_dist:
        parts.append('其中 距离 指绝对值 a 减 b')
    return '；'.join(parts)

def format_answer(ans: str) -> str:
    """
    标准化答案字符串（保留双方括号格式）。
    """
    return ans