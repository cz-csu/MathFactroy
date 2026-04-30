# logic_5_0.py
# 自定义操作函数文件，供 YAML 使用的 custom_operator 引用
# 注意：函数名必须与 YAML 中的 custom_operator 键一致
import random
from typing import List, Tuple, Dict

# ------------------------
# 基础工具
# ------------------------
def _pm(b: bool) -> str:
    return '+' if b else '-'

def _bp(s: str) -> bool:
    return s == '+'

def choice_from_list(lst):
    return random.choice(list(lst))

def pick_vars(var_pool: List[str], n: int) -> List[str]:
    # 保持随机但避免过多偏差
    return random.sample(list(var_pool), n)

def sample_inputs_random(n: int) -> List[str]:
    return [choice_from_list(['+', '-']) for _ in range(n)]

# 根据难度选择操作集
def pick_ops_set(level: int) -> List[str]:
    base = ['AND', 'OR', 'NOT']
    # 难度高时更大概率引入 XOR
    if level >= 3:
        if random.random() < 0.7:
            base.append('XOR')
    else:
        if random.random() < 0.3:
            base.append('XOR')
    return base

# ------------------------
# 两输入逻辑门
# ------------------------
def _gate_func(gate_type: str):
    gt = str(gate_type).upper()
    if gt == 'AND':
        return lambda a, b: a and b
    if gt == 'OR':
        return lambda a, b: a or b
    if gt == 'NAND':
        return lambda a, b: not (a and b)
    if gt == 'NOR':
        return lambda a, b: not (a or b)
    if gt == 'XOR':
        return lambda a, b: (a and (not b)) or ((not a) and b)
    if gt == 'XNOR':
        return lambda a, b: not ((a and (not b)) or ((not a) and b))
    # 默认回退 OR
    return lambda a, b: a or b

def truth_table_for_gate(gate_type: str) -> str:
    f = _gate_func(gate_type)
    rows = [
        '[' + ','.join(['-', '-', _pm(f(False, False))]) + ']',
        '[' + ','.join(['-', '+', _pm(f(False, True))]) + ']',
        '[' + ','.join(['+', '-', _pm(f(True, False))]) + ']',
        '[' + ','.join(['+', '+', _pm(f(True, True))]) + ']',
    ]
    header = '[I1,I2,O]'
    return '[[' + ';'.join([header] + rows) + ']]'

def gate_output(gate_type: str, i1: str, i2: str) -> str:
    f = _gate_func(gate_type)
    o = f(_bp(i1), _bp(i2))
    return '[[[{}]]]'.format(_pm(o))

# ------------------------
# 门网络：由输入取反、两输入门与输出取反组成
# ------------------------
def gen_gate_network_spec(gate_pool) -> Dict:
    gate = choice_from_list(gate_pool)
    pre1 = random.random() < 0.5
    pre2 = random.random() < 0.5
    post = random.random() < 0.5
    return {'mode': 'net', 'gate': gate, 'pre_not': [pre1, pre2], 'post_not': post}

def _eval_network(spec: Dict, a: bool, b: bool) -> bool:
    gate = spec.get('gate', 'OR')
    pre = spec.get('pre_not', [False, False])
    post = spec.get('post_not', False)
    a2 = (not a) if pre[0] else a
    b2 = (not b) if pre[1] else b
    f = _gate_func(gate)
    o = f(a2, b2)
    if post:
        o = not o
    return o

def truth_table_for_network(spec: Dict) -> str:
    rows = [
        '[' + ','.join(['-', '-', _pm(_eval_network(spec, False, False))]) + ']',
        '[' + ','.join(['-', '+', _pm(_eval_network(spec, False, True))]) + ']',
        '[' + ','.join(['+', '-', _pm(_eval_network(spec, True, False))]) + ']',
        '[' + ','.join(['+', '+', _pm(_eval_network(spec, True, True))]) + ']',
    ]
    header = '[I1,I2,O]'
    return '[[' + ';'.join([header] + rows) + ']]'

