# logic_11_0.py
import random
import time
import re

# ------------------------------
# Global time limit for uniqueness checks (if needed by resampling)
# ------------------------------
TIME_LIMIT_SEC = 180.0

# ------------------------------
# Vocab pools expanded for diversity
# ------------------------------
_SUBJECTS = [
    '科学', '团队合作', '教育改革', '航天探索', '人工智能', '城市治理', '法律研究', '医学研究',
    '生态保护', '社会服务', '基础研究', '工程建设', '文化传承', '环境治理', '灾害救援',
    '公共卫生', '材料科学', '信息安全', '交通优化', '量子技术', '农业现代化'
]
_PREDICATES_Q1 = [
    '一人之力所能完成的事业', '个人独立承担的任务', '单人项目', '个人行为', '单独可以实现的目标',
    '单兵作战', '个人独立完成的事业', '单人能完成的工程', '个人可完成的工作', '个人独立能完成的事业',
    '无需协作的事务', '独立实施的方案', '无需团队的行动'
]
_ENVIRONMENTS = [
    '火星', '深海', '月球', '木星卫星', '土卫六', '系外行星', '南极冰湖', '高原冻土层',
    '热带雨林', '戈壁荒漠', '冰原冻土', '高压深海'
]
_NAMES = [
    '李明', '小林', '王强', '张伟', '陈磊', '刘洋', '赵晨', '孙浩', '周宁', '高杰',
    '黄磊', '吴迪', '郑凯', '杨帆', '何敏', '林峰', '郭晨', '陶然'
]
_BASE_PROPS = [
    '项目按时完成', '女排夺冠', '计划成功实施', '火车准时到达', '航天发射成功', '球队晋级',
    '论文被接收', '设备正常运行', '决策被通过', '实验得到验证', '方案达成指标', '系统稳定运行'
]
_EVENTS = [
    '夺冠', '晋级', '获奖', '通过评审', '完成任务', '打破纪录', '完成实验', '达成目标',
    '取得突破', '登上榜首', '通过答辩'
]

# 扩展字母池以支持更长链式推演与多样性
_LETTER_POOL = ['p', 'q', 'r', 's', 't', 'u']

# Q2 命题文本库（将接到“在{env}”后）
_Q2_PROPS = [
    '存在液态水', '存在稳定大气', '具备磁场', '温度适宜生命', '发现有机分子', '存在光合作用迹象',
    '适宜形成降水循环', '表面辐射水平可控', '存在季节性变化', '地质活动仍然活跃'
]

def _pick_letters_from_pool(n):
    return random.sample(_LETTER_POOL, n)

# ------------------------------
# Modal text helpers
# ------------------------------
def _modal_nl_token(token, base_text):
    if token == 'p':
        return base_text
    if token == '#p':
        return f'必然{base_text}'
    if token == '$p':
        return f'可能{base_text}'
    if token == '#!p':
        return f'必然不{base_text}'
    if token == '$!p':
        return f'可能不{base_text}'
    if token == '!$p':
        return f'不可能{base_text}'
    if token == '!#p':
        return f'不必然{base_text}'
    if token == '!$!p':
        return f'不可能不{base_text}'
    if token == '!#!p':
        return f'不必然不{base_text}'
    return base_text

def _modal_nl_token_var(token, base_text, var='p'):
    t = token.replace(var, 'p')
    return _modal_nl_token(t, base_text)

# ------------------------------
# Format checks
# ------------------------------
def _is_bracketed_scalar(ans):
    # e.g., [[x]], [[1]], [[A]]
    return isinstance(ans, str) and re.fullmatch(r'\[\[\s*[^;\[\]]+\s*\]\]', ans) is not None

def _is_bracketed_pair(ans):
    # e.g., [[A];[B]]
    return isinstance(ans, str) and re.fullmatch(r'\[\[\s*[A-D]\s*\];\[\s*[A-D]\s*\]\]', ans) is not None

# ------------------------------
# Uniqueness utilities (not used in current deterministic setting but kept)
# ------------------------------
def _bounded_resample(predicate_fn, sample_fn, max_try=2000):
    start = time.time()
    last = None
    for _ in range(max_try):
        data = sample_fn()
        last = data
        if predicate_fn(data):
            return data
        if time.time() - start > TIME_LIMIT_SEC:
            break
    return last

