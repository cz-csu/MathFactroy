# operation_19_7.py

import math
import random
import time
from typing import List, Tuple, Dict, Any


def compute_C(a: int, b: int) -> int:
    """
    计算 C(a, b) = b^4 - a^4
    说明：题面已明确 a、b 为整数且 a < b，本函数直接给出代数定义。
    """
    return b ** 4 - a ** 4


def _is_square(n: int) -> bool:
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


def find_integer_pairs_for_target(T: int) -> List[Tuple[int, int]]:
    """
    枚举所有整数组合 (a, b) 满足 a < b 且 b^4 - a^4 = T。
    基于分解 T = (b^2 - a^2)(b^2 + a^2)，进行同奇偶、平方判定，生成所有符号组合。
    返回按字典序升序（先 a 后 b）排列的列表。
    """
    if T <= 0:
        return []
    pairs = set()
    for d1 in range(1, int(math.isqrt(T)) + 1):
        if T % d1 != 0:
            continue
        d2 = T // d1
        # 两种排列
        for x, y in ((d1, d2), (d2, d1)):
            if y < x:
                continue
            if (x + y) % 2 != 0:
                continue
            u = (x + y) // 2  # b^2
            v = (y - x) // 2  # a^2
            if u < 0 or v < 0:
                continue
            if not (_is_square(u) and _is_square(v)):
                continue
            bu = math.isqrt(u)
            av = math.isqrt(v)
            for a_sign in (-1, 1):
                for b_sign in (-1, 1):
                    a = a_sign * av
                    b = b_sign * bu
                    if a < b and compute_C(a, b) == T:
                        pairs.add((a, b))
    return sorted(pairs)


def sample_target_T(min_abs: int = 1, max_abs: int = 12, ensure_min_pairs: int = 1, max_trials: int = 5000) -> int:
    """
    抽样严格正的目标值 T = b^4 - a^4，a、b 随机取自 [-max_abs, max_abs]，且满足：
      - max(|a|, |b|) >= min_abs
      - |b| > |a| 使得 T > 0
    并保证 find_integer_pairs_for_target(T) 至少有 ensure_min_pairs 个解。
    """
    if max_abs < 0:
        raise ValueError("max_abs 必须为非负")
    if min_abs < 0:
        min_abs = 0
    trials = 0
    while trials < max_trials:
        trials += 1
        a = random.randint(-max_abs, max_abs)
        b = random.randint(-max_abs, max_abs)
        if max(abs(a), abs(b)) < min_abs:
            continue
        if abs(b) <= abs(a):
            continue
        T = compute_C(a, b)
        if T <= 0:
            continue
        pairs = find_integer_pairs_for_target(T)
        if len(pairs) >= ensure_min_pairs:
            return T
    # 兜底策略：系统性搜索
    for abs_b in range(min_abs + 1, max_abs + 1):
        for abs_a in range(min_abs, abs_b):
            for sb in (-1, 1):
                for sa in (-1, 1):
                    a = sa * abs_a
                    b = sb * abs_b
                    T = compute_C(a, b)
                    if T <= 0:
                        continue
                    pairs = find_integer_pairs_for_target(T)
                    if len(pairs) >= ensure_min_pairs:
                        return T
    return compute_C(min_abs, min_abs + 1)


def _filter_parity(pairs: List[Tuple[int, int]], mode: str) -> List[Tuple[int, int]]:
    """
    奇偶筛选:
      - even_even: a、b 都为偶数
      - odd_odd: a、b 都为奇数
      - mixed: 一奇一偶
    """
    if mode == 'even_even':
        return sorted([(a, b) for (a, b) in pairs if a % 2 == 0 and b % 2 == 0])
    elif mode == 'odd_odd':
        return sorted([(a, b) for (a, b) in pairs if a % 2 != 0 and b % 2 != 0])
    elif mode == 'mixed':
        return sorted([(a, b) for (a, b) in pairs if (a % 2 == 0) ^ (b % 2 == 0)])
    else:
        return []


