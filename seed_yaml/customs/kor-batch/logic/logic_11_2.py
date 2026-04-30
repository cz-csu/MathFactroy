# logic_11_0.py
import random
import time
import re

# ---------------------------------------------
# Utility: generate proposition letters p, q, r, s, t, u, v
# ---------------------------------------------
def make_prop_letters(n):
    base = ['p', 'q', 'r', 's', 't', 'u', 'v']
    return base[:max(1, min(n, len(base)))]

# ---------------------------------------------
# Utility: join a list by single space (no quotes)
# ---------------------------------------------
def join_with_space(lst):
    return ' '.join(str(x) for x in lst)

# ---------------------------------------------
# Build a fixed-format example answer for instruction
# Five segments joined by given separator
# Ensure Q2 segment strictly follows [[[...]];[[...]]] format
# ---------------------------------------------
def build_example_answer(separator):
    # 示例仅演示格式，不代表当前题面
    q1 = '[[p]]'
    q2 = '[[[p]];[[$(p>q)]]]'
    q3 = '[[A];[B]]'
    q4 = '[[3]]'
    q5 = '[[D]]'
    return separator.join([q1, q2, q3, q4, q5])

# ---------------------------------------------
# Rule base: (code, text)
# ---------------------------------------------
def _base_rules_texts():
    return [
        ('R1', '#x 成立则 $!x 不成立'),
        ('R2', '#x 成立则 $x 也成立'),
        ('R3', '$(x>y) 与 #x 不足以推出 #y'),
        ('R4', '$x 与 $(x>y) 不足以推出 #y'),
        ('R5', '!(#x 与 #!x) 必然项不可同时为真'),
        ('R6', '$x 与 $!x 可以相容'),
        ('R7', '#(x-!x) 必然排中律'),
        ('R8', '#(x>y) 与 #x 推出 #y'),
        ('R9', '$x 与 #!x 可以相容'),
        ('R10', '#!x 与 #x 构成矛盾')
    ]

# ---------------------------------------------
# Generate catalog ensuring R2 & R8 included, size = tasks_num
# Return list of dict: {'idx':int,'code':str,'text':str}
# ---------------------------------------------
def _make_catalog(rnd, tasks_num):
    base = _base_rules_texts()
    must = [b for b in base if b[0] in ('R2', 'R8')]
    others = [b for b in base if b[0] not in ('R2', 'R8')]
    rnd.shuffle(others)
    k = max(2, min(tasks_num, len(base)))
    selected = must[:]
    need = k - len(selected)
    if need > 0:
        selected.extend(others[:need])
    rnd.shuffle(selected)
    catalog = []
    for i, (code, txt) in enumerate(selected):
        catalog.append({'idx': i + 1, 'code': code, 'text': txt})
    return catalog

def _catalog_text(catalog):
    return '\n'.join([f'({it["idx"]}) {it["text"]}' for it in catalog])

def _index_of_code(catalog, code):
    for it in catalog:
        if it['code'] == code:
            return it['idx']
    return None

# ---------------------------------------------
# Pretty render helpers for task texts
# ---------------------------------------------
def _neg(a):
    return f'非 {a}'

def _or(a, b):
    return f'{a} 或 {b}'

def _imp(a, b):
    return f'{a} 蕴含 {b}'

def _nec(s):
    return f'必然 {s}'

def _pos(s):
    return f'可能 {s}'

# ---------------------------------------------
# Robust parser: Map bracket-formula to natural language statement for Q1/Q2 text
# Handles: #(x-!x), $(x>y), #(x>y), #x, #!x, $x, $!x, !$x
# ---------------------------------------------
def _strip_outer_brackets(s):
    t = s.strip()
    if t.startswith('[[') and t.endswith(']]'):
        return t[2:-2]
    if t.startswith('[') and t.endswith(']'):
        return t[1:-1]
    return t

def _formula_to_text(bracket, a2=None, a3=None):
    s = _strip_outer_brackets(bracket).strip()
    # sequence by specificity
    if s.startswith('!$'):
        atom = s[2:]
        return f'不可能 {atom}'
    if s.startswith('#(') and s.endswith(')'):
        content = s[2:-1]
        m = re.match(r'^([a-z]+)-!([a-z]+)$', content)
        if m:
            x1, x2 = m.group(1), m.group(2)
            if x1 == x2:
                return _nec(_or(x1, _neg(x1)))
        m = re.match(r'^([a-z]+)>(!?[a-z]+)$', content)
        if m:
            x, y = m.group(1), m.group(2)
            ytxt = _neg(y[1:]) if y.startswith('!') else y
            return _nec(_imp(x, ytxt))
    if s.startswith('$(') and s.endswith(')'):
        content = s[2:-1]
        m = re.match(r'^([a-z]+)>([a-z]+)$', content)
        if m:
            x, y = m.group(1), m.group(2)
            return _pos(_imp(x, y))
    if s.startswith('#!'):
        atom = s[2:]
        return _nec(_neg(atom))
    if s.startswith('#'):
        atom = s[1:]
        return _nec(atom)
    if s.startswith('$!'):
        atom = s[2:]
        return _pos(_neg(atom))
    if s.startswith('$'):
        atom = s[1:]
        return _pos(atom)
    return s

