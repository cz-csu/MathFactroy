# logic_2_0.py
# 自定义运算符与解析器，支持 !, &, |, >, = 的解析、等价替换、求值与随机实例生成
from typing import List, Tuple, Dict, Any
import random
import time

# ----------------------------
# AST 结构与解析/打印
# ----------------------------
class Node:
    def __init__(self, kind: str, value=None, children: List['Node']=None):
        self.kind = kind  # 'var','const','not','and','or','imp','eq'
        self.value = value
        self.children = children or []

    def __repr__(self):
        if self.kind in ('var', 'const'):
            return f"{self.kind}:{self.value}"
        return f"{self.kind}({', '.join(repr(c) for c in self.children)})"

def _tokenize(s: str) -> List[str]:
    s = s.replace(' ', '')
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in '()!&|>=':
            tokens.append(c)
            i += 1
        elif c in '01':
            tokens.append(c)
            i += 1
        elif c.isalpha():
            j = i
            while j < len(s) and s[j].isalpha():
                j += 1
            tokens.append(s[i:j])
            i = j
        else:
            i += 1
    return tokens

def _parse(tokens: List[str]) -> Node:
    pos = 0
    def peek():
        return tokens[pos] if pos < len(tokens) else None
    def eat(t=None):
        nonlocal pos
        cur = peek()
        if t is not None and cur != t:
            raise ValueError(f"Expected {t}, got {cur}")
        pos += 1
        return cur
    def parse_atom():
        cur = peek()
        if cur == '!':
            eat('!')
            return Node('not', children=[parse_atom()])
        elif cur == '(':
            eat('(')
            node = parse_eq()
            if peek() != ')':
                raise ValueError("Missing )")
            eat(')')
            return node
        elif cur in ('0','1'):
            eat(cur)
            return Node('const', value=cur)
        elif cur is not None and cur.isalpha():
            name = eat()
            return Node('var', value=name)
        else:
            raise ValueError(f"Unexpected token {cur}")
    def parse_and():
        node = parse_atom()
        while peek() == '&':
            eat('&')
            node = Node('and', children=[node, parse_atom()])
        return node
    def parse_or():
        node = parse_and()
        while peek() == '|':
            eat('|')
            node = Node('or', children=[node, parse_and()])
        return node
    def parse_imp():
        node = parse_or()
        # 右结合
        while peek() == '>':
            eat('>')
            node = Node('imp', children=[node, parse_imp()])
        return node
    def parse_eq():
        node = parse_imp()
        # 右结合
        while peek() == '=':
            eat('=')
            node = Node('eq', children=[node, parse_eq()])
        return node
    ast = parse_eq()
    if pos != len(tokens):
        raise ValueError("Extra tokens")
    return ast

def _to_pure(ast: Node) -> Node:
    k = ast.kind
    if k in ('var','const'):
        return ast
    if k == 'not':
        return Node('not', children=[_to_pure(ast.children[0])])
    if k == 'and':
        return Node('and', children=[_to_pure(ast.children[0]), _to_pure(ast.children[1])])
    if k == 'or':
        return Node('or', children=[_to_pure(ast.children[0]), _to_pure(ast.children[1])])
    if k == 'imp':
        A = _to_pure(ast.children[0])
        B = _to_pure(ast.children[1])
        return Node('or', children=[Node('not', children=[A]), B])
    if k == 'eq':
        A = _to_pure(ast.children[0])
        B = _to_pure(ast.children[1])
        left = Node('or', children=[Node('not', children=[A]), B])
        right = Node('or', children=[Node('not', children=[B]), A])
        return Node('and', children=[left, right])
    return ast

# 打印为仅含 !,&,| 的字符串（最小括号）
_prec_pure = {'not':3,'and':2,'or':1,'var':4,'const':4}
def _to_string_pure(ast: Node) -> str:
    k = ast.kind
    if k == 'var':
        return ast.value
    if k == 'const':
        return ast.value
    if k == 'not':
        s = _to_string_pure(ast.children[0])
        if _prec_pure.get(ast.children[0].kind, 0) < _prec_pure['not']:
            s = f"({s})"
        return f"!{s}"
    if k in ('and','or'):
        op = '&' if k == 'and' else '|'
        l, r = ast.children
        ls = _to_string_pure(l)
        rs = _to_string_pure(r)
        if _prec_pure.get(l.kind,0) < _prec_pure[k]:
            ls = f"({ls})"
        if _prec_pure.get(r.kind,0) < _prec_pure[k]:
            rs = f"({rs})"
        return f"{ls}{op}{rs}"
    # 若含 imp/eq，先转纯
    return _to_string_pure(_to_pure(ast))