# ------------------------------
# Q1: Symbolization single
# ------------------------------
def gen_q1_data(difficulty_level):
    patterns = ['NOT_POSS', 'NEC_NOT', 'POSS_NOT', 'NOT_NEC', 'POSS_POS', 'NOT_POSS_NOT']
    pattern = random.choice(patterns)
    subj = random.choice(_SUBJECTS)
    pred = random.choice(_PREDICATES_Q1)
    letter = random.choice(_LETTER_POOL)  # 扩展字母池
    return {
        'pattern': pattern,
        'subject': subj,
        'predicate': pred,
        'letter': letter
    }

def render_q1_desc(data):
    subj = data['subject']
    pred = data['predicate']
    letter = data['letter']
    if data['pattern'] == 'NOT_POSS':
        sent = f'{subj}不可能是{pred}'
    elif data['pattern'] == 'NEC_NOT':
        sent = f'{subj}必然不是{pred}'
    elif data['pattern'] == 'POSS_NOT':
        sent = f'{subj}可能不是{pred}'
    elif data['pattern'] == 'NOT_NEC':
        sent = f'{subj}不必然是{pred}'
    elif data['pattern'] == 'POSS_POS':
        sent = f'{subj}可能是{pred}'
    else:  # NOT_POSS_NOT
        sent = f'{subj}不可能不是{pred}'
    example = '[[!$x]]'
    return (
        f'1 符号化下述模态命题 {sent} 用 {letter} 表示 {subj}是{pred} '
        f'答案格式 [[符号]] 示例 {example} 示例仅作格式说明 与实际答案无关'
    )

def solve_q1(data):
    l = data['letter']
    if data['pattern'] == 'NOT_POSS':
        return f'[[!${l}]]'
    elif data['pattern'] == 'NEC_NOT':
        return f'[[#!{l}]]'
    elif data['pattern'] == 'POSS_NOT':
        return f'[[$!{l}]]'
    elif data['pattern'] == 'NOT_NEC':
        return f'[[!#{l}]]'
    elif data['pattern'] == 'POSS_POS':
        return f'[[${l}]]'
    else:
        return f'[[!$!{l}]]'

def verify_q1(data, ans):
    if not _is_bracketed_scalar(ans):
        return False
    return ans == solve_q1(data)

# ------------------------------
# Q2: Chain inference for strongest entailed conclusion
# ------------------------------
def gen_q2_data(difficulty_level):
    env = random.choice(_ENVIRONMENTS)
    # 链长随难度：1->3步，2->4步，3->5步
    if difficulty_level <= 1:
        chain_len = 3
    elif difficulty_level == 2:
        chain_len = 4
    else:
        chain_len = 5
    letters = _pick_letters_from_pool(chain_len)
    props = random.sample(_Q2_PROPS, chain_len)
    texts = [f'在{env}{prop}' for prop in props]
    conditionals = [(letters[i], letters[i+1]) for i in range(chain_len - 1)]
    return {
        'env': env,
        'letters': letters,
        'texts': texts,
        'conditionals': conditionals,
        'target_letter': letters[-1]
    }

def render_q2_desc(data):
    letters = data['letters']
    texts = data['texts']
    conditionals = data['conditionals']
    rules = '可用规则 R0 若x且(x>y)则y 以及 7 从必然x可推出x'
    numeral = ['一', '二', '三', '四', '五', '六']
    premise_parts = []
    premise_parts.append(f'前提{numeral[0]} 必然{texts[0]}')
    for idx, (a, b) in enumerate(conditionals, start=1):
        i = letters.index(a)
        j = letters.index(b)
        premise_parts.append(f'前提{numeral[idx]} 如果{texts[i]}那么{texts[j]}')
    premise_text = ' '.join(premise_parts)
    mapping_text = ' '.join([f'用 {letters[i]} 表示 {texts[i]}' for i in range(len(letters))])
    example = '[[x]]'
    strongest_def = '最强结论指在仅允许使用上述规则的前提下由给定前提出发能推出的所有字母命题中位于推理链末端的那一项'
    return (
        f'2 已知{premise_text} {mapping_text} {rules} 写出可推出的最强结论 '
        f'{strongest_def} 答案格式 [[字母]] 示例 {example} 示例仅作格式说明 与实际答案无关'
    )

