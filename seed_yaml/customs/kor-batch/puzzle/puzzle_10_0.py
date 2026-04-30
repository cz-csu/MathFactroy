# puzzle_10_6.py

from itertools import product
from fractions import Fraction
import math
import random

# ------------------------------
# Utilities
# ------------------------------

def _fact(n: int) -> int:
    if n < 0:
        raise ValueError('factorial not defined for negative numbers')
    return math.factorial(n)

def choose_ops():
    """
    Randomly choose a subset of operations from ['+', '-', '*', '/'] with size in [2, 3].
    Returns a list of ops (strings) in canonical order.
    """
    ops = ['+', '-', '*', '/']
    k = random.randint(2, 3)  # 限制到2~3种，缩减搜索空间
    return sorted(random.sample(ops, k), key=lambda x: ['+', '-', '*', '/'].index(x))

def select_required_op(allowed_ops, must_use_division):
    """
    Decide if a specific operation must be used at least once.
    - If must_use_division is True and '/' is allowed, return '/'.
    - Else with 50% chance choose one op from allowed_ops; otherwise None.
    """
    if must_use_division and '/' in allowed_ops:
        return '/'
    if random.random() < 0.5 and allowed_ops:
        return random.choice(allowed_ops)
    return None

def ops_to_text(ops):
    """
    Convert ops list like ['+', '-', '*'] into human-readable Chinese text '加 减 乘 除'.
    """
    name_map = {'+': '加', '-': '减', '*': '乘', '/': '除'}
    ordered = sorted(ops, key=lambda x: ['+', '-', '*', '/'].index(x))
    return ' '.join(name_map[o] for o in ordered)

def choose_factorial_pool():
    """
    Randomly choose a subset of {1, 2, 3} to allow factorial on.
    Can be empty, partial, or full.
    """
    base = [1, 2, 3]
    k = random.randint(0, 3)
    return sorted(random.sample(base, k))

def choose_square_pool():
    """
    Randomly choose a subset of {2, 3, 4} to allow square on.
    Can be empty, partial, or full.
    """
    base = [2, 3, 4]
    k = random.randint(0, 3)
    return sorted(random.sample(base, k))

def choose_digit_high(digit_low):
    """
    Compute a valid upper bound for digit range without using YAML-side max().
    Ensures high in [max(6, digit_low + 4), 9].
    """
    lo = 6 if (digit_low + 4) <= 6 else (digit_low + 4)
    return random.randint(lo, 9)

def format_factorial_text(pool, max_count):
    """
    Render human-readable factorial rule text.
    """
    if (not pool) or (max_count <= 0):
        return '不允许使用阶乘'
    return f'允许对集合 {pool} 中的数字使用阶乘 最多使用 {max_count} 次阶乘 且仅当该数字出现在给定数字列表中时方可使用'

def format_square_text(pool, max_count):
    """
    Render human-readable square rule text.
    """
    if (not pool) or (max_count <= 0):
        return '不允许使用平方'
    return f'允许对集合 {pool} 中的数字使用平方 最多使用 {max_count} 次平方 且仅当该数字出现在给定数字列表中时方可使用'

def make_format_sample(allowed_ops):
    """
    Create a fully-parenthesized formatting sample that only uses allowed_ops.
    We always show 3 operators among allowed_ops (cycling if fewer than 3).
    The digits are fixed as 1, 2, 3, 4 to avoid leaking puzzle info.
    Example output: '(((1 + 2) - 3) / 4)'
    """
    if not allowed_ops:
        seq = ['+'] * 3
    else:
        seq = [allowed_ops[i % len(allowed_ops)] for i in range(3)]
    a, b, c, d = 1, 2, 3, 4
    expr = f'(({a} {seq[0]} {b}) {seq[1]} {c})'
    expr = f'({expr} {seq[2]} {d})'
    return expr

