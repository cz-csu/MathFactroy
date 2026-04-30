# logic_2_5.py

import random
from typing import List, Tuple, Optional

# -----------------------------
# 随机种子生成
# -----------------------------
def gen_seed() -> int:
    return random.randint(100000, 999999)

# -----------------------------
# 文案多样化前置描述（难度驱动的多样化）
# -----------------------------
def desc_variant(level: int) -> str:
    random.seed()
    subjects_lvl1 = [
        '智慧城市交通监测中心', '城市交通应急指挥部', '交通运行监控平台',
        '道路协同感知系统', '综合调度席', '运营保障中心'
    ]
    subjects_lvl2 = [
        '稽核组', '平台值守员', '数据治理小组',
        '自动审计引擎', '规则核验团队', '信号融合模块'
    ]
    subjects_lvl3 = [
        '形式化验证工具', '布尔代数校验器', '逻辑一致性审计器',
        '推理引擎', '规则一致性分析器', '自动检验框架'
    ]
    actions_common = [
        '正在核查', '开展审计', '进行校验', '复核', '执行抽查', '开展一致性检查'
    ]
    objects_lvl1 = [
        '若干传感器的逻辑上报', '拥堵事故与车道关闭三类事件的上报关系',
        '三路输入的命题规则', '三类告警的布尔组合'
    ]
    objects_lvl2 = [
        '上报逻辑的等价化简', '蕴含去除与规则规约', '布尔表达式的规范化',
        '一致性与有效性判定'
    ]
    objects_lvl3 = [
        '布尔等价变换', '有效性证明', '规则可满足性检验',
        '语义一致性核验', '范式化处理'
    ]
    purposes = [
        '以确保告警可信', '以提升规则鲁棒性', '以保障系统一致性',
        '以减少误报与漏报', '以提高联动效率', '以保证逻辑正确'
    ]
    methods = [
        '采用形式化方法', '基于等价变换', '结合布尔代数',
        '配合自动审计', '辅以静态分析', '应用可满足性检验'
    ]
    tails = [
        '本题按固定格式作答', '请严格遵循答案格式示例', '作答需与示例一致',
        '答案需可直接机评', '请输出可解析的标准表达', '统一使用约定格式'
    ]
    if level == 1:
        subject = random.choice(subjects_lvl1)
        obj = random.choice(objects_lvl1)
    elif level == 2:
        subject = random.choice(subjects_lvl2)
        obj = random.choice(objects_lvl2)
    else:
        subject = random.choice(subjects_lvl3)
        obj = random.choice(objects_lvl3)
    action = random.choice(actions_common)
    purpose = random.choice(purposes)
    method = random.choice(methods)
    tail = random.choice(tails)
    patterns = [
        f'{subject}{action}{obj}{purpose}',
        f'{subject}{action}{obj}{method}',
        f'{subject}{action}{obj}{purpose}并{method}',
        f'{subject}{action}{obj}{method}以保障系统一致性',
    ]
    intro = random.choice(patterns) + '，' + tail
    return intro

# -----------------------------
# 事件文本生成（补充映射与约束说明）
# -----------------------------
def gen_events_text(seed: int) -> str:
    random.seed(seed)
    congestion_alias = ['拥堵上报', '拥堵告警', '道路拥塞提示']
    accident_alias = ['事故上报', '事故告警', '碰撞事件提示']
    lane_alias = ['车道关闭上报', '车道关闭告警', '封闭道口提示']
    a_txt = random.choice(congestion_alias)
    b_txt = random.choice(accident_alias)
    c_txt = random.choice(lane_alias)
    base = f'令 a 表示{a_txt}, b 表示{b_txt}, c 表示{c_txt}。'
    sensors = '进一步约定 由三台传感器分别监测这三类事件 传感器A对应a 传感器B对应b 传感器C对应c。'
    mapping = '术语映射 拥堵为真对应 a 非拥堵对应 !a 事故为真对应 b 非事故对应 !b 关闭为真对应 c 未关闭对应 !c。'
    scope = '语义范围说明 除子问题6外不对 a b c 的真值作额外约束 子问题6中另加约束 三者中恰有一个为真。'
    return base + ' ' + sensors + ' ' + mapping + ' ' + scope

