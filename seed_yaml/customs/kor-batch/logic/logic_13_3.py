# logic_13_0.py
# 自定义运算符文件，供YAML通过 custom_operator 引入
# 注意：函数名需与YAML中声明的完全一致
# 本文件实现题目素材生成、唯一性与多样性校验、答案计算与文本渲染逻辑

import random
import time

# ------------- 基础格式与工具函数 -------------

def _rng(seed):
    return random.Random(seed)

def _choose(rng, pool, k=1):
    pool = list(pool)
    rng.shuffle(pool)
    return pool[:k]

def _time_phrase_to_op(phrase):
    # 映射：过去某时→H，过去时期或过去一直→A，未来某时→F，未来时期或未来一直→G，现在→T
    mapping = {
        '过去某时': 'H',
        '过去时期': 'A',
        '过去一直': 'A',
        '未来某时': 'F',
        '未来时期': 'G',
        '未来一直': 'G',
        '现在': 'T',
    }
    return mapping.get(phrase, 'H')

def _build_prop(op, neg):
    # 统一使用 p 作为普通命题
    return f'{op}{"¬" if neg else ""}p'

# 关系分类字母：A:※, B:↦, C:⚭, D:⁂
def _classify_pair(l, r):
    # 输入 l,r: dict {'op': 'A/H/F/G/T', 'neg': bool}
    if (l['op'] == 'A' and not l['neg'] and r['op'] == 'H' and r['neg']) or \
       (l['op'] == 'A' and l['neg'] and r['op'] == 'H' and not r['neg']) or \
       (l['op'] == 'G' and not l['neg'] and r['op'] == 'F' and r['neg']) or \
       (l['op'] == 'G' and l['neg'] and r['op'] == 'F' and not r['neg']):
        return 'A'  # ※ 不能同真也不能同假
    if (l['op'] == 'A' and not l['neg'] and r['op'] == 'A' and r['neg']) or \
       (l['op'] == 'G' and not l['neg'] and r['op'] == 'G' and r['neg']):
        return 'B'  # ↦ 不能同真可同假
    if (l['op'] == 'H' and not l['neg'] and r['op'] == 'H' and r['neg']) or \
       (l['op'] == 'F' and not l['neg'] and r['op'] == 'F' and r['neg']):
        return 'C'  # ⚭ 不能同假可同真
    if (l['op'] == 'A' and r['op'] == 'H' and l['neg'] == r['neg']) or \
       (l['op'] == 'G' and r['op'] == 'F' and l['neg'] == r['neg']):
        return 'D'  # ⁂ 可同真可同假
    return 'D'

# ------------- q1：符号化命题 -------------

def make_q1_data(person_pool, city_pool, verb_pool, time_phrases, seed):
    """
    生成两条自然语言命题及其内部结构，返回：
    {
      'sentences': [str, str],
      'structs': [
          {'op': 'H/A/F/G/T', 'neg': bool, 'person': str, 'verb': str, 'city': str or None, 'time_phrase': str},
          {...}
      ]
    }
    """
    rng = _rng(seed)
    persons = _choose(rng, person_pool, 2)
    # 包含地点类谓词关键词：工作、居住
    loc_verbs = [v for v in verb_pool if ('工作' in v or '居住' in v)]
    nonloc_verbs = [v for v in verb_pool if v not in loc_verbs]
    if len(loc_verbs) == 0:
        loc_verbs = ['工作']
    if len(nonloc_verbs) == 0:
        nonloc_verbs = ['认真工作']
    v1 = _choose(rng, loc_verbs, 1)[0]
    v2 = _choose(rng, nonloc_verbs, 1)[0]
    c1 = _choose(rng, city_pool, 1)[0]
    # 时间短语与否定
    t1 = _choose(rng, time_phrases, 1)[0]
    t2 = _choose(rng, time_phrases, 1)[0]
    neg1 = rng.choice([True, False])
    neg2 = rng.choice([True, False])

    # 保证两条命题在 (op, neg) 组合上不完全相同，避免显见线索
    op1 = _time_phrase_to_op(t1)
    op2 = _time_phrase_to_op(t2)
    tries = 0
    while op1 == op2 and neg1 == neg2 and tries < 5:
        t2 = _choose(rng, time_phrases, 1)[0]
        neg2 = rng.choice([True, False])
        op2 = _time_phrase_to_op(t2)
        tries += 1

    s1 = f'{persons[0]}{t1}{("没有" if neg1 else "")}在{c1}{v1}'
    s2 = f'{persons[1]}{t2}{("并非" if neg2 else "")}{v2}'

    structs = [
        {'op': _time_phrase_to_op(t1), 'neg': neg1, 'person': persons[0], 'verb': v1, 'city': c1, 'time_phrase': t1},
        {'op': _time_phrase_to_op(t2), 'neg': neg2, 'person': persons[1], 'verb': v2, 'city': None, 'time_phrase': t2},
    ]
    return {'sentences': [s1, s2], 'structs': structs}