# 打印包含 >,= 的原始字符串（用于展示原式）
_prec_raw = {'not':4,'and':3,'or':2,'imp':1,'eq':0,'var':5,'const':5}
def _to_string_raw(ast: Node) -> str:
    k = ast.kind
    if k == 'var':
        return ast.value
    if k == 'const':
        return ast.value
    if k == 'not':
        s = _to_string_raw(ast.children[0])
        if _prec_raw.get(ast.children[0].kind,0) < _prec_raw['not']:
            s = f"({s})"
        return f"!{s}"
    if k in ('and','or','imp','eq'):
        op = {'and':'&','or':'|','imp':'>','eq':'='}[k]
        l, r = ast.children
        ls = _to_string_raw(l)
        rs = _to_string_raw(r)
        if _prec_raw.get(l.kind,0) < _prec_raw[k]:
            ls = f"({ls})"
        if _prec_raw.get(r.kind,0) <= _prec_raw[k]:
            rs = f"({rs})"
        return f"{ls}{op}{rs}"
    return _to_string_raw(_to_pure(ast))

def _eval_pure(ast: Node, env: Dict[str,bool]) -> bool:
    k = ast.kind
    if k == 'var':
        return bool(env.get(ast.value, False))
    if k == 'const':
        return ast.value == '1'
    if k == 'not':
        return not _eval_pure(ast.children[0], env)
    if k == 'and':
        return _eval_pure(ast.children[0], env) and _eval_pure(ast.children[1], env)
    if k == 'or':
        return _eval_pure(ast.children[0], env) or _eval_pure(ast.children[1], env)
    return _eval_pure(_to_pure(ast), env)

# ----------------------------
# 随机表达式生成与多样化
# ----------------------------
def gen_var_names(n: int) -> List[str]:
    base = ['p','q','r','s','t']
    return base[:max(1, min(n, len(base)))]

def pick_cities(k: int) -> List[str]:
    pool = ['Shanghai','Suzhou','Hangzhou','Nanjing','Wuhan','Chengdu','Shenzhen','Guangzhou','Tianjin','XiAn','Chongqing','Harbin']
    return random.sample(pool, k)

def gen_person_labels(k: int) -> List[str]:
    pools = [
        ['A','B','C','D','E'],
        ['Ann','Bob','Chen','Dina','Evan'],
        ['First','Second','Third','Fourth','Fifth'],
        ['Alpha','Beta','Gamma','Delta','Epsilon'],
        ['Red','Blue','Green','Yellow','Purple']
    ]
    labels = random.choice(pools)
    return labels[:k]

def glossary_text() -> str:
    return '变量限 p q r 表达式类小问答案仅允许使用 ! & | 可使用括号 且不得包含空格 常量 0 与 1 在题干与规范析取范式中允许 蕴含与等价只会出现在题干或判等题的被判断式中 符号分别为 > 与 ='

def _rand_leaf(var_names: List[str]) -> Node:
    typ = random.choice(['var','const','var','var'])
    if typ == 'var':
        return Node('var', value=random.choice(var_names))
    else:
        return Node('const', value=random.choice(['0','1']))

def _rand_unary(child: Node) -> Node:
    if random.random() < 0.4:
        return Node('not', children=[child])
    return child

def _rand_internal_op() -> str:
    return random.choices(['imp','eq','and','or'], weights=[4,3,2,2], k=1)[0]

def _rand_bool_tree(var_names: List[str], depth: int) -> Node:
    if depth <= 1:
        return _rand_unary(_rand_leaf(var_names))
    left = _rand_bool_tree(var_names, depth-1)
    right = _rand_bool_tree(var_names, depth-1 if random.random()<0.7 else depth-2 if depth>2 else 1)
    op = _rand_internal_op()
    return _rand_unary(Node(op, children=[left, right]))

def _contains_imp_or_eq(ast: Node) -> bool:
    if ast.kind in ('imp','eq'):
        return True
    return any(_contains_imp_or_eq(c) for c in ast.children)

def gen_imp_expr(var_names: List[str], depth: int) -> str:
    for _ in range(200):
        ast = _rand_bool_tree(var_names, max(2, depth))
        if _contains_imp_or_eq(ast):
            return _to_string_raw(ast)
    vs = var_names[:]
    while len(vs) < 3:
        vs.append(vs[0])
    x,y,z = vs[0], vs[1], vs[2]
    return f"({x}>{y})>{z}"

