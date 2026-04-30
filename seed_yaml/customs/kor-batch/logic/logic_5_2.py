# logic_5_22.py
from typing import List, Tuple, Union, Dict, Set
import random
import time

# AST 类型定义
# VAR: ('VAR', idx)
# NOT: ('NOT', node)
# AND/OR/XOR/IMP: ('AND'| 'OR' | 'XOR' | 'IMP', left, right)
AST = Tuple

# --------------------------
# 词汇风格（中文同义词集）
# --------------------------
def _choose_lex(lex_style_id: int) -> Dict[str, str]:
    if lex_style_id == 1:
        return {
            'AND': '并且',
            'OR': '或者',
            'XOR': '仅一真',
            'IMP': '若则',
            'NOT': '取非',
        }
    elif lex_style_id == 2:
        return {
            'AND': '同时',
            'OR': '至少其一',
            'XOR': '恰一真',
            'IMP': '如果则',
            'NOT': '外层非',
        }
    else:
        return {
            'AND': '且',
            'OR': '或',
            'XOR': '异或',
            'IMP': '蕴含',
            'NOT': '非',
        }

# --------------------------
# 基础构造函数
# --------------------------
def _mk_var(i: int) -> AST:
    return ('VAR', i)

def _mk_not(node: AST) -> AST:
    return ('NOT', node)

def _mk_bin(op: str, a: AST, b: AST) -> AST:
    return (op, a, b)

def _rand_vars(rng: random.Random, n: int, k: int = 2) -> List[int]:
    return rng.sample(range(1, n + 1), k)

# --------------------------
# 文本渲染（中文）
# --------------------------
def _ast_text(node: AST, lex: Dict[str, str]) -> str:
    t = node[0]
    if t == 'VAR':
        return f'I{node[1]}'
    if t == 'NOT':
        inner = _ast_text(node[1], lex)
        return f"{lex['NOT']}({inner})"
    if t in ('AND', 'OR', 'XOR', 'IMP'):
        left = _ast_text(node[1], lex)
        right = _ast_text(node[2], lex)
        if t == 'AND':
            return f'({left}{lex["AND"]}{right})'
        if t == 'OR':
            return f'({left}{lex["OR"]}{right})'
        if t == 'XOR':
            return f'({left}{lex["XOR"]}{right})'
        if t == 'IMP':
            return f'({left}{lex["IMP"]}{right})'
    return '错误'

# --------------------------
# 评估 AST
# --------------------------
def _eval_ast(node: AST, bits: List[int]) -> bool:
    t = node[0]
    if t == 'VAR':
        idx = node[1] - 1
        return bool(bits[idx])
    if t == 'NOT':
        return not _eval_ast(node[1], bits)
    if t == 'AND':
        return _eval_ast(node[1], bits) and _eval_ast(node[2], bits)
    if t == 'OR':
        return _eval_ast(node[1], bits) or _eval_ast(node[2], bits)
    if t == 'XOR':
        return _eval_ast(node[1], bits) ^ _eval_ast(node[2], bits)
    if t == 'IMP':
        return (not _eval_ast(node[1], bits)) or _eval_ast(node[2], bits)
    raise ValueError('未知节点类型')

# --------------------------
# 子式生成（带高级运算概率）
# --------------------------
def _make_clause(rng: random.Random, n: int, adv_rate: int) -> AST:
    use_adv = rng.random() < (max(0, min(adv_rate, 100)) / 100.0)
    if use_adv:
        a, b = _rand_vars(rng, n, 2)
        op = rng.choice(['XOR', 'IMP'])
        return _mk_bin(op, _mk_var(a), _mk_var(b))
    mode = rng.choice(['lit', 'and', 'or'])
    if mode == 'lit':
        i = rng.randint(1, n)
        node = _mk_var(i)
        if rng.random() < 0.5:
            node = _mk_not(node)
        return node
    elif mode == 'and':
        a, b = _rand_vars(rng, n, 2)
        left = _mk_var(a)
        right = _mk_var(b)
        if rng.random() < 0.4:
            left = _mk_not(left)
        if rng.random() < 0.4:
            right = _mk_not(right)
        return _mk_bin('AND', left, right)
    else:
        a, b = _rand_vars(rng, n, 2)
        left = _mk_var(a)
        right = _mk_var(b)
        if rng.random() < 0.4:
            left = _mk_not(left)
        if rng.random() < 0.4:
            right = _mk_not(right)
        return _mk_bin('OR', left, right)

