# logic_1_0.py
# -*- coding: utf-8 -*-
import random
import time
from typing import List, Dict, Tuple

# ---------------------------------------------------------
# Tokenizer and Parser for the given logic syntax
# Operators: ~, &, ||, =::>, =
# Precedence: ~ > & > || > =::> > =
# Grammar:
#   equiv    := implies ( '=' implies )*
#   implies  := lor ( '=::>' lor )*
#   lor      := land ( '||' land )*
#   land     := lnot ( '&' lnot )*
#   lnot     := '~' lnot | atom
#   atom     := VAR | '(' equiv ')'
# ---------------------------------------------------------

class Token:
    def __init__(self, typ: str, val: str = ''):
        self.typ = typ
        self.val = val
    def __repr__(self):
        return f'Token({self.typ},{self.val})'

def tokenize(s: str) -> List['Token']:
    i = 0
    n = len(s)
    tokens: List[Token] = []
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
            continue
        if c == '(':
            tokens.append(Token('LPAREN', '('))
            i += 1
            continue
        if c == ')':
            tokens.append(Token('RPAREN', ')'))
            i += 1
            continue
        if c == '~':
            tokens.append(Token('NOT', '~'))
            i += 1
            continue
        if c == '&':
            tokens.append(Token('AND', '&'))
            i += 1
            continue
        if c == '|':
            if i + 1 < n and s[i+1] == '|':
                tokens.append(Token('OR', '||'))
                i += 2
                continue
            else:
                raise ValueError('Single | found; expected ||')
        if c == '=':
            if s[i:i+4] == '=::>':
                tokens.append(Token('IMPLIES', '=::>'))
                i += 4
                continue
            else:
                tokens.append(Token('EQUIV', '='))
                i += 1
                continue
        if c == 'p':
            j = i + 1
            while j < n and s[j].isdigit():
                j += 1
            if j == i + 1:
                raise ValueError('p must be followed by number')
            tokens.append(Token('VAR', s[i:j]))
            i = j
            continue
        raise ValueError(f'Unexpected character {c} in formula')
    return tokens

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token('EOF', '')

    def eat(self, typ: str) -> Token:
        tk = self.peek()
        if tk.typ != typ:
            raise ValueError(f'Expected {typ}, got {tk.typ}')
        self.pos += 1
        return tk

    # AST nodes: ('var', name) | ('not', node) | ('and', l, r)
    #            ('or', l, r) | ('implies', l, r) | ('equiv', l, r)

    def parse(self):
        node = self.parse_equiv()
        if self.peek().typ != 'EOF':
            raise ValueError('Unexpected tokens after parse')
        return node

    def parse_equiv(self):
        node = self.parse_implies()
        while self.peek().typ == 'EQUIV':
            self.eat('EQUIV')
            right = self.parse_implies()
            node = ('equiv', node, right)
        return node

    def parse_implies(self):
        node = self.parse_or()
        while self.peek().typ == 'IMPLIES':
            self.eat('IMPLIES')
            right = self.parse_or()
            node = ('implies', node, right)
        return node

    def parse_or(self):
        node = self.parse_and()
        while self.peek().typ == 'OR':
            self.eat('OR')
            right = self.parse_and()
            node = ('or', node, right)
        return node

    def parse_and(self):
        node = self.parse_not()
        while self.peek().typ == 'AND':
            self.eat('AND')
            right = self.parse_not()
            node = ('and', node, right)
        return node

    def parse_not(self):
        if self.peek().typ == 'NOT':
            self.eat('NOT')
            node = self.parse_not()
            return ('not', node)
        return self.parse_atom()

    def parse_atom(self):
        tk = self.peek()
        if tk.typ == 'VAR':
            self.eat('VAR')
            return ('var', tk.val)
        if tk.typ == 'LPAREN':
            self.eat('LPAREN')
            node = self.parse_equiv()
            self.eat('RPAREN')
            return node
        raise ValueError(f'Unexpected token {tk}')