def net_output(spec: Dict, i1: str, i2: str) -> str:
    o = _eval_network(spec, _bp(i1), _bp(i2))
    return '[[[{}]]]'.format(_pm(o))

def _gate_name_cn(gt: str) -> str:
    m = {
        'AND': '与',
        'OR': '或',
        'NAND': '非与',
        'NOR': '非或',
        'XOR': '异或',
        'XNOR': '同或'
    }
    return m.get(str(gt).upper(), '或')

def network_desc_cn(spec: Dict) -> str:
    pre = spec.get('pre_not', [False, False])
    gate = _gate_name_cn(spec.get('gate', 'OR'))
    post = spec.get('post_not', False)
    s1 = 'I1加非' if pre[0] else 'I1不变'
    s2 = 'I2加非' if pre[1] else 'I2不变'
    s3 = '并对输出再取非' if post else '直接作为输出'
    return f'{s1} 与 {s2} 后通过{gate}门 {s3}'

# ------------------------
# 答案字符串规范化
# ------------------------
def _sanitize_tt(s: str) -> str:
    if not isinstance(s, str):
        return s
    t = s.strip()
    if t.startswith('[[['):
        t = '[[' + t[3:]
    t = t.replace(']];', '];')
    while t.endswith(']]]]'):
        t = t[:-2]
    return t

def truth_table_for_q1(mode: str, gate_type: str, net_spec: Dict) -> str:
    if str(mode) == 'gate':
        s = truth_table_for_gate(gate_type)
    else:
        s = truth_table_for_network(net_spec)
    s2 = _sanitize_tt(s)
    if not validate_tt_q1(s2):
        s2 = truth_table_for_gate(gate_type) if str(mode) == 'gate' else truth_table_for_network(net_spec)
    return s2

def output_for_q3(mode: str, gate_type: str, net_spec: Dict, i1: str, i2: str) -> str:
    if str(mode) == 'gate':
        return gate_output(gate_type, i1, i2)
    return net_output(net_spec, i1, i2)

# ------------------------
# 表达式解析与生成
# ------------------------
class _ExprParser:
    def __init__(self, s: str, vars_set: set):
        # 允许包含空格，解析前先去掉
        self.s = s.replace(' ', '')
        self.i = 0
        self.n = len(self.s)
        self.vars = vars_set

    def parse(self, env: dict) -> bool:
        val = self._parse_or(env)
        self._skip_spaces()
        if self.i != self.n:
            raise ValueError('表达式未完整解析')
        return val

    def _skip_spaces(self):
        # 保留，以便未来需要兼容含空白的表达式
        while self.i < self.n and self.s[self.i].isspace():
            self.i += 1

    def _peek(self) -> str:
        return self.s[self.i] if self.i < self.n else ''

    def _eat(self, ch: str) -> bool:
        if self._peek() == ch:
            self.i += 1
            return True
        return False

    def _parse_or(self, env: dict) -> bool:
        val = self._parse_xor(env)
        while self._eat('∨'):
            rhs = self._parse_xor(env)
            val = val or rhs
        return val

    def _parse_xor(self, env: dict) -> bool:
        val = self._parse_and(env)
        while self._eat('⊕'):
            rhs = self._parse_and(env)
            val = (val and (not rhs)) or ((not val) and rhs)
        return val

    def _parse_and(self, env: dict) -> bool:
        val = self._parse_not(env)
        while self._eat('∧'):
            rhs = self._parse_not(env)
            val = val and rhs
        return val

    def _parse_not(self, env: dict) -> bool:
        if self._eat('¬'):
            return not self._parse_not(env)
        return self._parse_atom(env)

    def _parse_atom(self, env: dict) -> bool:
        if self._eat('('):
            val = self._parse_or(env)
            if not self._eat(')'):
                raise ValueError('缺少右括号')
            return val
        ch = self._peek()
        if not ch:
            raise ValueError('意外结束')
        if ch in self.vars:
            self.i += 1
            return bool(env[ch])
        raise ValueError(f'非法符号 {ch}')