# --------------------------
# 结构强化：保证至少一个高级运算
# --------------------------
def _ensure_advanced(parts: List[AST], n: int, rng: random.Random, require_adv: bool) -> List[AST]:
    if not require_adv:
        return parts
    has_adv = any(p[0] in ('XOR', 'IMP') for p in parts)
    if not has_adv:
        idx = rng.randrange(len(parts))
        a, b = _rand_vars(rng, n, 2)
        parts[idx] = _mk_bin(rng.choice(['XOR', 'IMP']), _mk_var(a), _mk_var(b))
    return parts

# --------------------------
# 子式组合（树形风格）
# --------------------------
def _combine_chain(rng: random.Random, parts: List[AST]) -> AST:
    expr = parts[0]
    used_ops: Set[str] = set()
    for p in parts[1:]:
        op = rng.choice(['AND', 'OR'])
        used_ops.add(op)
        expr = _mk_bin(op, expr, p)
    if len(used_ops) < 2 and len(parts) >= 2:
        flip = 'OR' if expr[0] == 'AND' else 'AND'
        expr = _mk_bin(flip, expr[1], expr[2])
    return expr

def _combine_balanced(rng: random.Random, parts: List[AST]) -> AST:
    nodes = parts[:]
    used_ops: Set[str] = set()
    while len(nodes) > 1:
        new_nodes: List[AST] = []
        for i in range(0, len(nodes), 2):
            if i + 1 < len(nodes):
                op = rng.choice(['AND', 'OR'])
                used_ops.add(op)
                new_nodes.append(_mk_bin(op, nodes[i], nodes[i + 1]))
            else:
                new_nodes.append(nodes[i])
        nodes = new_nodes
    expr = nodes[0]
    if len(used_ops) < 2 and len(parts) >= 2:
        flip = 'OR' if expr[0] == 'AND' else 'AND'
        expr = _mk_bin(flip, expr[1], expr[2])
    return expr

def _combine_random(rng: random.Random, parts: List[AST]) -> AST:
    nodes = parts[:]
    used_ops: Set[str] = set()
    while len(nodes) > 1:
        i = rng.randrange(len(nodes))
        j = rng.randrange(len(nodes))
        while j == i:
            j = rng.randrange(len(nodes))
        a, b = nodes[i], nodes[j]
        op = rng.choice(['AND', 'OR'])
        used_ops.add(op)
        comp = _mk_bin(op, a, b)
        for idx in sorted([i, j], reverse=True):
            del nodes[idx]
        nodes.append(comp)
    expr = nodes[0]
    if len(used_ops) < 2 and len(parts) >= 2:
        flip = 'OR' if expr[0] == 'AND' else 'AND'
        expr = _mk_bin(flip, expr[1], expr[2])
    return expr

def _combine_with_style(rng: random.Random, parts: List[AST], style_id: int) -> AST:
    if len(parts) == 1:
        return parts[0]
    if style_id == 1:
        return _combine_balanced(rng, parts)
    elif style_id == 2:
        return _combine_random(rng, parts)
    else:
        return _combine_chain(rng, parts)

# --------------------------
# 外层取非
# --------------------------
def _apply_outer_not(rng: random.Random, expr: AST, not_rate: int) -> AST:
    times = min(max(0, not_rate), 2)
    for _ in range(times):
        if rng.random() < 0.5:
            expr = _mk_not(expr)
    return expr

# --------------------------
# 构造表达式（总入口）
# --------------------------
def _build_expression(input_num: int, clause_num: int, not_rate: int, seed: int,
                      adv_rate: int, tree_style_id: int, require_adv: bool) -> AST:
    rng = random.Random(seed)
    parts = [_make_clause(rng, input_num, adv_rate) for _ in range(clause_num)]
    parts = _ensure_advanced(parts, input_num, rng, require_adv)
    expr = _combine_with_style(rng, parts, tree_style_id)
    expr = _apply_outer_not(rng, expr, not_rate)
    return expr

