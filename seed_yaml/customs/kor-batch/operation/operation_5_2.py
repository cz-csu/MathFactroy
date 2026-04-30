# operation_5_6.py
# 并联等效最小和四元组求解（直接计算模式，扩展规则集，带可行性与唯一性预检的规则生成）
from math import gcd
from typing import List, Tuple, Dict, Any
import random

def _reduced_key(x: int, y: int) -> Tuple[int, int]:
    """将 xy/(x+y) 约分到最简分数，返回 (num, den)。"""
    num = x * y
    den = x + y
    g = gcd(num, den)
    return (num // g, den // g)

def _generate_pairs(max_load: int) -> Dict[Tuple[int, int], List[Tuple[int, int]]]:
    """生成所有 1<=x<=y<=max_load 的有序对，并按并联等效值的既约分数聚类。"""
    bucket: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
    for x in range(1, max_load + 1):
        for y in range(x, max_load + 1):
            key = _reduced_key(x, y)
            bucket.setdefault(key, []).append((x, y))
    for k in bucket:
        bucket[k].sort()
    return bucket

def _rule_ok(a: int, b: int, c: int, d: int, rule: Dict[str, Any]) -> bool:
    """单条规则校验。未知类型一律判 False。"""
    rtype = rule.get('type', None)
    if rtype == 'sum_diff':
        delta = int(rule.get('delta', 0))
        return (a + b) - (c + d) == delta
    elif rtype == 'gcd_pair':
        g1 = int(rule.get('g1', 1))
        g2 = int(rule.get('g2', 1))
        return gcd(a, b) == g1 and gcd(c, d) == g2
    elif rtype == 'prod_diff':
        pdelta = int(rule.get('pdelta', 0))
        return a * b - c * d == pdelta
    elif rtype == 'sum_parity':
        same = bool(rule.get('same', True))
        lhs = (a + b) & 1
        rhs = (c + d) & 1
        return (lhs == rhs) if same else (lhs != rhs)
    elif rtype == 'coprime':
        which = rule.get('pair', 'ab')
        if which == 'ab':
            return gcd(a, b) == 1
        elif which == 'cd':
            return gcd(c, d) == 1
        else:
            return False
    elif rtype == 'multiple':
        a_mod = int(rule.get('a_mod', 2))
        c_mod = int(rule.get('c_mod', 2))
        return (a % a_mod == 0) and (c % c_mod == 0)
    elif rtype == 'cross_coprime':
        which = rule.get('pair', 'ac')
        if which == 'ac':
            return gcd(a, c) == 1
        elif which == 'bd':
            return gcd(b, d) == 1
        else:
            return False
    elif rtype == 'sum_ratio':
        p = int(rule.get('p', 1))
        q = int(rule.get('q', 1))
        if p <= 0 or q <= 0:
            return False
        return (a + b) * q == (c + d) * p
    elif rtype == 'key_mod':
        target = rule.get('target', 'den')
        div = int(rule.get('div', 2))
        if div <= 1:
            return False
        # 由于在同一桶中比较，a∞b 与 c∞d 的最简分数相同。此处用 (a,b) 计算即可。
        num, den = _reduced_key(a, b)
        if target == 'den':
            return den % div == 0
        elif target == 'num':
            return num % div == 0
        else:
            return False
    else:
        return False

def _rules_ok(a: int, b: int, c: int, d: int, rules: List[Dict[str, Any]]) -> bool:
    """检查所有规则均满足。空列表视为 True。"""
    if not rules:
        return True
    for r in rules:
        if not _rule_ok(a, b, c, d, r):
            return False
    return True

def find_min_parallel_quadruple_gen(max_load: int,
                                    rules: List[Dict[str, Any]]) -> List[int]:
    """
    在给定参数下搜索满足约束的最小和四元组 (a, b, c, d)。
    返回 [a, b, c, d]。若不存在可行解，抛出 ValueError。
    """
    if max_load < 2:
        raise ValueError('max_load must be at least 2')

    buckets = _generate_pairs(max_load)

    best_sum = None
    best_quad: Tuple[int, int, int, int] = None
    for key, pairs in buckets.items():
        # 只有共享相同并联等效值的对之间才可能形成可行四元组
        if len(pairs) < 2:
            continue
        n = len(pairs)
        for i in range(n):
            for j in range(i + 1, n):
                # 由于 pairs 有序且 j>i，可保证两对整体按字典序排序
                p1 = pairs[i]
                p2 = pairs[j]
                a, b = p1
                c, d = p2
                if not _rules_ok(a, b, c, d, rules):
                    continue
                total = a + b + c + d
                if best_sum is None or total < best_sum:
                    best_sum = total
                    best_quad = (a, b, c, d)
    if best_quad is None:
        raise ValueError('No feasible quadruple found for given constraints.')
    return [best_quad[0], best_quad[1], best_quad[2], best_quad[3]]

def is_unique_min_parallel_quadruple_gen(max_load: int,
                                         rules: List[Dict[str, Any]]) -> bool:
    """
    验证在给定参数下最小和四元组是否唯一（按规范化条件）。
    返回 True 表示唯一且存在；False 表示不存在或存在并列最小。
    """
    try:
        buckets = _generate_pairs(max_load)
    except Exception:
        return False
    best_sum = None
    tie_count = 0
    for key, pairs in buckets.items():
        if len(pairs) < 2:
            continue
        n = len(pairs)
        for i in range(n):
            for j in range(i + 1, n):
                p1 = pairs[i]
                p2 = pairs[j]
                a, b = p1
                c, d = p2
                if not _rules_ok(a, b, c, d, rules):
                    continue
                s = a + b + c + d
                if best_sum is None or s < best_sum:
                    tie_count = 1
                    best_sum = s
                elif s == best_sum:
                    tie_count += 1
    return best_sum is not None and tie_count == 1

# 兼容保留：旧函数（若有其他模板引用）
def _extra_ok(a: int, b: int, c: int, d: int,
              extra_rule_type: int,
              delta_val: int,
              prod_delta: int,
              g1: int,
              g2: int) -> bool:
    if extra_rule_type == 0:
        return (a + b) - (c + d) == delta_val
    elif extra_rule_type == 1:
        return gcd(a, b) == g1 and gcd(c, d) == g2
    elif extra_rule_type == 2:
        return (a * b) - (c * d) == prod_delta
    else:
        return False

def find_min_parallel_quadruple_ext(max_load: int,
                                    extra_rule_type: int,
                                    delta_val: int,
                                    prod_delta: int,
                                    g1: int,
                                    g2: int) -> List[int]:
    buckets = _generate_pairs(max_load)
    best_sum = None
    best_quad = None
    for key, pairs in buckets.items():
        if len(pairs) < 2:
            continue
        n = len(pairs)
        for i in range(n):
            for j in range(i + 1, n):
                p1 = pairs[i]
                p2 = pairs[j]
                a, b = p1
                c, d = p2
                if not _extra_ok(a, b, c, d, extra_rule_type, delta_val, prod_delta, g1, g2):
                    continue
                s = a + b + c + d
                if best_sum is None or s < best_sum:
                    best_sum = s
                    best_quad = (a, b, c, d)
    if best_quad is None:
        raise ValueError('No feasible quadruple found for given constraints.')
    return [best_quad[0], best_quad[1], best_quad[2], best_quad[3]]

def is_unique_min_parallel_quadruple_ext(max_load: int,
                                         extra_rule_type: int,
                                         delta_val: int,
                                         prod_delta: int,
                                         g1: int,
                                         g2: int) -> bool:
    try:
        buckets = _generate_pairs(max_load)
    except Exception:
        return False
    best_sum = None
    tie_count = 0
    for key, pairs in buckets.items():
        if len(pairs) < 2:
            continue
        n = len(pairs)
        for i in range(n):
            for j in range(i + 1, n):
                p1 = pairs[i]
                p2 = pairs[j]
                a, b = p1
                c, d = p2
                if not _extra_ok(a, b, c, d, extra_rule_type, delta_val, prod_delta, g1, g2):
                    continue
                s = a + b + c + d
                if best_sum is None or s < best_sum:
                    tie_count = 1
                    best_sum = s
                elif s == best_sum:
                    tie_count += 1
    return best_sum is not None and tie_count == 1

# ---------- 新增：规则文本格式化与可行唯一规则生成 ----------

def _rule_to_text(rule: Dict[str, Any]) -> str:
    """与题面文本严格一致的中文描述"""
    t = rule.get('type')
    if t == 'sum_diff':
        return f"a 加 b 减去 c 加 d 等于 {int(rule.get('delta', 0))}"
    if t == 'gcd_pair':
        return f"两对的最大公约数分别为 {int(rule.get('g1', 1))} 与 {int(rule.get('g2', 1))}"
    if t == 'prod_diff':
        return f"a 乘以 b 减去 c 乘以 d 等于 {int(rule.get('pdelta', 0))}"
    if t == 'sum_parity':
        same = bool(rule.get('same', True))
        return "两对的元素和奇偶性相同" if same else "两对的元素和奇偶性不同"
    if t == 'coprime':
        pair = rule.get('pair', 'ab')
        if pair == 'ab':
            return "a 和 b 互质"
        else:
            return "c 和 d 互质"
    if t == 'multiple':
        return f"a 是 {int(rule.get('a_mod', 2))} 的倍数 且 c 是 {int(rule.get('c_mod', 2))} 的倍数"
    if t == 'cross_coprime':
        pair = rule.get('pair', 'ac')
        if pair == 'ac':
            return "a 和 c 互质"
        else:
            return "b 和 d 互质"
    if t == 'sum_ratio':
        return f"a 加 b 与 c 加 d 之比为 {int(rule.get('p', 1))} 比 {int(rule.get('q', 1))}"
    if t == 'key_mod':
        target = rule.get('target', 'den')
        div = int(rule.get('div', 2))
        if target == 'den':
            return f"公共等效值约为最简分数后 分母是 {div} 的倍数"
        else:
            return f"公共等效值约为最简分数后 分子是 {div} 的倍数"
    return ""

def _check_exists_and_unique(max_load: int, rules: List[Dict[str, Any]]) -> Tuple[bool, bool]:
    """一次扫描同时判断是否存在解与最小和是否唯一。"""
    try:
        buckets = _generate_pairs(max_load)
    except Exception:
        return (False, False)
    best_sum = None
    tie = 0
    for key, pairs in buckets.items():
        if len(pairs) < 2:
            continue
        n = len(pairs)
        for i in range(n - 1):
            a, b = pairs[i]
            for j in range(i + 1, n):
                c, d = pairs[j]
                if not _rules_ok(a, b, c, d, rules):
                    continue
                total = a + b + c + d
                if best_sum is None or total < best_sum:
                    best_sum = total
                    tie = 1
                elif total == best_sum:
                    tie += 1
    if best_sum is None:
        return (False, False)
    return (True, tie == 1)

def _random_rule(max_load: int) -> Dict[str, Any]:
    """按加权随机生成一条规则，参数范围偏保守以提升可行率。"""
    candidates = [
        ('sum_parity', 5),
        ('coprime', 4),
        ('multiple', 4),
        ('key_mod', 4),
        ('gcd_pair', 3),
        ('cross_coprime', 3),
        ('sum_diff', 2),
        ('sum_ratio', 2),
        ('prod_diff', 1),
    ]
    types = [t for t, _ in candidates]
    weights = [w for _, w in candidates]
    t = random.choices(types, weights=weights, k=1)[0]

    if t == 'sum_parity':
        return {'type': 'sum_parity', 'same': bool(random.getrandbits(1))}
    if t == 'coprime':
        return {'type': 'coprime', 'pair': random.choice(['ab', 'cd'])}
    if t == 'multiple':
        return {'type': 'multiple', 'a_mod': random.randint(2, 4), 'c_mod': random.randint(2, 4)}
    if t == 'key_mod':
        return {'type': 'key_mod', 'target': random.choice(['den', 'num']), 'div': random.randint(2, 5)}
    if t == 'gcd_pair':
        return {'type': 'gcd_pair', 'g1': random.randint(1, 3), 'g2': random.randint(1, 3)}
    if t == 'cross_coprime':
        return {'type': 'cross_coprime', 'pair': random.choice(['ac', 'bd'])}
    if t == 'sum_diff':
        return {'type': 'sum_diff', 'delta': random.randint(-4, 4)}
    if t == 'sum_ratio':
        p = random.randint(1, 3)
        q = random.randint(1, 3)
        return {'type': 'sum_ratio', 'p': p, 'q': q}
    if t == 'prod_diff':
        return {'type': 'prod_diff', 'pdelta': random.randint(-6, 6)}
    return {'type': 'sum_parity', 'same': True}

def gen_feasible_rule_pack(max_load: int, rule_count: int) -> Dict[str, Any]:
    """
    生成“存在解且最小和唯一”的规则集合与对应文本，且规则文本两两不同。
    返回形如 {'rules': [...], 'text': '...'} 的字典。
    """
    if rule_count < 2:
        rule_count = 2
    if rule_count > 3:
        rule_count = 3
    tries = 800  # 尝试上限，平衡可行率与性能
    for _ in range(tries):
        # 文本去重采样
        used_texts = set()
        rules: List[Dict[str, Any]] = []
        guard = 0
        while len(rules) < rule_count and guard < 60:
            guard += 1
            r = _random_rule(max_load)
            txt = _rule_to_text(r)
            if not txt or txt in used_texts:
                continue
            used_texts.add(txt)
            rules.append(r)
        if len(rules) != rule_count:
            continue
        exists, unique = _check_exists_and_unique(max_load, rules)
        if not (exists and unique):
            continue
        text = '；'.join([_rule_to_text(r) for r in rules])
        if not text:
            text = '无附加约束'
        return {'rules': rules, 'text': text}
    raise ValueError('Failed to sample feasible and unique rules within retry limit.')

__all__ = [
    'find_min_parallel_quadruple_gen',
    'is_unique_min_parallel_quadruple_gen',
    'find_min_parallel_quadruple_ext',
    'is_unique_min_parallel_quadruple_ext',
    'gen_feasible_rule_pack'
]