# ---------------------------------------------
# Relationship classifier for modal pairs (conforms to printed rules)
# Returns 'A' for compatible, 'B' for contradiction
# Rules used:
# - $x 与 $!x 兼容 (R6)
# - $x 与 #!x 兼容 (R9)
# - #x 与 #!x 矛盾 (R10/R5)
# - #x 与 $!x 矛盾 (由R1: #x -> 不可能非x)
# ---------------------------------------------
def _classify_pair(form1, form2):
    def head(s):
        s = s.strip()
        if s.startswith('#!'):
            return ('#', True)
        if s.startswith('#'):
            return ('#', False)
        if s.startswith('$!'):
            return ('$', True)
        if s.startswith('$'):
            return ('$', False)
        return (None, False)

    h1 = head(form1)
    h2 = head(form2)

    # necessity vs negated necessity => contradiction
    if (h1 == ('#', False) and h2 == ('#', True)) or (h1 == ('#', True) and h2 == ('#', False)):
        return 'B'
    # possibility vs possibility of negation => compatible
    if (h1[0] == '$' and h2[0] == '$') and (h1[1] != h2[1]):
        return 'A'
    # $x and #!x => compatible (R9)
    if (h1 == ('$', False) and h2 == ('#', True)) or (h2 == ('$', False) and h1 == ('#', True)):
        return 'A'
    # #x and $!x => contradiction (R1)
    if (h1 == ('#', False) and h2 == ('$', True)) or (h2 == ('#', False) and h1 == ('$', True)):
        return 'B'
    # default: treat as compatible
    return 'A'

# ---------------------------------------------
# Instantiate a concrete inference example for a rule (for Q4)
# ---------------------------------------------
def _instantiate_rule_example(rule_code, a2, a3):
    if rule_code == 'R2':
        # Premise: #a2 ; Conclusion: $a2
        premise = [f'#{a2}']
        concl = f'${a2}'
        premise_text = f'前提 {premise[0]}'
        concl_text = f'可得 {concl}'
        return premise_text, concl_text
    elif rule_code == 'R8':
        # Premises: #(a2>a3) and #a2 ; Conclusion: #a3
        premise = [f'#({a2}>{a3})', f'#{a2}']
        concl = f'#{a3}'
        premise_text = f'前提 {premise[0]} 与 {premise[1]}'
        concl_text = f'可得 {concl}'
        return premise_text, concl_text
    # Fallback to R2 pattern
    premise = [f'#{a2}']
    concl = f'${a2}'
    premise_text = f'前提 {premise[0]}'
    concl_text = f'可得 {concl}'
    return premise_text, concl_text

# ---------------------------------------------
# Generate Q3 pairs from compatible/contradictory sets
# ---------------------------------------------
def _generate_q3_pairs(rnd, a2, a3):
    # candidates that require consulting multiple rules
    compat_pairs = [
        (f'${a2}', f'$!{a2}'),  # R6
        (f'${a3}', f'#!{a3}')   # R9
    ]
    contrad_pairs = [
        (f'#{a2}', f'#!{a2}'),  # R10/R5
        (f'#{a3}', f'$!{a3}')   # R1 implication (#x -> !$( !x ))
    ]
    p1 = rnd.choice(compat_pairs)
    p2 = rnd.choice(contrad_pairs)
    # randomize order
    if rnd.randint(0, 1) == 1:
        first, second = p1, p2
    else:
        first, second = p2, p1
    c1 = _classify_pair(first[0], first[1])
    c2 = _classify_pair(second[0], second[1])
    # text for rendering
    t1 = f'{first[0]} 与 {first[1]}'
    t2 = f'{second[0]} 与 {second[1]}'
    return c1, c2, t1, t2

