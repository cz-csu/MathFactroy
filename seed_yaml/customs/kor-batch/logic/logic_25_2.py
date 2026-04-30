# logic_25_8.py
# -*- coding: utf-8 -*-
import random
import time

# -----------------------------
# Pattern support and options
# -----------------------------

def get_supported_patterns():
    # 扩展后的谬误模式集合（保持与选项映射一致）
    return ['AffCons', 'IncorrNeg', 'CondSwap', 'MisSuff', 'MisNec']

def make_options_list():
    # 中文化的目标与干扰项（与映射保持一致）
    return [
        '肯定后件法',     # A 目标：AffCons
        '否定前件法',     # B 目标：IncorrNeg
        '互换前后件法',   # C 目标：CondSwap
        '以充分为必要',   # D 目标：MisSuff
        '以必要为充分',   # E 目标：MisNec
        '选言三段误用',   # F 干扰
        '量化置换错误',   # G 干扰
        '非法换质',       # H 干扰
        '不当推论',       # I 干扰
        '子集倒置错误'    # J 干扰
    ]

PATTERN_TO_OPTION_NAME = {
    'AffCons': '肯定后件法',
    'IncorrNeg': '否定前件法',
    'CondSwap': '互换前后件法',
    'MisSuff': '以充分为必要',
    'MisNec': '以必要为充分'
}

# -----------------------------
# General helpers
# -----------------------------

def pick_one(seq):
    # 保证可迭代输入均可随机选择
    return random.choice(list(seq))

def _ensure_unique(seq):
    # 简单去重保持顺序
    seen = set()
    out = []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

# 新增：答案格式化，确保为[[X]]
def enforce_letter_format(letter):
    # 将任意输入规整为单个大写字母A-J
    if not isinstance(letter, str):
        try:
            letter = str(letter)
        except Exception:
            letter = 'A'
    letter = letter.strip().upper()
    allowed = ['A','B','C','D','E','F','G','H','I','J']
    if letter in allowed:
        return letter
    for ch in letter:
        if ch in allowed:
            return ch
    return 'A'

def format_answer(letter):
    l = enforce_letter_format(letter)
    return f'[[{l}]]'

def format_block(prefix, content):
    # 若content为空白，则返回空串；否则返回 "prefix content"
    try:
        txt = str(content).strip()
    except Exception:
        txt = ''
    return f'{prefix} {txt}' if txt else ''

# -----------------------------
# Style pack builders
# -----------------------------

_P_TO_Q_FORMS = [
    ('if', 'then'),                  # if P then Q  -> P->Q
    ('whenever', ''),                # whenever P Q -> P->Q
    ('implies', ''),                 # P implies Q  -> P->Q
    ('sufficient_for', ''),          # P is sufficient for Q -> P->Q
    ('leads_to', ''),                # P leads to Q -> P->Q
    ('results_in', ''),              # P results in Q -> P->Q
    ('follows_from', ''),            # Q follows from P -> P->Q
]
_Q_TO_P_FORMS = [
    ('only_if', ''),                 # Q only if P  -> Q->P
    ('requires', ''),                # Q requires P -> Q->P
    ('is_necessary_for', ''),        # P is necessary for Q -> Q->P
]

_NEGATION_FORMS = [
    'not',
    'does_not_happen',
    'no_occurs',
    'fails_to_occur'
]

_CONCLUSION_PREFIXES = ['therefore', 'hence', 'thus', 'as a result']

def build_style_pack():
    cf = pick_one(_P_TO_Q_FORMS + _Q_TO_P_FORMS)
    nf = pick_one(_NEGATION_FORMS)
    cp = pick_one(_CONCLUSION_PREFIXES)
    return {'cond_form': cf, 'neg_form': nf, 'concl_prefix': cp}

def build_style_pack_for(pattern):
    # 根据目标模式挑选方向安全的条件句式，避免歧义
    if pattern in ('AffCons', 'IncorrNeg', 'CondSwap'):
        cf = pick_one(_P_TO_Q_FORMS)  # 强制 P->Q
    elif pattern in ('MisSuff', 'MisNec'):
        cf = pick_one(_P_TO_Q_FORMS + _Q_TO_P_FORMS)
    else:
        cf = pick_one(_P_TO_Q_FORMS)
    nf = pick_one(_NEGATION_FORMS)
    cp = pick_one(_CONCLUSION_PREFIXES)
    return {'cond_form': cf, 'neg_form': nf, 'concl_prefix': cp}