def answer_q1(q1_data):
    """
    根据 q1_data 结构输出符号化答案，格式：'[[Op];[Op]]'，例如：'[[Hp];[A¬p]]'
    """
    structs = q1_data['structs']
    a1 = _build_prop(structs[0]['op'], structs[0]['neg'])
    a2 = _build_prop(structs[1]['op'], structs[1]['neg'])
    return f'[[{a1}];[{a2}]]'

# ------------- q2：关系类型判断 -------------

def make_q2_data(person_pool, city_pool, verb_pool, time_phrases, seed):
    """
    生成两对命题，用于关系判断。返回：
    {
      'pairs': [
        {'left': {'op':..., 'neg':...}, 'right': {'op':..., 'neg':...}, 'desc_left': str, 'desc_right': str},
        {...}
      ]
    }
    """
    rng = _rng(seed + 7)
    persons = _choose(rng, person_pool, 2)
    v = _choose(rng, verb_pool, 1)[0]
    c = _choose(rng, city_pool, 1)[0]

    # 随机选择两种关系类型来生成对（两种不同）
    relation_pool = ['STAR', 'ARROW', 'CIRCLE', 'ASTER']  # 分别对应※、↦、⚭、⁂
    chosen_relations = _choose(rng, relation_pool, 2)

    def mk_desc(p, phrase, neg, city, verb):
        if city is not None:
            return f'{p}{phrase}{("没有" if neg else "")}在{city}{verb}'
        else:
            return f'{p}{phrase}{("并非" if neg else "")}{verb}'

    def mk_pair(rel_tag):
        # STAR: (Ap, H¬p) 或变体
        # ARROW: (Ap, A¬p) 或 (Gp, G¬p)
        # CIRCLE: (Hp, H¬p) 或 (Fp, F¬p)
        # ASTER: (Ap, Hp) 或 (Gp, Fp) 或其否定变体
        tA = '过去一直'
        tH = '过去某时'
        tG = '未来一直'
        tF = '未来某时'
        if rel_tag == 'STAR':
            left = {'op': 'A', 'neg': False}
            right = {'op': 'H', 'neg': True}
            dleft = mk_desc(persons[0], tA, left['neg'], c, v)
            dright = mk_desc(persons[0], tH, right['neg'], c, v)
        elif rel_tag == 'ARROW':
            if _rng(seed + 70007).choice([True, False]):
                left = {'op': 'A', 'neg': False}
                right = {'op': 'A', 'neg': True}
                dleft = mk_desc(persons[0], tA, left['neg'], c, v)
                dright = mk_desc(persons[0], tA, right['neg'], c, v)
            else:
                left = {'op': 'G', 'neg': False}
                right = {'op': 'G', 'neg': True}
                dleft = mk_desc(persons[1], tG, left['neg'], None, v)
                dright = mk_desc(persons[1], tG, right['neg'], None, v)
        elif rel_tag == 'CIRCLE':
            if _rng(seed + 80008).choice([True, False]):
                left = {'op': 'H', 'neg': False}
                right = {'op': 'H', 'neg': True}
                dleft = mk_desc(persons[0], tH, left['neg'], c, v)
                dright = mk_desc(persons[0], tH, right['neg'], c, v)
            else:
                left = {'op': 'F', 'neg': False}
                right = {'op': 'F', 'neg': True}
                dleft = mk_desc(persons[1], tF, left['neg'], None, v)
                dright = mk_desc(persons[1], tF, right['neg'], None, v)
        else:  # ASTER
            if _rng(seed + 90009).choice([True, False]):
                left = {'op': 'A', 'neg': _rng(seed + 91010).choice([False, True])}
                right = {'op': 'H', 'neg': left['neg']}
                dleft = mk_desc(persons[0], tA, left['neg'], c, v)
                dright = mk_desc(persons[0], tH, right['neg'], c, v)
            else:
                left = {'op': 'G', 'neg': _rng(seed + 92020).choice([False, True])}
                right = {'op': 'F', 'neg': left['neg']}
                dleft = mk_desc(persons[1], tG, left['neg'], None, v)
                dright = mk_desc(persons[1], tF, right['neg'], None, v)
        return {'left': left, 'right': right, 'desc_left': dleft, 'desc_right': dright, 'rel_tag': rel_tag}

    pairs = [mk_pair(chosen_relations[0]), mk_pair(chosen_relations[1])]
    return {'pairs': pairs}