def eval_ast(ast, env: Dict[str, bool]) -> bool:
    typ = ast[0]
    if typ == 'var':
        return env[ast[1]]
    if typ == 'not':
        return not eval_ast(ast[1], env)
    if typ == 'and':
        return eval_ast(ast[1], env) and eval_ast(ast[2], env)
    if typ == 'or':
        return eval_ast(ast[1], env) or eval_ast(ast[2], env)
    if typ == 'implies':
        left = eval_ast(ast[1], env)
        right = eval_ast(ast[2], env)
        return (not left) or right
    if typ == 'equiv':
        return eval_ast(ast[1], env) == eval_ast(ast[2], env)
    raise ValueError(f'Unknown AST node {typ}')

def vars_in_formula(s: str) -> List[str]:
    import re
    vs = sorted(set(re.findall(r'p\d+', s)), key=lambda x: int(x[1:]))
    return vs

def enumerate_assignments(vars_list: List[str]) -> List[Dict[str, bool]]:
    n = len(vars_list)
    res = []
    for mask in range(1 << n):
        env = {}
        for i, v in enumerate(vars_list):
            env[v] = bool((mask >> i) & 1)
        res.append(env)
    return res

def fmt_assignment(vars_list: List[str], env: Dict[str, bool]) -> str:
    bits = []
    for v in vars_list:
        bits.append('✓' if env[v] else 'x')
    return '|'.join(bits)

def ast_depth(ast) -> int:
    t = ast[0]
    if t == 'var':
        return 0
    if t == 'not':
        return 1 + ast_depth(ast[1])
    if t in ('and', 'or', 'implies', 'equiv'):
        return 1 + max(ast_depth(ast[1]), ast_depth(ast[2]))
    raise ValueError('bad ast')

def formula_level_label(ast) -> str:
    d = ast_depth(ast)
    if d == 0:
        return 'A'
    if d == 1:
        return 'B'
    if d == 2:
        return 'C'
    return 'D'

# ---------------------------------------------------------
# Helpers for random formula generation
# ---------------------------------------------------------
def _choice_distinct(n: int, k: int) -> List[int]:
    return random.sample(range(1, n + 1), k)

def _rand_atom(n: int) -> str:
    return f'p{random.randint(1, n)}'

def _maybe_parenthesize(s: str) -> str:
    if s.startswith('p') and s[1:].isdigit():
        return s
    return f'({s})'

def _gen_formula(n_atoms: int, max_depth: int, allow_imp: bool, allow_equiv: bool) -> str:
    if max_depth <= 0:
        return _rand_atom(n_atoms)
    ops = ['~', '&', '||']
    if allow_imp:
        ops.append('=::>')
    if allow_equiv:
        ops.append('=')
    op = random.choice(ops)
    if op == '~':
        return f'~{_maybe_parenthesize(_gen_formula(n_atoms, max_depth - 1, allow_imp, allow_equiv))}'
    left = _gen_formula(n_atoms, max_depth - 1, allow_imp, allow_equiv)
    right = _gen_formula(n_atoms, max_depth - 1, allow_imp, allow_equiv)
    return f'({left}{op}{right})'

def _canonical_xor(a: int, b: int) -> str:
    la, lb = sorted([a, b])
    return f'(p{la}&~p{lb})||(~p{la}&p{lb})'

