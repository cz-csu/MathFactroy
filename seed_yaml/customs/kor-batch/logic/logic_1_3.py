# logic_1_0.py
import random
import itertools
import re
import time

# -----------------------
# 基础工具与操作符包
# -----------------------
def generate_props(p_num):
    """生成命题名列表 ['p1', 'p2', ...]"""
    return [f'p{i+1}' for i in range(p_num)]

def gen_op_pack():
    """
    随机生成符号包（全局一致）：
      - NOT, AND, OR, IMP, BICOND
      - 真值表中的真/假标记 T/F
    """
    op_sets = [
        {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '='},
        {'NOT': '¬', 'AND': '∧', 'OR': '∨', 'IMP': '→', 'BICOND': '↔'},
        {'NOT': '~', 'AND': '∧', 'OR': '∨', 'IMP': '->', 'BICOND': '<->'},
    ]
    t_f_sets = [
        {'T': '✓', 'F': 'x'},
        {'T': 'T', 'F': 'F'},
        {'T': '1', 'F': '0'},
    ]
    op = random.choice(op_sets)
    tf = random.choice(t_f_sets)
    op.update(tf)
    return op

def _rand_distinct_pairs(names, k=3):
    """生成 k 个不重复命题对 (a,b)，确保 a!=b，整体不重复（以集合去重），再随机恢复左右顺序"""
    pairs = set()
    attempts = 0
    while len(pairs) < k and attempts < 100:
        if len(names) < 2:
            break
        a, b = random.sample(names, 2)
        pairs.add(tuple(sorted((a, b))))
        attempts += 1
    res = []
    for a, b in pairs:
        if random.choice([True, False]):
            res.append((a, b))
        else:
            res.append((b, a))
    while len(res) < k:
        if len(names) >= 2:
            a, b = random.sample(names, 2)
            res.append((a, b))
        else:
            res.append((names[0], names[0]))
    return res[:k]

def _format_neg(name, neg=False, op_pack=None):
    if op_pack is None:
        return f'~{name}' if neg else name
    return f'{op_pack["NOT"]}{name}' if neg else name

# -----------------------
# 通用解析：将自定义符号转为 Python 表达式并计算
# -----------------------
def _extract_props(formula):
    """从公式中提取出现的命题名列表（按字面出现顺序去重）"""
    names = re.findall(r'p\d+', formula)
    seen = set()
    res = []
    for n in names:
        if n not in seen:
            seen.add(n)
            res.append(n)
    return res

def _to_python_expr(formula, vals, op_pack):
    """
    将使用自定义符号的公式转为 Python 布尔表达式：
      NOT -> not
      AND -> and
      OR  -> or
      A IMP B    -> (not A) or B
      A BICOND B -> (A and B) or ((not A) and (not B))
    并把命题替换为 vals['pK']。
    注意：增加对括号否定 ~(...) / ¬(...) 的支持。
    """
    s = formula
    neg = re.escape(op_pack['NOT'])
    imp = re.escape(op_pack['IMP'])
    bic = re.escape(op_pack['BICOND'])
    AND = re.escape(op_pack['AND'])
    OR = re.escape(op_pack['OR'])

    # 1) 处理条件与双条件（两侧允许前缀否定的命题名；复杂括号情况在本模板中未使用）
    name_pat = fr'(?:{neg})?p\d+'
    while re.search(fr'{name_pat}\s*{imp}\s*{name_pat}', s):
        s = re.sub(fr'({name_pat})\s*{imp}\s*({name_pat})', r'(not (\1) or (\2))', s)
    while re.search(fr'{name_pat}\s*{bic}\s*{name_pat}', s):
        s = re.sub(fr'({name_pat})\s*{bic}\s*({name_pat})', r'((\1 and \2) or ((not (\1)) and (not (\2))))', s)

    # 2) 基本逻辑连接词
    s = s.replace(op_pack['AND'], ' and ')
    s = s.replace(op_pack['OR'], ' or ')

    # 3) 否定处理
    # 3.1 "~pK"/"¬pK" -> " not pK"
    s = re.sub(fr'{neg}(p\d+)', r' not \1', s)
    # 3.2 "~(" / "¬(" -> " not ("
    s = re.sub(fr'{neg}\s*\(', ' not (', s)

    # 4) 将 pK 替换为 vals["pK"]
    def repl_name(m):
        name = m.group(0)
        return f'vals["{name}"]'
    s = re.sub(r'\bp\d+\b', repl_name, s)

    return s