def answer_q2(q2_data):
    """
    根据 pairs 判断每对的关系类型，输出 '[[A];[B]]' 等（A 为 ※，B 为 ↦，C 为 ⚭，D 为 ⁂）
    """
    p1 = q2_data['pairs'][0]
    p2 = q2_data['pairs'][1]
    a1 = _classify_pair(p1['left'], p1['right'])
    a2 = _classify_pair(p2['left'], p2['right'])
    return f'[[{a1}];[{a2}]]'

# ------------- q3：公式编号识别（多公式可变生成） -------------

def make_q3_data(person_pool, city_pool, verb_pool, seed):
    """
    随机生成一个可由规则直接对应的陈述形式，返回：
    {
      'text': str,
      'formula_id': int
    }
    覆盖公式：1,2,3,4,5,7,8
    """
    rng = _rng(seed + 23)
    p = _choose(rng, person_pool, 1)[0]
    v = _choose(rng, verb_pool, 1)[0]
    # 判断是否需要地点
    needs_city = ('工作' in v or '居住' in v)
    c = _choose(rng, city_pool, 1)[0] if needs_city else None

    # 选择公式编号
    fid = rng.choice([1, 2, 3, 4, 5, 7, 8])

    # 针对不同公式生成“已知…则…”或等价句式（简洁表达）
    if fid == 1:
        # Hp → ¬H¬p
        premise = f'{p}过去某时{("在" + c if needs_city else "")}{v}' if needs_city else f'{p}过去某时{v}'
        conclusion = f'过去并非存在{p}{("不在" + c if needs_city else "不")}{v}的时刻'
        text = f'已知 {premise} 则 {conclusion}'
    elif fid == 2:
        # Fp → ¬F¬p
        premise = f'{p}未来某时将{("在" + c if needs_city else "")}{v}'
        conclusion = f'未来并非存在{p}{("不在" + c if needs_city else "不")}{v}的时刻'
        text = f'已知 {premise} 则 {conclusion}'
    elif fid == 3:
        # Gp → ¬G¬p
        premise = f'{p}未来一直将会{("在" + c if needs_city else "")}{v}'
        conclusion = f'未来并非一直{("不在" + c if needs_city else "不")}{v}'
        text = f'已知 {premise} 则 {conclusion}'
    elif fid == 4:
        # H¬p ↔ ¬Ap
        if needs_city:
            left = f'{p}在过去某时没有在{c}{v}'
            right = f'非{p}过去一直在{c}{v}'
        else:
            left = f'{p}在过去某时并非{v}'
            right = f'非{p}过去一直{v}'
        text = f'{right} 与 {left} 等价'
    elif fid == 5:
        # Ap → ¬A¬p
        premise = f'{p}过去一直{("在" + c if needs_city else "")}{v}'
        conclusion = f'过去并非一直{("不在" + c if needs_city else "不")}{v}'
        text = f'已知 {premise} 则 {conclusion}'
    elif fid == 7:
        # ¬Hp → H¬p
        premise = f'{p}过去某时并未{("在" + c if needs_city else "")}{v}'
        conclusion = f'{p}过去某时{("不在" + c if needs_city else "不")}{v}'
        text = f'已知 {premise} 则 {conclusion}'
    else:
        # fid == 8: ¬Fp → F¬p
        premise = f'{p}未来某时并不会{("在" + c if needs_city else "")}{v}'
        conclusion = f'{p}未来某时{("不在" + c if needs_city else "不")}{v}'
        text = f'已知 {premise} 则 {conclusion}'

    return {'text': text, 'formula_id': fid}

