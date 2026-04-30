# file: puzzle_10_7.py
import random
import time
from itertools import permutations, product
from fractions import Fraction

OPS = ['+', '-', '×', '÷']

def _apply(op, x: Fraction, y: Fraction):
    if op == '+':
        return x + y
    if op == '-':
        return x - y
    if op == '×':
        return x * y
    if op == '÷':
        if y == 0:
            return None
        return x / y
    return None

def _eval_pair_pair(a, b, c, d, op1, op2, op3):
    # (a op1 b) op2 (c op3 d)
    A = _apply(op1, Fraction(a), Fraction(b))
    if A is None:
        return None
    C = _apply(op3, Fraction(c), Fraction(d))
    if C is None:
        return None
    R = _apply(op2, A, C)
    return R

def _eval_left_nested(a, b, c, d, op1, op2, op3):
    # ((a op1 b) op2 c) op3 d
    A = _apply(op1, Fraction(a), Fraction(b))
    if A is None:
        return None
    B = _apply(op2, A, Fraction(c))
    if B is None:
        return None
    R = _apply(op3, B, Fraction(d))
    return R

def _eval_right_nested(a, b, c, d, op1, op2, op3):
    # a op1 (b op2 (c op3 d))
    C = _apply(op3, Fraction(c), Fraction(d))
    if C is None:
        return None
    B = _apply(op2, Fraction(b), C)
    if B is None:
        return None
    R = _apply(op1, Fraction(a), B)
    return R

def _render_expr(structure, a, b, c, d, op1, op2, op3, target):
    if structure == 'pair_pair':
        return f'({a} {op1} {b}) {op2} ({c} {op3} {d}) = {target}'
    if structure == 'left_nested':
        return f'(({a} {op1} {b}) {op2} {c}) {op3} {d} = {target}'
    if structure == 'right_nested':
        return f'{a} {op1} ({b} {op2} ({c} {op3} {d})) = {target}'
    return f'({a} {op1} {b}) {op2} ({c} {op3} {d}) = {target}'

def _eval_dispatch(structure):
    if structure == 'pair_pair':
        return _eval_pair_pair
    if structure == 'left_nested':
        return _eval_left_nested
    if structure == 'right_nested':
        return _eval_right_nested
    return _eval_pair_pair

def _structure_text(structure):
    if structure == 'pair_pair':
        return '(a op1 b) op2 (c op3 d)'
    if structure == 'left_nested':
        return '((a op1 b) op2 c) op3 d'
    if structure == 'right_nested':
        return 'a op1 (b op2 (c op3 d))'
    return '(a op1 b) op2 (c op3 d)'

def _rule_text(rule):
    t = rule.get('type')
    if t == 'exactly':
        return f'三个运算符中{rule["op"]}恰好出现{rule["k"]}次'
    if t == 'at_least':
        return f'三个运算符中{rule["op"]}至少出现{rule["k"]}次'
    if t == 'forbid':
        return f'禁止使用{rule["op"]}'
    if t == 'require_both':
        return f'三个运算符中必须同时出现{rule["ops"][0]}与{rule["ops"][1]}'
    return '三个运算符满足指定规则'

def _rule_satisfied(ops, rule):
    if rule is None:
        return True
    t = rule.get('type')
    if t == 'exactly':
        return ops.count(rule['op']) == rule['k']
    if t == 'at_least':
        return ops.count(rule['op']) >= rule['k']
    if t == 'forbid':
        return rule['op'] not in ops
    if t == 'require_both':
        a, b = rule['ops']
        return (a in ops) and (b in ops)
    return True

def _example_ops(rule):
    # 为内部构造候选时使用，与最终格式示例无关
    if rule['type'] == 'exactly':
        k = rule['k']
        op = rule['op']
        others = [x for x in OPS if x != op]
        seq = [op] * k
        while len(seq) < 3:
            seq.append(random.choice(others))
        random.shuffle(seq)
        return tuple(seq[:3])
    if rule['type'] == 'at_least':
        k = rule['k']
        op = rule['op']
        others = [x for x in OPS if x != op]
        seq = [op] * k
        while len(seq) < 3:
            seq.append(random.choice(others))
        random.shuffle(seq)
        return tuple(seq[:3])
    if rule['type'] == 'forbid':
        allowed = [x for x in OPS if x != rule['op']]
        return tuple(random.choices(allowed, k=3))
    if rule['type'] == 'require_both':
        a, b = rule['ops']
        others = [x for x in OPS if x not in [a, b]]
        third = random.choice(others + [a, b])
        seq = [a, b, third]
        random.shuffle(seq)
        return tuple(seq)
    return ('+', '-', '×')