def gen_assoc_pair(var_names: List[str]) -> Tuple[str, str]:
    op = random.choice(['imp','and','or','eq'])
    vs = random.sample(var_names, min(3, len(var_names)))
    while len(vs) < 3:
        vs.append(var_names[0])
    x,y,z = vs[0], vs[1], vs[2]
    if op == 'imp':
        return f"({x}>{y})>{z}", f"{x}>({y}>{z})"
    if op == 'and':
        return f"({x}&{y})&{z}", f"{x}&({y}&{z})"
    if op == 'or':
        return f"({x}|{y})|{z}", f"{x}|({y}|{z})"
    return f"({x}={y})={z}", f"{x}=({y}={z})"

def gen_assoc_e1(var_names: List[str]) -> str:
    e1, _ = gen_assoc_pair(var_names)
    return e1

def gen_assoc_e2(var_names: List[str]) -> str:
    _, e2 = gen_assoc_pair(var_names)
    return e2

# ----------------------------
# 基础等价操作
# ----------------------------
def remove_implication(expr: str) -> str:
    ast = _parse(_tokenize(expr))
    pure = _to_pure(ast)
    s = _to_string_pure(pure)
    return f"[[{s}]]"

def _vars_order(var_names: List[str]) -> List[str]:
    order = ['p','q','r','s','t']
    return [v for v in order if v in var_names]

def _all_assignments(var_names: List[str]) -> List[Dict[str,bool]]:
    arr = []
    n = len(var_names)
    for mask in range(1<<n):
        env = {}
        for i, v in enumerate(var_names):
            env[v] = bool((mask>>i) & 1)
        arr.append(env)
    return arr

def equiv_judge(e1: str, e2: str, var_names: List[str]) -> str:
    vars_ord = _vars_order(var_names)
    a1 = _to_pure(_parse(_tokenize(e1)))
    a2 = _to_pure(_parse(_tokenize(e2)))
    eq = True
    for env in _all_assignments(vars_ord):
        if _eval_pure(a1, env) != _eval_pure(a2, env):
            eq = False
            break
    return '[[A]]' if eq else '[[B]]'

# ----------------------------
# 规范化 DNF（仅 0/1 或 变量/非变量项的析取）
# ----------------------------
def _canonical_dnf(expr: str, var_names: List[str]) -> str:
    vars_ord = _vars_order(var_names)
    ast = _to_pure(_parse(_tokenize(expr)))
    all_env = _all_assignments(vars_ord)
    ones = []
    for env in all_env:
        val = _eval_pure(ast, env)
        if val:
            ones.append(env)
    if len(ones) == 0:
        return '0'
    if len(ones) == len(all_env):
        return '1'
    minterms = []
    for env in ones:
        lits = []
        for v in vars_ord:
            lits.append(v if env[v] else f"!{v}")
        minterms.append('&'.join(lits))
    minterms.sort()
    return '|'.join(minterms)

def gen_simplify_pair(var_names: List[str], depth: int) -> Tuple[str,str]:
    e1 = gen_imp_expr(var_names, depth)
    e2 = gen_imp_expr(var_names, depth)
    return e1, e2

def simplify_pair_canonical(e1: str, e2: str, var_names: List[str]) -> str:
    s1 = _canonical_dnf(e1, var_names)
    s2 = _canonical_dnf(e2, var_names)
    return f"[[{s1}];[{s2}]]"

# ----------------------------
# 等价判断题（两条）
# ----------------------------
def _tpl_valid_pair(var_names: List[str]) -> Tuple[str,str]:
    x = var_names[0]
    y = var_names[1] if len(var_names)>1 else var_names[0]
    z = var_names[2] if len(var_names)>2 else var_names[0]
    valids = [
        (f"{x}", f"({x}&{y})|({x}&!{y})"),
        (f"{x}|{y}", f"({x}&{y})|({x}&!{y})|(!{x}&{y})"),
        (f"{x}&({y}|{z})", f"({x}&{y})|({x}&{z})"),
        (f"{x}|({y}&{z})", f"({x}|{y})&({x}|{z})"),
        (f"!({x}&{y})", f"!{x}|!{y}"),
        (f"!({x}|{y})", f"!{x}&!{y}"),
        (f"{x}|0", f"{x}"),
        (f"{x}&1", f"{x}")
    ]
    return random.choice(valids)