def answer_q3(q3_data):
    return f'[[{q3_data["formula_id"]}]]'

# ------------- q4：按规则进行推理选择（包含链式与单步两类模板） -------------

def make_q4_data(person_pool, verb_pool, seed, difficulty_seed):
    """
    随机选取一个模板：
    - 单步模板：从某前提推出唯一正确项（1,2,3,5,7,8）
    - 链式模板：前提为 ¬Hp，正确项为 ¬Ap（不出现 H¬p 作为选项，确保唯一性）
    难度控制：difficulty_seed >= 2 时强制选择链式模板，提高多步推演比例。
    返回包含 premise、options、correct 等。
    """
    rng = _rng(seed + 101)

    def mk_single_step():
        formula_candidates = [1, 2, 3, 5, 7, 8]
        fid = rng.choice(formula_candidates)
        person = _choose(rng, person_pool, 1)[0]
        verb = _choose(rng, verb_pool, 1)[0]

        if fid == 1:
            # Hp → ¬H¬p
            premise = f'{person}过去某时{verb}'
            base = [
                ('A', f'过去并非存在{person}不{verb}的时刻', {'op': 'H', 'neg': None, 'composite': 'not(H(not p))'}, True),
                ('B', f'{person}未来一直会{verb}', {'op': 'G', 'neg': False}, False),
                ('C', f'{person}现在{verb}', {'op': 'T', 'neg': False}, False),
                ('D', f'{person}过去一直{verb}', {'op': 'A', 'neg': False}, False),
            ]
        elif fid == 2:
            # Fp → ¬F¬p
            premise = f'{person}未来某时将{verb}'
            base = [
                ('A', f'未来并非存在{person}不{verb}的时刻', {'op': 'F', 'neg': None, 'composite': 'not(F(not p))'}, True),
                ('B', f'{person}过去某时不{verb}', {'op': 'H', 'neg': True}, False),
                ('C', f'{person}过去一直不{verb}', {'op': 'A', 'neg': True}, False),
                ('D', f'{person}现在不{verb}', {'op': 'T', 'neg': True}, False),
            ]
        elif fid == 3:
            # Gp → ¬G¬p
            premise = f'{person}未来一直将会{verb}'
            base = [
                ('A', f'未来并非一直不{verb}', {'op': 'G', 'neg': None, 'composite': 'not(G(not p))'}, True),
                ('B', f'{person}过去某时不{verb}', {'op': 'H', 'neg': True}, False),
                ('C', f'{person}过去一直不{verb}', {'op': 'A', 'neg': True}, False),
                ('D', f'{person}现在不{verb}', {'op': 'T', 'neg': True}, False),
            ]
        elif fid == 5:
            # Ap → ¬A¬p
            premise = f'{person}过去一直{verb}'
            base = [
                ('A', f'过去并非一直不{verb}', {'op': 'A', 'neg': None, 'composite': 'not(A(not p))'}, True),
                ('B', f'{person}未来一直会{verb}', {'op': 'G', 'neg': False}, False),
                ('C', f'{person}现在{verb}', {'op': 'T', 'neg': False}, False),
                ('D', f'{person}过去一直不{verb}', {'op': 'A', 'neg': True}, False),
            ]
        elif fid == 7:
            # ¬Hp → H¬p
            premise = f'{person}过去某时并未{verb}'
            base = [
                ('A', f'{person}过去某时不{verb}', {'op': 'H', 'neg': True}, True),
                ('B', f'{person}过去一直{verb}', {'op': 'A', 'neg': False}, False),
                ('C', f'{person}未来某时{verb}', {'op': 'F', 'neg': False}, False),
                ('D', f'{person}现在{verb}', {'op': 'T', 'neg': False}, False),
            ]
        else:
            # fid == 8: ¬Fp → F¬p
            premise = f'{person}未来某时并不会{verb}'
            base = [
                ('A', f'{person}未来某时不{verb}', {'op': 'F', 'neg': True}, True),
                ('B', f'{person}过去某时{verb}', {'op': 'H', 'neg': False}, False),
                ('C', f'{person}过去一直{verb}', {'op': 'A', 'neg': False}, False),
                ('D', f'{person}现在{verb}', {'op': 'T', 'neg': False}, False),
            ]
        return premise, base

    def mk_chain():
        # 链式：¬Hp → H¬p（7），H¬p ↔ ¬Ap（4），唯一正确项：¬Ap（不出现 H¬p 或其等价表述）
        person = _choose(rng, person_pool, 1)[0]
        verb = _choose(rng, verb_pool, 1)[0]
        premise = f'{person}过去某时并未{verb}'
        base = [
            ('A', f'非{person}过去一直{verb}', {'op': 'A', 'neg': None, 'composite': 'not(A(p))'}, True),  # ¬Ap
            ('B', f'{person}未来某时不{verb}', {'op': 'F', 'neg': True}, False),
            ('C', f'{person}过去一直不{verb}', {'op': 'A', 'neg': True}, False),
            ('D', f'{person}过去某时{verb}', {'op': 'H', 'neg': False}, False),
        ]
        return premise, base

    # 难度控制：difficulty_seed >= 2 时优先链式
    if difficulty_seed >= 2 or rng.random() < 0.5:
        premise, base = mk_chain()
    else:
        premise, base = mk_single_step()

    rng.shuffle(base)
    letters = ['A', 'B', 'C', 'D']
    options = {}
    opt_meta = {}
    correct_letter = None
    correct_count = 0
    for i, (_, text, meta, is_corr) in enumerate(base):
        lab = letters[i]
        options[lab] = text
        opt_meta[lab] = {'meta': meta, 'is_corr': is_corr}
        if is_corr:
            correct_letter = lab
            correct_count += 1

    # 一致性断言：必须恰有一项为真
    if correct_count != 1:
        # 兜底保证
        for lab in letters:
            opt_meta[lab]['is_corr'] = False
        correct_letter = 'A'
        opt_meta['A']['is_corr'] = True

    return {
        'premise': premise,
        'options': options,
        'correct': correct_letter,
        'meta': {'opt_meta': opt_meta}
    }

