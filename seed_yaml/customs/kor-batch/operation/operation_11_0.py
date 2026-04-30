# operation_11_1.py
from typing import Optional, List, Tuple, Dict, Any
import random
import math
import time


def randint_inclusive(lo: int, hi: int) -> int:
    if not (isinstance(lo, int) and isinstance(hi, int)):
        raise ValueError("Bounds must be integers")
    if lo > hi:
        raise ValueError("Lower bound must not exceed upper bound")
    return random.randint(lo, hi)


def choose_range(min_low: int, min_high: int, width_low: int, width_high: int) -> List[int]:
    """
    在给定区间内随机选择起点与宽度，返回 [x_min, x_max]，确保宽度至少为 1。
    """
    if not all(isinstance(x, int) for x in [min_low, min_high, width_low, width_high]):
        raise ValueError("All inputs must be integers")
    if min_low > min_high:
        raise ValueError("min_low must not exceed min_high")
    if width_low > width_high:
        raise ValueError("width_low must not exceed width_high")
    x_min = randint_inclusive(min_low, min_high)
    width = randint_inclusive(max(1, width_low), max(1, width_high))
    x_max = x_min + max(1, width)
    return [x_min, x_max]


def choose_operator() -> Tuple[int, str, str]:
    """
    随机选择一种自定义运算及其符号与中文定义文本。
    返回 (op_id, op_symbol, op_desc_text)。
    约定：
      - op_id=0: a^b - b^a，符号 '¥'
      - op_id=1: a*b^2 - b*a^2，符号 '⊙'
      - op_id=2: a^(b+1) - b^a，符号 '※'
      - op_id=3: a*b + a^2 - b，符号 '∆'
      - op_id=4: a^2 + b^2 - a*b，符号 '◇'
    """
    ops = [
        (0, '¥', 'a 的 b 次方减去 b 的 a 次方'),
        (1, '⊙', 'a 乘以 b 的平方减去 b 乘以 a 的平方'),
        (2, '※', 'a 的 b 加一次方减去 b 的 a 次方'),
        (3, '∆', 'a 乘以 b 加上 a 的平方再减去 b'),
        (4, '◇', 'a 的平方加上 b 的平方再减去 a 乘以 b'),
    ]
    return random.choice(ops)


def op_calc(a: int, b: int, op_id: int) -> int:
    """
    计算自定义运算 a ? b 的值，? 由 op_id 决定。
    """
    if not (isinstance(a, int) and isinstance(b, int) and isinstance(op_id, int)):
        raise ValueError("Inputs must be integers")
    if a <= 0 or b <= 0:
        raise ValueError("a and b must be positive integers")
    if op_id == 0:
        return pow(a, b) - pow(b, a)
    elif op_id == 1:
        return a * (b ** 2) - b * (a ** 2)
    elif op_id == 2:
        return pow(a, b + 1) - pow(b, a)
    elif op_id == 3:
        return a * b + a * a - b
    elif op_id == 4:
        return a * a + b * b - a * b
    else:
        raise ValueError("Unknown operator id")


def nth(seq, i: int):
    if not isinstance(i, int):
        raise ValueError("Index must be integer")
    return seq[i]


def gcd_int(a: int, b: int) -> int:
    if not (isinstance(a, int) and isinstance(b, int)):
        raise ValueError("Inputs must be integers")
    return math.gcd(a, b)


def digit_sum(n: int) -> int:
    if not isinstance(n, int):
        raise ValueError("Input must be integer")
    n_abs = abs(n)
    s = 0
    while n_abs > 0:
        s += n_abs % 10
        n_abs //= 10
    return s


def is_prime(n: int) -> bool:
    if not isinstance(n, int):
        raise ValueError("Input must be integer")
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    r = int(math.isqrt(n))
    f = 3
    while f <= r:
        if n % f == 0:
            return False
        f += 2
    return True


def count_divisors(n: int) -> int:
    if not isinstance(n, int) or n <= 0:
        return 0
    cnt = 0
    r = int(math.isqrt(n))
    for d in range(1, r + 1):
        if n % d == 0:
            cnt += 2 if d * d != n else 1
    return cnt