# --------------------------
# 规则参数派生与位变换
# --------------------------
def _derive_rule_params(n: int, seed: int) -> Dict[str, Union[int, List[int]]]:
    rng = random.Random(987654 + seed * 31 + n)
    # 触发索引，保证四者互不相同
    a, b = rng.sample(range(1, n + 1), 2)
    rem = [i for i in range(1, n + 1) if i not in (a, b)]
    c, d = rng.sample(rem, 2)
    # 两批位集，互不重叠且非空
    pool = [i for i in range(1, n + 1) if i not in (a, b, c, d)]
    if not pool:
        pool = [i for i in range(1, n + 1) if i not in (a, b, c, d)][:] or [1]
    g1_size = max(1, min(len(pool), rng.randint(1, max(1, n // 2))))
    g1 = rng.sample(pool, g1_size)
    pool2 = [i for i in pool if i not in g1]
    if not pool2:
        pool2 = [i for i in range(1, n + 1) if i not in set(g1 + [a, b, c, d])]
        if not pool2:
            pool2 = [i for i in range(1, n + 1) if i not in g1]
    g2_size = max(1, min(len(pool2), rng.randint(1, max(1, n // 2))))
    g2 = rng.sample(pool2, g2_size)
    # 最终确保互不重叠
    g2 = [x for x in g2 if x not in g1]
    m = rng.randint(2, min(4, n))
    r = rng.randint(0, m - 1)
    return {'a': a, 'b': b, 'c': c, 'd': d, 'g1': sorted(g1), 'g2': sorted(g2), 'm': m, 'r': r}

def _imp(u: int, v: int, bits: List[int]) -> bool:
    return (not bool(bits[u - 1])) or bool(bits[v - 1])

def _xor(u: int, v: int, bits: List[int]) -> bool:
    return (bool(bits[u - 1]) ^ bool(bits[v - 1]))

def _apply_transform(bits: List[int], params: Dict[str, Union[int, List[int]]]) -> List[int]:
    j = bits[:]
    # 触发判定基于原始输入位 bits
    if _imp(params['a'], params['b'], bits):
        for idx in params['g1']:
            j[idx - 1] ^= 1
    if _xor(params['c'], params['d'], bits):
        for idx in params['g2']:
            j[idx - 1] ^= 1
    return j

# --------------------------
# 文本生成：表达式与规则说明
# --------------------------
def gen_expr_text(input_num: int, clause_num: int, not_rate: int, seed: int,
                  adv_rate: int, tree_style_id: int, require_adv: bool, lex_style_id: int) -> str:
    ast = _build_expression(input_num, clause_num, not_rate, seed, adv_rate, tree_style_id, require_adv)
    lex = _choose_lex(lex_style_id)
    return _ast_text(ast, lex)

def gen_ops_explain(lex_style_id: int) -> str:
    lex = _choose_lex(lex_style_id)
    return (
        f"{lex['AND']} 两个输入都为真时为真；"
        f"{lex['OR']} 至少一个为真时为真；"
        f"{lex['XOR']} 恰有一个为真时为真；"
        f"{lex['IMP']} 当左式为真而右式为假时为假 否则为真 等价于 {lex['NOT']}左式 或 右式；"
        f"{lex['NOT']} 将真假翻转。"
    )

def gen_format_example(input_num: int) -> str:
    rng = random.Random(1234567 + input_num * 97)
    def _rand_bits() -> List[int]:
        return [rng.randrange(0, 2) for _ in range(input_num)]
    a = _rand_bits()
    b = _rand_bits()
    while b == a:
        b = _rand_bits()
    sa = '[' + ','.join(str(x) for x in a) + ']'
    sb = '[' + ','.join(str(x) for x in b) + ']'
    return '[' + sa + ';' + sb + ']'

def gen_format_example_single(input_num: int) -> str:
    rng = random.Random(890123 + input_num * 131)
    bits = [rng.randrange(0, 2) for _ in range(input_num)]
    return '[' + ','.join(str(x) for x in bits) + ']'

def gen_rules_text(input_num: int, seed: int, lex_style_id: int) -> str:
    p = _derive_rule_params(input_num, seed)
    lex = _choose_lex(lex_style_id)
    g1 = '[' + ','.join(str(x) for x in p['g1']) + ']'
    g2 = '[' + ','.join(str(x) for x in p['g2']) + ']'
    # 增加顺序与位映射规范：I1 为最低位，按二进制递增顺序输出
    return (
        f"先执行位变换 触发判定基于原始输入位 规则一 当 I{p['a']}{lex['IMP']}I{p['b']} 为真时 将索引集合 {g1} 中的位取非 "
        f"规则二 当 I{p['c']}{lex['XOR']}I{p['d']} 为真时 将索引集合 {g2} 中的位取非 两批索引互不重叠 "
        f"随后用变换后的位代入表达式 并对变换后的位执行奇偶校验 "
        f"位向量顺序为[I1,...,I{input_num}] I1 为最低位 I{input_num} 为最高位 "
        f"满足组合的输出顺序采用二进制递增 从全零到全一 以分号分隔 并严格按此顺序排列"
    )

def get_mod_m(input_num: int, seed: int) -> int:
    return _derive_rule_params(input_num, seed)['m']

def get_mod_r(input_num: int, seed: int) -> int:
    return _derive_rule_params(input_num, seed)['r']

# --------------------------
# 满足组合枚举（含位变换与奇偶门）
# --------------------------
def _enumerate_satisfying_ex(ast: AST, input_num: int, seed: int) -> List[List[int]]:
    p = _derive_rule_params(input_num, seed)
    res: List[List[int]] = []
    total = 1 << input_num
    for mask in range(total):
        bits = [(mask >> b) & 1 for b in range(input_num)]
        j = _apply_transform(bits, p)
        ok_expr = _eval_ast(ast, j)
        ok_parity = (sum(j) % p['m'] == p['r'])
        if ok_expr and ok_parity:
            res.append(bits)
    return res

# --------------------------
# 格式化输出满足组合（严格格式）
# --------------------------
def format_combinations_ex(input_num: int, clause_num: int, not_rate: int, seed: int,
                           adv_rate: int, tree_style_id: int, require_adv: bool) -> str:
    ast = _build_expression(input_num, clause_num, not_rate, seed, adv_rate, tree_style_id, require_adv)
    combos = _enumerate_satisfying_ex(ast, input_num, seed)
    inner = ';'.join('[' + ','.join(str(x) for x in c) + ']' for c in combos)
    return '[' + inner + ']'

# --------------------------
# 计数与唯一最小权重组合
# --------------------------
def count_satisfying(input_num: int, clause_num: int, not_rate: int, seed: int,
                     adv_rate: int, tree_style_id: int, require_adv: bool) -> str:
    ast = _build_expression(input_num, clause_num, not_rate, seed, adv_rate, tree_style_id, require_adv)
    combos = _enumerate_satisfying_ex(ast, input_num, seed)
    return str(len(combos))

def _weight(bits: List[int]) -> int:
    # 位置编号从 1 开始的二次幂权重和，保证不同组合权重不同
    w = 0
    for i, b in enumerate(bits, start=1):
        if b:
            w += (1 << (i - 1))
    return w

def format_min_weight_combo(input_num: int, clause_num: int, not_rate: int, seed: int,
                            adv_rate: int, tree_style_id: int, require_adv: bool) -> str:
    ast = _build_expression(input_num, clause_num, not_rate, seed, adv_rate, tree_style_id, require_adv)
    combos = _enumerate_satisfying_ex(ast, input_num, seed)
    if not combos:
        return '[]'
    min_combo = min(combos, key=_weight)
    return '[' + ','.join(str(x) for x in min_combo) + ']'

# --------------------------
# 基础数量校验（避免显见）
# --------------------------
def assert_satisfying_count(input_num: int, clause_num: int, not_rate: int, seed: int,
                            adv_rate: int, tree_style_id: int, require_adv: bool,
                            min_sat: int, max_sat: int) -> bool:
    ast = _build_expression(input_num, clause_num, not_rate, seed, adv_rate, tree_style_id, require_adv)
    cnt = len(_enumerate_satisfying_ex(ast, input_num, seed))
    return (cnt >= min_sat) and (cnt <= max_sat) and (cnt != 0)

# --------------------------
# 唯一性校验（最小权重唯一）
# --------------------------
def assert_weight_min_unique(input_num: int, clause_num: int, not_rate: int, seed: int,
                             adv_rate: int, tree_style_id: int, require_adv: bool) -> bool:
    ast = _build_expression(input_num, clause_num, not_rate, seed, adv_rate, tree_style_id, require_adv)
    combos = _enumerate_satisfying_ex(ast, input_num, seed)
    if not combos:
        return False
    weights = [_weight(c) for c in combos]
    m = min(weights)
    return weights.count(m) == 1

# --------------------------
# 结构有效性综合校验（含时间上限）
# --------------------------
def _collect_ops(node: AST, ops: Set[str], vars_used: Set[int]) -> None:
    t = node[0]
    if t == 'VAR':
        vars_used.add(node[1])
    elif t == 'NOT':
        _collect_ops(node[1], ops, vars_used)
    else:
        ops.add(t)
        _collect_ops(node[1], ops, vars_used)
        _collect_ops(node[2], ops, vars_used)

def assert_instance_valid(input_num: int, clause_num: int, not_rate: int, seed: int,
                          adv_rate: int, tree_style_id: int, require_adv: bool,
                          min_sat: int, max_sat: int, time_limit_ms: int) -> bool:
    t0 = time.time()
    ast = _build_expression(input_num, clause_num, not_rate, seed, adv_rate, tree_style_id, require_adv)
    combos = _enumerate_satisfying_ex(ast, input_num, seed)
    if (time.time() - t0) * 1000.0 > max(1, time_limit_ms):
        return False
    cnt = len(combos)
    if not (cnt >= min_sat and cnt <= max_sat):
        return False
    ops: Set[str] = set()
    vars_used: Set[int] = set()
    _collect_ops(ast, ops, vars_used)
    combo_ops = {op for op in ops if op in ('AND', 'OR')}
    if len(combo_ops) < 2 and clause_num >= 2:
        return False
    if len(vars_used) < 2:
        return False
    if require_adv and not any(op in ('XOR', 'IMP') for op in ops):
        return False
    return True