def answer_q4(q4_data):
    return f'[[{q4_data["correct"]}]]'

def _verify_q4_unique(q4_data):
    # 根据生成时的标注校验正确项唯一性
    opt_meta = q4_data.get('meta', {}).get('opt_meta', {})
    true_marks = [k for k, v in opt_meta.items() if v.get('is_corr', False)]
    return len(true_marks) == 1 and q4_data.get('correct', None) in true_marks

# ------------- q5：多步链式推理（至少两步） -------------

def make_q5_data(person_pool, city_pool, verb_pool, seed):
    """
    选取可触发两步推理链的前提：
    模板：已知 ¬Hp，依据 7: ¬Hp→H¬p 与 4: H¬p↔¬Ap 推出最简规范结论 ¬Ap。
    返回：
    {
      'premise_text': str,  # 自然语言（不泄露答案）
      'answer_prop': '¬Ap'
    }
    """
    rng = _rng(seed + 211)
    person = _choose(rng, person_pool, 1)[0]
    verb = _choose(rng, verb_pool, 1)[0]
    # 是否需要地点（不影响结论，仅用于自然语言可读性）
    needs_city = ('工作' in verb or '居住' in verb)
    city = _choose(rng, city_pool, 1)[0] if needs_city else None

    if needs_city:
        premise_text = f'已知 {person}过去某时并未在{city}{verb} 依据上方规则推出不含量词的最简结论 请按 [[命题]] 格式输出 不要添加其他字符'
    else:
        premise_text = f'已知 {person}过去某时并未{verb} 依据上方规则推出不含量词的最简结论 请按 [[命题]] 格式输出 不要添加其他字符'

    return {'premise_text': premise_text, 'answer_prop': '¬Ap'}