def _eval_expr(expr: str, var_names: List[str], assignment: List[str]) -> bool:
    if len(assignment) != len(var_names):
        raise ValueError('赋值长度与变量数量不一致')
    env = {v: _bp(val) for v, val in zip(var_names, assignment)}
    parser = _ExprParser(expr, set(var_names))
    return parser.parse(env)

def expr_output(expr: str, var_names: List[str], assignment: List[str]) -> str:
    val = _eval_expr(expr, var_names, assignment)
    return '[[[{}]]]'.format(_pm(val))

def _all_assignments(var_names: List[str]) -> List[List[str]]:
    n = len(var_names)
    res = []
    for idx in range(1 << n):
        asg = []
        for k in range(n - 1, -1, -1):
            bit = (idx >> k) & 1
            asg.append(_pm(bit == 1))
        res.append(asg)
    return res

def truth_table_for_expr(expr: str, var_names: List[str]) -> str:
    n = len(var_names)
    header = '[' + ','.join(var_names + ['O']) + ']'
    rows = []
    for asg in _all_assignments(var_names):
        val = _pm(_eval_expr(expr, var_names, asg))
        rows.append('[' + ','.join(asg + [val]) + ']')
    return '[[' + ';'.join([header] + rows) + ']]'

def first_k_satisfying_assignments(expr: str, var_names: List[str], target: str, k: int) -> str:
    ass = _all_assignments(var_names)
    if target not in ['+', '-']:
        target = '+'
    want = target == '+'
    sat = []
    for a in ass:
        if _eval_expr(expr, var_names, a) == want:
            sat.append(a)
    k = max(1, min(k, len(sat))) if len(sat) > 0 else 0
    rows = ['[' + ','.join(r) + ']' for r in sat[:k]]
    return '[[' + ';'.join(rows) + ']]'

def choose_target_and_k(expr: str, var_names: List[str], k_upper: int):
    ass = _all_assignments(var_names)
    true_list = []
    false_list = []
    for a in ass:
        if _eval_expr(expr, var_names, a):
            true_list.append(a)
        else:
            false_list.append(a)
    target = choice_from_list(['+', '-'])
    sat_list = true_list if target == '+' else false_list
    if len(sat_list) == 0:
        target = '+' if target == '-' else '-'
        sat_list = true_list if target == '+' else false_list
    k = random.randint(1, max(1, min(k_upper, len(sat_list)))) if len(sat_list) > 0 else 0
    return (target, k)

# ------------------------
# 表达式生成：确保非平凡且至少使用两个不同变量
# ------------------------
def _gen_expr_rec(vars_list: List[str], depth: int, ops_set: List[str]) -> str:
    if depth <= 1:
        v = choice_from_list(vars_list)
        if 'NOT' in ops_set and random.random() < 0.5:
            return '¬' + v
        return v
    bin_ops = [op for op in ops_set if op in ('AND', 'OR', 'XOR')]
    if not bin_ops:
        return '¬' + _gen_expr_rec(vars_list, depth - 1, ops_set)
    op = choice_from_list(bin_ops)
    left = _gen_expr_rec(vars_list, depth - 1, ops_set)
    right = _gen_expr_rec(vars_list, depth - 1, ops_set)
    if 'NOT' in ops_set and random.random() < 0.3:
        left = '¬(' + left + ')'
    if 'NOT' in ops_set and random.random() < 0.3:
        right = '¬(' + right + ')'
    sym = {'AND': '∧', 'OR': '∨', 'XOR': '⊕'}[op]
    return '(' + left + sym + right + ')'

def _expr_uses_at_least_two_vars(expr: str, var_names: List[str]) -> bool:
    count = 0
    for v in var_names:
        if v in expr:
            count += 1
    return count >= 2

def _expr_is_nontrivial(expr: str, var_names: List[str]) -> bool:
    vals = set()
    for a in _all_assignments(var_names):
        vals.add(_eval_expr(expr, var_names, a))
        if len(vals) > 1:
            return True
    return False

