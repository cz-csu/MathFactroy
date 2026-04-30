# operation_1_5.py
import random
from typing import List, Tuple, Dict, Any

def gen_with_parity(lo: int, hi: int, parity_bit: int) -> int:
    """
    Generate a random integer in [lo, hi] with given parity.
    parity_bit: 0 for even, 1 for odd.
    Falls back to nearest feasible value if interval lacks such parity.
    """
    if parity_bit not in (0, 1):
        parity_bit = 0
    start = lo if (lo % 2 == parity_bit) else lo + 1
    end = hi if (hi % 2 == parity_bit) else hi - 1
    if start > end:
        cand = lo if (lo % 2 == parity_bit) else (lo + 1 if lo + 1 <= hi else lo - 1)
        if cand < lo or cand > hi:
            cand = min(max(cand, lo), hi)
        return cand
    count = ((end - start) // 2) + 1
    k = random.randint(0, count - 1)
    return start + 2 * k

def star_op(a: int, b: int, op_type: int, bias: int, k: int) -> int:
    """
    Generalized non-associative binary operation:
      0: a - b + bias
      1: a + b - bias
      2: a - k*b + bias
      3: k*a - b + bias
    """
    if op_type == 0:
        return a - b + bias
    elif op_type == 1:
        return a + b - bias
    elif op_type == 2:
        return a - k * b + bias
    elif op_type == 3:
        return k * a - b + bias
    return a - b + bias

def eval_expr(c1: int, c2: int, c3: int, c4: int, x: int, y: int,
              op_type: int, bias: int, kcoef: int, expr_type: int) -> int:
    """
    Evaluate expression according to expr_type:
      0: ((c1※c2)※(c3※X))※(Y※c4)
      1: (((c1※c2)※c3)※X)※(Y※c4)
      2: ((c1※(c2※c3))※X)※(Y※c4)
      3: ((c1※(c2※X))※(c3※Y))※c4
    where ※ is star_op determined by op_type, bias, kcoef.
    """
    def op(a, b): return star_op(a, b, op_type, bias, kcoef)
    if expr_type == 0:
        t1 = op(c1, c2)
        t2 = op(c3, x)
        t3 = op(t1, t2)
        t4 = op(y, c4)
        return op(t3, t4)
    elif expr_type == 1:
        t1 = op(c1, c2)
        t2 = op(t1, c3)
        t3 = op(t2, x)
        t4 = op(y, c4)
        return op(t3, t4)
    elif expr_type == 2:
        t1 = op(c2, c3)
        t2 = op(c1, t1)
        t3 = op(t2, x)
        t4 = op(y, c4)
        return op(t3, t4)
    elif expr_type == 3:
        t1 = op(c2, x)
        t2 = op(c1, t1)
        t3 = op(c3, y)
        t4 = op(t2, t3)
        return op(t4, c4)
    t1 = op(c1, c2)
    t2 = op(c3, x)
    t3 = op(t1, t2)
    t4 = op(y, c4)
    return op(t3, t4)

def op_description(op_type: int, bias: int, kcoef: int) -> str:
    """
    Render the textual description of the operation ※ for the puzzle statement.
    """
    if op_type == 0:
        return f"令 a※b 等于 a - b + {bias}"
    elif op_type == 1:
        return f"令 a※b 等于 a + b - {bias}"
    elif op_type == 2:
        return f"令 a※b 等于 a - {kcoef}×b + {bias}"
    elif op_type == 3:
        return f"令 a※b 等于 {kcoef}×a - b + {bias}"
    return f"令 a※b 等于 a - b + {bias}"

def expr_description(c1: int, c2: int, c3: int, c4: int, expr_type: int) -> str:
    """
    Render the exact parenthesized expression with numbers inserted.
    """
    if expr_type == 0:
        return f"(({c1}※{c2})※({c3}※X))※(Y※{c4})"
    elif expr_type == 1:
        return f"((({c1}※{c2})※{c3})※X)※(Y※{c4})"
    elif expr_type == 2:
        return f"(({c1}※({c2}※{c3}))※X)※(Y※{c4})"
    elif expr_type == 3:
        return f"(({c1}※({c2}※X))※({c3}※Y))※{c4}"
    return f"(({c1}※{c2})※({c3}※X))※(Y※{c4})"

def parity_text(use_flag: bool, even_flag: bool) -> str:
    """
    Human-readable parity text under toggle:
      - use_flag True: '偶数' if even_flag else '奇数'
      - use_flag False: '任意整数'
    """
    if not use_flag:
        return "任意整数"
    return "偶数" if bool(even_flag) else "奇数"

def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return abs(a)

def _lcm(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return abs(a // _gcd(a, b) * b)

def _digitsum(n: int) -> int:
    n = abs(n)
    s = 0
    while n:
        s += n % 10
        n //= 10
    return s

def _popcount(n: int) -> int:
    n = abs(n)
    c = 0
    while n:
        c += (n & 1)
        n >>= 1
    return c

def pick_alt_expr(primary: int) -> int:
    """
    Pick a different expr_type from {0,1,2,3} than primary.
    """
    cand = [0, 1, 2, 3]
    if primary in cand:
        cand.remove(primary)
    return random.choice(cand) if cand else (primary + 1) % 4

def gen_rules(rule_num: int,
              chosen_x: int, chosen_y: int,
              x_lower: int, x_upper: int,
              y_lower: int, y_upper: int,
              x_parity_on: bool, y_parity_on: bool) -> List[Dict[str, Any]]:
    """
    Generate a list of constraint rules satisfied by (chosen_x, chosen_y).
    Rules are picked from a pool to diversify content and difficulty.
    Each rule is a dict with fields:
      - 'type': str
      - 'params': dict
      - 'text': str (Chinese sentence for rendering)
    Design choices:
      - Remove 'diff_abs' (X与Y的绝对差) 强约束，避免与线性约束合力直接唯一化
      - 对'和'相关约束 sum_mod 与 floor_div_sum 做分组互斥，只取其一
    """
    rules: List[Dict[str, Any]] = []
    pool: List[Dict[str, Any]] = []

    # Divisibility for X
    divs_x = [d for d in range(2, 10) if chosen_x % d == 0]
    if divs_x:
        d = random.choice(divs_x)
        pool.append({
            'type': 'div_x',
            'params': {'d': d},
            'text': f"X可被{d}整除"
        })

    # Divisibility for Y
    divs_y = [d for d in range(2, 10) if chosen_y % d == 0]
    if divs_y:
        d = random.choice(divs_y)
        pool.append({
            'type': 'div_y',
            'params': {'d': d},
            'text': f"Y可被{d}整除"
        })

    # Modulo for X
    m1 = random.randint(3, 8)
    r1 = chosen_x % m1
    pool.append({
        'type': 'mod_x',
        'params': {'m': m1, 'r': r1},
        'text': f"X除以{m1}的余数为{r1}"
    })

    # Modulo for Y
    m2 = random.randint(3, 8)
    r2 = chosen_y % m2
    pool.append({
        'type': 'mod_y',
        'params': {'m': m2, 'r': r2},
        'text': f"Y除以{m2}的余数为{r2}"
    })

    # Sum modulo
    m3 = random.randint(3, 8)
    r3 = (chosen_x + chosen_y) % m3
    pool.append({
        'type': 'sum_mod',
        'params': {'m': m3, 'r': r3},
        'text': f"X与Y之和除以{m3}的余数为{r3}"
    })

    # Relative comparison
    if chosen_x > chosen_y:
        pool.append({
            'type': 'cmp',
            'params': {'rel': 'gt'},
            'text': "X大于Y"
        })
    elif chosen_x < chosen_y:
        pool.append({
            'type': 'cmp',
            'params': {'rel': 'lt'},
            'text': "X小于Y"
        })

    # Congruent modulo (X≡Y mod m) if difference has a small factor
    dxy = chosen_x - chosen_y
    if dxy != 0:
        facs = [m for m in range(3, 9) if dxy % m == 0]
        if facs:
            m = random.choice(facs)
            pool.append({
                'type': 'congruent',
                'params': {'m': m},
                'text': f"X与Y同余模{m}"
            })

    # Coprime
    if _gcd(chosen_x, chosen_y) == 1:
        pool.append({
            'type': 'coprime',
            'params': {},
            'text': "X与Y互质"
        })

    # Weighted digit sum equality
    s_ds = 2 * _digitsum(chosen_x) + 3 * _digitsum(chosen_y)
    pool.append({
        'type': 'digitsum_lin',
        'params': {'coefx': 2, 'coefy': 3, 's': s_ds},
        'text': f"2倍的X的各位数字之和加上3倍的Y的各位数字之和等于{s_ds}"
    })

    # Popcount sum
    p_pc = _popcount(chosen_x) + _popcount(chosen_y)
    pool.append({
        'type': 'popcount_sum',
        'params': {'p': p_pc},
        'text': f"把X与Y写成二进制后其中1的个数之和为{p_pc}"
    })

    # Floor division of sum
    m_fd = random.randint(3, 7)
    q_fd = (chosen_x + chosen_y) // m_fd
    pool.append({
        'type': 'floor_div_sum',
        'params': {'m': m_fd, 'q': q_fd},
        'text': f"X与Y之和除以{m_fd}得到的整数商等于{q_fd}"
    })

    # Product modulo
    m_pm = random.randint(4, 9)
    r_pm = (chosen_x * chosen_y) % m_pm
    pool.append({
        'type': 'prod_mod',
        'params': {'m': m_pm, 'r': r_pm},
        'text': f"X与Y的乘积除以{m_pm}的余数为{r_pm}"
    })

    # Weighted linear congruence
    a_w = random.randint(2, 5)
    b_w = random.randint(2, 5)
    m_w = random.randint(5, 9)
    r_w = (a_w * chosen_x + b_w * chosen_y) % m_w
    pool.append({
        'type': 'weighted_mod',
        'params': {'a': a_w, 'b': b_w, 'm': m_w, 'r': r_w},
        'text': f"{a_w}×X加{b_w}×Y对{m_w}取模的结果为{r_w}"
    })

    # Select up to rule_num unique rules with group-wise mutual exclusion
    random.shuffle(pool)
    taken_types = set()
    taken_groups = set()
    group_map = {
        'sum_mod': 'sum_group',
        'floor_div_sum': 'sum_group'
    }
    for rule in pool:
        if len(rules) >= max(1, rule_num):
            break
        rtype = rule['type']
        if rtype in taken_types:
            continue
        g = group_map.get(rtype, None)
        if g is not None and g in taken_groups:
            continue
        taken_types.add(rtype)
        if g is not None:
            taken_groups.add(g)
        rules.append(rule)

    return rules

def rules_description(rules: List[Dict[str, Any]]) -> str:
    """
    Render a readable concatenation of rules.
    """
    if not rules:
        return "无附加约束"
    return "；".join([r['text'] for r in rules])

def _satisfy_rule(x: int, y: int, rule: Dict[str, Any]) -> bool:
    t = rule['type']
    p = rule['params']
    if t == 'div_x':
        return x % p['d'] == 0
    if t == 'div_y':
        return y % p['d'] == 0
    if t == 'mod_x':
        return x % p['m'] == p['r']
    if t == 'mod_y':
        return y % p['m'] == p['r']
    if t == 'sum_mod':
        return (x + y) % p['m'] == p['r']
    if t == 'cmp':
        rel = p['rel']
        if rel == 'gt':
            return x > y
        if rel == 'lt':
            return x < y
        return True
    if t == 'congruent':
        return (x - y) % p['m'] == 0
    if t == 'coprime':
        return _gcd(x, y) == 1
    if t == 'digitsum_lin':
        return 2 * _digitsum(x) + 3 * _digitsum(y) == p['s']
    if t == 'popcount_sum':
        return (_popcount(x) + _popcount(y)) == p['p']
    if t == 'floor_div_sum':
        return (x + y) // p['m'] == p['q']
    if t == 'prod_mod':
        return (x * y) % p['m'] == p['r']
    if t == 'weighted_mod':
        return (p['a'] * x + p['b'] * y) % p['m'] == p['r']
    return True

def solve_pairs_v3(c1: int, c2: int, c3: int, c4: int, target: int,
                   x_lower: int, x_upper: int, y_lower: int, y_upper: int,
                   x_parity_on: bool, y_parity_on: bool,
                   x_even: bool, y_even: bool,
                   ax: int, by: int, lin_sum: int,
                   op_type: int, bias: int, kcoef: int, expr_type: int,
                   rules: List[Dict[str, Any]]) -> str:
    """
    Legacy solver kept for backward compatibility.
    """
    pairs: List[Tuple[int, int]] = []
    for x in range(x_lower, x_upper + 1):
        if x_parity_on and ((x % 2 == 0) != bool(x_even)):
            continue
        for y in range(y_lower, y_upper + 1):
            if y_parity_on and ((y % 2 == 0) != bool(y_even)):
                continue
            if ax * x + by * y != lin_sum:
                continue
            ok = True
            for r in rules:
                if not _satisfy_rule(x, y, r):
                    ok = False
                    break
            if not ok:
                continue
            val = eval_expr(c1, c2, c3, c4, x, y, op_type, bias, kcoef, expr_type)
            if val == target:
                pairs.append((x, y))

    if not pairs:
        return '[]'
    if len(pairs) == 1:
        x0, y0 = pairs[0]
        return f"[[{x0},{y0}]]"
    parts = [f"{x},{y}" for x, y in pairs]
    return f"[[{' or '.join(parts)}]]"

def has_unique_solution_v3(c1: int, c2: int, c3: int, c4: int, target: int,
                           x_lower: int, x_upper: int, y_lower: int, y_upper: int,
                           x_parity_on: bool, y_parity_on: bool,
                           x_even: bool, y_even: bool,
                           ax: int, by: int, lin_sum: int,
                           op_type: int, bias: int, kcoef: int, expr_type: int,
                           rules: List[Dict[str, Any]]) -> bool:
    """
    Legacy uniqueness check kept for backward compatibility.
    """
    count = 0
    for x in range(x_lower, x_upper + 1):
        if x_parity_on and ((x % 2 == 0) != bool(x_even)):
            continue
        for y in range(y_lower, y_upper + 1):
            if y_parity_on and ((y % 2 == 0) != bool(y_even)):
                continue
            if ax * x + by * y != lin_sum:
                continue
            ok = True
            for r in rules:
                if not _satisfy_rule(x, y, r):
                    ok = False
                    break
            if not ok:
                continue
            if eval_expr(c1, c2, c3, c4, x, y, op_type, bias, kcoef, expr_type) == target:
                count += 1
                if count > 1:
                    return False
    return count == 1

def solve_pairs_v4(c1: int, c2: int, c3: int, c4: int,
                   target1: int, target2: int,
                   x_lower: int, x_upper: int, y_lower: int, y_upper: int,
                   x_parity_on: bool, y_parity_on: bool,
                   x_even: bool, y_even: bool,
                   ax: int, by: int, lin_sum: int,
                   op_type: int, bias: int, kcoef: int,
                   expr_type1: int, expr_type2: int,
                   rules: List[Dict[str, Any]]) -> str:
    """
    Search all pairs (X, Y) satisfying:
      - Ranges for X, Y
      - Optional parity constraints per x_parity_on, y_parity_on
      - Linear equality ax*X + by*Y == lin_sum
      - All extra rules in 'rules'
      - eval_expr(..., expr_type1) == target1
      - eval_expr(..., expr_type2) == target2
    Return:
      - '[[x,y]]' for a single solution
      - '[[x1,y1 or x2,y2 or …]]' for multiple solutions
      - '[]' if none
    """
    pairs: List[Tuple[int, int]] = []
    for x in range(x_lower, x_upper + 1):
        if x_parity_on and ((x % 2 == 0) != bool(x_even)):
            continue
        for y in range(y_lower, y_upper + 1):
            if y_parity_on and ((y % 2 == 0) != bool(y_even)):
                continue
            if ax * x + by * y != lin_sum:
                continue
            ok = True
            for r in rules:
                if not _satisfy_rule(x, y, r):
                    ok = False
                    break
            if not ok:
                continue
            v1 = eval_expr(c1, c2, c3, c4, x, y, op_type, bias, kcoef, expr_type1)
            if v1 != target1:
                continue
            v2 = eval_expr(c1, c2, c3, c4, x, y, op_type, bias, kcoef, expr_type2)
            if v2 != target2:
                continue
            pairs.append((x, y))

    if not pairs:
        return '[]'
    if len(pairs) == 1:
        x0, y0 = pairs[0]
        return f"[[{x0},{y0}]]"
    parts = [f"{x},{y}" for x, y in pairs]
    return f"[[{' or '.join(parts)}]]"

def has_unique_solution_v4(c1: int, c2: int, c3: int, c4: int,
                           target1: int, target2: int,
                           x_lower: int, x_upper: int, y_lower: int, y_upper: int,
                           x_parity_on: bool, y_parity_on: bool,
                           x_even: bool, y_even: bool,
                           ax: int, by: int, lin_sum: int,
                           op_type: int, bias: int, kcoef: int,
                           expr_type1: int, expr_type2: int,
                           rules: List[Dict[str, Any]]) -> bool:
    """
    Verify there exists exactly one pair (X, Y) satisfying all puzzle constraints
    with two expressions simultaneously.
    """
    count = 0
    for x in range(x_lower, x_upper + 1):
        if x_parity_on and ((x % 2 == 0) != bool(x_even)):
            continue
        for y in range(y_lower, y_upper + 1):
            if y_parity_on and ((y % 2 == 0) != bool(y_even)):
                continue
            if ax * x + by * y != lin_sum:
                continue
            ok = True
            for r in rules:
                if not _satisfy_rule(x, y, r):
                    ok = False
                    break
            if not ok:
                continue
            v1 = eval_expr(c1, c2, c3, c4, x, y, op_type, bias, kcoef, expr_type1)
            if v1 != target1:
                continue
            v2 = eval_expr(c1, c2, c3, c4, x, y, op_type, bias, kcoef, expr_type2)
            if v2 != target2:
                continue
            count += 1
            if count > 1:
                return False
    return count == 1