def answer_q5(q5_data):
    # 链式推理：¬Hp → H¬p（7），H¬p ↔ ¬Ap（4），最简规范结论为 ¬Ap
    return f'[[{q5_data["answer_prop"]}]]'

# ------------- 文本渲染辅助（供 variables 生成 query 文本） -------------

def render_q1_desc(q1_data):
    s1, s2 = q1_data['sentences']
    return (
        '1 符号化以下命题 使用 p 表示普通命题 输出格式 [[X];[Y]] 其中每项形如 Op 或 O¬p O 取 H A F G T 不要添加其他字符 示例 [[Hp];[A¬p]]\n'
        f'1 {s1}\n2 {s2}'
    )

def render_q2_desc(q2_data):
    p1, p2 = q2_data['pairs']
    return (
        '2 下列句子分别属于哪种关系 选项 A 为 ※ 关系 B 为 ↦ 关系 C 为 ⚭ 关系 D 为 ⁂ 关系 '
        '请仅按 [[A/B/C/D];[A/B/C/D]] 输出 不要添加其他字符 示例 [[A];[C]]\n'
        f'1 {p1["desc_left"]} 与 {p1["desc_right"]}\n'
        f'2 {p2["desc_left"]} 与 {p2["desc_right"]}'
    )

def render_q3_desc(q3_data):
    return (
        f'3 {q3_data["text"]} 这对应哪条推理公式 请仅按 [[number]] 输出 不要添加其他字符 示例 [[4]]'
    )

def render_q4_desc(q4_data):
    # 不暴露模板类别，统一以“依据规则进行判断”
    opts = q4_data['options']
    return (
        f'4 依据题面所给规则 从 {q4_data["premise"]} 可推出下列哪项 '
        '请仅按 [[A/B/C/D]] 输出 不要添加其他字符 示例 [[A]]\n'
        f'A {opts["A"]}\nB {opts["B"]}\nC {opts["C"]}\nD {opts["D"]}'
    )

def render_q5_desc(q5_data):
    return f'5 {q5_data["premise_text"]} 示例 [[Hp]]'

# ------------- 统一打包与唯一性校验 -------------

def _verify_q2_diverse(q2_data):
    # 要求两对关系类型不同，提高推理丰富度
    p1, p2 = q2_data['pairs']
    a1 = _classify_pair(p1['left'], p1['right'])
    a2 = _classify_pair(p2['left'], p2['right'])
    return a1 != a2

def _verify_q1_nontrivial(q1_data):
    # 避免两条命题在 (op,neg) 上完全相同
    s = q1_data['structs']
    return not (s[0]['op'] == s[1]['op'] and s[0]['neg'] == s[1]['neg'])