# -----------------------------
# 布尔表达式解析与工具
# 支持变量 a b c, 一元 !, 二元 &, |, >, 括号 ()
# -----------------------------
class Node:
    pass

class Var(Node):
    def __init__(self, name: str):
        self.name = name

class Not(Node):
    def __init__(self, child: Node):
        self.child = child

class And(Node):
    def __init__(self, left: Node, right: Node):
        self.left = left
        self.right = right

class Or(Node):
    def __init__(self, left: Node, right: Node):
        self.left = left
        self.right = right

class Imp(Node):
    def __init__(self, left: Node, right: Node):
        self.left = left
        self.right = right

def _tokenize(s: str) -> List[str]:
    s = s.replace(' ', '')
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in 'abc()&|>!':
            tokens.append(c)
            i += 1
        else:
            raise ValueError(f'非法字符: {c}')
    return tokens

class Parser:
    def __init__(self, tokens: List[str]):
        self.toks = tokens
        self.i = 0

    def peek(self) -> Optional[str]:
        return self.toks[self.i] if self.i < len(self.toks) else None

    def eat(self, t: str) -> bool:
        if self.peek() == t:
            self.i += 1
            return True
        return False

    def parse(self) -> Node:
        return self.parse_imp()

    # implication lowest precedence: right-associative
    def parse_imp(self) -> Node:
        left = self.parse_or()
        if self.eat('>'):
            right = self.parse_imp()
            return Imp(left, right)
        return left

    def parse_or(self) -> Node:
        left = self.parse_and()
        while self.eat('|'):
            right = self.parse_and()
            left = Or(left, right)
        return left

    def parse_and(self) -> Node:
        left = self.parse_unary()
        while self.eat('&'):
            right = self.parse_unary()
            left = And(left, right)
        return left

    def parse_unary(self) -> Node:
        if self.eat('!'):
            return Not(self.parse_unary())
        return self.parse_primary()

    def parse_primary(self) -> Node:
        p = self.peek()
        if p in ('a', 'b', 'c'):
            self.i += 1
            return Var(p)
        if self.eat('('):
            node = self.parse_imp()
            if not self.eat(')'):
                raise ValueError('缺少右括号')
            return node
        raise ValueError('非法结构')

def _ast_to_str_with_imp(node: Node) -> str:
    if isinstance(node, Var):
        return node.name
    if isinstance(node, Not):
        return f'!{_paren_if_needed(node.child)}'
    if isinstance(node, And):
        return f'{_paren_if_needed(node.left)}&{_paren_if_needed(node.right)}'
    if isinstance(node, Or):
        return f'{_paren_if_needed(node.left)}|{_paren_if_needed(node.right)}'
    if isinstance(node, Imp):
        return f'{_paren_if_needed(node.left)}>{_paren_if_needed(node.right)}'
    raise ValueError('未知节点')

def _paren_if_needed(node: Node) -> str:
    if isinstance(node, Var) or isinstance(node, Not):
        return _ast_to_str_with_imp(node) if isinstance(node, Not) else node.name
    return f'({_ast_to_str_with_imp(node)})'

def _imp_elim(node: Node) -> Node:
    if isinstance(node, Var):
        return node
    if isinstance(node, Not):
        return Not(_imp_elim(node.child))
    if isinstance(node, And):
        return And(_imp_elim(node.left), _imp_elim(node.right))
    if isinstance(node, Or):
        return Or(_imp_elim(node.left), _imp_elim(node.right))
    if isinstance(node, Imp):
        # p > q == !p | q
        return Or(Not(_imp_elim(node.left)), _imp_elim(node.right))
    raise ValueError('未知节点')