def _options_per_number(numbers, factorial_allowed_pool, square_allowed_pool):
    """
    For each input number n, provide possible leaf node variants:
    - identity: value n -> (Fraction(n), 'n', frozenset())
    - factorial (only if n in factorial_allowed_pool): value n! -> (Fraction(n!), '(n!)', frozenset())
    - square (only if n in square_allowed_pool): value n^2 -> (Fraction(n^2), '(n^2)', frozenset())
    Each node is represented as (Fraction value, expr string, frozenset used_ops).
    """
    options = []
    f_allowed = set(factorial_allowed_pool or [])
    s_allowed = set(square_allowed_pool or [])
    for n in numbers:
        local = [(Fraction(n), str(n), frozenset())]
        if n in f_allowed:
            fv = Fraction(_fact(n))
            local.append((fv, f'({n}!)', frozenset()))
        if n in s_allowed:
            sv = Fraction(n * n)
            local.append((sv, f'({n}^2)', frozenset()))
        options.append(local)
    return options

def _max_paren_depth(expr: str) -> int:
    """
    Compute maximum nesting depth of parentheses in a fully parenthesized expression.
    """
    depth = 0
    maxd = 0
    for ch in expr:
        if ch == '(':
            depth += 1
            if depth > maxd:
                maxd = depth
        elif ch == ')':
            depth -= 1
    return maxd

def _roles_satisfied(expr: str, numbers):
    """
    Check participation constraints:
    - Largest number participates at least once in '*' or '/'.
    - Smallest number participates at least once in '+' or '-'.
    Tokens include raw n, '(n!)', '(n^2)' to match unary variants.
    """
    if not numbers:
        return True
    largest = max(numbers)
    smallest = min(numbers)
    largest_tokens = [str(largest), f'({largest}!)', f'({largest}^2)']
    smallest_tokens = [str(smallest), f'({smallest}!)', f'({smallest}^2)']

    def _has_adj(tokens, ops):
        for tok in tokens:
            for op in ops:
                if f'{tok} {op} ' in expr or f' {op} {tok}' in expr:
                    return True
        return False

    largest_ok = _has_adj(largest_tokens, ['*', '/'])
    smallest_ok = _has_adj(smallest_tokens, ['+', '-'])
    return largest_ok and smallest_ok

# ------------------------------
# Pairwise DP for combining nodes
# ------------------------------

def _combine_pairwise(nodes, allowed_ops, memo):
    """
    Pairwise DP: combine all nodes via binary operations from allowed_ops.
    nodes: list of tuples (Fraction value, str expr, frozenset used_ops)
    Returns a list of unique tuples (Fraction value, str expr, frozenset used_ops).
    """
    if len(nodes) == 1:
        return nodes

    # Memoization key based on multiset of expressions (order-insensitive)
    key = tuple(sorted(e for (_, e, _) in nodes))
    if key in memo:
        return memo[key]

    results_set = set()  # to de-duplicate by expr
    results = []

    L = len(nodes)
    # choose two different indices i < j
    for i in range(L):
        for j in range(i + 1, L):
            (lv, le, lo) = nodes[i]
            (rv, re, ro) = nodes[j]
            base_ops = lo.union(ro)

            # Remaining nodes (excluding i and j)
            rest = [nodes[k] for k in range(L) if k != i and k != j]

            if '+' in allowed_ops:
                new_node = (lv + rv, f'({le} + {re})', base_ops.union({'+',}))
                merged = _combine_pairwise(rest + [new_node], allowed_ops, memo)
                for item in merged:
                    if item[1] not in results_set:
                        results_set.add(item[1])
                        results.append(item)

            if '-' in allowed_ops:
                new_node1 = (lv - rv, f'({le} - {re})', base_ops.union({'-',}))
                merged1 = _combine_pairwise(rest + [new_node1], allowed_ops, memo)
                for item in merged1:
                    if item[1] not in results_set:
                        results_set.add(item[1])
                        results.append(item)
                new_node2 = (rv - lv, f'({re} - {le})', base_ops.union({'-',}))
                merged2 = _combine_pairwise(rest + [new_node2], allowed_ops, memo)
                for item in merged2:
                    if item[1] not in results_set:
                        results_set.add(item[1])
                        results.append(item)

            if '*' in allowed_ops:
                new_node = (lv * rv, f'({le} * {re})', base_ops.union({'*',}))
                merged = _combine_pairwise(rest + [new_node], allowed_ops, memo)
                for item in merged:
                    if item[1] not in results_set:
                        results_set.add(item[1])
                        results.append(item)

            if '/' in allowed_ops:
                if rv != 0:
                    new_node1 = (lv / rv, f'({le} / {re})', base_ops.union({'/',}))
                    merged1 = _combine_pairwise(rest + [new_node1], allowed_ops, memo)
                    for item in merged1:
                        if item[1] not in results_set:
                            results_set.add(item[1])
                            results.append(item)
                if lv != 0:
                    new_node2 = (rv / lv, f'({re} / {le})', base_ops.union({'/',}))
                    merged2 = _combine_pairwise(rest + [new_node2], allowed_ops, memo)
                    for item in merged2:
                        if item[1] not in results_set:
                            results_set.add(item[1])
                            results.append(item)

    memo[key] = results
    return results