def make_all_pack(person_pool, city_pool, verb_pool, time_phrases, seed, difficulty_seed):
    """
    统一生成并验证整套题：
    - Q4 唯一正确选项（链式概率由 difficulty_seed 控制）
    - Q2 两对关系类型不同
    - Q1 非平凡性（两条命题在 (op,neg) 不完全相同）
    返回打包文本与答案
    """
    rng = _rng(seed + difficulty_seed * 10007)
    max_tries = 80
    start = time.time()
    for _ in range(max_tries):
        s1 = rng.randint(1, 10**6)
        s2 = rng.randint(1, 10**6)
        s3 = rng.randint(1, 10**6)
        s4 = rng.randint(1, 10**6)
        s5 = rng.randint(1, 10**6)

        q1d = make_q1_data(person_pool, city_pool, verb_pool, time_phrases, s1)
        q2d = make_q2_data(person_pool, city_pool, verb_pool, time_phrases, s2)
        q3d = make_q3_data(person_pool, city_pool, verb_pool, s3)
        q4d = make_q4_data(person_pool, verb_pool, s4, difficulty_seed)
        q5d = make_q5_data(person_pool, city_pool, verb_pool, s5)

        if not _verify_q4_unique(q4d):
            if time.time() - start > 150:
                break
            continue
        if not _verify_q2_diverse(q2d):
            if time.time() - start > 150:
                break
            continue
        if not _verify_q1_nontrivial(q1d):
            if time.time() - start > 150:
                break
            continue

        t1 = render_q1_desc(q1d)
        t2 = render_q2_desc(q2d)
        t3 = render_q3_desc(q3d)
        t4 = render_q4_desc(q4d)
        t5 = render_q5_desc(q5d)

        a1 = answer_q1(q1d)
        a2 = answer_q2(q2d)
        a3 = answer_q3(q3d)
        a4 = answer_q4(q4d)
        a5 = answer_q5(q5d)

        pack = {
            'q1_data': q1d, 'q2_data': q2d, 'q3_data': q3d, 'q4_data': q4d, 'q5_data': q5d,
            'q1_text': t1, 'q2_text': t2, 'q3_text': t3, 'q4_text': t4, 'q5_text': t5,
            'answers': {'q1': a1, 'q2': a2, 'q3': a3, 'q4': a4, 'q5': a5},
            'ok': True
        }
        return pack

    # 兜底
    q1d = make_q1_data(person_pool, city_pool, verb_pool, time_phrases, seed + 1)
    q2d = make_q2_data(person_pool, city_pool, verb_pool, time_phrases, seed + 2)
    q3d = make_q3_data(person_pool, city_pool, verb_pool, seed + 3)
    q4d = make_q4_data(person_pool, verb_pool, seed + 4, difficulty_seed)
    q5d = make_q5_data(person_pool, city_pool, verb_pool, seed + 5)
    return {
        'q1_data': q1d, 'q2_data': q2d, 'q3_data': q3d, 'q4_data': q4d, 'q5_data': q5d,
        'q1_text': render_q1_desc(q1d),
        'q2_text': render_q2_desc(q2d),
        'q3_text': render_q3_desc(q3d),
        'q4_text': render_q4_desc(q4d),
        'q5_text': render_q5_desc(q5d),
        'answers': {
            'q1': answer_q1(q1d),
            'q2': answer_q2(q2d),
            'q3': answer_q3(q3d),
            'q4': answer_q4(q4d),
            'q5': answer_q5(q5d)
        },
        'ok': True
    }

# ------------- 安全获取答案的自定义操作符（供YAML ans_formula使用） -------------

def get_ans(qpack, key):
    """
    安全获取答案文本，避免在YAML中直接进行嵌套字典索引造成引号冲突
    返回固定格式字符串，题面已明确输出格式与示例
    """
    return qpack['answers'][key]