# ---------------------------------------------------------
# Q1: randomized count and phrasing
# ---------------------------------------------------------
def build_symbolization_task(atom_num: int) -> Dict[str, str]:
    start_t = time.time()
    count = random.randint(3, 5)
    types_pool = ['AND', 'OR', 'XOR']
    lines, answers = [], []
    phrasing_and = [
        '同时成立 命题 p{a} 与 p{b}',
        '二者皆真 命题 p{a} 与 p{b}',
        '二者同时发生 p{a} 与 p{b}'
    ]
    phrasing_or = [
        '至少一项成立 命题 p{a} 与 p{b}',
        '二者至少真一项 p{a} 与 p{b}',
        '二者有其一成立 p{a} 与 p{b}'
    ]
    phrasing_xor = [
        '恰好一项成立 命题 p{a} 与 p{b}',
        '二者不同时真且不同时假 命题 p{a} 与 p{b}',
        '二者一真一假 命题 p{a} 与 p{b}'
    ]
    used_pairs = set()
    meta_pairs, meta_ops = [], []
    max_attempts = 200
    while len(answers) < count and max_attempts > 0:
        max_attempts -= 1
        t = random.choice(types_pool)
        a, b = _choice_distinct(atom_num, 2)
        kpair = tuple(sorted((a, b)))
        if kpair in used_pairs:
            continue
        used_pairs.add(kpair)
        if t == 'AND':
            text = random.choice(phrasing_and).format(a=a, b=b)
            ans = f'p{a}&p{b}'
        elif t == 'OR':
            text = random.choice(phrasing_or).format(a=a, b=b)
            ans = f'p{a}||p{b}'
        else:
            text = random.choice(phrasing_xor).format(a=a, b=b)
            ans = _canonical_xor(a, b)
        lines.append(f'陈述{len(lines)+1} {text}')
        answers.append(f'[{ans}]')
        meta_pairs.append(kpair)
        meta_ops.append(t)
        if time.time() - start_t > 10:
            break
    while len(answers) < count:
        a, b = _choice_distinct(atom_num, 2)
        lines.append(f'陈述{len(lines)+1} ' + random.choice(phrasing_and).format(a=a, b=b))
        answers.append(f'[p{a}&p{b}]')
        meta_pairs.append(tuple(sorted((a, b))))
        meta_ops.append('AND')
    prompt = '；'.join(lines)
    answer = '[' + ';'.join(answers) + ']'
    return {'prompt': prompt, 'answer': answer, 'count': len(answers), 'meta': {'pairs': meta_pairs, 'ops': meta_ops}}

# ---------------------------------------------------------
# Q2: conditional/biconditional symbolization
# ---------------------------------------------------------
def build_conditional_symbolization_task(atom_num: int) -> Dict[str, str]:
    start_t = time.time()
    count = random.randint(3, 5)
    lines, answers = [], []
    templates = [
        (False, '=::>', False, '若 p{a} 则 p{b}'),
        (False, '=::>', True,  '若 p{a} 则 非 p{b}'),
        (True,  '=::>', False, '若 非 p{a} 则 p{b}'),
        (True,  '=::>', True,  '若 非 p{a} 则 非 p{b}'),
        (False, '=',    False, 'p{a} 当且仅当 p{b}'),
        (True,  '=',    False, '非 p{a} 当且仅当 p{b}'),
        (False, '=',    True,  'p{a} 当且仅当 非 p{b}')
    ]
    used_pairs = set()
    meta_pairs, meta_ops = [], []
    max_attempts = 300
    while len(answers) < count and max_attempts > 0:
        max_attempts -= 1
        a, b = _choice_distinct(atom_num, 2)
        pair = tuple(sorted((a, b)))
        if pair in used_pairs:
            continue
        used_pairs.add(pair)
        neg_l, op, neg_r, txt = random.choice(templates)
        l = f'~p{a}' if neg_l else f'p{a}'
        r = f'~p{b}' if neg_r else f'p{b}'
        ans = f'{l}=::>{r}' if op == '=::>' else f'{l}={r}'
        lines.append(f'命题{len(lines)+1} ' + txt.format(a=a, b=b))
        answers.append(f'[{ans}]')
        meta_pairs.append(pair)
        meta_ops.append(op)
        if time.time() - start_t > 10:
            break
    while len(answers) < count:
        a, b = _choice_distinct(atom_num, 2)
        lines.append(f'命题{len(lines)+1} ' + templates[0][3].format(a=a, b=b))
        answers.append(f'[p{a}=::>p{b}]')
        meta_pairs.append(tuple(sorted((a, b))))
        meta_ops.append('=::>')
    prompt = '；'.join(lines)
    answer = '[' + ';'.join(answers) + ']'
    return {'prompt': prompt, 'answer': answer, 'count': len(answers), 'meta': {'pairs': meta_pairs, 'ops': meta_ops}}