def _get_intermediates(structure, a, b, c, d, op1, op2, op3):
    # 返回 {'A': Fraction/None, 'B': Fraction/None, 'C': Fraction/None}
    if structure == 'pair_pair':
        A = _apply(op1, Fraction(a), Fraction(b))
        C = _apply(op3, Fraction(c), Fraction(d))
        if A is None or C is None:
            return {'A': None, 'B': None, 'C': None}
        return {'A': A, 'B': None, 'C': C}
    if structure == 'left_nested':
        A = _apply(op1, Fraction(a), Fraction(b))
        if A is None:
            return {'A': None, 'B': None, 'C': None}
        B = _apply(op2, A, Fraction(c))
        if B is None:
            return {'A': None, 'B': None, 'C': None}
        return {'A': A, 'B': B, 'C': None}
    if structure == 'right_nested':
        C = _apply(op3, Fraction(c), Fraction(d))
        if C is None:
            return {'A': None, 'B': None, 'C': None}
        B = _apply(op2, Fraction(b), C)
        if B is None:
            return {'A': None, 'B': None, 'C': None}
        return {'A': None, 'B': B, 'C': C}
    return {'A': None, 'B': None, 'C': None}

def _is_integer(x: Fraction):
    return x is not None and x.denominator == 1

def _is_even_integer(x: Fraction):
    return _is_integer(x) and (x.numerator % 2 == 0)

def _is_positive_fraction(x: Fraction):
    return x is not None and x > 0

def _den_leq(x: Fraction, k: int):
    return x is not None and x.denominator <= k

def _random_rule():
    # 主规则库：exactly, at_least, forbid, require_both
    rule_types = ['exactly', 'at_least', 'forbid', 'require_both']
    t = random.choice(rule_types)
    if t in ['exactly', 'at_least']:
        op = random.choice(['-', '÷'])
        k = random.choice([1, 2])
        return {'type': t, 'op': op, 'k': k}
    if t == 'forbid':
        op = random.choice(['÷', '-'])
        return {'type': t, 'op': op}
    if t == 'require_both':
        pair_pool = [['+', '×'], ['+', '÷'], ['-', '×']]
        ops = random.choice(pair_pool)
        return {'type': t, 'ops': ops}
    return {'type': 'exactly', 'op': '-', 'k': 1}

def _random_mid_rule(structure):
    # 次规则：针对结构的中间量 A/B/C 施加约束
    if structure == 'pair_pair':
        candidates = ['A', 'C']
    elif structure == 'left_nested':
        candidates = ['A', 'B']
    else:
        candidates = ['B', 'C']
    target = random.choice(candidates)
    pred_type = random.choice(['integer', 'even_integer', 'positive_frac', 'den_leq'])
    rule = {'type': 'mid', 'target': target, 'pred': pred_type}
    if pred_type == 'den_leq':
        rule['k'] = random.choice([2, 3, 4, 5, 6, 7])
    return rule

def _mid_rule_text(mid_rule):
    t = mid_rule['target']
    p = mid_rule['pred']
    if p == 'integer':
        return f'{t}必须为整数'
    if p == 'even_integer':
        return f'{t}必须为偶整数'
    if p == 'positive_frac':
        return f'{t}必须为正分数'
    if p == 'den_leq':
        return f'{t}的分母不大于{mid_rule["k"]}'
    return f'{t}满足指定中间量规则'

def _mid_satisfied(structure, a, b, c, d, op1, op2, op3, mid_rule):
    mids = _get_intermediates(structure, a, b, c, d, op1, op2, op3)
    x = mids.get(mid_rule['target'])
    p = mid_rule['pred']
    if p == 'integer':
        return _is_integer(x)
    if p == 'even_integer':
        return _is_even_integer(x)
    if p == 'positive_frac':
        return _is_positive_fraction(x) and (x.denominator != 1)
    if p == 'den_leq':
        return _den_leq(x, mid_rule['k'])
    return True

def list_all_solutions(nums, target, structure='pair_pair', rule=None, mid_rule=None, time_budget=30.0):
    """
    枚举所有满足：
    - 指定结构（pair_pair/left_nested/right_nested）
    - 满足主运算符规则 rule 与次规则 mid_rule
    - 每个给定的数字使用且仅使用一次
    - 结果等于 target
    采用时间预算与早停策略：
      - 超过 time_budget 秒立即返回当前已统计结果
      - 一旦发现超过1个解，立即返回（用于唯一性验证高效结束）
    返回所有解的字典列表，每个包含 perm, ops, expr
    """
    start = time.time()
    eval_fn = _eval_dispatch(structure)
    sols = []
    target_frac = Fraction(target)
    perms = set(permutations(nums, 4))
    for a, b, c, d in perms:
        for op1, op2, op3 in product(OPS, repeat=3):
            if (time.time() - start) > time_budget:
                return sols
            ops = [op1, op2, op3]
            if not _rule_satisfied(ops, rule):
                continue
            if mid_rule is not None and not _mid_satisfied(structure, a, b, c, d, op1, op2, op3, mid_rule):
                continue
            R = eval_fn(a, b, c, d, op1, op2, op3)
            if R is None:
                continue
            if R == target_frac:
                sols.append({
                    'perm': [a, b, c, d],
                    'ops': [op1, op2, op3],
                    'expr': _render_expr(structure, a, b, c, d, op1, op2, op3, target)
                })
                if len(sols) > 1:
                    return sols
    return sols