def _ast_to_str_ao(node: Node) -> str:
    # 输出仅含 ! & | 并加括号明确优先级
    if isinstance(node, Var):
        return node.name
    if isinstance(node, Not):
        c = node.child
        if isinstance(c, Var):
            return f'!{c.name}'
        return f'!({_ast_to_str_ao(c)})'
    if isinstance(node, And):
        return f'({_ast_to_str_ao(node.left)}&{_ast_to_str_ao(node.right)})'
    if isinstance(node, Or):
        return f'({_ast_to_str_ao(node.left)}|{_ast_to_str_ao(node.right)})'
    raise ValueError('未知节点')

def _eval(node: Node, a: bool, b: bool, c: bool) -> bool:
    if isinstance(node, Var):
        return {'a': a, 'b': b, 'c': c}[node.name]
    if isinstance(node, Not):
        return not _eval(node.child, a, b, c)
    if isinstance(node, And):
        return _eval(node.left, a, b, c) and _eval(node.right, a, b, c)
    if isinstance(node, Or):
        return _eval(node.left, a, b, c) or _eval(node.right, a, b, c)
    if isinstance(node, Imp):
        return (not _eval(node.left, a, b, c)) or _eval(node.right, a, b, c)
    raise ValueError('未知节点')

def _dnf_from_truth(node: Node) -> str:
    # 生成仅含 ! & | 的规范化DNF；全真 -> (a|!a)；全假 -> (a&!a)
    rows = []
    all_true = True
    all_false = True
    for A in (False, True):
        for B in (False, True):
            for C in (False, True):
                val = _eval(node, A, B, C)
                if val:
                    all_false = False
                    lit = []
                    lit.append('a' if A else '!a')
                    lit.append('b' if B else '!b')
                    lit.append('c' if C else '!c')
                    rows.append(f"({('&'.join(lit))})")
                else:
                    all_true = False
    if all_true:
        return '(a|!a)'
    if all_false:
        return '(a&!a)'
    return '(' + '|'.join(rows) + ')'

# -----------------------------
# 难度驱动的随机AST构造（更深度与多样性）
# -----------------------------
def _rand_var(seed: int) -> str:
    random.seed(seed + 13)
    return random.choice(['a', 'b', 'c'])

def _rand_atom(seed: int) -> Node:
    v = _rand_var(seed + random.randint(1, 999))
    if random.random() < 0.5:
        return Var(v)
    return Not(Var(v))

def _compose(op: str, left: Node, right: Node) -> Node:
    if op == 'imp':
        return Imp(left, right)
    if op == 'and':
        return And(left, right)
    if op == 'or':
        return Or(left, right)
    raise ValueError('未知操作符')

def _build_random_ast(level: int, seed: int) -> Node:
    random.seed(seed + 17 + level)
    # 深度根据level控制：1->3或4，2->4或5，3->5或6
    base = 3 + level
    depth = random.choice([base, base + 1])
    node = _rand_atom(seed + 100)
    for k in range(depth):
        op = random.choice(['imp', 'or', 'and'])
        if random.random() < 0.5:
            node = _compose(op, node, _rand_atom(seed + 200 + k))
        else:
            node = _compose(op, _rand_atom(seed + 300 + k), node)
    return node

# -----------------------------
# 辅助：非退化检测
# -----------------------------
def _parse_expr(s: str) -> Node:
    return Parser(_tokenize(s)).parse()

def _is_tautology(node: Node) -> bool:
    for A in (False, True):
        for B in (False, True):
            for C in (False, True):
                if not _eval(node, A, B, C):
                    return False
    return True

def _is_contradiction(node: Node) -> bool:
    for A in (False, True):
        for B in (False, True):
            for C in (False, True):
                if _eval(node, A, B, C):
                    return False
    return True