# ---------------------------------------------------------
# Q3: truth sets for 2-3 formulas
# ---------------------------------------------------------
def build_truth_task(atom_num: int) -> Dict[str, str]:
    start_t = time.time()
    count = random.randint(2, 3)
    parts, lines = [], []
    formulas, vars_counts = [], []
    attempts = 0
    have_3vars = False
    while (len(parts) < count or not have_3vars) and attempts < 400:
        attempts += 1
        f = _gen_formula(
            atom_num,
            max_depth=random.randint(2, 3),
            allow_imp=True,
            allow_equiv=bool(random.getrandbits(1))
        )
        try:
            ast = Parser(tokenize(f)).parse()
        except Exception:
            if time.time() - start_t > 10:
                break
            continue
        vs = vars_in_formula(f)
        if len(vs) < 2:
            if time.time() - start_t > 10:
                break
            continue
        Tset, Fset = [], []
        for env in enumerate_assignments(vs):
            val = eval_ast(ast, env)
            code = fmt_assignment(vs, env)
            (Tset if val else Fset).append(code)
        if len(Tset) == 0 or len(Fset) == 0:
            if time.time() - start_t > 10:
                break
            continue
        part = f'[T:{",".join(Tset)};F:{",".join(Fset)}]'
        parts.append(part)
        lines.append(f'公式{len(lines)+1} {f}')
        formulas.append(f)
        vars_counts.append(len(vs))
        if len(vs) >= 3:
            have_3vars = True
        if time.time() - start_t > 10:
            break
    while len(parts) < count:
        p, q = _choice_distinct(atom_num, 2)
        f = f'(p{p}=::>p{q})'
        ast = Parser(tokenize(f)).parse()
        vs = vars_in_formula(f)
        Tset, Fset = [], []
        for env in enumerate_assignments(vs):
            val = eval_ast(ast, env)
            code = fmt_assignment(vs, env)
            (Tset if val else Fset).append(code)
        part = f'[T:{",".join(Tset)};F:{",".join(Fset)}]'
        parts.append(part)
        lines.append(f'公式{len(lines)+1} {f}')
        formulas.append(f)
        vars_counts.append(len(vs))
    prompt = '；'.join(lines)
    answer = '[' + ';'.join(parts) + ']'
    return {'prompt': prompt, 'answer': answer, 'count': len(parts), 'meta': {'formulas': formulas, 'vars_counts': vars_counts}}

# ---------------------------------------------------------
# Q4: level classification with presence of D
# ---------------------------------------------------------
def build_level_task(atom_num: int) -> Dict[str, str]:
    start_t = time.time()
    count = random.randint(1, 3)
    labels, lines = [], []
    meta_labels = []
    attempts = 0
    have_D = False
    while (len(labels) < count or not have_D) and attempts < 400:
        attempts += 1
        f = _gen_formula(
            atom_num,
            max_depth=random.randint(3, 4),
            allow_imp=True,
            allow_equiv=True
        )
        try:
            ast = Parser(tokenize(f)).parse()
        except Exception:
            if time.time() - start_t > 10:
                break
            continue
        lab = formula_level_label(ast)
        labels.append(f'[{lab}]')
        lines.append(f'给定公式{len(lines)+1} {f}')
        meta_labels.append(lab)
        if lab == 'D':
            have_D = True
        if time.time() - start_t > 10:
            break
    if not have_D:
        p, q, r = _choice_distinct(atom_num, 3) if atom_num >= 3 else ([1, 2, 1])
        f = f'(((p{p}&~p{q})||(~p{p}&p{q}))=::>(p{r}||(p{p}&p{q})))'
        try:
            ast = Parser(tokenize(f)).parse()
            lab = formula_level_label(ast)
        except Exception:
            lab = 'D'
        if labels:
            labels[-1] = f'[{lab}]'
            if lines:
                lines[-1] = f'给定公式{len(lines)} {f}'
            meta_labels[-1] = lab
        else:
            labels.append(f'[{lab}]')
            lines.append(f'给定公式1 {f}')
            meta_labels.append(lab)
    prompt = '；'.join(lines)
    answer = '[' + ';'.join(labels) + ']'
    return {'prompt': prompt, 'answer': answer, 'count': len(labels), 'meta': {'labels': meta_labels}}