def _sample_numbers(min_val, max_val, size, allow_dup):
    if allow_dup:
        return [random.randint(min_val, max_val) for _ in range(size)]
    span = max_val - min_val + 1
    if span < size:
        # 纠偏：不足时强制允许重复
        return [random.randint(min_val, max_val) for _ in range(size)]
    pool = list(range(min_val, max_val + 1))
    random.shuffle(pool)
    return pool[:size]

def _format_example(structure):
    """
    中性结构示例：仅展示空格、括号与等号位置，运算符以 op1/op2/op3 作为占位符，
    不提供具体运算符，避免对玩家形成显见线索。
    """
    if structure == 'pair_pair':
        return '(a op1 b) op2 (c op3 d) = 目标值'
    if structure == 'left_nested':
        return '((a op1 b) op2 c) op3 d = 目标值'
    if structure == 'right_nested':
        return 'a op1 (b op2 (c op3 d)) = 目标值'
    return '(a op1 b) op2 (c op3 d) = 目标值'

def generate_instance(min_val, max_val, size, allow_dup, require_int, target_min, target_max, max_trials=8000, global_budget=120.0):
    """
    逆向生成：
    1) 随机选择括号结构与一个主运算规则
    2) 随机选择一个中间量规则
    3) 随机采样数字
    4) 随机采样满足主规则的运算符三元组与排列
    5) 计算 target 并检查范围与是否为整数（由 require_int 控制，YAML 保证为 True）
    6) 全枚举在 time_budget 内验证唯一性，若唯一则返回；否则重试
    """
    structures = ['pair_pair', 'left_nested', 'right_nested']
    t0 = time.time()

    for _ in range(max_trials):
        if (time.time() - t0) > global_budget:
            break

        structure = random.choice(structures)
        rule = _random_rule()
        mid_rule = _random_mid_rule(structure)
        rule_text = _rule_text(rule)
        mid_rule_text = _mid_rule_text(mid_rule)
        nums = _sample_numbers(min_val, max_val, size, allow_dup)
        format_text = _structure_text(structure)
        format_example = _format_example(structure)

        # 随机选择一个排列与满足规则的运算符三元组
        perm = random.choice(list(set(permutations(nums, 4))))
        op1, op2, op3 = _example_ops(rule)
        a, b, c, d = perm

        # 次规则必须可满足
        if not _mid_satisfied(structure, a, b, c, d, op1, op2, op3, mid_rule):
            continue

        eval_fn = _eval_dispatch(structure)
        R = eval_fn(a, b, c, d, op1, op2, op3)
        if R is None:
            continue

        # 目标需为整数（YAML 已强制 True）
        if require_int and R.denominator != 1:
            continue
        target = int(R)

        # 范围检查
        if not (target_min <= target <= target_max):
            continue

        # 唯一性验证（预算足够覆盖全部空间）
        sols = list_all_solutions(nums, target, structure=structure, rule=rule, mid_rule=mid_rule, time_budget=30.0)
        if len(sols) == 1:
            return {
                'nums': nums,
                'target': target,
                'solution': sols[0],
                'solution_count': 1,
                'structure': structure,
                'rule': rule,
                'mid_rule': mid_rule,
                'rule_text': rule_text,
                'mid_rule_text': mid_rule_text,
                'format_text': format_text,
                'format_example': format_example
            }

    # 兜底：未在预算内找到唯一解则返回占位，触发上层重试
    structure = random.choice(structures)
    rule = _random_rule()
    mid_rule = _random_mid_rule(structure)
    rule_text = _rule_text(rule)
    mid_rule_text = _mid_rule_text(mid_rule)
    nums = _sample_numbers(min_val, max_val, size, allow_dup)
    format_text = _structure_text(structure)
    format_example = _format_example(structure)
    a, b, c, d = nums[:4]
    op1, op2, op3 = _example_ops(rule)
    fallback_expr = _render_expr(structure, a, b, c, d, op1, op2, op3, target_min)
    return {
        'nums': nums,
        'target': target_min,
        'solution': {
            'perm': [a, b, c, d],
            'ops': [op1, op2, op3],
            'expr': fallback_expr
        },
        'solution_count': 0,
        'structure': structure,
        'rule': rule,
        'mid_rule': mid_rule,
        'rule_text': rule_text,
        'mid_rule_text': mid_rule_text,
        'format_text': format_text,
        'format_example': format_example
    }