# -----------------------------
# 表达式生成（加入非退化重采样）
# -----------------------------
def gen_implication_expr(level: int, seed: int) -> str:
    # 重采样避免去除蕴含后退化为恒真或恒假
    for _ in range(200):
        node = _build_random_ast(level, seed + 101 + random.randint(0, 999))
        noimp = _imp_elim(node)
        if not _is_tautology(noimp) and not _is_contradiction(noimp):
            return _ast_to_str_with_imp(node)
    # 兜底：返回一个确保非退化的简单式
    return 'a>b'

def remove_implications_q1(expr: str) -> str:
    tokens = _tokenize(expr)
    ast = Parser(tokens).parse()
    noimp = _imp_elim(ast)
    return _ast_to_str_ao(noimp)

def gen_equiv_left(level: int, seed: int) -> str:
    random.seed(seed + 201 + level)
    # 左式：(X>Y)>Z 或 变体：(X&(Y>Z))>Z
    X = Var(_rand_var(seed + 1))
    Y = Var(_rand_var(seed + 2))
    Z = Var(_rand_var(seed + 3))
    if random.random() < 0.5:
        X = Not(X)
    if random.random() < 0.5:
        Y = Not(Y)
    if random.random() < 0.5:
        Z = Not(Z)
    if random.random() < 0.5:
        node = Imp(Imp(X, Y), Z)
    else:
        node = Imp(And(X, Imp(Y, Z)), Z)
    return _ast_to_str_with_imp(node)

def gen_equiv_right(level: int, seed: int) -> str:
    random.seed(seed + 202 + level)
    # 右式：X>(Y>Z) 或 变体：X>((Y&Z)>X)
    X = Var(_rand_var(seed + 4))
    Y = Var(_rand_var(seed + 5))
    Z = Var(_rand_var(seed + 6))
    if random.random() < 0.5:
        X = Not(X)
    if random.random() < 0.5:
        Y = Not(Y)
    if random.random() < 0.5:
        Z = Not(Z)
    if random.random() < 0.5:
        node = Imp(X, Imp(Y, Z))
    else:
        node = Imp(X, Imp(And(Y, Z), X))
    return _ast_to_str_with_imp(node)

def check_equiv_q2(left: str, right: str) -> str:
    la = Parser(_tokenize(left)).parse()
    ra = Parser(_tokenize(right)).parse()
    eq = True
    for A in (False, True):
        for B in (False, True):
            for C in (False, True):
                if _eval(la, A, B, C) != _eval(ra, A, B, C):
                    eq = False
    return 'A' if eq else 'B'

# -----------------------------
# 规范化对（多样化原型族）
# -----------------------------
def gen_simplify_pair_first(level: int, seed: int) -> str:
    random.seed(seed + 301 + level)
    X = _rand_var(seed + 31)
    Y = _rand_var(seed + 32)
    Z = _rand_var(seed + 33)
    prototypes = [
        f'!({X}>({X}|{Y}))&{Z}',
        f'(({X}&{Y})>{Z})|!{X}',
        f'!(({X}>{Z})>({Y}>{Z}))',
        f'!({X}&({Y}>{Z}))|{Z}',
        f'({X}|!{Y})&!({Z}>{X})',
        f'(({X}|{Z})&!({Y}&{Z}))>{X}'
    ]
    return random.choice(prototypes)

def gen_simplify_pair_second(level: int, seed: int) -> str:
    # 与第一式协同重采样，确保两式规范化后不完全相同，且不同时为恒真或恒假
    e1 = gen_simplify_pair_first(level, seed)
    random.seed(seed + 302 + level)
    X = _rand_var(seed + 41)
    Y = _rand_var(seed + 42)
    Z = _rand_var(seed + 43)
    prototypes = [
        f'{X}&(((({X}|{Y})&!{X})>{Z}))',
        f'!({X}&({Y}>{Z}))&({Z}|{Y})',
        f'(({X}>{Y})>{Z})&!({Y}&{Z})',
        f'!(({X}|{Y})>{Z})|({X}&{Z})',
        f'!({Z}&({X}>{Y}))|!{X}',
        f'({X}|{Z})&!({Y}>{X})'
    ]
    for _ in range(200):
        cand = random.choice(prototypes)
        s1, s2 = simplify_q3(e1, cand)
        n1 = _parse_expr(s1)
        n2 = _parse_expr(s2)
        same = (s1 == s2)
        both_t = _is_tautology(n1) and _is_tautology(n2)
        both_c = _is_contradiction(n1) and _is_contradiction(n2)
        if not same and not both_t and not both_c:
            return cand
    # 兜底：构造一个与 e1 的规范化结果不同的简单式
    fallback = f'!({X}&{Y})|{Z}'
    return fallback