def ones_parity(n: int) -> int:
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be nonnegative integer")
    return bin(n).count('1') % 2


def sample_operands_q1(op_id: int, max_abs: int = 500000, trials: int = 500) -> Tuple[int, int]:
    """
    为 q1 选择 (a1, b1)，使得 |op_calc(a1, b1)| 不超过 max_abs。
    - 幂类(0, 2)：限制基数与指数较小（2..6），避免产生超大数。
    - 其余(1, 3, 4)：允许更大取值（2..20），但仍控制上界。
    """
    if not (isinstance(op_id, int) and isinstance(max_abs, int)):
        raise ValueError("Inputs must be integers")
    if max_abs <= 0:
        max_abs = 500000

    if op_id in (0, 2):
        lo, hi = 2, 6
    else:
        lo, hi = 2, 20

    for _ in range(max(50, trials)):
        a = randint_inclusive(lo, hi)
        b = randint_inclusive(lo, hi)
        try:
            val = op_calc(a, b, op_id)
        except Exception:
            continue
        if abs(val) <= max_abs:
            return a, b

    # 兜底：选择中等规模
    a = max(lo, min(hi, (lo + hi) // 2))
    b = a
    return a, b


def pick_a2_x_with_limit_op(op_id: int, x_min: int, x_max: int, target_abs_limit: int,
                             a2_min: int = 2, a2_max: int = 7, max_trials: int = 1200) -> Tuple[int, int, int]:
    """
    随机选取 a2 与 x_true 使得 |op_calc(a2, x_true, op_id)| <= target_abs_limit。
    返回 (a2, x_true, target)。
    """
    if not all(isinstance(v, int) for v in [op_id, x_min, x_max, target_abs_limit, a2_min, a2_max, max_trials]):
        raise ValueError("All inputs must be integers")
    if x_min <= 0 or x_max <= 0 or a2_min <= 0 or a2_max <= 0:
        raise ValueError("Ranges must be positive")
    if x_min > x_max:
        raise ValueError("x_min must not exceed x_max")
    if a2_min > a2_max:
        raise ValueError("a2_min must not exceed a2_max")
    trials = 0
    while trials < max_trials:
        a2 = randint_inclusive(a2_min, a2_max)
        x_true = randint_inclusive(x_min, x_max)
        t = op_calc(a2, x_true, op_id)
        if abs(t) <= target_abs_limit:
            return a2, x_true, t
        trials += 1
    # 兜底：取中间值（可能超出限制，但题面仍一致）
    a2 = max(2, min(7, (a2_min + a2_max) // 2))
    x_true = max(x_min, min(x_max, (x_min + x_max) // 2))
    t = op_calc(a2, x_true, op_id)
    return a2, x_true, t


def sample_clues(op_id: int, a2: int, x_true: int, target: int, x_min: int, x_max: int,
                 min_clues: int = 5) -> Dict[str, Any]:
    """
    抽取线索并逐步增补，保证在 [x_min, x_max] 上唯一解。
    至少包含：
      - 一条与运算值直接相关的线索（op_mod 或 op_parity）
      - 一条与 X 本身性质直接相关的线索（x_mod 或 gcd/digit_sum/parity/prime 等）
    最少线索数不少于 min_clues，最多 6 条。
    返回 pack: {'types': [...], 'params': {...}}
    """
    params: Dict[str, Any] = {}
    # 基本参数
    params['g'] = gcd_int(a2, x_true)
    params['ds'] = digit_sum(x_true)
    params['parity'] = x_true % 2
    params['mx'] = random.choice([3, 4, 5, 6, 7, 8, 9, 11, 13])
    params['rx'] = x_true % params['mx']
    params['m'] = random.choice([6, 7, 8, 9, 10, 12, 14, 15, 11, 13])
    params['r'] = op_calc(a2, x_true, op_id) % params['m']
    params['pflag'] = is_prime(x_true)
    params['upper'] = int(x_true * 2 >= x_min + x_max)  # 1 表示右半含中点，否则 0
    dk_choices = [2, 3, 4]
    params['dk'] = random.choice(dk_choices)
    params['drv'] = count_divisors(x_true) % params['dk']
    params['onesp'] = ones_parity(x_true)
    params['sm'] = random.choice([4, 5, 6, 7, 8, 9])
    params['sr'] = (x_true + a2) % params['sm']
    params['tparity'] = abs(op_calc(a2, x_true, op_id)) % 2
    params['a2v'] = a2  # 用于文本渲染

    # 线索池
    pool = ['gcd', 'digit_sum', 'parity', 'x_mod', 'op_mod', 'prime',
            'range_half', 'dcount_mod', 'ones_parity', 'sum_with_a2', 'op_parity']
    random.shuffle(pool)

    # 强制至少包含一个运算值线索 + 一个 X 性质线索
    chosen: List[str] = []
    # 运算值线索优先
    op_related = ['op_mod', 'op_parity']
    x_related = ['x_mod', 'gcd', 'digit_sum', 'parity', 'prime', 'dcount_mod', 'ones_parity', 'sum_with_a2', 'range_half']

    # 固定一条运算值线索
    chosen.append(random.choice(op_related))
    # 固定一条 X 性质线索
    chosen.append(random.choice(x_related))

    def check_unique(types_sel: List[str]) -> bool:
        return verify_unique_x_general(op_id, a2, target, x_min, x_max,
                                       {'types': types_sel, 'params': params})

    # 逐步增补直到唯一，限制最多 6 条
    for t in pool:
        if t in chosen:
            continue
        chosen.append(t)
        if check_unique(chosen):
            break
        if len(chosen) >= 6:
            break

    # 保证最小线索数
    min_need = max(1, min(6, int(min_clues)))
    if len(chosen) < min_need:
        for t in pool:
            if t not in chosen:
                chosen.append(t)
                if len(chosen) >= min_need:
                    break

    # 兜底：若仍不唯一或过少，强化典型信息
    if not check_unique(chosen):
        if 'digit_sum' not in chosen:
            chosen.append('digit_sum')
        if 'x_mod' not in chosen:
            params['mx'] = random.choice([7, 8, 9, 11, 13])
            params['rx'] = x_true % params['mx']
            chosen.append('x_mod')
        if 'gcd' not in chosen:
            chosen.append('gcd')

    # 再裁剪到最多 6 条
    chosen = chosen[:6]

    return {'types': chosen, 'params': params}


def clue_text(pack: Dict[str, Any], op_symbol: str) -> str:
    """
    将 pack 转成中文线索文本，使用分号连接，并带序号（1...n）。
    """
    types = pack.get('types', [])
    p = pack.get('params', {})
    texts: List[str] = []
    idx = 1
    for t in types:
        if t == 'gcd':
            texts.append(f'（{idx}）X 与 {p.get("a2v", "a2")} 的最大公约数为 {p["g"]}')
        elif t == 'digit_sum':
            texts.append(f'（{idx}）X 的数位和为 {p["ds"]}')
        elif t == 'parity':
            texts.append(f'（{idx}）X 为{"偶数" if p["parity"] == 0 else "奇数"}')
        elif t == 'x_mod':
            texts.append(f'（{idx}）X 对 {p["mx"]} 取模的余数为 {p["rx"]}')
        elif t == 'op_mod':
            texts.append(f'（{idx}）{op_symbol} 运算值对 {p["m"]} 取模的余数为 {p["r"]}')
        elif t == 'prime':
            texts.append(f'（{idx}）X 为{"质数" if p["pflag"] else "合数"}')
        elif t == 'range_half':
            texts.append('（{0}）X 位于区间右半部分含中点'.format(idx) if p['upper'] == 1 else '（{0}）X 位于区间左半部分含中点'.format(idx))
        elif t == 'dcount_mod':
            texts.append(f'（{idx}）X 的正因子个数对 {p["dk"]} 取模的余数为 {p["drv"]}')
        elif t == 'ones_parity':
            texts.append(f'（{idx}）X 的二进制表示中 1 的个数为{"偶数" if p["onesp"] == 0 else "奇数"}')
        elif t == 'sum_with_a2':
            texts.append(f'（{idx}）X 与 {p.get("a2v", "a2")} 之和对 {p["sm"]} 取模的余数为 {p["sr"]}')
        elif t == 'op_parity':
            texts.append(f'（{idx}）{op_symbol} 运算值为{"偶数" if p["tparity"] == 0 else "奇数"}')
        idx += 1
    return '；'.join(texts)


def _x_satisfy(op_id: int, a2: int, target: int, x: int, pack: Dict[str, Any],
               x_min: Optional[int] = None, x_max: Optional[int] = None) -> bool:
    if x <= 0:
        return False
    if op_calc(a2, x, op_id) != target:
        return False
    types = pack.get('types', [])
    p = pack.get('params', {})
    for t in types:
        if t == 'gcd':
            if gcd_int(a2, x) != p['g']:
                return False
        elif t == 'digit_sum':
            if digit_sum(x) != p['ds']:
                return False
        elif t == 'parity':
            if (x % 2) != p['parity']:
                return False
        elif t == 'x_mod':
            if (x % p['mx']) != p['rx']:
                return False
        elif t == 'op_mod':
            if (op_calc(a2, x, op_id) % p['m']) != p['r']:
                return False
        elif t == 'prime':
            if is_prime(x) != p['pflag']:
                return False
        elif t == 'range_half':
            if x_min is None or x_max is None:
                return False
            cond_upper = (x * 2 >= x_min + x_max)
            if (1 if cond_upper else 0) != p['upper']:
                return False
        elif t == 'dcount_mod':
            if count_divisors(x) % p['dk'] != p['drv']:
                return False
        elif t == 'ones_parity':
            if ones_parity(x) != p['onesp']:
                return False
        elif t == 'sum_with_a2':
            if (x + a2) % p['sm'] != p['sr']:
                return False
        elif t == 'op_parity':
            if abs(op_calc(a2, x, op_id)) % 2 != p['tparity']:
                return False
        else:
            return False
    return True


def verify_unique_x_general(op_id: int, a2: int, target: int, x_min: int, x_max: int,
                            pack: Dict[str, Any], time_limit_sec: float = 120.0) -> bool:
    """
    在 [x_min, x_max] 上验证满足 pack 线索与运算等式的 X 是否唯一。
    为保证效率加入时间上限保护，超时直接返回 False。
    """
    if not all(isinstance(v, int) for v in [op_id, a2, target, x_min, x_max]):
        raise ValueError("All inputs must be integers")
    if x_min > x_max:
        return False
    start = time.time()
    cnt = 0
    for x in range(x_min, x_max + 1):
        if time.time() - start > time_limit_sec:
            return False
        if _x_satisfy(op_id, a2, target, x, pack, x_min, x_max):
            cnt += 1
            if cnt > 1:
                return False
    return cnt == 1


def find_x_by_clues_general(op_id: int, a2: int, target: int, x_min: int, x_max: int,
                            pack: Dict[str, Any], time_limit_sec: float = 120.0) -> Optional[int]:
    """
    返回唯一的 X；若不存在唯一解或超时则返回 None。
    """
    if not all(isinstance(v, int) for v in [op_id, a2, target, x_min, x_max]):
        raise ValueError("All inputs must be integers")
    if x_min > x_max:
        return None
    start = time.time()
    sol = None
    cnt = 0
    for x in range(x_min, x_max + 1):
        if time.time() - start > time_limit_sec:
            return None
        if _x_satisfy(op_id, a2, target, x, pack, x_min, x_max):
            sol = x
            cnt += 1
            if cnt > 1:
                return None
    return sol


def checksum_from_pack(op_id: int, a2: int, target: int, x_min: int, x_max: int,
                       pack: Dict[str, Any]) -> Optional[int]:
    """
    计算校验码 M：
      M = 100 * gcd(a2, X) + 10 * (digit_sum(X) % 10) + (0 if X 为偶数 else 1)
    若无法唯一确定 X 返回 None。
    """
    x = find_x_by_clues_general(op_id, a2, target, x_min, x_max, pack)
    if x is None:
        return None
    g = gcd_int(a2, x)
    ds1 = digit_sum(x) % 10
    parity_bit = 0 if (x % 2 == 0) else 1
    return 100 * g + 10 * ds1 + parity_bit