def gen_random_expr(var_names: List[str], depth: int, ops_set: List[str]) -> str:
    for _ in range(50):
        expr = _gen_expr_rec(var_names, depth, ops_set)
        if _expr_uses_at_least_two_vars(expr, var_names) and _expr_is_nontrivial(expr, var_names):
            return expr
    if len(var_names) >= 2:
        return '(' + var_names[0] + '∧¬' + var_names[1] + ')'
    return '¬' + var_names[0]

def _equiv_expr(e1: str, e2: str, var_names: List[str]) -> bool:
    for a in _all_assignments(var_names):
        if _eval_expr(e1, var_names, a) != _eval_expr(e2, var_names, a):
            return False
    return True

def gen_random_expr_distinct(var_names: List[str], depth: int, ops_set: List[str], expr_to_avoid: str) -> str:
    for _ in range(100):
        cand = gen_random_expr(var_names, depth, ops_set)
        if not _equiv_expr(cand, expr_to_avoid, var_names):
            return cand
    # 兜底：强行构造一个和 expr_to_avoid 不等价的式子
    if len(var_names) >= 2:
        base1 = '(' + var_names[0] + '⊕' + var_names[1] + ')'
        base2 = '(' + var_names[0] + '∧' + var_names[1] + ')'
        if not _equiv_expr(base1, expr_to_avoid, var_names):
            return base1
        if not _equiv_expr(base2, expr_to_avoid, var_names):
            return base2
    ne = '¬(' + expr_to_avoid + ')'
    return ne

def pretty_expr_cn(expr: str, style: str) -> str:
    if str(style) == 'math':
        s = expr
        s = s.replace('¬', '非')
        s = s.replace('∧', ' 与 ')
        s = s.replace('∨', ' 或 ')
        s = s.replace('⊕', ' 异或 ')
        return s
    return expr

# ------------------------
# 泛化扩展：组合电路
# ------------------------
def choose_i1_i2(var_names: List[str]) -> List[str]:
    if len(var_names) < 2:
        raise ValueError('需要至少两个变量来映射 I1 与 I2')
    a, b = random.sample(list(var_names), 2)
    return [a, b]

def _eval_gate_or_net(mode: str, gate_type: str, net_spec: Dict, a: bool, b: bool) -> bool:
    if str(mode) == 'gate':
        f = _gate_func(gate_type)
        return f(a, b)
    return _eval_network(net_spec, a, b)

def combined_truth_table(expr: str,
                         var_names: List[str],
                         pair: List[str],
                         mode: str,
                         gate_type: str,
                         net_spec: Dict,
                         pre_not_e1: bool,
                         post_not: bool,
                         comb_op: str) -> str:
    if len(pair) != 2:
        raise ValueError('I1/I2 映射必须包含两个变量名')
    i1_name, i2_name = pair[0], pair[1]
    header = '[' + ','.join(var_names + ['OC']) + ']'
    rows = []
    for a in _all_assignments(var_names):
        env = {v: _bp(val) for v, val in zip(var_names, a)}
        e1 = _eval_expr(expr, var_names, a)
        if pre_not_e1:
            e1 = not e1
        g = _eval_gate_or_net(mode, gate_type, net_spec, env[i1_name], env[i2_name])
        if str(comb_op).upper() == 'XOR':
            oc = (e1 and (not g)) or ((not e1) and g)
        else:
            oc = not ((e1 and (not g)) or ((not e1) and g))
        if post_not:
            oc = not oc
        rows.append('[' + ','.join(a + [_pm(oc)]) + ']')
    return '[[' + ';'.join([header] + rows) + ']]'