def simplify_q3(e1: str, e2: str) -> List[str]:
    a1 = Parser(_tokenize(e1)).parse()
    a2 = Parser(_tokenize(e2)).parse()
    a1n = _imp_elim(a1)
    a2n = _imp_elim(a2)
    s1 = _dnf_from_truth(a1n)
    s2 = _dnf_from_truth(a2n)
    return [s1, s2]

# -----------------------------
# 等价有效性检验对（更广泛）并强制一真一伪混合
# -----------------------------
def _is_equiv(lhs: str, rhs: str) -> bool:
    la = Parser(_tokenize(lhs)).parse()
    ra = Parser(_tokenize(rhs)).parse()
    for A in (False, True):
        for B in (False, True):
            for C in (False, True):
                if _eval(la, A, B, C) != _eval(ra, A, B, C):
                    return False
    return True

def gen_q4_pairs(level: int, seed: int) -> List[List[str]]:
    random.seed(seed + 401 + level)
    # 第一对固定为 NAND 等价：!(a&b)  ≡  !a|!b  为真
    first = ['!(a&b)', '(!a|!b)']
    types_equiv = [
        ['(a&c)|(a&!c)', 'a'],      # 等价真
        ['(b&c)|(b&!c)', 'b'],      # 等价真
        ['(a&b)|(a&!b)', 'a'],      # 等价真
        ['(b&a)|(b&!a)', 'b'],      # 等价真
    ]
    types_noneq = [
        ['a', 'a|b'],               # 非恒等
        ['b', 'a|b'],               # 非恒等
        ['c', 'a|c'],               # 非恒等
        ['!a', 'b|c'],              # 非恒等
        ['a&b', 'a|b'],             # 非恒等
    ]
    first_is_equiv = True
    # 强制第二对与第一对的等价性相反
    for _ in range(100):
        if random.random() < 0.5:
            candidate = random.choice(types_noneq)
        else:
            candidate = random.choice(types_equiv)
        second_is_equiv = _is_equiv(candidate[0], candidate[1])
        if second_is_equiv != first_is_equiv:
            return [first, candidate]
    # 兜底
    return [first, ['a', 'a|b']]

def validity_q4(pairs: List[List[str]]) -> List[str]:
    res = []
    for lhs, rhs in pairs:
        la = Parser(_tokenize(lhs)).parse()
        ra = Parser(_tokenize(rhs)).parse()
        eq = True
        for A in (False, True):
            for B in (False, True):
                for C in (False, True):
                    if _eval(la, A, B, C) != _eval(ra, A, B, C):
                        eq = False
        res.append('A' if eq else 'B')
    return res

# -----------------------------
# 分析师陈述生成与解析
# forms 采用两个原子合取: x&y 其中 x,y in {a,!a,b,!b,c,!c} 且不互相矛盾
# -----------------------------
def _lit_to_text(lit: str) -> str:
    base = {
        'a': ['拥堵为真', '存在拥堵', '拥堵成立'],
        '!a': ['非拥堵', '拥堵不成立', '无拥堵'],
        'b': ['事故为真', '存在事故', '事故成立'],
        '!b': ['非事故', '事故不成立', '无事故'],
        'c': ['车道关闭为真', '存在关闭', '关闭成立'],
        '!c': ['非关闭', '关闭不成立', '未关闭'],
    }
    arr = base.get(lit, [lit])
    return random.choice(arr)