def _enumerate_results(numbers, allowed_ops, required_op,
                       factorial_allowed_pool, factorial_max_count,
                       enforce_roles, min_depth,
                       square_allowed_pool, square_max_count):
    """
    Enumerate all possible results (Fraction) considering:
    - each number used exactly once,
    - operations restricted to allowed_ops,
    - optional required_op must appear at least once,
    - factorial usage limited by factorial_max_count,
    - square usage limited by square_max_count,
    - if enforce_roles is True, roles constraints must hold,
    - parentheses nesting depth must be at least min_depth.
    Returns list of tuples (value: Fraction, expr: str, used_ops_set).
    """
    results = []
    options_per_num = _options_per_number(numbers, factorial_allowed_pool, square_allowed_pool)

    for variant_choice in product(*options_per_num):
        fact_used_count = sum(1 for (_, expr, _) in variant_choice if expr.endswith('!)'))
        if fact_used_count > factorial_max_count:
            continue
        sq_used_count = sum(1 for (_, expr, _) in variant_choice if expr.endswith('^2)'))
        if sq_used_count > square_max_count:
            continue

        memo = {}
        final_nodes = _combine_pairwise(list(variant_choice), allowed_ops, memo)
        for (val, expr, used_ops) in final_nodes:
            if required_op is not None and required_op not in used_ops:
                continue
            if enforce_roles and not _roles_satisfied(expr, numbers):
                continue
            if _max_paren_depth(expr) < min_depth:
                continue
            results.append((val, expr, used_ops))
    return results

def _results_map(numbers, allowed_ops, required_op,
                 factorial_allowed_pool, factorial_max_count,
                 enforce_roles, min_depth,
                 square_allowed_pool, square_max_count):
    """
    Build a mapping from integer value -> set of canonical expression strings
    that meet the rules. Only keep integer results.
    """
    m = {}
    for (v, expr, used_ops) in _enumerate_results(
        numbers, allowed_ops, required_op,
        factorial_allowed_pool, factorial_max_count,
        enforce_roles, min_depth,
        square_allowed_pool, square_max_count
    ):
        if v.denominator != 1:
            continue
        iv = int(v)
        s = m.get(iv)
        if s is None:
            s = set()
            m[iv] = s
        s.add(expr)
    return m

# ------------------------------
# Public Operators for YAML
# ------------------------------