def _render_conditional(p_text, q_text, cond_form):
    # 根据风格渲染条件句
    tag1, tag2 = cond_form
    if tag1 == 'if':
        return f'if {p_text} then {q_text}'
    elif tag1 == 'whenever':
        return f'whenever {p_text} {q_text}'
    elif tag1 == 'implies':
        return f'{p_text} implies {q_text}'
    elif tag1 == 'sufficient_for':
        return f'{p_text} is sufficient for {q_text}'
    elif tag1 == 'only_if':
        # Q only if P 等价 Q -> P
        return f'{q_text} only if {p_text}'
    elif tag1 == 'requires':
        # Q requires P 等价 Q -> P
        return f'{q_text} requires {p_text}'
    elif tag1 == 'leads_to':
        return f'{p_text} leads to {q_text}'
    elif tag1 == 'results_in':
        return f'{p_text} results in {q_text}'
    elif tag1 == 'follows_from':
        # Q follows from P 等价 P -> Q
        return f'{q_text} follows from {p_text}'
    elif tag1 == 'is_necessary_for':
        # P is necessary for Q 等价 Q -> P
        return f'{p_text} is necessary for {q_text}'
    else:
        return f'if {p_text} then {q_text}'

def _negate(text, neg_form):
    if neg_form == 'not':
        return f'not {text}'
    elif neg_form == 'does_not_happen':
        return f'{text} does not happen'
    elif neg_form == 'no_occurs':
        return f'no {text} occurs'
    elif neg_form == 'fails_to_occur':
        return f'{text} fails to occur'
    else:
        return f'not {text}'

def build_term_notes(pattern):
    if pattern in ('MisSuff', 'MisNec'):
        return (
            '术语说明 必要条件 指在该情境下若要发生某事 Q 必须有条件 P 支持 '
            '充分条件 指在该情境下若具备条件 P 则一定能得到 Q '
            '注意 仅必要或仅充分并不能直接互相推出'
        )
    else:
        return ''

# -----------------------------
# Theme and predicates
# -----------------------------