def _tpl_invalid_pair(var_names: List[str]) -> Tuple[str,str]:
    x = var_names[0]
    y = var_names[1] if len(var_names)>1 else var_names[0]
    z = var_names[2] if len(var_names)>2 else var_names[0]
    invalids = [
        (f"{x}&({y}|{z})", f"({x}&{y})|{z}"),
        (f"{x}|{y}", f"{x}&{y}"),
        (f"{x}", f"{y}"),
        (f"!({x}&{y})", f"!{x}&{y}"),
        (f"{x}", f"{x}|{y}")
    ]
    return random.choice(invalids)

def gen_eq_pair_valid(var_names: List[str]) -> Tuple[str,str]:
    return _tpl_valid_pair(var_names)

def gen_eq_pair_invalid(var_names: List[str]) -> Tuple[str,str]:
    return _tpl_invalid_pair(var_names)

def _is_tautology(l: str, r: str, var_names: List[str]) -> bool:
    a = _to_pure(_parse(_tokenize(l)))
    b = _to_pure(_parse(_tokenize(r)))
    vars_ord = _vars_order(var_names)
    for env in _all_assignments(vars_ord):
        if _eval_pure(a, env) != _eval_pure(b, env):
            return False
    return True

def validate_eqs(eq1_lhs: str, eq1_rhs: str, eq2_lhs: str, eq2_rhs: str, var_names: List[str]) -> str:
    v1 = _is_tautology(eq1_lhs, eq1_rhs, var_names)
    v2 = _is_tautology(eq2_lhs, eq2_rhs, var_names)
    s1 = 'A' if v1 else 'B'
    s2 = 'A' if v2 else 'B'
    return f"[[{s1}];[{s2}]]"

# ----------------------------
# 三人陈述场景与唯一性验证
# ----------------------------
def _lit_eval(lit: str, env: Dict[str,bool]) -> bool:
    if lit.startswith('!'):
        return not env[lit[1:]]
    return env[lit]

def _random_two_literals(var_names: List[str]) -> Tuple[str,str]:
    lits = []
    for v in var_names:
        lits.append(v)
        lits.append(f"!{v}")
    l1 = random.choice(lits)
    lits2 = [x for x in lits if x != l1]
    l2 = random.choice(lits2)
    return l1, l2

def _one_hot_assignments(var_names: List[str]) -> List[Dict[str,bool]]:
    base = var_names[:3]
    res = []
    for i in range(len(base)):
        env = {v: False for v in base}
        env[base[i]] = True
        res.append(env)
    return res

def _neg_count(lit: str) -> int:
    return 1 if lit.startswith('!') else 0

def compute_extra_clues(scn: Dict[str,Any]) -> Dict[str,int]:
    persons = scn['persons']
    env = scn['solution_env']
    first_true = 0
    second_true = 0
    neg_total = 0
    for person in persons:
        l1, l2 = scn['clauses'][person]
        if _lit_eval(l1, env): first_true += 1
        if _lit_eval(l2, env): second_true += 1
        neg_total += _neg_count(l1) + _neg_count(l2)
    return {
        'first_true_count': first_true,
        'second_true_count': second_true,
        'negations_total': neg_total
    }

def format_extra_clues_text(scn: Dict[str,Any]) -> str:
    clues = compute_extra_clues(scn)
    return f"first clauses true count {clues['first_true_count']} second clauses true count {clues['second_true_count']} total negations {clues['negations_total']}"

def clue_counts(scn: Dict[str,Any]) -> str:
    clues = compute_extra_clues(scn)
    return f"[[{clues['first_true_count']}];[{clues['second_true_count']}];[{clues['negations_total']}]]"

def verify_unique_scenario(scn: Dict[str,Any]) -> bool:
    persons = scn['persons']
    var_names = scn['var_names']
    target_clues = compute_extra_clues(scn)
    count = 0
    for env in _one_hot_assignments(var_names):
        counts = []
        for person in persons:
            c1, c2 = scn['clauses'][person]
            cnt = int(_lit_eval(c1, env)) + int(_lit_eval(c2, env))
            counts.append(cnt)
        if sorted(counts) == [0,1,2]:
            clues_tmp = {
                'first_true_count': 0,
                'second_true_count': 0,
                'negations_total': 0
            }
            for person in persons:
                l1, l2 = scn['clauses'][person]
                if _lit_eval(l1, env): clues_tmp['first_true_count'] += 1
                if _lit_eval(l2, env): clues_tmp['second_true_count'] += 1
                clues_tmp['negations_total'] += _neg_count(l1) + _neg_count(l2)
            if clues_tmp == target_clues:
                count += 1
    return count == 1

