# operation_10_7.py
import random
import math
import time
from typing import Tuple, List, Dict

# ----------------------------
# 基础数论与运算工具
# ----------------------------
def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    r = int(n ** 0.5)
    for d in range(3, r + 1, 2):
        if n % d == 0:
            return False
    return True

def random_prime_in_range(a: int, b: int) -> int:
    lo, hi = (a, b) if a <= b else (b, a)
    pool = [x for x in range(lo, hi + 1) if is_prime(x)]
    if not pool:
        raise ValueError(f"No prime in range [{lo}, {hi}]")
    return random.choice(pool)

def random_distinct_prime_in_range(a: int, b: int, exclude: int) -> int:
    lo, hi = (a, b) if a <= b else (b, a)
    pool = [x for x in range(lo, hi + 1) if is_prime(x) and x != exclude]
    if not pool:
        raise ValueError(f"No distinct prime in range [{lo}, {hi}] excluding {exclude}")
    return random.choice(pool)

def rand_in_range(a: int, b: int) -> int:
    lo, hi = (a, b) if a <= b else (b, a)
    return random.randint(lo, hi)

def binom(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    return math.comb(n, k)

def reduce_fraction(num: int, den: int) -> Tuple[int, int]:
    if den == 0:
        raise ZeroDivisionError("Denominator cannot be zero")
    g = math.gcd(num, den)
    num //= g
    den //= g
    if den < 0:
        num = -num
        den = -den
    return (num, den)

# ----------------------------
# S 的计算
# ----------------------------
def compute_S_value(p: int, q: int, a: int, b: int, c: int, d: int, alpha: int, beta: int) -> int:
    """
    S = alpha * C(p + a, p + b) + beta * C(q + c, q + d)
    在构造中保证 1 ≤ b < a ≤ 4 与 1 ≤ d < c ≤ 4，因此组合数有效。
    """
    n1 = p + a
    k1 = p + b
    n2 = q + c
    k2 = q + d
    term1 = binom(n1, k1)
    term2 = binom(n2, k2)
    return alpha * term1 + beta * term2

def compute_S_fraction(p: int, q: int, a: int, b: int, c: int, d: int, alpha: int, beta: int) -> Tuple[int, int]:
    S = compute_S_value(p, q, a, b, c, d, alpha, beta)
    return reduce_fraction(S, 1)

def parity_of_S(p: int, q: int, a: int, b: int, c: int, d: int, alpha: int, beta: int) -> str:
    S = compute_S_value(p, q, a, b, c, d, alpha, beta)
    return 'even' if (S % 2 == 0) else 'odd'

def mod_of_S(p: int, q: int, a: int, b: int, c: int, d: int, alpha: int, beta: int, modulus: int) -> int:
    if modulus <= 0:
        raise ValueError("modulus must be positive")
    S = compute_S_value(p, q, a, b, c, d, alpha, beta)
    return S % modulus

# ----------------------------
# 枚举候选与计数
# ----------------------------
def _enumerate_candidates() -> List[Dict[str, int]]:
    cands = []
    for a in [3, 4]:
        for b in [1, 2]:
            if not (1 <= b < a):
                continue
            for c in [3, 4]:
                for d in [1, 2]:
                    if not (1 <= d < c):
                        continue
                    for alpha in [1, 2, 3]:
                        for beta in [1, 2, 3]:
                            cands.append({'a': a, 'b': b, 'c': c, 'd': d, 'alpha': alpha, 'beta': beta})
    return cands

def _solve_count(rules: List[Dict[str, object]], cands: List[Dict[str, int]]) -> int:
    cnt = 0
    for cand in cands:
        ok = True
        for rule in rules:
            if not rule['pred'](cand):
                ok = False
                break
        if ok:
            cnt += 1
    return cnt

def _as_text_parity(is_even: bool) -> str:
    return '偶数' if is_even else '奇数'

# ----------------------------
# 规则生成（去除显见线索，增强关系化与同余化）
# ----------------------------
def generate_rule_settings() -> Dict[str, object]:
    """
    随机生成 p, q, modulus 与未知量 a, b, c, d, alpha, beta，
    构造 7-9 条关系型规则文本，使该规则集合对未知量有唯一解，同时避免显见线索。
    返回：
    {
        'p','q','modulus','a','b','c','d','alpha','beta',
        'rules_str','rule_num'
    }
    """
    cands_all = _enumerate_candidates()
    start_time = time.time()
    tries = 0

    while True:
        tries += 1
        # 超时与重试保护
        if time.time() - start_time > 180:
            raise RuntimeError('Rule generation timeout exceeded 180 seconds')
        if tries > 1200:
            raise RuntimeError('Failed to find unique rule set within retries')

        # 目标解（隐藏）
        a = random.choice([3, 4])
        b = random.choice([x for x in [1, 2] if x < a])
        c = random.choice([3, 4])
        d = random.choice([x for x in [1, 2] if x < c])
        alpha = random.choice([1, 2, 3])
        beta = random.choice([1, 2, 3])
        sol = {'a': a, 'b': b, 'c': c, 'd': d, 'alpha': alpha, 'beta': beta}

        # 随机质数与模
        p = random_prime_in_range(3, 37)
        q = random_distinct_prime_in_range(3, 43, p)
        modulus = rand_in_range(5, 19)

        # 规则池（避免直接等值与显见线索）
        rules_pool: List[Dict[str, object]] = []

        # 基本奇偶与同余
        ab_even = ((a + b) % 2 == 0)
        rules_pool.append({
            'pred': (lambda cand, even=ab_even: ((cand['a'] + cand['b']) % 2 == (0 if even else 1))),
            'text': f"a 与 b 的和是{_as_text_parity(ab_even)}",
            'tags': {'par_ab'}
        })

        cd_even = ((c + d) % 2 == 0)
        rules_pool.append({
            'pred': (lambda cand, even=cd_even: ((cand['c'] + cand['d']) % 2 == (0 if even else 1))),
            'text': f"c 与 d 的和是{_as_text_parity(cd_even)}",
            'tags': {'par_cd'}
        })

        par_2a_b = (2 * a + b) % 2
        par_c_2d = (c + 2 * d) % 2
        same_parity_pair = (par_2a_b == par_c_2d)
        rules_pool.append({
            'pred': (lambda cand, same=same_parity_pair:
                     (((2 * cand['a'] + cand['b']) % 2) == ((cand['c'] + 2 * cand['d']) % 2)) if same
                     else (((2 * cand['a'] + cand['b']) % 2) != ((cand['c'] + 2 * cand['d']) % 2))),
            'text': f"2a 加 b 与 c 加 2d 的奇偶性{'相同' if same_parity_pair else '不同'}",
            'tags': {'rel_par'}
        })

        mod3_val1 = (a * c + b * d) % 3
        rules_pool.append({
            'pred': (lambda cand, r=mod3_val1: ((cand['a'] * cand['c'] + cand['b'] * cand['d']) % 3 == r)),
            'text': f"a 乘以 c 与 b 乘以 d 之和对 3 的余数等于 {mod3_val1}",
            'tags': {'mod3_mix'}
        })

        mod3_val2 = (a + b + c + d) % 3
        rules_pool.append({
            'pred': (lambda cand, r=mod3_val2: ((cand['a'] + cand['b'] + cand['c'] + cand['d']) % 3 == r)),
            'text': f"a 与 b 与 c 与 d 的和对 3 的余数等于 {mod3_val2}",
            'tags': {'mod3_sum'}
        })

        # a 与 c 的大小关系（避免直接等于）
        if a > c:
            rules_pool.append({
                'pred': lambda cand: cand['a'] > cand['c'],
                'text': 'a 大于 c',
                'tags': {'ac_order'}
            })
        elif a < c:
            rules_pool.append({
                'pred': lambda cand: cand['a'] < cand['c'],
                'text': 'a 小于 c',
                'tags': {'ac_order'}
            })
        else:
            # 若目标解 a==c，则用间接约束替代等式（避免显见）
            # 用：(a + c) 的奇偶性 与 (b + d) 的奇偶性是否相同，确保仍提供有效信息但不直给等式
            same = ((a + c) % 2) == ((b + d) % 2)
            rules_pool.append({
                'pred': (lambda cand, same=same:
                         (((cand['a'] + cand['c']) % 2) == ((cand['b'] + cand['d']) % 2)) if same
                         else (((cand['a'] + cand['c']) % 2) != ((cand['b'] + cand['d']) % 2))),
                'text': f"a 加 c 与 b 加 d 的奇偶性{'相同' if same else '不同'}",
                'tags': {'ac_indirect'}
            })

        # alpha 与 beta 的关系（不直接给相等）
        if alpha != beta:
            delta = beta - alpha
            if abs(delta) == 1:
                if delta == 1:
                    rules_pool.append({
                        'pred': lambda cand: cand['beta'] == cand['alpha'] + 1,
                        'text': 'beta 等于 alpha 加 1',
                        'tags': {'ab_delta1'}
                    })
                else:
                    rules_pool.append({
                        'pred': lambda cand: cand['alpha'] == cand['beta'] + 1,
                        'text': 'alpha 等于 beta 加 1',
                        'tags': {'ab_delta1'}
                    })
            else:
                s_ab_even = ((alpha + beta) % 2 == 0)
                rules_pool.append({
                    'pred': (lambda cand, even=s_ab_even:
                             ((cand['alpha'] + cand['beta']) % 2 == (0 if even else 1))),
                    'text': f"alpha 与 beta 的和是{_as_text_parity(((alpha + beta) % 2) == 0)}",
                    'tags': {'ab_par'}
                })
            # 保留不等信息
            rules_pool.append({
                'pred': lambda cand: cand['alpha'] != cand['beta'],
                'text': 'alpha 不等于 beta',
                'tags': {'ab_neq'}
            })
        else:
            # 目标解若相等，给和的奇偶与与某个组合信息，不直接给相等
            s_ab_even = ((alpha + beta) % 2 == 0)
            rules_pool.append({
                'pred': (lambda cand, even=s_ab_even:
                         ((cand['alpha'] + cand['beta']) % 2 == (0 if even else 1))),
                'text': f"alpha 与 beta 的和是{_as_text_parity(s_ab_even)}",
                'tags': {'ab_par'}
            })

        # b + d 的质数性
        bd_sum = b + d
        if is_prime(bd_sum):
            rules_pool.append({
                'pred': lambda cand: is_prime(cand['b'] + cand['d']),
                'text': 'b 与 d 的和是质数',
                'tags': {'bd_prime'}
            })
        else:
            rules_pool.append({
                'pred': lambda cand: not is_prime(cand['b'] + cand['d']),
                'text': 'b 与 d 的和不是质数',
                'tags': {'bd_prime'}
            })

        # beta + d 的奇偶
        beta_d_even = ((beta + d) % 2 == 0)
        rules_pool.append({
            'pred': (lambda cand, even=beta_d_even:
                     ((cand['beta'] + cand['d']) % 2 == (0 if even else 1))),
            'text': f"beta 与 d 的和是{_as_text_parity(beta_d_even)}",
            'tags': {'bd_par'}
        })

        # alpha*beta 的奇偶 与 modulus 的奇偶关系
        same_parity = ((alpha * beta) % 2) == (modulus % 2)
        rules_pool.append({
            'pred': (lambda cand, m=modulus, same=same_parity:
                     (((cand['alpha'] * cand['beta']) % 2) == (m % 2)) if same
                     else (((cand['alpha'] * cand['beta']) % 2) != (m % 2))),
            'text': f"alpha 乘以 beta 的奇偶性与模数 {modulus} 的奇偶性{'相同' if same_parity else '不同'}",
            'tags': {'ab_m_par'}
        })

        # 与 p, q 的当且仅当
        if (q > p) and (alpha > beta):
            rules_pool.append({
                'pred': lambda cand: (cand['alpha'] > cand['beta']) == (q > p),
                'text': 'alpha 大于 beta 当且仅当 q 大于 p',
                'tags': {'ab_pq_iff'}
            })
        elif (q > p) and (alpha < beta):
            rules_pool.append({
                'pred': lambda cand: (cand['alpha'] < cand['beta']) == (q > p),
                'text': 'alpha 小于 beta 当且仅当 q 大于 p',
                'tags': {'ab_pq_iff'}
            })
        elif (p > q) and (alpha > beta):
            rules_pool.append({
                'pred': lambda cand: (cand['alpha'] > cand['beta']) == (p > q),
                'text': 'alpha 大于 beta 当且仅当 p 大于 q',
                'tags': {'ab_pq_iff'}
            })
        elif (p > q) and (alpha < beta):
            rules_pool.append({
                'pred': lambda cand: (cand['alpha'] < cand['beta']) == (p > q),
                'text': 'alpha 小于 beta 当且仅当 p 大于 q',
                'tags': {'ab_pq_iff'}
            })

        # b 与 q 的余数关联的当且仅当约束（不直接给 b 的值）
        iff_b_q = ((b == 2) == (q % 4 == 1))
        if iff_b_q:
            rules_pool.append({
                'pred': lambda cand: (cand['b'] == 2) == (q % 4 == 1),
                'text': f"b 等于 2 当且仅当 q 对 4 的余数等于 {1}",
                'tags': {'b_q_iff'}
            })
        else:
            # 备用：b 的奇偶性与 (q % 4 == 1) 的真假是否相同
            same = ((b % 2) == (1 if (q % 4 == 1) else 0))
            rules_pool.append({
                'pred': (lambda cand, same=same:
                         ((cand['b'] % 2) == (1 if (q % 4 == 1) else 0)) if same
                         else ((cand['b'] % 2) != (1 if (q % 4 == 1) else 0))),
                'text': f"b 的奇偶性与命题 q 对 4 的余数等于 1 的真假{'相同' if same else '不同'}",
                'tags': {'b_q_par'}
            })

        # XOR 断言：恰好一条为真（选用不显见的成分）
        pred1_true = (b == 1)
        pred2_true = (alpha == 3)
        if (pred1_true ^ pred2_true):
            rules_pool.append({
                'pred': lambda cand: ((cand['b'] == 1) ^ (cand['alpha'] == 3)),
                'text': '下面两条断言中恰好一条为真：b 等于 1 与 alpha 等于 3',
                'tags': {'xor1'}
            })
        else:
            p3 = (p % 3 == 2)
            if ((a == 4) ^ p3):
                rules_pool.append({
                    'pred': (lambda cand, p3=p3: ((cand['a'] == 4) ^ p3)),
                    'text': f"下面两条断言中恰好一条为真：a 等于 4 与 p 对 3 的余数等于 {2}",
                    'tags': {'xor2'}
                })
            else:
                # 备用 XOR
                rules_pool.append({
                    'pred': lambda cand: ((cand['d'] == 1) ^ (cand['beta'] == 2)),
                    'text': '下面两条断言中恰好一条为真：d 等于 1 与 beta 等于 2',
                    'tags': {'xor3'}
                })

        # 反冗余选择：避免显见线索组合（标签互斥）
        def non_trivial_ok(cur_rules: List[Dict[str, object]], new_rule: Dict[str, object]) -> bool:
            cur_tags = set()
            for r in cur_rules:
                cur_tags |= r.get('tags', set())
            new_tags = new_rule.get('tags', set())

            # 避免同时出现多条过于集中的同类型信息
            # 例如过多的奇偶同类标签或同时存在多个关于同一对象的 IFF
            if 'ac_order' in cur_tags and 'ac_order' in new_tags:
                return False
            if 'ab_delta1' in cur_tags and 'ab_delta1' in new_tags:
                return False
            if 'ab_pq_iff' in cur_tags and 'ab_pq_iff' in new_tags:
                return False
            # 避免 par_ab 与 par_cd 与 rel_par 三者全齐时再加入更多同类
            par_count = sum(tag in cur_tags for tag in ['par_ab', 'par_cd', 'rel_par'])
            if par_count >= 3 and any(t in new_tags for t in ['par_ab', 'par_cd', 'rel_par']):
                return False
            return True

        # 贪心选取 7-9 条，要求唯一解，且通过反冗余筛选
        random.shuffle(rules_pool)
        selected: List[Dict[str, object]] = []
        for rule in rules_pool:
            if not non_trivial_ok(selected, rule):
                continue
            selected.append(rule)
            if len(selected) < 7:
                continue
            count = _solve_count(selected, cands_all)
            if count == 1:
                # 可以提前结束，但不超过9条
                break
            if len(selected) >= 9 and count != 1:
                selected = []
                break

        if selected and _solve_count(selected, cands_all) == 1 and len(selected) >= 7:
            lines = []
            for i, rule in enumerate(selected, 1):
                lines.append(f"{i}. {rule['text']}")
            rules_str = "\n".join(lines)
            return {
                'p': p, 'q': q, 'modulus': modulus,
                'a': a, 'b': b, 'c': c, 'd': d, 'alpha': alpha, 'beta': beta,
                'rules_str': rules_str,
                'rule_num': len(selected)
            }