def build_predicate_pair(theme):
    bank = {
        'urban policy': [
            ('a bus adheres to the timetable', 'the traffic flow is smooth'),
            ('a district improves signal coordination', 'average commute time decreases'),
            ('a lane is dedicated to buses', 'congestion reduces')
        ],
        'public health': [
            ('a patient completes the full vaccination schedule', 'herd immunity strengthens'),
            ('a clinic follows sterilization protocols', 'infection risk decreases'),
            ('a city imposes mask mandates', 'transmission declines')
        ],
        'ecology': [
            ('a wetland is preserved', 'downstream flood risk decreases'),
            ('a forest is intact', 'biodiversity remains high'),
            ('an invasive species is removed', 'native populations recover')
        ],
        'education': [
            ('a course implements active learning', 'student engagement improves'),
            ('a school reduces class size', 'learning outcomes improve'),
            ('a teacher offers timely feedback', 'test scores increase')
        ],
        'finance': [
            ('a firm diversifies revenue streams', 'cash flow volatility decreases'),
            ('a portfolio hedges with options', 'downside risk is limited'),
            ('a borrower maintains low leverage', 'default probability decreases')
        ],
        'software engineering': [
            ('a module has comprehensive unit tests', 'the release is stable'),
            ('a team performs code reviews', 'defect density decreases'),
            ('a service enables rate limiting', 'outage propagation is constrained')
        ],
        'supply chain': [
            ('a supplier has dual sourcing', 'stockout likelihood decreases'),
            ('a warehouse maintains safety stock', 'fulfillment stability improves'),
            ('a route is dynamically optimized', 'delivery delay decreases')
        ],
        'astronomy': [
            ('a planet lies in the habitable zone', 'liquid water persists'),
            ('a telescope avoids light pollution', 'signal quality improves'),
            ('a star has sufficient mass', 'nuclear fusion initiates')
        ],
        'sports management': [
            ('a team coordinates defensive rotations', 'opponent efficiency decreases'),
            ('a roster balances player workload', 'injury risk decreases'),
            ('a club invests in youth development', 'long term performance improves')
        ],
        'agriculture': [
            ('a field has adequate irrigation', 'crop yield increases'),
            ('a farm rotates crops', 'soil fertility improves'),
            ('a greenhouse regulates temperature', 'disease incidence decreases')
        ],
        'energy grid': [
            ('a substation has redundancy', 'outage risk decreases'),
            ('a grid integrates storage', 'frequency stability improves'),
            ('a line is upgraded', 'transmission loss decreases')
        ],
        'transport logistics': [
            ('a fleet maintains vehicles proactively', 'delivery reliability improves'),
            ('a hub optimizes loading procedures', 'turnaround time decreases'),
            ('a route avoids bottlenecks', 'schedule adherence improves')
        ],
        'marine biology': [
            ('a reef is protected', 'fish populations increase'),
            ('a zone restricts overfishing', 'ecosystem balance improves'),
            ('a habitat restores kelp', 'biodiversity increases')
        ],
        'meteorology': [
            ('a front carries sufficient moisture', 'precipitation occurs'),
            ('a region has strong temperature gradient', 'storms intensify'),
            ('a high pressure system persists', 'skies remain clear')
        ],
        'manufacturing quality': [
            ('a process controls variance', 'defect rate decreases'),
            ('a line calibrates sensors', 'yield improves'),
            ('a supplier meets specifications', 'rework decreases')
        ],
        'election polling': [
            ('a sample achieves random selection', 'polling error decreases'),
            ('a survey uses neutral wording', 'response bias decreases'),
            ('a panel reaches target demographics', 'estimate accuracy improves')
        ],
        'network security': [
            ('a server patches vulnerabilities', 'breach risk decreases'),
            ('a system enforces least privilege', 'attack surface decreases'),
            ('a team monitors anomalies', 'intrusions are contained')
        ],
        'pharmaceutical trials': [
            ('a trial randomizes participants', 'confounding decreases'),
            ('a study ensures blinding', 'measurement bias decreases'),
            ('a protocol controls dosage', 'adverse events decrease')
        ],
        'marketing analytics': [
            ('a campaign segments audiences', 'conversion rate increases'),
            ('a product optimizes pricing', 'revenue per user increases'),
            ('a channel improves attribution', 'budget efficiency improves')
        ],
        'robotics': [
            ('a robot uses sensor fusion', 'navigation accuracy improves'),
            ('a controller updates in real time', 'tracking error decreases'),
            ('a planner considers obstacles', 'collision risk decreases')
        ],
        'library systems': [
            ('a catalog improves indexing', 'search efficiency increases'),
            ('a system automates reminders', 'late returns decrease'),
            ('a policy simplifies access', 'checkout rate increases')
        ],
        'waste management': [
            ('a city expands recycling capacity', 'landfill pressure decreases'),
            ('a route optimizes collection', 'operational cost decreases'),
            ('a program educates residents', 'contamination rate decreases')
        ]
    }
    if theme not in bank:
        candidates = [
            ('a unit satisfies a required condition', 'the desired outcome occurs'),
            ('a component meets reliability threshold', 'system stability improves'),
            ('a signal exceeds the set level', 'the alarm is triggered')
        ]
    else:
        candidates = bank[theme]
    return list(pick_one(candidates))

# -----------------------------
# Auxiliary context
# -----------------------------

def build_aux_context(theme, p_text, q_text):
    # 将背景信息表述为通俗中文（插入英文谓词不影响理解）
    generic = [
        f'在一般情况下 即便没有 {p_text} 也可能通过其他途径达成 {q_text}',
        f'通常认为 {q_text} 至少需要 {p_text} 或某个替代环节参与',
        f'历史经验表明 替代环节若无额外配置往往难以发挥作用',
        f'背景约束显示 替代环节在常规操作中与 {p_text} 相对独立'
    ]
    theme_additions = {
        'software engineering': [
            '在默认配置下 替代环节通常保持关闭状态',
            '旧版模块很少在未显式启用时触发替代环节'
        ],
        'public health': [
            '若无专项投入 替代环节在多季节中难以被激活',
            '基层资源通常不足以在无外部支持下启用替代环节'
        ],
        'finance': [
            '常规市场波动下 替代环节不易被触发',
            '制度限制使得替代环节在普通周期中保持低活跃'
        ],
        'energy grid': [
            '负荷高峰期很少有余量支持替代环节',
            '如无需求侧响应 替代环节通常默认关闭'
        ],
        'education': [
            '学期中段额外训练较少 难以支撑替代环节',
            '若未提前安排 替代环节对多数课程不可用'
        ]
    }
    pack = list(generic)
    if theme in theme_additions:
        pack += theme_additions[theme]
    selected = random.sample(pack, k=2)
    return '; '.join(_ensure_unique(selected))