# ---------------------------------------------------------
# Legacy Q5 classifier retained (not used by YAML after refactor)
# ---------------------------------------------------------
def classify_formula(formula: str) -> str:
    ast = Parser(tokenize(formula)).parse()
    vs = vars_in_formula(formula)
    vals = []
    for env in enumerate_assignments(vs):
        vals.append(eval_ast(ast, env))
    if all(vals):
        return 'A'
    if not any(vals):
        return 'B'
    return 'C'

def _tautology_patterns(atom_num: int) -> List[str]:
    p, q = _choice_distinct(atom_num, 2) if atom_num >= 2 else (1, 1)
    r = random.randint(1, atom_num) if atom_num >= 1 else 1
    return [
        f'p{p}=::>(p{p}||p{q})',
        f'(p{p}&p{q})=::>p{p}',
        f'(p{p}=::>p{q})=::>(~p{q}=::>~p{p})',
        f'(p{p}=::>p{q})=::>((p{r}=::>p{p})=::>((p{r}=::>p{q})))'
    ]

def _contradiction_patterns(atom_num: int) -> List[str]:
    p, q = _choice_distinct(atom_num, 2) if atom_num >= 2 else (1, 1)
    r = random.randint(1, atom_num) if atom_num >= 1 else 1
    return [
        f'(p{p}&~p{p})',
        f'((p{p}=::>p{q})&(p{p}&~p{q}))',
        f'((p{p}&p{q})&(~p{p}||~p{q})&p{r})'
    ]

def _contingency_candidates(atom_num: int) -> List[str]:
    p, q = _choice_distinct(atom_num, 2) if atom_num >= 2 else (1, 1)
    r = random.randint(1, atom_num) if atom_num >= 1 else 1
    return [
        f'(p{p}=::>p{q})&(p{q}||p{r})',
        f'(p{p}=p{q})&(p{q}=::>p{r})',
        _canonical_xor(p, q),
        f'(p{p}=::>p{q})&(~p{q}||p{r})'
    ]

# ---------------------------------------------------------
# New Q5: Deduction task with unique solution
# ---------------------------------------------------------
def _tpl_at_least_one(a: int, b: int) -> Tuple[str, str]:
    return (f'(p{a}||p{b})', f'至少一项成立 p{a} 与 p{b}')

def _tpl_at_most_one(a: int, b: int) -> Tuple[str, str]:
    return (f'~((p{a}&p{b}))', f'至多一项成立 p{a} 与 p{b}')

def _tpl_exactly_one(a: int, b: int) -> Tuple[str, str]:
    return (_canonical_xor(a, b), f'恰好一项成立 p{a} 与 p{b}')

def _tpl_imp(a: int, b: int) -> Tuple[str, str]:
    return (f'(p{a}=::>p{b})', f'若 p{a} 则 p{b}')

def _tpl_equiv(a: int, b: int) -> Tuple[str, str]:
    return (f'(p{a}=p{b})', f'p{a} 与 p{b} 真值相同')