def _filter_sign(pairs: List[Tuple[int, int]], mode: str) -> List[Tuple[int, int]]:
    """
    符号筛选:
      - neg_pos: a<0 且 b>0
      - pos_pos: a>0 且 b>0
      - neg_neg: a<0 且 b<0
    """
    if mode == 'neg_pos':
        return sorted([(a, b) for (a, b) in pairs if a < 0 and b > 0])
    elif mode == 'pos_pos':
        return sorted([(a, b) for (a, b) in pairs if a > 0 and b > 0])
    elif mode == 'neg_neg':
        return sorted([(a, b) for (a, b) in pairs if a < 0 and b < 0])
    else:
        return []


def _apply_extremum(pairs: List[Tuple[int, int]], kind: str) -> List[Tuple[int, int]]:
    """
    极值筛选:
      - min_sum / max_sum：按 a+b 极值选取
      - min_gap / max_gap：按 b-a 极值选取
    返回可能的一个或多个并列极值的有序对，保持字典序。
    """
    if not pairs:
        return []
    if kind in ('min_sum', 'max_sum'):
        vals = [(a + b, (a, b)) for (a, b) in pairs]
        chosen = min(v for v, _ in vals) if kind == 'min_sum' else max(v for v, _ in vals)
        res = sorted([p for v, p in vals if v == chosen])
        return res[:1] if len(res) == 1 else res
    elif kind in ('min_gap', 'max_gap'):
        vals = [(b - a, (a, b)) for (a, b) in pairs]
        chosen = min(v for v, _ in vals) if kind == 'min_gap' else max(v for v, _ in vals)
        res = sorted([p for v, p in vals if v == chosen])
        return res[:1] if len(res) == 1 else res
    else:
        return []


def _apply_mod_filter(pairs: List[Tuple[int, int]], r: int, m: int, s: int, n: int) -> List[Tuple[int, int]]:
    """
    模约束筛选：a ≡ m (mod r) 且 b ≡ n (mod s)
    """
    return sorted([(a, b) for (a, b) in pairs if (a % r == m and b % s == n)])


def _apply_filter(pairs: List[Tuple[int, int]], info: Dict[str, Any]) -> List[Tuple[int, int]]:
    """
    根据 info 的规则应用筛选，返回满足规则的有序对列表（字典序升序）。
    支持:
      - extremum: min_sum/max_sum/min_gap/max_gap
      - sign_neg_pos / sign_pos_pos / sign_neg_neg
      - parity_even_even / parity_odd_odd / parity_mixed
      - mod_filter
      - compound: 先应用子规则1，再对子集应用子规则2
    """
    t = info.get('type')
    if t in ('min_sum', 'max_sum', 'min_gap', 'max_gap'):
        return _apply_extremum(pairs, t)
    elif t == 'sign_neg_pos':
        return _filter_sign(pairs, 'neg_pos')
    elif t == 'sign_pos_pos':
        return _filter_sign(pairs, 'pos_pos')
    elif t == 'sign_neg_neg':
        return _filter_sign(pairs, 'neg_neg')
    elif t == 'parity_even_even':
        return _filter_parity(pairs, 'even_even')
    elif t == 'parity_odd_odd':
        return _filter_parity(pairs, 'odd_odd')
    elif t == 'parity_mixed':
        return _filter_parity(pairs, 'mixed')
    elif t == 'mod_filter':
        r = int(info['params']['r'])
        m = int(info['params']['m'])
        s = int(info['params']['s'])
        n = int(info['params']['n'])
        return _apply_mod_filter(pairs, r, m, s, n)
    elif t == 'compound':
        subs = info.get('subs', [])
        current = pairs[:]
        for sub in subs:
            current = _apply_filter(current, sub)
            if not current:
                break
        return sorted(current)
    else:
        return []