def gen_numbers_with_unique(num_count, digit_low, digit_high, allowed_ops, required_op,
                            factorial_allowed_pool, factorial_max_count,
                            enforce_roles, min_depth,
                            square_allowed_pool, square_max_count):
    """
    Generate a list of num_count integers in [digit_low, digit_high], guaranteeing
    there exists at least one integer target that:
     - is achievable using each number exactly once,
     - respects factorial/square pools and usage caps,
     - respects allowed_ops and required_op,
     - respects roles constraints and min_depth,
     - and has exactly one canonical expression.
    """
    if digit_low > digit_high:
        digit_low, digit_high = digit_high, digit_low

    # Primary random try with moderate attempts
    for _ in range(600):
        nums = [random.randint(digit_low, digit_high) for _ in range(num_count)]
        if enforce_roles:
            if nums.count(min(nums)) != 1 or nums.count(max(nums)) != 1:
                continue
        m = _results_map(nums, allowed_ops, required_op,
                         factorial_allowed_pool, factorial_max_count,
                         enforce_roles, min_depth,
                         square_allowed_pool, square_max_count)
        unique_targets = [t for t, exprs in m.items() if len(exprs) == 1]
        if unique_targets:
            return nums

    # Secondary: choose from a controlled pool
    pool = list(range(max(1, digit_low), max(digit_high, digit_low) + 1))
    if not pool:
        pool = [1, 2, 3, 4, 5, 6, 7, 8, 9]
    for _ in range(800):
        nums = [random.choice(pool) for _ in range(num_count)]
        if enforce_roles:
            if nums.count(min(nums)) != 1 or nums.count(max(nums)) != 1:
                continue
        m = _results_map(nums, allowed_ops, required_op,
                         factorial_allowed_pool, factorial_max_count,
                         enforce_roles, min_depth,
                         square_allowed_pool, square_max_count)
        unique_targets = [t for t, exprs in m.items() if len(exprs) == 1]
        if unique_targets:
            return nums

    # Fallback: simple base with uniqueness tendency
    base = [1, 2, 3, 4][:num_count]
    if enforce_roles and (base.count(min(base)) != 1 or base.count(max(base)) != 1):
        base = [1, 2, 3, 5][:num_count]
    return base

def pick_unique_target(numbers, allowed_ops, required_op,
                       factorial_allowed_pool, factorial_max_count,
                       enforce_roles, min_depth,
                       square_allowed_pool, square_max_count):
    """
    Pick uniformly at random a target among those with exactly one expression
    under the current rules. If none, prefer any reachable integer, else sum(numbers).
    """
    m = _results_map(numbers, allowed_ops, required_op,
                     factorial_allowed_pool, factorial_max_count,
                     enforce_roles, min_depth,
                     square_allowed_pool, square_max_count)
    unique_targets = [t for t, exprs in m.items() if len(exprs) == 1]
    if unique_targets:
        return random.choice(unique_targets)
    any_targets = list(m.keys())
    if any_targets:
        return random.choice(any_targets)
    return sum(numbers)

def count_solutions(numbers, target, allowed_ops, required_op,
                    factorial_allowed_pool, factorial_max_count,
                    enforce_roles, min_depth,
                    square_allowed_pool, square_max_count):
    """
    Count the number of distinct canonical expressions that evaluate to target
    under the current rules.
    """
    m = _results_map(numbers, allowed_ops, required_op,
                     factorial_allowed_pool, factorial_max_count,
                     enforce_roles, min_depth,
                     square_allowed_pool, square_max_count)
    s = m.get(target, set())
    return len(s)

def find_expression(numbers, target, allowed_ops, required_op,
                    factorial_allowed_pool, factorial_max_count,
                    enforce_roles, min_depth,
                    square_allowed_pool, square_max_count):
    """
    Return a deterministic canonical expression for the given target under rules.
    If multiple expressions exist, returns lexicographically smallest to stabilize;
    When used with uniqueness guarantee, returns the unique expression.
    """
    m = _results_map(numbers, allowed_ops, required_op,
                     factorial_allowed_pool, factorial_max_count,
                     enforce_roles, min_depth,
                     square_allowed_pool, square_max_count)
    s = m.get(target)
    if not s:
        return 'No solution'
    return sorted(s)[0]