# -----------------------------
# Support chain to increase depth
# -----------------------------

def build_support_chain(theme, p_text, q_text):
    indicators = [
        'an independent indicator rises',
        'a secondary metric improves',
        'a corroborating signal is detected'
    ]
    obs_phrases = [
        'recent records show the indicator is elevated',
        'field logs confirm the metric increased',
        'the monitoring system reports the signal present'
    ]
    stmt1_forms = [
        f'if {q_text} then {pick_one(indicators)}',
        f'whenever {q_text} {pick_one(indicators)}',
        f'{q_text} results in {pick_one(indicators)}'
    ]
    stmt1 = pick_one(stmt1_forms)
    stmt2 = pick_one(obs_phrases)
    return [stmt1, stmt2]

# -----------------------------
# Premises and conclusion
# -----------------------------

def build_premises_and_conclusion(pattern, p_text, q_text, style_pack):
    noise_bank = [
        'measurement error cannot be fully eliminated',
        'auxiliary factors may affect efficiency',
        'estimation precision changes with sample size',
        'resource constraints fluctuate over time'
    ]
    noise_num = pick_one([1, 1, 2])
    noise = random.sample(noise_bank, k=noise_num)

    cond_sentence = _render_conditional(p_text, q_text, style_pack['cond_form'])
    neg_p = _negate(p_text, style_pack['neg_form'])
    neg_q = _negate(q_text, style_pack['neg_form'])
    prefix = style_pack['concl_prefix']

    if pattern == 'AffCons':
        main_premises = [cond_sentence, q_text]
        conclusion = f'{prefix} {p_text}'
    elif pattern == 'IncorrNeg':
        main_premises = [cond_sentence, neg_p]
        conclusion = f'{prefix} {neg_q}'
    elif pattern == 'CondSwap':
        main_premises = [cond_sentence]
        swapped = _render_conditional(q_text, p_text, style_pack['cond_form'])
        conclusion = f'{prefix} {swapped}'
    elif pattern == 'MisSuff':
        suff_sentence = f'{p_text} is sufficient for {q_text}'
        main_premises = [suff_sentence]
        conclusion = f'{prefix} {p_text} is necessary for {q_text}'
    elif pattern == 'MisNec':
        nec_sentence = f'{p_text} is necessary for {q_text}'
        main_premises = [nec_sentence]
        conclusion = f'{prefix} {p_text} is sufficient for {q_text}'
    else:
        main_premises = [cond_sentence, neg_p]
        conclusion = f'{prefix} {neg_q}'

    support_chain = build_support_chain(theme=None, p_text=p_text, q_text=q_text)

    premises = []
    if len(noise) == 2:
        premises.append(noise[0])
        premises.extend(main_premises[:1])
        premises.append(noise[1])
        premises.extend(main_premises[1:])
    elif len(noise) == 1:
        premises.append(noise[0])
        premises.extend(main_premises)
    else:
        premises.extend(main_premises)

    premises.extend(support_chain)
    premises = _ensure_unique(premises)
    return {'premises': premises, 'conclusion': conclusion}

# -----------------------------
# Formatting helpers
# -----------------------------

def render_premises_text(premises_list):
    # 输出带序号的前提文本，增强可读性与多步结构感
    items = list(premises_list)
    return '; '.join([f'（{i+1}）{items[i]}' for i in range(len(items))])

def compose_options_text(letters, names):
    items = []
    for ltr, nm in zip(letters, names):
        items.append(f'{ltr}. {nm}')
    return ' '.join(items)

# -----------------------------
# Option descriptions
# -----------------------------

def _option_def_map():
    return {
        '肯定后件法': '观察到后件就断言前件成立',
        '否定前件法': '否定前件就断言后件不成立',
        '互换前后件法': '把前提的前后件互换当作结论',
        '以充分为必要': '把充分条件误当作必要条件',
        '以必要为充分': '把必要条件误当作充分条件',
        '选言三段误用': '对选言命题进行不当的三段论推导',
        '量化置换错误': '在全称与特称之间进行不当置换',
        '非法换质': '越出有效规则对命题进行不合法换质',
        '不当推论': '结论并非由前提所许可',
        '子集倒置错误': '在集合关系中进行不当的子集倒置'
    }