def solve_q2(data):
    return f'[[{data["target_letter"]}]]'

def verify_q2(data, ans):
    if not _is_bracketed_scalar(ans):
        return False
    return ans == solve_q2(data)

# ------------------------------
# Q3: Relationship labels between modal sentences
# ------------------------------
# Label mapping reference:
# A: 矛盾 -> (#p, $!p) or (#!p, $p)
# B: 对立 -> (#p, #!p)
# C: 下属 -> (#p, $p) or (#!p, $!p)
# D: 下反对 -> ($p, $!p)
def _pair_text(pair_type, base_text):
    if pair_type == 'A_pos':
        return f'命题一 必然{base_text} 与 命题二 可能不{base_text}'
    if pair_type == 'A_neg':
        return f'命题一 必然不{base_text} 与 命题二 可能{base_text}'
    if pair_type == 'B':
        return f'命题一 必然{base_text} 与 命题二 必然不{base_text}'
    if pair_type == 'C_pos':
        return f'命题一 必然{base_text} 与 命题二 可能{base_text}'
    if pair_type == 'C_neg':
        return f'命题一 必然不{base_text} 与 命题二 可能不{base_text}'
    if pair_type == 'D':
        return f'命题一 可能{base_text} 与 命题二 可能不{base_text}'
    return ''

def _pair_label(pair_type):
    if pair_type in ('A_pos', 'A_neg'):
        return 'A'
    if pair_type == 'B':
        return 'B'
    if pair_type in ('C_pos', 'C_neg'):
        return 'C'
    if pair_type == 'D':
        return 'D'
    return 'A'

def gen_q3_data(difficulty_level):
    base = random.choice(_BASE_PROPS)
    tokens = ['A_pos', 'A_neg', 'B', 'C_pos', 'C_neg', 'D']
    pair1 = random.choice(tokens)
    # 为提升辨析难度与多样性，确保两组落于不同关系类别
    label1 = _pair_label(pair1)
    candidates = [t for t in tokens if _pair_label(t) != label1]
    pair2 = random.choice(candidates)
    return {
        'base': base,
        'pair_types': [pair1, pair2]
    }

def render_q3_desc(data):
    base = data['base']
    p1, p2 = data['pair_types']
    t1 = _pair_text(p1, base)
    t2 = _pair_text(p2, base)
    rules = (
        '判定规则 A 矛盾关系 指 #p 与 $!p 或 #!p 与 $p '
        'B 对立关系 指 #p 与 #!p '
        'C 下属关系 指 #p 与 $p 或 #!p 与 $!p '
        'D 下反对关系 指 $p 与 $!p'
    )
    return (
        f'3 判断下列两组句子之间的关系 两组相互独立分别判断 关系选项 A 矛盾关系 B 对立关系 C 下属关系 D 下反对关系 '
        f'{rules} '
        f'请按 [[A/B/C/D];[A/B/C/D]] 格式作答 示例 [[A];[B]] 示例仅作格式说明 与实际答案无关 '
        f'第一组 {t1} 第二组 {t2}'
    )

def solve_q3(data):
    l1 = _pair_label(data['pair_types'][0])
    l2 = _pair_label(data['pair_types'][1])
    return f'[[{l1}];[{l2}]]'

def verify_q3(data, ans):
    if not _is_bracketed_pair(ans):
        return False
    return ans == solve_q3(data)

# ------------------------------
# Q4: Map an inference to a formula number (expanded catalog)
# ------------------------------
_FORMULA_CATALOG = [
    {'num': 1, 'prem': '#p',  'conc': '!$!p', 'desc': '从必然p可推出不可能非p'},
    {'num': 2, 'prem': '$p',  'conc': '!#!p', 'desc': '从可能p可推出非必然非p'},
    {'num': 3, 'prem': '#!p', 'conc': '!$p',  'desc': '从必然非p可推出不可能p'},
    {'num': 4, 'prem': '$!p', 'conc': '!#p',  'desc': '从可能非p可推出非必然p'},
    {'num': 7, 'prem': '#p',  'conc': 'p',    'desc': '从必然p可推出p'},
    {'num': 9, 'prem': '#p',  'conc': '$p',   'desc': '从必然p可推出可能p'}
]