def _tpl_diff(a: int, b: int) -> Tuple[str, str]:
    return (_canonical_xor(a, b), f'p{a} 与 p{b} 真值不同')

def _tpl_true(a: int) -> Tuple[str, str]:
    return (f'p{a}', f'命题 p{a} 为真')

def _tpl_false(a: int) -> Tuple[str, str]:
    return (f'~p{a}', f'命题 p{a} 为假')

def _tpl_at_most_one_three(a: int, b: int, c: int) -> Tuple[str, str]:
    f = f'~(((p{a}&p{b}))||((p{a}&p{c}))||((p{b}&p{c})))'
    return (f, f'三者中至多一真 p{a} p{b} p{c}')

def _tpl_at_least_two_three(a: int, b: int, c: int) -> Tuple[str, str]:
    f = f'(((p{a}&p{b}))||((p{a}&p{c}))||((p{b}&p{c})))'
    return (f, f'三者中至少两真 p{a} p{b} p{c}')

def _eval_formulas(formulas: List[str], var_ids: List[int]) -> List[Dict[str, bool]]:
    vs = [f'p{i}' for i in var_ids]
    asts = [Parser(tokenize(f)).parse() for f in formulas]
    sols = []
    for env in enumerate_assignments(vs):
        ok = True
        for ast in asts:
            if not eval_ast(ast, env):
                ok = False
                break
        if ok:
            sols.append(env)
    return sols

def build_deduction_task(atom_num: int) -> Dict[str, str]:
    # choose 3 or 4 variables (>=3 ensured by atom_num domain)
    k = 3 if atom_num >= 3 else atom_num
    var_ids = sorted(random.sample(range(1, atom_num + 1), k))
    # template pool
    pair_tpls = [_tpl_at_least_one, _tpl_at_most_one, _tpl_exactly_one, _tpl_imp, _tpl_equiv, _tpl_diff]
    single_tpls = [_tpl_true, _tpl_false]
    triple_tpls = [_tpl_at_most_one_three, _tpl_at_least_two_three]

    start_t = time.time()
    best = None
    attempts = 0
    while attempts < 300:
        attempts += 1
        formulas, texts = [], []
        m = random.randint(3, 5)
        for _ in range(m):
            choice = random.random()
            if k >= 3 and choice < 0.25:
                a, b, c = random.sample(var_ids, 3)
                f, t = random.choice(triple_tpls)(a, b, c)
            elif choice < 0.75:
                a, b = random.sample(var_ids, 2)
                f, t = random.choice(pair_tpls)(a, b)
            else:
                a = random.choice(var_ids)
                f, t = random.choice(single_tpls)(a)
            formulas.append(f)
            texts.append(t)
        try:
            sols = _eval_formulas(formulas, var_ids)
        except Exception:
            continue
        if len(sols) == 1:
            best = (formulas, texts, sols[0])
            break
        if time.time() - start_t > 10:
            break
    if best is None:
        # strong fallback for uniqueness: fix three variables with patterns
        if len(var_ids) < 3:
            var_ids = [1, 2, 3]
        a, b, c = var_ids[0], var_ids[1], var_ids[2]
        formulas = [
            _tpl_at_least_one(a, b)[0],
            _tpl_diff(a, b)[0],
            _tpl_imp(b, c)[0],
            _tpl_true(a)[0]
        ]
        texts = [
            _tpl_at_least_one(a, b)[1],
            _tpl_diff(a, b)[1],
            _tpl_imp(b, c)[1],
            _tpl_true(a)[1]
        ]
        sols = _eval_formulas(formulas, var_ids)
        if len(sols) == 0:
            # force simple unique
            formulas = [f'p{a}', f'~p{b}', f'(p{a}=::>p{c})']
            texts = [f'命题 p{a} 为真', f'命题 p{b} 为假', f'若 p{a} 则 p{c}']
            sols = _eval_formulas(formulas, var_ids)
        env = sols[0] if sols else {f'p{i}': True for i in var_ids}
        best = (formulas, texts, env)

    formulas, texts, env = best
    # prompt
    var_desc = '、'.join([f'p{i}' for i in var_ids])
    lines = [f'条件{idx+1} {txt}' for idx, txt in enumerate(texts)]
    prompt = f'涉及变量为 {var_desc} 共 {len(formulas)} 条约束：' + '；'.join(lines)

    # answer
    inner = ','.join([f'p{i}={"✓" if env[f"p{i}"] else "x"}' for i in sorted(var_ids)])
    answer = f'[[{inner}]]'

    meta = {
        'vars': var_ids,
        'formulas': formulas,
        'unique': True,
        'solution': {f'p{i}': env[f'p{i}'] for i in var_ids}
    }
    return {'prompt': prompt, 'answer': answer, 'meta': meta}