def combined_desc_cn(pre_not_e1: bool,
                     post_not: bool,
                     comb_op: str,
                     mode: str,
                     gate_type: str,
                     net_spec: Dict,
                     i1_name: str,
                     i2_name: str) -> str:
    gdesc = f'单个{_gate_name_cn(gate_type)}门' if str(mode) == 'gate' else network_desc_cn(net_spec)
    part1 = '对 E1 先取非' if pre_not_e1 else 'E1 直接输出'
    op_cn = '异或' if str(comb_op).upper() == 'XOR' else '同或'
    tail = '再对结果取非' if post_not else '结果不再取非'
    return f'将 {i1_name} 与 {i2_name} 输入到 {gdesc} 得到 G 将 {part1} 与 G 进行{op_cn} {tail} 得组合输出 OC'

def verify_instance_uniqueness(var_names: List[str],
                               expr: str,
                               pair: List[str],
                               mode: str,
                               gate_type: str,
                               net_spec: Dict,
                               pre_not_e1: bool,
                               post_not: bool,
                               comb_op: str) -> bool:
    try:
        i1_name, i2_name = pair[0], pair[1]
    except Exception:
        return False
    oc_vals = []
    e1_vals = []
    ne1_vals = []
    g_vals = []
    for a in _all_assignments(var_names):
        env = {v: _bp(val) for v, val in zip(var_names, a)}
        e1 = _eval_expr(expr, var_names, a)
        e1p = (not e1) if pre_not_e1 else e1
        g = _eval_gate_or_net(mode, gate_type, net_spec, env[i1_name], env[i2_name])
        if str(comb_op).upper() == 'XOR':
            oc = (e1p and (not g)) or ((not e1p) and g)
        else:
            oc = not ((e1p and (not g)) or ((not e1p) and g))
        if post_not:
            oc = not oc
        oc_vals.append(oc)
        e1_vals.append(e1)
        ne1_vals.append(not e1)
        g_vals.append(g)
    # 不允许退化为常量或等同于某一分量
    if len(set(oc_vals)) < 2:
        return False
    same_e1 = all(oc_vals[i] == e1_vals[i] for i in range(len(oc_vals)))
    same_ne1 = all(oc_vals[i] == ne1_vals[i] for i in range(len(oc_vals)))
    same_g = all(oc_vals[i] == g_vals[i] for i in range(len(oc_vals)))
    if same_e1 or same_ne1 or same_g:
        return False
    return True

# ------------------------
# 新增：差异计数与校验
# ------------------------
def mismatch_count(e1: str, e2: str, var_names: List[str]) -> int:
    cnt = 0
    for a in _all_assignments(var_names):
        if _eval_expr(e1, var_names, a) != _eval_expr(e2, var_names, a):
            cnt += 1
    return cnt

def mismatch_e1_vs_g(expr: str,
                     var_names: List[str],
                     mode: str,
                     gate_type: str,
                     net_spec: Dict,
                     i1_name: str,
                     i2_name: str) -> int:
    cnt = 0
    for a in _all_assignments(var_names):
        env = {v: _bp(val) for v, val in zip(var_names, a)}
        e1 = _eval_expr(expr, var_names, a)
        g = _eval_gate_or_net(mode, gate_type, net_spec, env[i1_name], env[i2_name])
        if e1 != g:
            cnt += 1
    return cnt

def validate_nonneg_int(s) -> bool:
    # 既支持字符串也支持整数/可转换类型
    if isinstance(s, int):
        return s >= 0
    if isinstance(s, float):
        # 浮点数仅在为非负整数值时通过
        return s >= 0 and float(s).is_integer()
    if isinstance(s, str):
        t = s.strip()
        if t == '':
            return False
        return all(ch.isdigit() for ch in t)
    # 其他类型尽量转为字符串再校验
    try:
        t = str(s).strip()
        if t == '':
            return False
        return all(ch.isdigit() for ch in t)
    except Exception:
        return False

# ------------------------
# 答案格式校验（增强版：严格检查行序与去重）
# ------------------------
def _split_outer(s: str) -> List[str]:
    if not isinstance(s, str):
        return []
    st = s.strip()
    if not (st.startswith('[[') and st.endswith(']]')):
        return []
    inner = st[2:-2]
    if inner == '':
        return []
    parts = inner.split(';')
    for p in parts:
        p2 = p.strip()
        if not (p2.startswith('[') and p2.endswith(']')):
            return []
    return [p.strip() for p in parts]