def _eval_formula(formula, vals, op_pack):
    """安全地计算公式在给定赋值下的真值"""
    expr = _to_python_expr(formula, vals, op_pack)
    return eval(expr, {'__builtins__': {}}, {'vals': vals})

# -----------------------
# Q1: 与或非的符号化
# -----------------------
def gen_q1_specs(p_names, count):
    """
    当 count >= 3 时，确保 AND/OR/XOR 至少各出现一次；
    当 count == 2 时，包含 XOR 且另一种为 AND 或 OR；
    当 count == 1 时，随机选择一种。
    """
    base_types = ['AND', 'OR', 'XOR']
    pairs = _rand_distinct_pairs(p_names, k=count)
    specs = []
    if count >= 3:
        chosen = ['AND', 'OR', 'XOR']
        while len(chosen) < count:
            chosen.append(random.choice(base_types))
        random.shuffle(chosen)
    elif count == 2:
        chosen = ['XOR', random.choice(['AND', 'OR'])]
        random.shuffle(chosen)
    else:
        chosen = [random.choice(base_types)]
    for i in range(count):
        specs.append({'type': chosen[i], 'a': pairs[i][0], 'b': pairs[i][1]})
    return specs

def render_q1_desc(q1_specs, p_names, op_pack):
    parts = []
    for idx, spec in enumerate(q1_specs, start=1):
        a, b = spec['a'], spec['b']
        if spec['type'] == 'AND':
            s = f'句子{idx} {a}与{b}'
        elif spec['type'] == 'OR':
            s = f'句子{idx} {a}或{b}'
        else:
            s = f'句子{idx} {a}和{b}恰好一个为真'
        parts.append(s)
    count = len(q1_specs)
    and_t, or_t, not_t = op_pack['AND'], op_pack['OR'], op_pack['NOT']
    sample_items = []
    for i in range(count):
        if i % 3 == 0:
            sample_items.append(f'[p1{and_t}p2]')
        elif i % 3 == 1:
            sample_items.append(f'[p3{or_t}p4]')
        else:
            sample_items.append(f'[(({ "p1"}{and_t}{not_t}p2){or_t}({not_t}p1{and_t}p2))]'.replace('"p1"', 'p1'))
    sample = '[[' + ';'.join(sample_items) + ']]'
    rule_expr = f'(({ "A"}{and_t}{not_t}B){or_t}({not_t}A{and_t}B))'.replace('"A"', 'A')
    rule = f'恰好一个为真必须严格写作 {rule_expr} 不得改变括号与项的顺序 不得添加或省略任何空格'
    tip = '注意 整体以[[开头 内部每个式子外层再加[] 因此视觉上可能出现[[[ 属于格式要求的一致体现'
    return f'使用仅含与或非的形式符号化下列{count}句 与记号为 {and_t} 或记号为 {or_t} 非记号为 {not_t} 按给定顺序表达 不得交换左右顺序 {rule} {tip} {" ".join(parts)} 输出格式为 双左方括号 每个句子对应一个方括号表达式 用分号分隔 最后双右方括号 示例 {sample}'

def symbolize_q1(q1_specs, op_pack):
    AND = op_pack['AND']
    OR = op_pack['OR']
    NOT = op_pack['NOT']
    exprs = []
    for spec in q1_specs:
        a, b = spec['a'], spec['b']
        if spec['type'] == 'AND':
            exprs.append(f'[{a}{AND}{b}]')
        elif spec['type'] == 'OR':
            exprs.append(f'[{a}{OR}{b}]')
        else:
            exprs.append(f'[(({a}{AND}{NOT}{b}){OR}({NOT}{a}{AND}{b}))]')
    return '[[' + ';'.join(exprs) + ']]'

def assert_q1(q1_specs, ans, op_pack):
    expect = symbolize_q1(q1_specs, op_pack)
    if ans != expect:
        return False
    types = [s['type'] for s in q1_specs]
    if len(types) >= 3:
        if not all(t in types for t in ['AND', 'OR', 'XOR']):
            return False
    elif len(types) == 2:
        if 'XOR' not in types:
            return False
    return True