def attach_option_definitions(options):
    defs = _option_def_map()
    out = []
    for nm in options:
        desc = defs.get(nm, '未指定方法')
        out.append(f'{nm} - {desc}')
    return out

# -----------------------------
# Option shuffle and answer
# -----------------------------

def shuffle_options_and_get_answer(pattern, options_base):
    options = list(options_base)
    random.shuffle(options)
    letters = ['A','B','C','D','E','F','G','H','I','J']
    expect_name = PATTERN_TO_OPTION_NAME.get(pattern, '否定前件法')
    assert options.count(expect_name) == 1, 'target option must appear exactly once'
    idx = options.index(expect_name)
    return {'options': options, 'answer_letter': letters[idx]}

def classify_fallacy(pattern, shuffled_options=None):
    letters = ['A','B','C','D','E','F','G','H','I','J']
    name = PATTERN_TO_OPTION_NAME.get(pattern, '否定前件法')
    if shuffled_options is None:
        base = make_options_list()
        return letters[base.index(name)]
    else:
        assert shuffled_options.count(name) == 1, 'target option must appear exactly once'
        idx = shuffled_options.index(name)
        return letters[idx]

# -----------------------------
# Uniqueness guard
# -----------------------------

def _detect_affcons(premises, conclusion, p_text, q_text, style_pack):
    cond = _render_conditional(p_text, q_text, style_pack['cond_form'])
    prefix = style_pack['concl_prefix']
    return (cond in premises) and (q_text in premises) and (conclusion == f'{prefix} {p_text}')

def _detect_incorrneg(premises, conclusion, p_text, q_text, style_pack):
    cond = _render_conditional(p_text, q_text, style_pack['cond_form'])
    neg_p = _negate(p_text, style_pack['neg_form'])
    neg_q = _negate(q_text, style_pack['neg_form'])
    prefix = style_pack['concl_prefix']
    return (cond in premises) and (neg_p in premises) and (conclusion == f'{prefix} {neg_q}')

def _detect_condswap(premises, conclusion, p_text, q_text, style_pack):
    cond = _render_conditional(p_text, q_text, style_pack['cond_form'])
    swapped = _render_conditional(q_text, p_text, style_pack['cond_form'])
    prefix = style_pack['concl_prefix']
    bad_phrases = [
        f'{p_text} is necessary for {q_text}',
        f'{p_text} is sufficient for {q_text}',
    ]
    if (cond in premises) and (conclusion == f'{prefix} {swapped}'):
        for bp in bad_phrases:
            if bp in premises or bp in conclusion:
                return False
        return True
    return False

def _detect_missuff(premises, conclusion, p_text, q_text, style_pack):
    prefix = style_pack['concl_prefix']
    suff_prem = f'{p_text} is sufficient for {q_text}'
    nec_conc = f'{p_text} is necessary for {q_text}'
    return (suff_prem in premises) and (conclusion == f'{prefix} {nec_conc}')

def _detect_misnec(premises, conclusion, p_text, q_text, style_pack):
    prefix = style_pack['concl_prefix']
    nec_prem = f'{p_text} is necessary for {q_text}'
    suff_conc = f'{p_text} is sufficient for {q_text}'
    return (nec_prem in premises) and (conclusion == f'{prefix} {suff_conc}')

def validate_uniqueness(pattern, p_text, q_text, style_pack, premises_conclusion, options_list=None, timeout_sec=170.0):
    t0 = time.monotonic()
    premises = list(premises_conclusion['premises'])
    conclusion = premises_conclusion['conclusion']

    matches = []
    if _detect_affcons(premises, conclusion, p_text, q_text, style_pack):
        matches.append('AffCons')
    if _detect_incorrneg(premises, conclusion, p_text, q_text, style_pack):
        matches.append('IncorrNeg')
    if _detect_condswap(premises, conclusion, p_text, q_text, style_pack):
        matches.append('CondSwap')
    if _detect_missuff(premises, conclusion, p_text, q_text, style_pack):
        matches.append('MisSuff')
    if _detect_misnec(premises, conclusion, p_text, q_text, style_pack):
        matches.append('MisNec')

    if (time.monotonic() - t0) > timeout_sec:
        return False

    return (len(matches) == 1 and matches[0] == pattern)