# ---------------------------------------------
# Generate the entire puzzle meta pack
# ---------------------------------------------
def generate_meta_pack(props, tasks_num, separator):
    rnd = random.Random()
    rnd.seed(sum(ord(ch) for ch in ''.join(props)) + tasks_num * 97 + random.randint(1, 10**9))

    # Build catalog and text
    catalog = _make_catalog(rnd, tasks_num)
    catalog_text = _catalog_text(catalog)

    # Q1: template pairs with explicit text
    a1 = rnd.choice(props)
    q1_templates = [
        ('不可能 {a}', f'[[!${a1}]]'),
        ('必然 {a}', f'[[#{a1}]]'),
        ('可能 非 {a}', f'[[$!{a1}]]'),
        ('可能 {a}', f'[[${a1}]]')
    ]
    q1_raw_text, part1 = rnd.choice(q1_templates)
    q1_text = q1_raw_text.format(a=a1)

    # Q2: pick two templates for two statements, render their NL text
    a2 = rnd.choice(props)
    a3 = rnd.choice([p for p in props if p != a2] or [a2])
    q2_candidates = [
        (f'[[#({a2}-!{a2})]]', None),
        (f'[[$({a2}>{a3})]]', None),
        (f'[[#({a3}>!{a2})]]', None),
        (f'[[${a3}]]', None),
        (f'[[#{a2}]]', None),
        (f'[[$!{a3}]]', None)
    ]
    rnd.shuffle(q2_candidates)
    picked = q2_candidates[:2]
    p2_left = picked[0][0]
    p2_right = picked[1][0]
    part2 = f'[{p2_left};{p2_right}]'
    q2_s1_text = _formula_to_text(p2_left)
    q2_s2_text = _formula_to_text(p2_right)

    # Q3: classify two pairs requiring consultation of multiple rules
    c1, c2, q3_pair1_text, q3_pair2_text = _generate_q3_pairs(rnd, a2, a3)
    part3 = f'[[{c1}];[{c2}]]'

    # Q4: choose rule among R2 or R8 that exist in catalog; build instance; locate index
    q4_rule = rnd.choice(['R2', 'R8'])
    q4_idx = _index_of_code(catalog, q4_rule)
    premise_text, concl_text = _instantiate_rule_example(q4_rule, a2, a3)
    part4 = f'[[{q4_idx}]]'

    # Q5: two-step inference:
    # Step1: #(a2>a3) & #a2 -> #a3 (R8)
    # Step2: #(a3>a4) & #a3 -> #a4 (R8)
    # Final: #a4 -> $a4 (R2)
    a4_candidates = [p for p in props if p != a3]
    a4 = rnd.choice(a4_candidates) if a4_candidates else a3
    premise_text_q5 = f'#({a2}>{a3}) 与 #{a2} 以及 #({a3}>{a4}) 为前提'
    labels = ['A', 'B', 'C', 'D']
    target_atom = a4
    distractors = [p for p in props if p != target_atom]
    if len(distractors) == 0:
        distractors = [target_atom, target_atom, target_atom]
    while len(distractors) < 3:
        distractors.append(distractors[rnd.randint(0, max(0, len(distractors)-1))])
    distractors = distractors[:3]
    candidate_atoms = [target_atom] + distractors
    rnd.shuffle(candidate_atoms)
    options = []
    for i, L in enumerate(labels):
        tgt = candidate_atoms[i]
        options.append((L, f'${tgt}'))
    q5_target = f'${target_atom}'
    correct_label = None
    for L, concl in options:
        if concl == q5_target:
            correct_label = L
            break
    part5 = f'[[{correct_label}]]'

    # Build Chinese task text with explicit content
    lines = []
    lines.append('规则表如下：')
    lines.append(catalog_text)
    lines.append('任务说明：')
    # Q1
    lines.append(f'第1问 将下列陈述用括号表达式符号化：{q1_text}')
    # Q2
    lines.append('第2问 写出下列两条陈述的括号表达式，依次用分号分隔并总体加一层方括号：')
    lines.append(f'陈述1 {q2_s1_text}')
    lines.append(f'陈述2 {q2_s2_text}')
    # Q3
    lines.append('第3问 判断下列两个模态公式对的关系，A 表示可相容，B 表示矛盾，并按顺序用分号分隔后加双层方括号：')
    lines.append(f'对1 {q3_pair1_text}')
    lines.append(f'对2 {q3_pair2_text}')
    # Q4
    lines.append('第4问 依据规则表，在下列推理实例中选择对应的规则编号：')
    lines.append(f'{premise_text}，{concl_text}')
    # Q5
    lines.append('第5问 在下列前提下，结合规则表进行必要的两步推演，仅有一个选项可以被推出，选择它的字母：')
    lines.append(f'前提 {premise_text_q5}')
    lines.append('可选项如下：')
    for L, concl in options:
        lines.append(f'{L} {concl}')
    task_text = '\n'.join(lines)

    meta = {
        'props': props,
        'separator': separator,
        'tasks_num': tasks_num,
        'part1': part1,
        'part2': part2,
        'part3': part3,
        'part4': part4,
        'part5': part5,
        'catalog': catalog,
        'task_text': task_text,
        'premise_text_q4': premise_text,
        'concl_text_q4': concl_text,
        'premise_text_q5': premise_text_q5,
        'options': options,
        'correct_label': correct_label,
        'q5_target': q5_target,
        'q4_rule': q4_rule,
        'q4_idx': q4_idx,
        'q1_text': q1_text,
        'q2_s1_text': q2_s1_text,
        'q2_s2_text': q2_s2_text
    }
    return meta