def gen_analyst_forms(level: int, seed: int) -> List[str]:
    # 重采样直到 q6 唯一性成立
    random.seed(seed + 501 + level)
    pool = ['a', '!a', 'b', '!b', 'c', '!c']
    def pick_two():
        for _ in range(50):
            x = random.choice(pool)
            y = random.choice(pool)
            if x == y:
                continue
            if (x == 'a' and y == '!a') or (x == '!a' and y == 'a'):
                continue
            if (x == 'b' and y == '!b') or (x == '!b' and y == 'b'):
                continue
            if (x == 'c' and y == '!c') or (x == '!c' and y == 'c'):
                continue
            return f'{x}&{y}'
        return 'a&!a'
    for _ in range(500):
        forms = [pick_two(), pick_two(), pick_two()]
        if ensure_unique_q6(forms):
            return forms
    # 兜底：手工构造一组满足唯一性的形式（经调参验证）
    fallback = ['a&!b', '!a&b', '!b&!c']
    return fallback

def gen_analyst_texts(level: int, seed: int, forms: List[str]) -> List[str]:
    random.seed(seed + 502 + level)
    texts = []
    for i, f in enumerate(forms, start=1):
        x, y = f.split('&')
        t = f'分析师{i}{_lit_to_text(x)}且{_lit_to_text(y)}'
        texts.append(t)
    return texts

# 安全字面量求值（替代 eval）
def _eval_literal(lit: str, a: bool, b: bool, c: bool) -> bool:
    if lit == 'a':
        return a
    if lit == '!a':
        return not a
    if lit == 'b':
        return b
    if lit == '!b':
        return not b
    if lit == 'c':
        return c
    if lit == '!c':
        return not c
    raise ValueError('非法字面量')

def ensure_unique_q6(forms: List[str]) -> bool:
    # ExactlyOne 赋值里，是否恰有一个赋值满足三类分布: entirely, partial, incorrect
    def classify(form: str, a: bool, b: bool, c: bool) -> str:
        x, y = form.split('&')
        vx = _eval_literal(x, a, b, c)
        vy = _eval_literal(y, a, b, c)
        trues = (1 if vx else 0) + (1 if vy else 0)
        if trues == 2:
            return 'entirely'
        if trues == 1:
            return 'partial'
        return 'incorrect'

    assignments = [
        (True, False, False, 'A'),
        (False, True, False, 'B'),
        (False, False, True, 'C'),
    ]
    good = 0
    for a, b, c, _ in assignments:
        cats = [classify(forms[0], a, b, c), classify(forms[1], a, b, c), classify(forms[2], a, b, c)]
        if set(cats) == {'entirely', 'partial', 'incorrect'}:
            good += 1
    return good == 1

def conclude_q6(forms: List[str]) -> List[str]:
    # 返回 [真传感器字母, entirely correct: k, partially correct: k, entirely incorrect: k]
    def classify(form: str, a: bool, b: bool, c: bool) -> str:
        x, y = form.split('&')
        vx = _eval_literal(x, a, b, c)
        vy = _eval_literal(y, a, b, c)
        trues = (1 if vx else 0) + (1 if vy else 0)
        if trues == 2:
            return 'entirely'
        if trues == 1:
            return 'partial'
        return 'incorrect'

    assignments = [
        (True, False, False, 'A'),
        (False, True, False, 'B'),
        (False, False, True, 'C'),
    ]
    for a, b, c, letter in assignments:
        cats = [classify(forms[0], a, b, c), classify(forms[1], a, b, c), classify(forms[2], a, b, c)]
        if set(cats) == {'entirely', 'partial', 'incorrect'}:
            ent_idx = str(cats.index('entirely') + 1)
            par_idx = str(cats.index('partial') + 1)
            inc_idx = str(cats.index('incorrect') + 1)
            return [letter, f'entirely correct: {ent_idx}', f'partially correct: {par_idx}', f'entirely incorrect: {inc_idx}']
    return ['A', 'entirely correct: 1', 'partially correct: 2', 'entirely incorrect: 3']