def gen_q4_data(difficulty_level):
    base = random.choice(_BASE_PROPS)
    entry = random.choice(_FORMULA_CATALOG)
    return {
        'base': base,
        'entry': entry
    }

def render_q4_desc(data):
    base = data['base']
    e = data['entry']
    prem = _modal_nl_token(e['prem'], base)
    conc = _modal_nl_token(e['conc'], base)
    mapping_text = (
        '已知公式编号与推理对应关系 1 从必然p可推出不可能非p 2 从可能p可推出非必然非p '
        '3 从必然非p可推出不可能p 4 从可能非p可推出非必然p 7 从必然p可推出p 9 从必然p可推出可能p'
    )
    return (
        f'4 由 {prem} 可推出 {conc} 请问对应的真值模态推理公式编号是多少 '
        f'{mapping_text} '
        f'答案格式 [[数字]] 示例 [[7]] 示例仅作格式说明 与实际答案无关'
    )

def solve_q4(data):
    return f'[[{data["entry"]["num"]}]]'

def verify_q4(data, ans):
    if not _is_bracketed_scalar(ans):
        return False
    return ans == solve_q4(data)

# ------------------------------
# Q5: Multi-step chain reasoning with single correct option
# ------------------------------
def gen_q5_data(difficulty_level):
    person = random.choice(_NAMES)
    e1, e2, e3 = random.sample(_EVENTS, 3)
    letters = ['p', 'q', 'r']
    premises = [
        ('#p', None),
        ('p>q', None),
        ('q>r', None)
    ]
    return {
        'person': person,
        'events': [e1, e2, e3],
        'letters': letters,
        'premises': premises
    }

def render_q5_desc(data):
    person = data['person']
    e1, e2, e3 = data['events']
    rules = '可用规则 R0 若x且(x>y)则y 以及 7 从必然x可推出x'
    premise_text = (
        f'前提一 必然{person}会{e1} '
        f'前提二 如果{person}会{e1}那么{person}会{e2} '
        f'前提三 如果{person}会{e2}那么{person}会{e3}'
    )
    mapping_text = (
        f'用 p 表示 {person}会{e1} 用 q 表示 {person}会{e2} 用 r 表示 {person}会{e3}'
    )
    base_r = f'{person}会{e3}'
    tokens = ['r', '#r', '$r', '!#r']
    seed_str = f'{person}|{e1}|{e2}|{e3}'
    rnd = random.Random(seed_str)
    rnd.shuffle(tokens)
    labels = ['A', 'B', 'C', 'D']
    labeled = list(zip(labels, tokens))
    data['q5_options'] = labeled
    option_lines = ' '.join([f'{lab} {_modal_nl_token_var(tok, base_r, var="r")}' for lab, tok in labeled])
    return (
        f'5 已知{premise_text} {mapping_text} {rules} '
        f'下列哪一项必定成立 {option_lines} '
        f'答案唯一且仅有一项正确 答案格式 [[A/B/C/D]] 示例 [[A]] 示例仅作格式说明 与实际答案无关'
    )

def solve_q5(data):
    person = data['person']
    e1, e2, e3 = data['events']
    tokens = ['r', '#r', '$r', '!#r']
    seed_str = f'{person}|{e1}|{e2}|{e3}'
    rnd = random.Random(seed_str)
    rnd.shuffle(tokens)
    labels = ['A', 'B', 'C', 'D']
    labeled = list(zip(labels, tokens))
    correct_label = [lab for lab, tok in labeled if tok == 'r'][0]
    return f'[[{correct_label}]]'

def verify_q5(data, ans):
    if not _is_bracketed_scalar(ans):
        return False
    person = data['person']
    e1, e2, e3 = data['events']
    tokens = ['r', '#r', '$r', '!#r']
    seed_str = f'{person}|{e1}|{e2}|{e3}'
    rnd = random.Random(seed_str)
    rnd.shuffle(tokens)
    labels = ['A', 'B', 'C', 'D']
    labeled = list(zip(labels, tokens))
    correct_label = [lab for lab, tok in labeled if tok == 'r'][0]
    if ans != f'[[{correct_label}]]':
        return False
    # 唯一性验证：仅一项为 r
    if sum(1 for _, tok in labeled if tok == 'r') != 1:
        return False
    return True