# ---------------------------------------------
# Render description text for YAML desc (no quotes)
# ---------------------------------------------
def render_desc_text(meta_pack, props, separator):
    lines = []
    lines.append('可用原子命题为 ' + join_with_space(props))
    lines.append('规则表与任务如下：')
    lines.append(meta_pack['task_text'])
    lines.append(f'答案格式：按顺序返回五段括号答案并使用分隔符 {separator} 连接，顺序对应 Q1 Q2 Q3 Q4 Q5')
    lines.append('各段格式规范：')
    lines.append('Q1 形如 [[公式]]')
    lines.append('Q2 两条公式分别用双层方括号包裹，再整体用一层方括号，不含空格写作 [[[公式1]];[[公式2]]]')
    lines.append('Q3 形如 [[A];[B]] 或 [[B];[A]]')
    lines.append('Q4 形如 [[编号]]')
    lines.append('Q5 形如 [[字母]]')
    return '\n'.join(lines)

# ---------------------------------------------
# Final combined answer builder
# ---------------------------------------------
def build_final_answer(meta_pack, separator='===='):
    return separator.join([meta_pack['part1'], meta_pack['part2'], meta_pack['part3'], meta_pack['part4'], meta_pack['part5']])

# ---------------------------------------------
# Uniqueness validator (strengthened)
# Ensures Q1/Q2/Q3/Q4/Q5 consistency, shape, no-space requirement,
# and that R8-like rule text appears exactly once in the catalog.
# ---------------------------------------------
def validate_unique(meta_pack):
    t0 = time.time()
    # Shape checks
    p1 = meta_pack.get('part1', '')
    p2 = meta_pack.get('part2', '')
    p3 = meta_pack.get('part3', '')
    p4 = meta_pack.get('part4', '')
    p5 = meta_pack.get('part5', '')
    for seg in (p1, p2, p3, p4, p5):
        if not isinstance(seg, str):
            return False
        if ' ' in seg:
            return False
    ok = True
    ok = ok and p1.startswith('[[') and p1.endswith(']]')
    ok = ok and p2.startswith('[') and p2.endswith(']')
    ok = ok and p3.startswith('[[') and p3.endswith(']]')
    ok = ok and p4.startswith('[[') and p4.endswith(']]')
    ok = ok and p5.startswith('[[') and p5.endswith(']]')
    if not ok:
        return False

    # Q1 mapping check: parsed text equals generated q1_text
    q1_text = meta_pack.get('q1_text', '')
    if _formula_to_text(p1).strip() != q1_text.strip():
        return False

    # Q2 mapping check: extract two inner formulas
    core = p2[1:-1] if len(p2) >= 2 and p2[0] == '[' and p2[-1] == ']' else p2
    inner = re.findall(r'\[\[(.*?)\]\]', core)
    if len(inner) != 2:
        return False
    left_br = f'[[{inner[0]}]]'
    right_br = f'[[{inner[1]}]]'
    if _formula_to_text(left_br).strip() != meta_pack.get('q2_s1_text', '').strip():
        return False
    if _formula_to_text(right_br).strip() != meta_pack.get('q2_s2_text', '').strip():
        return False

    # Catalog presence check for R2 and R8; and R8 text uniqueness
    catalog = meta_pack.get('catalog', [])
    codes = set([it['code'] for it in catalog])
    if 'R2' not in codes or 'R8' not in codes:
        return False
    base = _base_rules_texts()
    r8_text = [t for c, t in base if c == 'R8'][0]
    same_text_count = sum(1 for it in catalog if it['text'] == r8_text)
    if same_text_count != 1:
        return False

    # Q3/Q4 exact equality to generated parts
    if p3 != meta_pack.get('part3', ''):
        return False
    q4_rule = meta_pack.get('q4_rule', None)
    q4_idx = meta_pack.get('q4_idx', None)
    if q4_rule not in ('R2', 'R8') or q4_idx is None:
        return False
    idx_map = {it['code']: it['idx'] for it in catalog}
    if idx_map.get(q4_rule, None) != q4_idx:
        return False
    if p4 != meta_pack.get('part4', ''):
        return False

    # Q5 uniqueness: exactly one option equals target ($a4) and answer equals generated label
    options = meta_pack.get('options', [])
    target = meta_pack.get('q5_target', '')
    correct_label = meta_pack.get('correct_label', None)
    if not target or correct_label is None or not options:
        return False
    cnt = sum(1 for L, concl in options if concl == target)
    if cnt != 1:
        return False
    if p5 != meta_pack.get('part5', ''):
        return False

    # Time guard
    if time.time() - t0 > 170.0:
        return False

    return True