def pick_unique_filter_for_T(T: int) -> Dict[str, Any]:
    """
    针对给定 T 的解集，自动选择一个能唯一定位有序对的规则。
    优先选择“复合规则”(pattern + extremum)的两步筛选，若无唯一性则回退到简单规则。
    简单规则探索顺序：
      - 极值类：min_sum、max_sum、min_gap、max_gap
      - 符号类：sign_neg_pos、sign_pos_pos、sign_neg_neg
      - 奇偶类：parity_even_even、parity_odd_odd、parity_mixed
      - 模约束：在 r∈[2..9], s∈[2..9] 的组合中，寻找能唯一定位的模约束
    """
    pairs = find_integer_pairs_for_target(T)
    if not pairs:
        return {'type': 'min_sum', 'params': {}}

    # 1) 复合规则
    pattern_types = [
        {'type': 'sign_neg_pos', 'params': {}},
        {'type': 'sign_pos_pos', 'params': {}},
        {'type': 'sign_neg_neg', 'params': {}},
        {'type': 'parity_even_even', 'params': {}},
        {'type': 'parity_odd_odd', 'params': {}},
        {'type': 'parity_mixed', 'params': {}},
    ]
    extremum_types = ['min_sum', 'max_sum', 'min_gap', 'max_gap']
    for pat in pattern_types:
        sub1 = _apply_filter(pairs, pat)
        if not sub1:
            continue
        for ext in extremum_types:
            sub2 = _apply_extremum(sub1, ext)
            if len(sub2) == 1:
                return {'type': 'compound', 'subs': [pat, {'type': ext, 'params': {}}]}

    # 2) 简单极值
    for t in ('min_sum', 'max_sum', 'min_gap', 'max_gap'):
        info = {'type': t, 'params': {}}
        filtered = _apply_filter(pairs, info)
        if len(filtered) == 1:
            return info

    # 3) 简单符号
    for t in ('sign_neg_pos', 'sign_pos_pos', 'sign_neg_neg'):
        info = {'type': t, 'params': {}}
        filtered = _apply_filter(pairs, info)
        if len(filtered) == 1:
            return info

    # 4) 简单奇偶
    for t in ('parity_even_even', 'parity_odd_odd', 'parity_mixed'):
        info = {'type': t, 'params': {}}
        filtered = _apply_filter(pairs, info)
        if len(filtered) == 1:
            return info

    # 5) 模约束合成
    rng = list(range(2, 10))
    for (a, b) in pairs:
        for r in rng:
            m = a % r
            for s in rng:
                n = b % s
                info = {'type': 'mod_filter', 'params': {'r': r, 'm': m, 's': s, 'n': n}}
                filtered = _apply_filter(pairs, info)
                if len(filtered) == 1 and filtered[0] == (a, b):
                    return info

    # 回退
    return {'type': 'min_sum', 'params': {}}


def render_filter_desc(info: Dict[str, Any]) -> str:
    """
    生成中文规则描述文本，不包含英文引号。
    支持简单与复合规则的自然语言描述。
    """
    t = info.get('type')
    if t == 'min_sum':
        return '在所有有序对中选择 a 加 b 的值最小的那一对'
    elif t == 'max_sum':
        return '在所有有序对中选择 a 加 b 的值最大的那一对'
    elif t == 'min_gap':
        return '在所有有序对中选择 b 减 a 的值最小的那一对'
    elif t == 'max_gap':
        return '在所有有序对中选择 b 减 a 的值最大的那一对'
    elif t == 'sign_neg_pos':
        return '在满足 a 为负且 b 为正的有序对集合中选取'
    elif t == 'sign_pos_pos':
        return '在满足 a 与 b 都为正的有序对集合中选取'
    elif t == 'sign_neg_neg':
        return '在满足 a 与 b 都为负的有序对集合中选取'
    elif t == 'parity_even_even':
        return '在满足 a 与 b 都为偶数的有序对集合中选取'
    elif t == 'parity_odd_odd':
        return '在满足 a 与 b 都为奇数的有序对集合中选取'
    elif t == 'parity_mixed':
        return '在满足 a 与 b 一奇一偶的有序对集合中选取'
    elif t == 'mod_filter':
        r = int(info['params']['r'])
        m = int(info['params']['m'])
        s = int(info['params']['s'])
        n = int(info['params']['n'])
        return f'a 对 {r} 取模等于 {m} 且 b 对 {s} 取模等于 {n}'
    elif t == 'compound':
        subs = info.get('subs', [])
        if not subs:
            return '先满足集合筛选再进行极值选取'
        parts = []
        for sub in subs:
            if sub.get('type') == 'compound':
                parts.append('嵌套复合筛选')
            else:
                parts.append(render_filter_desc(sub))
        if len(parts) >= 2:
            return f'首先 {parts[0]} 然后 {parts[1]}'
        else:
            return parts[0]
    else:
        return '在所有有序对中选择 a 加 b 的值最小的一对'