def _parse_row(row: str) -> List[str]:
    cont = row.strip()[1:-1]
    if cont == '':
        return []
    return [x.strip() for x in cont.split(',') if x.strip() != '']

def _expected_assignments(var_names: List[str]) -> List[List[str]]:
    return _all_assignments(var_names)

def _expected_i1_i2() -> List[List[str]]:
    return [['-', '-'], ['-', '+'], ['+', '-'], ['+', '+']]

def _lex_key(row_vals: List[str]) -> Tuple[int, ...]:
    # - < + ，返回字典序键
    m = {'-': 0, '+': 1}
    return tuple(m.get(x, -1) for x in row_vals)

def validate_tt_q1(ans: str) -> bool:
    parts = _split_outer(ans)
    if not parts:
        return False
    if parts[0] != '[I1,I2,O]':
        return False
    if len(parts) != 5:
        return False
    rows = [_parse_row(r) for r in parts[1:]]
    if any(len(r) != 3 for r in rows):
        return False
    valid = {'+', '-'}
    for r in rows:
        if (r[0] not in valid) or (r[1] not in valid) or (r[2] not in valid):
            return False
    # 严格检查字典序
    exp = _expected_i1_i2()
    for i in range(4):
        if rows[i][0] != exp[i][0] or rows[i][1] != exp[i][1]:
            return False
    return True

def validate_tt_expr(ans: str, var_names: List[str]) -> bool:
    parts = _split_outer(ans)
    if not parts:
        return False
    header = '[' + ','.join(var_names + ['O']) + ']'
    if parts[0] != header:
        return False
    n = len(var_names)
    if len(parts) != (1 << n) + 1:
        return False
    rows = [_parse_row(r) for r in parts[1:]]
    valid = {'+', '-'}
    for r in rows:
        if len(r) != n + 1:
            return False
        for i in range(n):
            if r[i] not in valid:
                return False
        if r[-1] not in valid:
            return False
    # 严格检查字典序（按变量顺序，- < +）
    exp = _expected_assignments(var_names)
    for i in range(1 << n):
        if rows[i][:n] != exp[i]:
            return False
    return True

def validate_tt_with_last_col(ans: str, var_names: List[str], last_label: str) -> bool:
    parts = _split_outer(ans)
    if not parts:
        return False
    header = '[' + ','.join(var_names + [last_label]) + ']'
    if parts[0] != header:
        return False
    n = len(var_names)
    if len(parts) != (1 << n) + 1:
        return False
    rows = [_parse_row(r) for r in parts[1:]]
    valid = {'+', '-'}
    for r in rows:
        if len(r) != n + 1:
            return False
        for i in range(n):
            if r[i] not in valid:
                return False
        if r[-1] not in valid:
            return False
    exp = _expected_assignments(var_names)
    for i in range(1 << n):
        if rows[i][:n] != exp[i]:
            return False
    return True

def validate_cell(ans: str) -> bool:
    parts = _split_outer(ans)
    if not parts:
        return False
    if len(parts) != 1:
        return False
    r = _parse_row(parts[0])
    return len(r) == 1 and r[0] in {'+', '-'}

def validate_k_rows(ans: str, n_vars: int, k: int) -> bool:
    parts = _split_outer(ans)
    if parts is None:
        return False
    rows = [_parse_row(r) for r in parts] if parts else []
    valid = {'+', '-'}
    if any(len(r) != n_vars for r in rows):
        return False
    for r in rows:
        if any(x not in valid for x in r):
            return False
    # 检查行序递增与去重
    keys = [_lex_key(r) for r in rows]
    if any(any(v < 0 for v in key) for key in keys):
        return False
    if len(set(keys)) != len(keys):
        return False
    for i in range(1, len(keys)):
        if keys[i-1] >= keys[i]:
            return False
    # 行数限制
    if not (0 <= len(rows) <= min(k, (1 << n_vars))):
        return False
    return True