# ---------------------------------------------------------
# Uniqueness and coherence guard
# ---------------------------------------------------------
def guard_all(q1_pack: Dict, q2_pack: Dict, q3_pack: Dict, q4_pack: Dict, q5_pack: Dict) -> bool:
    start_t = time.time()
    # Q1 pairs unique
    q1_pairs = q1_pack.get('meta', {}).get('pairs', [])
    if len(q1_pairs) != len(set(q1_pairs)):
        raise ValueError('Q1 duplicate pairs detected')
    # Q2 pairs unique
    q2_pairs = q2_pack.get('meta', {}).get('pairs', [])
    if len(q2_pairs) != len(set(q2_pairs)):
        raise ValueError('Q2 duplicate pairs detected')
    # Q3 nontrivial and >=1 formula with >=3 vars
    ans3 = q3_pack['answer']
    if not ans3.startswith('[') or not ans3.endswith(']'):
        raise ValueError('Q3 answer format error')
    have_3vars = any(vc >= 3 for vc in q3_pack.get('meta', {}).get('vars_counts', []))
    if not have_3vars:
        raise ValueError('Q3 must include a >=3-vars formula')
    if ';' not in ans3 and 'T:' not in ans3:
        raise ValueError('Q3 missing truth sets')
    # Q4 must include D
    labels = q4_pack.get('meta', {}).get('labels', [])
    if not any(l == 'D' for l in labels):
        raise ValueError('Q4 lacks level D formula')
    # New Q5: unique solution check
    meta5 = q5_pack.get('meta', {})
    if not meta5.get('unique', False):
        raise ValueError('Q5 not marked unique')
    var_ids = meta5.get('vars', [])
    formulas = meta5.get('formulas', [])
    if not var_ids or not formulas:
        raise ValueError('Q5 meta missing vars or formulas')
    # Re-evaluate uniqueness
    try:
        asts = [Parser(tokenize(f)).parse() for f in formulas]
    except Exception as e:
        raise ValueError(f'Q5 formula parse error: {e}')
    vs = [f'p{i}' for i in var_ids]
    sols = []
    for env in enumerate_assignments(vs):
        ok = True
        for ast in asts:
            if not eval_ast(ast, env):
                ok = False
                break
        if ok:
            sols.append(env)
    if len(sols) != 1:
        raise ValueError('Q5 solution not unique under formulas')
    # Coverage across tasks: collect variables appearing
    cover = set()
    for a, b in q1_pairs:
        cover.add(f'p{a}'); cover.add(f'p{b}')
    for a, b in q2_pairs:
        cover.add(f'p{a}'); cover.add(f'p{b}')
    for f in q3_pack.get('meta', {}).get('formulas', []):
        cover.update(vars_in_formula(f))
    cover.update([f'p{i}' for i in var_ids])
    if len(cover) < 2:
        raise ValueError('Variable coverage too low')
    # Time bound
    if time.time() - start_t > 170:
        raise TimeoutError('Guard exceeded time limit')
    return True