# -----------------------
# Q2: 条件与双条件符号化
# -----------------------
def gen_q2_specs(p_names, count):
    pairs = _rand_distinct_pairs(p_names, k=count)
    specs = []
    types = []
    if count >= 3:
        types = ['COND', 'COND', 'BICOND']
        while len(types) < count:
            types.append(random.choice(['COND', 'BICOND']))
        random.shuffle(types)
    else:
        for _ in range(count):
            types.append(random.choice(['COND', 'BICOND']))
    for i in range(count):
        left, right = pairs[i]
        neg_l = random.choice([True, False])
        neg_r = random.choice([True, False])
        specs.append({'type': types[i], 'left': left, 'right': right, 'neg_left': neg_l, 'neg_right': neg_r})
    if not any(sp['neg_left'] or sp['neg_right'] for sp in specs):
        j = random.randrange(count)
        if random.choice([True, False]):
            specs[j]['neg_left'] = True
        else:
            specs[j]['neg_right'] = True
    return specs

def render_q2_desc(q2_specs, p_names, op_pack):
    parts = []
    for i, sp in enumerate(q2_specs, start=1):
        ltxt = f'非{sp["left"]}' if sp['neg_left'] else sp['left']
        rtxt = f'非{sp["right"]}' if sp['neg_right'] else sp['right']
        if sp['type'] == 'COND':
            parts.append(f'（{i}） {ltxt}条件蕴含{rtxt}')
        else:
            parts.append(f'（{i}） {sp["left"]}与{sp["right"]}双条件')
    count = len(q2_specs)
    NOT, IMP, BIC = op_pack['NOT'], op_pack['IMP'], op_pack['BICOND']
    sample_items = []
    for i in range(count):
        if i % 3 == 0:
            sample_items.append(f'[p1{IMP}p2]')
        elif i % 3 == 1:
            sample_items.append(f'[{NOT}p3{IMP}p4]')
        else:
            sample_items.append(f'[p3{BIC}p4]')
    sample = '[[' + ';'.join(sample_items) + ']]'
    rule = '不得添加空格或额外括号 双条件两端不得加否定'
    return f'用指定记号表示条件与双条件 条件记号为 {IMP} 双条件记号为 {BIC} 否定记号为 {NOT} 需依次给出以下{count}个关系 输出顺序必须与题面一致 {rule} {" ".join(parts)} 输出格式为 双左方括号 每个关系为一个方括号表达式 用分号分隔 最后双右方括号 示例 {sample}'

def symbolize_q2(q2_specs, op_pack):
    NOT, IMP, BIC = op_pack['NOT'], op_pack['IMP'], op_pack['BICOND']
    exprs = []
    for sp in q2_specs:
        l = _format_neg(sp['left'], sp['neg_left'], op_pack)
        r = _format_neg(sp['right'], sp['neg_right'], op_pack)
        if sp['type'] == 'COND':
            exprs.append(f'[{l}{IMP}{r}]')
        else:
            exprs.append(f'[{sp["left"]}{BIC}{sp["right"]}]')
    return '[[' + ';'.join(exprs) + ']]'

def assert_q2(q2_specs, ans, op_pack):
    expect = symbolize_q2(q2_specs, op_pack)
    if ans != expect:
        return False
    cnt_cond = sum(1 for sp in q2_specs if sp['type'] == 'COND')
    cnt_bi = sum(1 for sp in q2_specs if sp['type'] == 'BICOND')
    if len(q2_specs) >= 3 and not (cnt_cond >= 2 and cnt_bi >= 1):
        return False
    if not any(sp['neg_left'] or sp['neg_right'] for sp in q2_specs):
        return False
    return True