def gen_statements_scenario(var_names: List[str], cities: List[str], persons: List[str]) -> Dict[str,Any]:
    assert len(var_names) >= 3 and len(cities) == 3 and len(persons) == 3
    mapping = {var_names[0]: cities[0], var_names[1]: cities[1], var_names[2]: cities[2]}

    start_time = time.time()
    while True:
        if time.time() - start_time > 160.0:
            break
        clauses = {}
        for person in persons:
            l1, l2 = _random_two_literals(var_names[:3])
            if l1.startswith('!') and l1[1:] == l2:
                pool = [x for x in [v for v in var_names[:3]] + [f"!{v}" for v in var_names[:3]] if x != l1 and x != l1[1:]]
                l2 = random.choice(pool)
            if l2.startswith('!') and l2[1:] == l1:
                pool = [x for x in [v for v in var_names[:3]] + [f"!{v}" for v in var_names[:3]] if x != l2 and x != l2[1:]]
                l1 = random.choice(pool)
            clauses[person] = (l1, l2)

        sats = []
        for env in _one_hot_assignments(var_names):
            counts = []
            for person in persons:
                c1, c2 = clauses[person]
                cnt = int(_lit_eval(c1, env)) + int(_lit_eval(c2, env))
                counts.append(cnt)
            if sorted(counts) == [0,1,2]:
                sats.append(env)
        if len(sats) == 1:
            env = sats[0]
            cls = {}
            for person in persons:
                c1, c2 = clauses[person]
                cnt = int(_lit_eval(c1, env)) + int(_lit_eval(c2, env))
                if cnt == 2:
                    cls['entirelycorrect'] = person
                elif cnt == 1:
                    cls['partiallycorrect'] = person
                else:
                    cls['entirelyincorrect'] = person
            city_solution = None
            for v, val in env.items():
                if val:
                    city_solution = mapping[v]
            scn = {
                'var_names': var_names[:3],
                'mapping': mapping,
                'persons': persons,
                'clauses': clauses,
                'solution_env': env,
                'solution_city': city_solution,
                'classification': cls
            }
            if verify_unique_scenario(scn):
                return scn
    clauses = {
        persons[0]: (f"!{var_names[0]}", var_names[1]),
        persons[1]: (var_names[0], f"!{var_names[1]}"),
        persons[2]: (f"!{var_names[1]}", f"!{var_names[2]}")
    }
    env = {var_names[0]: False, var_names[1]: True, var_names[2]: False}
    cls = {'entirelycorrect': persons[0], 'partiallycorrect': persons[2], 'entirelyincorrect': persons[1]}
    scn_fb = {
        'var_names': var_names[:3],
        'mapping': mapping,
        'persons': persons,
        'clauses': clauses,
        'solution_env': env,
        'solution_city': mapping[var_names[1]],
        'classification': cls
    }
    return scn_fb

def format_mapping_text(scn: Dict[str,Any]) -> str:
    items = []
    for v in scn['var_names']:
        items.append(f"{v}={scn['mapping'][v]}")
    return ', '.join(items)

def format_statements_text(scn: Dict[str,Any]) -> List[str]:
    txts = []
    persons = scn['persons']
    mp = scn['mapping']
    verb = random.choice(['says', 'claims', 'states', 'asserts'])
    def lit_to_text(lit: str) -> str:
        if lit.startswith('!'):
            return f"the origin is not {mp[lit[1:]]}"
        else:
            return f"the origin is {mp[lit]}"
    for person in persons:
        l1, l2 = scn['clauses'][person]
        txts.append(f"{person} {verb} {lit_to_text(l1)} and {lit_to_text(l2)}")
    return txts

def repr_statements_from_scenario(scn: Dict[str,Any]) -> str:
    arr = []
    for person in scn['persons']:
        l1, l2 = scn['clauses'][person]
        arr.append(f"{l1}&{l2}")
    return f"[[{arr[0]}];[{arr[1]}];[{arr[2]}]]"

def solve_scenario(scn: Dict[str,Any]) -> str:
    city = scn['solution_city']
    ec = scn['classification']['entirelycorrect']
    pc = scn['classification']['partiallycorrect']
    ei = scn['classification']['entirelyincorrect']
    return f"[[{city}];[entirelycorrect:{ec}];[partiallycorrect:{pc}];[entirelyincorrect:{ei}]]"