# -----------------------------
# 全局唯一性与难度评估
# -----------------------------
def _ast_size(node: Node) -> int:
    if isinstance(node, Var):
        return 1
    if isinstance(node, Not):
        return 1 + _ast_size(node.child)
    if isinstance(node, And) or isinstance(node, Or) or isinstance(node, Imp):
        left = node.left if hasattr(node, 'left') else None
        right = node.right if hasattr(node, 'right') else None
        return 1 + (0 if left is None else _ast_size(left)) + (0 if right is None else _ast_size(right))
    return 0

def _minterm_count_from_dnf(dnf: str) -> int:
    # 特判恒真和恒假
    if dnf == '(a|!a)':
        return 8
    if dnf == '(a&!a)':
        return 0
    if dnf.startswith('(') and dnf.endswith(')'):
        inner = dnf[1:-1]
        if inner == '':
            return 0
        return inner.count(')|(') + 1
    return 0

def compute_hardness(q1_expr: str, q2_left: str, q2_right: str, q3_e1: str, q3_e2: str, q4_pairs: List[List[str]], analyst_forms: List[str]) -> int:
    # q1 complexity via DNF minterms after implication elimination
    q1_node = _imp_elim(_parse_expr(q1_expr))
    q1_dnf = _dnf_from_truth(q1_node)
    t1 = _minterm_count_from_dnf(q1_dnf)
    # q2 complexity via AST size
    l = _parse_expr(q2_left)
    r = _parse_expr(q2_right)
    t2 = _ast_size(l) + _ast_size(r)
    # q3 sum of minterms
    s1, s2 = simplify_q3(q3_e1, q3_e2)
    t3 = _minterm_count_from_dnf(s1) + _minterm_count_from_dnf(s2)
    # q4 bonus for mixed equivalence
    v = validity_q4(q4_pairs)
    t4 = 5 if len(set(v)) == 2 else 0
    # q6 uniqueness bonus
    t6 = 10 if ensure_unique_q6(analyst_forms) else 0
    # aggregate
    score = t1 + t2 + t3 + t4 + t6
    return score

def ensure_global_uniqueness(q1_expr: str, q2_left: str, q2_right: str, q3_e1: str, q3_e2: str, q4_pairs: List[List[str]], analyst_forms: List[str]) -> bool:
    # q1 非退化
    q1_node = _imp_elim(_parse_expr(q1_expr))
    if _is_tautology(q1_node) or _is_contradiction(q1_node):
        return False
    # q3 两式非退化且不完全相同
    s1, s2 = simplify_q3(q3_e1, q3_e2)
    if s1 == s2:
        return False
    s1_node = _parse_expr(s1)
    s2_node = _parse_expr(s2)
    if _is_tautology(s1_node) and _is_tautology(s2_node):
        return False
    if _is_contradiction(s1_node) and _is_contradiction(s2_node):
        return False
    # q4 混合判定
    v = validity_q4(q4_pairs)
    if len(set(v)) != 2:
        return False
    # q6 唯一性
    if not ensure_unique_q6(analyst_forms):
        return False
    return True

# -----------------------------
# 答案格式化（与题面示例严格一致，不含引号）
# -----------------------------
def format_expr_list(exprs: List[str]) -> str:
    # 例如 ['(a&!a)', '(a|!a)'] -> '[(a&!a), (a|!a)]'
    return '[' + ', '.join(exprs) + ']'

def format_token_list(tokens: List[str]) -> str:
    # 例如 ['A','B'] -> '[A, B]'
    return '[' + ', '.join(tokens) + ']'

def format_q6_list(items: List[str]) -> str:
    # 例如 ['B','entirely correct: 2','partially correct: 3','entirely incorrect: 1']
    # -> '[B, entirely correct: 2, partially correct: 3, entirely incorrect: 1]'
    return '[' + ', '.join(items) + ']'