# -----------------------
# Q3: 真值表输出（两式非等价）
# -----------------------
def gen_q3_formulas(p_names):
    props = random.sample(p_names, 3) if len(p_names) >= 3 else (p_names + ['pX', 'pY', 'pZ'])[:3]
    a, b, c = props
    templates = [
        f'{a}&{b}&~{c}',
        f'~({a}&{b})',
        f'({a}&{b})||~{c}',
        f'{a}&(~{b}||{c})',
        f'~({a}&~({b}||{c}))',
        f'({a}||{b})&~{c}',
        f'~({a}||({b}&{c}))',
    ]
    f1 = random.choice(templates)
    f2 = random.choice([t for t in templates if t != f1])

    def is_tauto(form):
        names = _extract_props(form)
        for bits in itertools.product([False, True], repeat=len(names)):
            vals = dict(zip(names, bits))
            if not _eval_formula(form, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'}):
                return False
        return True

    def is_contra(form):
        names = _extract_props(form)
        for bits in itertools.product([False, True], repeat=len(names)):
            vals = dict(zip(names, bits))
            if _eval_formula(form, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'}):
                return False
        return True

    def equivalent(fx, fy):
        names = sorted(set(_extract_props(fx)) | set(_extract_props(fy)))
        for bits in itertools.product([False, True], repeat=len(names)):
            vals = dict(zip(names, bits))
            vx = _eval_formula(fx, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'})
            vy = _eval_formula(fy, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'})
            if vx != vy:
                return False
        return True

    attempts = 0
    while (is_tauto(f1) or is_contra(f1) or is_tauto(f2) or is_contra(f2) or equivalent(f1, f2)) and attempts < 100:
        f1 = random.choice(templates)
        f2 = random.choice([t for t in templates if t != f1])
        attempts += 1

    return {'props': props, 'f1': f1, 'f2': f2}

def render_q3_desc(q3_spec, op_pack):
    a, b, c = q3_spec['props']
    f1 = q3_spec['f1']
    f2 = q3_spec['f2']
    Tm, Fm = op_pack['T'], op_pack['F']
    order_demo = f'{Fm}|{Fm}|{Fm} {Fm}|{Fm}|{Tm} {Fm}|{Tm}|{Fm} {Fm}|{Tm}|{Tm} {Tm}|{Fm}|{Fm} {Tm}|{Fm}|{Tm} {Tm}|{Tm}|{Fm} {Tm}|{Tm}|{Tm}'
    return f'在{a} {b} {c}的全部八种赋值下给出为真与为假的赋值列表 本小问中固定使用 ~ 表示非 & 表示与 || 表示或 与全局符号无关 公式一 {f1} 公式二 {f2} 赋值采用三元条目{a}|{b}|{c} 其中{Tm}表示真 {Fm}表示假 严格的枚举顺序为 {order_demo} 输出格式为 [[T:若干为真的赋值用分号分隔;F:所有为假的赋值用逗号分隔]];[[T:若干为真的赋值用分号分隔;F:所有为假的赋值用逗号分隔]] 示例 [[T:{Tm}|{Tm}|{Fm};F:{Fm}|{Fm}|{Fm},{Fm}|{Fm}|{Tm}]];[[T:{Tm}|{Fm}|{Fm};F:{Fm}|{Tm}|{Fm}]]'

def _format_triplet(props, vals, op_pack):
    marks = []
    for p in props:
        marks.append(op_pack['T'] if vals[p] else op_pack['F'])
    return '|'.join(marks)

def truth_values_q3(q3_spec, op_pack):
    props = q3_spec['props']
    f1 = q3_spec['f1']
    f2 = q3_spec['f2']
    t1, f1_list = [], []
    t2, f2_list = [], []
    for bits in itertools.product([False, True], repeat=3):
        vals = dict(zip(props, bits))
        v1 = _eval_formula(f1, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'})
        v2 = _eval_formula(f2, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'})
        trip = _format_triplet(props, vals, op_pack)
        if v1:
            t1.append(trip)
        else:
            f1_list.append(trip)
        if v2:
            t2.append(trip)
        else:
            f2_list.append(trip)
    s1 = f'[[T:{(";".join(t1))};F:{(",".join(f1_list))}]]'
    s2 = f'[[T:{(";".join(t2))};F:{(",".join(f2_list))}]]'
    return f'{s1};{s2}'

def assert_q3(q3_spec, ans, op_pack):
    expect = truth_values_q3(q3_spec, op_pack)
    return ans == expect

# -----------------------
# Q4: 层次判定（A/B/C/D）
# -----------------------
def gen_q4_spec(p_names, op_pack):
    choice = random.choice(['A', 'B', 'C', 'D'])
    p = random.choice(p_names)
    q = random.choice([x for x in p_names if x != p]) if len(p_names) > 1 else p
    NOT, AND, OR, IMP, BIC = op_pack['NOT'], op_pack['AND'], op_pack['OR'], op_pack['IMP'], op_pack['BICOND']
    if choice == 'A':
        formula = p
    elif choice == 'B':
        formula = f'{NOT}{p}'
    elif choice == 'C':
        form_templates = [
            f'{p}{AND}{q}',
            f'{p}{OR}{NOT}{q}',
            f'({p}{AND}{NOT}{q}){OR}{q}',
            f'{p}{AND}({NOT}{q}{OR}{p})',
        ]
        formula = random.choice(form_templates)
    else:
        if random.choice([True, False]):
            formula = f'{p}{IMP}{q}'
        else:
            formula = f'{p}{BIC}{q}'
    return {'formula': formula}

def render_q4_desc(q4_spec):
    f = q4_spec['formula']
    return f'判断公式 {f} 的层次 分类规则 A为原子命题 B为仅含一重否定 C为仅含与或非的合取析取 D为含有条件或双条件 输出格式为 [[单个层次字母]] 示例 [[D]]'

def level_q4(q4_spec, op_pack):
    f = q4_spec['formula']
    if (op_pack['IMP'] in f) or (op_pack['BICOND'] in f):
        return '[[D]]'
    if (op_pack['AND'] in f) or (op_pack['OR'] in f):
        return '[[C]]'
    if f.startswith(op_pack['NOT']):
        return '[[B]]'
    return '[[A]]'

def assert_q4(q4_spec, ans, op_pack):
    return ans == level_q4(q4_spec, op_pack)

# -----------------------
# Q5: 永真、永假、Neither 分类（f2 必为 Neither）
# -----------------------
def _classify_single(form, op_pack):
    names = _extract_props(form)
    all_vals = list(itertools.product([False, True], repeat=len(names)))
    tv = [_eval_formula(form, dict(zip(names, bits)), op_pack) for bits in all_vals]
    if all(tv):
        return 'A'  # 永真式
    if not any(tv):
        return 'B'  # 永假式
    return 'C'      # Neither

def gen_q5_formulas(p_names, op_pack):
    p = random.choice(p_names)
    q = random.choice([x for x in p_names if x != p]) if len(p_names) > 1 else p
    NOT, AND, OR, IMP, BIC = op_pack['NOT'], op_pack['AND'], op_pack['OR'], op_pack['IMP'], op_pack['BICOND']
    if random.choice([True, False]):
        f1 = random.choice([f'{p}{BIC}{p}', f'{p}{IMP}{p}'])
    else:
        f1 = f'{p}{AND}{NOT}{p}'
    candidates = [
        f'{p}{AND}{q}',
        f'{p}{OR}{NOT}{q}',
        f'({p}{AND}{NOT}{q}){OR}{q}',
        f'{p}{AND}({NOT}{q}{OR}{p})',
    ]
    f2 = random.choice(candidates)
    attempts = 0
    while _classify_single(f2, op_pack) != 'C' and attempts < 100:
        f2 = random.choice(candidates)
        attempts += 1
    return {'f1': f1, 'f2': f2}

def render_q5_desc(q5_spec):
    return f'将下列公式分类 A为永真式 Truth Formula B为永假式 Falsehood Formula C为既非永真也非永假 Neither 需按顺序给出两式的分类 ① {q5_spec["f1"]} ② {q5_spec["f2"]} 输出格式为 [[类别字母]];[[类别字母]] 示例 [[A]];[[C]]'

def classify_q5(q5_spec, op_pack):
    c1 = _classify_single(q5_spec['f1'], op_pack)
    c2 = _classify_single(q5_spec['f2'], op_pack)
    return f'[[{c1}]];[[{c2}]]'

def assert_q5(q5_spec, ans, op_pack):
    expect = classify_q5(q5_spec, op_pack)
    if ans != expect:
        return False
    return _classify_single(q5_spec['f2'], op_pack) == 'C'

# -----------------------
# Q6: 综合推理（唯一赋值）— 难度加强版
# -----------------------
def _xor_expr(a, b, op_pack):
    AND, OR, NOT = op_pack['AND'], op_pack['OR'], op_pack['NOT']
    return f'(({a}{AND}{NOT}{b}){OR}({NOT}{a}{AND}{b}))'

def gen_q6_spec(p_names, op_pack, difficulty_hint):
    """
    生成综合推理题（难度加强版）：
      - 难度2：3~4个命题，至少5条约束；
      - 难度3：4个命题，至少6条约束，且至少包含1条双条件、1条带否定的蕴含与1条合取/析取。
    穷举验证唯一解，必要时重采样；超限后使用兜底构型。
    返回:
      {'props': [...], 'constraints': [formula...], 'lines': [中文描述...]}
    """
    if difficulty_hint <= 2:
        target_props = random.choice([3, 4]) if len(p_names) >= 4 else min(3, len(p_names))
        target_constraints = 5
    else:
        target_props = 4 if len(p_names) >= 4 else min(3, len(p_names))
        target_constraints = 6 if target_props >= 4 else 5

    attempts_global = 0
    while attempts_global < 400:
        m = target_props
        props = random.sample(p_names, m) if len(p_names) >= m else p_names[:m]
        AND, OR, NOT, IMP, BIC = op_pack['AND'], op_pack['OR'], op_pack['NOT'], op_pack['IMP'], op_pack['BICOND']
        cs = []
        lines = []
        pairs = _rand_distinct_pairs(props, k=max(2, min(3, len(props))))

        # 1. 至少一个 XOR
        a, b = pairs[0]
        xexpr = _xor_expr(a, b, op_pack)
        cs.append(xexpr)
        lines.append(f'{a}和{b}恰好一个为真')

        # 2. 至少一个蕴含（左右可能带否定）
        if len(pairs) > 1:
            c, d = pairs[1]
        else:
            c, d = props[0], props[-1]
        imp_neg_left = random.choice([True, False])
        imp_neg_right = random.choice([True, False])
        ltxt = f'{NOT}{c}' if imp_neg_left else c
        rtxt = f'{NOT}{d}' if imp_neg_right else d
        cs.append(f'{ltxt}{IMP}{rtxt}')
        lines.append(f'{"非" + c if imp_neg_left else c}条件蕴含{"非" + d if imp_neg_right else d}')

        # 3. 至少一个与/或约束
        e = random.choice(props)
        f = random.choice([x for x in props if x != e]) if len(props) > 1 else e
        if random.choice([True, False]):
            cs.append(f'{e}{OR}{NOT}{f}')
            lines.append(f'{e}或非{f}')
        else:
            cs.append(f'{NOT}{e}{AND}{f}')
            lines.append(f'非{e}与{f}')

        # 4. 难度3时强制加入一个双条件
        if difficulty_hint >= 3 and len(props) >= 2:
            u, v = random.sample(props, 2)
            bic_expr = f'{u}{BIC}{v}'
            if bic_expr not in cs:
                cs.append(bic_expr)
                lines.append(f'{u}与{v}双条件')

        # 5. 继续增加约束直到满足目标条数（多样模板）
        def tmpl_imp_neg():
            g = random.choice(props)
            h = random.choice([x for x in props if x != g]) if len(props) > 1 else g
            return f'{NOT}{g}{IMP}{h}', f'非{g}条件蕴含{h}'

        def tmpl_and_neg():
            g = random.choice(props)
            h = random.choice([x for x in props if x != g]) if len(props) > 1 else g
            return f'{g}{AND}{NOT}{h}', f'{g}与非{h}'

        def tmpl_or():
            g = random.choice(props)
            h = random.choice([x for x in props if x != g]) if len(props) > 1 else g
            return f'{g}{OR}{h}', f'{g}或{h}'

        templates = [tmpl_imp_neg, tmpl_and_neg, tmpl_or]

        while len(cs) < target_constraints:
            expr, line = random.choice(templates)()
            if expr not in cs:
                cs.append(expr)
                lines.append(line)

        # 结构性覆盖检查：至少包含一次条件/双条件、至少一次否定、至少一次与或或
        has_imp_or_bic = any((op_pack['IMP'] in z) or (op_pack['BICOND'] in z) for z in cs)
        has_not = any(op_pack['NOT'] in z for z in cs)
        has_and_or = any((op_pack['AND'] in z) or (op_pack['OR'] in z) for z in cs)

        if not (has_imp_or_bic and has_not and has_and_or):
            attempts_global += 1
            continue

        # 穷举唯一性检测
        sols = []
        for bits in itertools.product([False, True], repeat=len(props)):
            vals = dict(zip(props, bits))
            ok = True
            for fml in cs:
                if not _eval_formula(fml, vals, op_pack):
                    ok = False
                    break
            if ok:
                sols.append(vals)
            if len(sols) > 1:
                break
        if len(sols) == 1:
            return {'props': props, 'constraints': cs, 'lines': lines}
        attempts_global += 1

    # 兜底（固定构型确保唯一）：p1,p2,p3 三命题
    props = p_names[:3] if len(p_names) >= 3 else (p_names + ['pX', 'pY', 'pZ'])[:3]
    a, b, c = props[0], props[1], props[2]
    AND, OR, NOT, IMP = op_pack['AND'], op_pack['OR'], op_pack['NOT'], op_pack['IMP']
    cs = [
        _xor_expr(a, b, op_pack),
        f'{b}{IMP}{c}',
        f'{a}{OR}{NOT}{c}',
        f'{NOT}{a}{IMP}{b}'
    ]
    lines = [
        f'{a}和{b}恰好一个为真',
        f'{b}条件蕴含{c}',
        f'{a}或非{c}',
        f'非{a}条件蕴含{b}'
    ]
    return {'props': props, 'constraints': cs, 'lines': lines}

def render_q6_desc(q6_spec, op_pack):
    """
    描述综合推理题：
      - 给出命题列表与约束中文说明（直接来自生成的 lines）
      - 说明输出顺序与真值标记
      - 提供基于当前符号包的示例
    """
    props = q6_spec['props']
    Tm, Fm = op_pack['T'], op_pack['F']
    lines = q6_spec['lines']
    order_hint = '|'.join(props)
    sample = f'[[{Tm}|{Fm}|{Tm}]]' if len(props) == 3 else f'[[{Tm}|{Fm}|{Tm}|{Fm}]]'
    return f'在命题 {" ".join(props)} 下 使下列所有约束同时为真 {"; ".join(lines)} 请给出满足条件的唯一赋值 按顺序输出为 {order_hint} 真值标记使用{Tm}与{Fm} 输出格式为 [[按顺序的真值条目]] 示例 {sample}'

def solve_q6(q6_spec, op_pack):
    """返回唯一赋值，格式 [[T|F|...]] 按 q6_spec["props"] 顺序输出"""
    props = q6_spec['props']
    cs = q6_spec['constraints']
    sols = []
    for bits in itertools.product([False, True], repeat=len(props)):
        vals = dict(zip(props, bits))
        ok = True
        for fml in cs:
            if not _eval_formula(fml, vals, op_pack):
                ok = False
                break
        if ok:
            sols.append(vals)
        if len(sols) > 1:
            break
    if len(sols) != 1:
        return '[[ERROR]]'
    marks = []
    for p in props:
        marks.append(op_pack['T'] if sols[0][p] else op_pack['F'])
    return f'[[{"|".join(marks)}]]'

def assert_q6(q6_spec, ans, op_pack):
    return ans == solve_q6(q6_spec, op_pack)

# -----------------------
# 全局唯一性与有效性验证
# -----------------------
def verify_unique_all(q1_specs, q2_specs, q3_spec, q4_spec, q5_spec, q6_spec, op_pack, time_limit_sec=5.0):
    start = time.time()
    # Q1 检查
    types = [s['type'] for s in q1_specs]
    if len(types) >= 3 and not all(t in types for t in ['AND', 'OR', 'XOR']):
        return False
    if len(types) == 2 and 'XOR' not in types:
        return False
    _ = symbolize_q1(q1_specs, op_pack)
    if time.time() - start > time_limit_sec:
        return False
    # Q2 检查
    cnt_cond = sum(1 for sp in q2_specs if sp['type'] == 'COND')
    cnt_bi = sum(1 for sp in q2_specs if sp['type'] == 'BICOND')
    has_neg = any(sp['neg_left'] or sp['neg_right'] for sp in q2_specs)
    if len(q2_specs) >= 3 and not (cnt_cond >= 2 and cnt_bi >= 1):
        return False
    if not has_neg:
        return False
    _ = symbolize_q2(q2_specs, op_pack)
    if time.time() - start > time_limit_sec:
        return False
    # Q3 检查：两式非永真/永假且不等价
    f1 = q3_spec['f1']
    f2 = q3_spec['f2']
    def is_tauto(form):
        names = _extract_props(form)
        for bits in itertools.product([False, True], repeat=len(names)):
            vals = dict(zip(names, bits))
            if not _eval_formula(form, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'}):
                return False
        return True
    def is_contra(form):
        names = _extract_props(form)
        for bits in itertools.product([False, True], repeat=len(names)):
            vals = dict(zip(names, bits))
            if _eval_formula(form, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'}):
                return False
        return True
    def equivalent(fx, fy):
        names = sorted(set(_extract_props(fx)) | set(_extract_props(fy)))
        for bits in itertools.product([False, True], repeat=len(names)):
            vals = dict(zip(names, bits))
            if _eval_formula(fx, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'}) != \
               _eval_formula(fy, vals, {'NOT': '~', 'AND': '&', 'OR': '||', 'IMP': '=::>', 'BICOND': '=', 'T': 'T', 'F': 'F'}):
                return False
        return True
    if is_tauto(f1) or is_contra(f1) or is_tauto(f2) or is_contra(f2) or equivalent(f1, f2):
        return False
    _ = truth_values_q3(q3_spec, op_pack)
    if time.time() - start > time_limit_sec:
        return False
    # Q4 检查
    lvl = level_q4(q4_spec, op_pack)
    if lvl not in {'[[A]]', '[[B]]', '[[C]]', '[[D]]'}:
        return False
    # Q5 检查
    if _classify_single(q5_spec['f2'], op_pack) != 'C':
        return False
    _ = classify_q5(q5_spec, op_pack)
    if time.time() - start > time_limit_sec:
        return False
    # Q6 检查：结构性覆盖 + 唯一赋值
    props = q6_spec['props']
    cs = q6_spec['constraints']
    has_imp_or_bic = any((op_pack['IMP'] in z) or (op_pack['BICOND'] in z) for z in cs)
    has_not = any(op_pack['NOT'] in z for z in cs)
    has_and_or = any((op_pack['AND'] in z) or (op_pack['OR'] in z) for z in cs)
    if not (has_imp_or_bic and has_not and has_and_or):
        return False
    sols = []
    for bits in itertools.product([False, True], repeat=len(props)):
        vals = dict(zip(props, bits))
        ok = True
        for fml in cs:
            if not _eval_formula(fml, vals, op_pack):
                ok = False
                break
        if ok:
            sols.append(vals)
        if len(sols) > 1:
            break
    if len(sols) != 1:
        return False
    _ = solve_q6(q6_spec, op_pack)
    return True

# -----------------------
# 最终答案拼接与校验
# -----------------------
def final_concat(a1, a2, a3, a4, a5, a6):
    """将六个小问答案用====拼接"""
    return f'{a1}===={a2}===={a3}===={a4}===={a5}===={a6}'

def assert_final(q1_specs, q2_specs, q3_spec, q4_spec, q5_spec, q6_spec, op_pack, ans):
    s1 = symbolize_q1(q1_specs, op_pack)
    s2 = symbolize_q2(q2_specs, op_pack)
    s3 = truth_values_q3(q3_spec, op_pack)
    s4 = level_q4(q4_spec, op_pack)
    s5 = classify_q5(q5_spec, op_pack)
    s6 = solve_q6(q6_spec, op_pack)
    expect = final_concat(s1, s2, s3, s4, s5, s6)
    if ans != expect:
        return False
    return verify_unique_all(q1_specs, q2_specs, q3_spec, q4_spec, q5_spec, q6_spec, op_pack)

# -----------------------
# 最终作答示例（与符号包一致）
# -----------------------
def render_q_all_sample(op_pack):
    Tm, Fm = op_pack['T'], op_pack['F']
    sample_q1 = '[[p1' + op_pack['AND'] + 'p2]]'
    sample_q2 = '[[p1' + op_pack['IMP'] + 'p2]]'
    sample_q3 = f'[[T:{Tm}|{Fm}|{Tm};F:{Fm}|{Fm}|{Fm}]];[[T:{Tm}|{Fm}|{Fm};F:{Fm}|{Tm}|{Fm}]]'
    sample_q4 = '[[C]]'
    sample_q5 = '[[A]];[[C]]'
    sample_q6 = f'[[{Tm}|{Fm}|{Tm}]]'
    return f'{sample_q1}===={sample_q2}===={sample_q3}===={sample_q4}===={sample_q5}===={sample_q6}'