def apply_filter_for_T(T: int, info: Dict[str, Any]) -> List[Tuple[int, int]]:
    """
    对给定 T 的解集应用筛选规则，返回满足规则的升序列表（字典序）。
    """
    pairs = find_integer_pairs_for_target(T)
    return _apply_filter(pairs, info)


def verify_unique_solution(T: int, info: Dict[str, Any], time_limit_s: float = 5.0) -> bool:
    """
    验证给定 T 与 info 是否唯一定位某一有序对。
    提供时间限制，确保高效。一般在毫秒级完成。
    """
    start = time.time()
    pairs = find_integer_pairs_for_target(T)
    if time.time() - start > time_limit_s:
        return False
    filtered = _apply_filter(pairs, info)
    if time.time() - start > time_limit_s:
        return False
    return len(filtered) == 1


def choose_target_with_unique_filter(min_abs: int, max_abs: int, ensure_pairs_min: int,
                                     max_trials: int = 8000,
                                     time_limit_s: float = 10.0) -> Dict[str, Any]:
    """
    联合采样 T 与唯一筛选规则：
      - 反复采样 T，计算其解集
      - 为该解集选择能唯一定位的筛选规则
      - 返回包含 T、info、desc 的打包字典
    若多次未成功，进行系统性搜索兜底，同时全流程不超过给定时间限制。
    返回:
      {
        'T': <int>,
        'info': <dict>,   # 筛选规则
        'desc': <str>     # 规则中文描述
      }
    """
    deadline = time.time() + time_limit_s
    trials = 0

    def try_make_pack(T: int) -> Dict[str, Any]:
        info = pick_unique_filter_for_T(T)
        if verify_unique_solution(T, info, time_limit_s=1.0):
            return {'T': int(T), 'info': info, 'desc': render_filter_desc(info)}
        return {}

    while trials < max_trials and time.time() < deadline:
        trials += 1
        T = sample_target_T(min_abs, max_abs, ensure_pairs_min, max_trials=2000)
        pack = try_make_pack(T)
        if pack:
            return pack

    # 兜底：系统性搜索
    for abs_b in range(min_abs + 1, max_abs + 1):
        for abs_a in range(min_abs, abs_b):
            for sb in (-1, 1):
                for sa in (-1, 1):
                    if time.time() >= deadline:
                        break
                    a = sa * abs_a
                    b = sb * abs_b
                    if abs(b) <= abs(a):
                        continue
                    T = compute_C(a, b)
                    if T <= 0:
                        continue
                    pairs = find_integer_pairs_for_target(T)
                    if len(pairs) < ensure_pairs_min:
                        continue
                    pack = try_make_pack(T)
                    if pack:
                        return pack
            if time.time() >= deadline:
                break
        if time.time() >= deadline:
            break

    # 最终兜底：选择一个 T 并返回非唯一规则的描述，此类将被后续断言过滤掉
    T = compute_C(min_abs, min_abs + 1)
    info = pick_unique_filter_for_T(T)
    return {'T': int(T), 'info': info, 'desc': render_filter_desc(info)}


def get_pack_T(pack: Dict[str, Any]) -> int:
    return int(pack['T'])


def get_pack_info(pack: Dict[str, Any]) -> Dict[str, Any]:
    return dict(pack['info'])


def get_pack_desc(pack: Dict[str, Any]) -> str:
    return str(pack['desc'])