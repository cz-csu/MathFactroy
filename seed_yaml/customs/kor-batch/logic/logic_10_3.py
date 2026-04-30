# logic_10_5.py
import random

# -----------------------------
# Utility: pick one element
# -----------------------------
def pick_one(pool):
    """
    Pick one element from a given iterable pool.
    """
    return random.choice(list(pool))

# -----------------------------
# Figure–mood selection
# -----------------------------
def choose_form():
    """
    Choose a valid (figure, mood) pair from curated classical valid moods.

    Returns:
        (figure, mood)
        figure in {'I','II','III','IV'}
        mood in standard valid set depending on figure
    """
    valid_map = {
        'I':  ['AAA', 'EAE', 'AII', 'EIO'],          # Barbara, Celarent, Darii, Ferio
        'II': ['EAE', 'AEE', 'EIO', 'AOO'],          # Cesare, Camestres, Festino, Baroco
        'III':['AII', 'IAI', 'EIO', 'OAO'],          # Datisi, Disamis, Ferison, Bocardo
        'IV': ['AEE', 'IAI', 'EIO']                  # Camenes, Dimaris, Fresison
    }
    fig = pick_one(list(valid_map.keys()))
    mood = pick_one(valid_map[fig])
    return (fig, mood)

# -----------------------------
# Term pools
# -----------------------------
def choose_terms_pool():
    """
    Choose distinct S, M, P from larger curated pools to increase diversity.
    Ensures terms are strings without special parsing-sensitive characters.
    """
    s_pool = [
        '种子创业者','天使投资人','车库创客','开源维护者','独立开发者','研究生','数据分析师',
        '物理研究者','本地手艺人','社区组织者','初级工程师','产品设计师','生物技术实习生',
        '非营利机构研究员','数学竞赛选手','机器人爱好者','城市规划师','音乐制作人',
        '软件测试工程师','人工智能从业者'
    ]
    m_pool = [
        '成熟市场从业者','资深经理人','职业营销者','高级分析师','全职工程师','注册会计师',
        '专业交易员','职业顾问','公司律师','资深总监','运营专家','云架构师','项目经理',
        '持牌经纪人','安全专家','战略顾问','数据科学家','产品经理','用户体验专家','增长黑客'
    ]
    p_pool = [
        '上市公司高管','公开上市企业CEO','证券交易所理事','上市公司董事会成员','上市公司管理层',
        '公众公司主席','上市企业高管团队','上市公司领导层','交易所上市公司董事','上市企业执行层',
        '公众公司经理人','上市企业高级职员','上市企业官员','公众公司负责人','上市机构管理者',
        '交易型企业高层','上市企业核心管理层','公众公司高管','上市企业重要官员','公众公司董事会'
    ]
    term_S = pick_one(s_pool)
    term_M = pick_one(m_pool)
    term_P = pick_one(p_pool)
    return (term_S, term_M, term_P)

# -----------------------------
# Rendering helpers (multi-template)
# -----------------------------
_A_TEMPLATES = [
    "所有{subj}都是{pred}",
    "所有{subj}均为{pred}",
    "每个{subj}都是{pred}",
    "任何{subj}都是{pred}",
    "所有{subj}皆为{pred}",
    "所有的{subj}都属于{pred}",
]

_E_TEMPLATES = [
    "所有{subj}都不是{pred}",
    "任何{subj}都不是{pred}",
    "没有任何{subj}是{pred}",
    "所有的{subj}不属于{pred}",
]

_I_TEMPLATES = [
    "有些{subj}是{pred}",
    "部分{subj}是{pred}",
    "至少有一个{subj}是{pred}",
]

_O_TEMPLATES = [
    "有些{subj}不是{pred}",
    "部分{subj}不是{pred}",
    "至少有一个{subj}不是{pred}",
    "有些{subj}不属于{pred}",
    "部分{subj}不属于{pred}",
]

def _render_by_letter(letter, subj, pred):
    """
    Render a single categorical statement in Chinese with randomized templates.
    """
    if letter == 'A':
        tpl = pick_one(_A_TEMPLATES)
    elif letter == 'E':
        tpl = pick_one(_E_TEMPLATES)
    elif letter == 'I':
        tpl = pick_one(_I_TEMPLATES)
    elif letter == 'O':
        tpl = pick_one(_O_TEMPLATES)
    else:
        raise ValueError("Invalid letter in mood")
    return tpl.format(subj=subj, pred=pred)

def render_statements(figure, mood, term_S, term_M, term_P):
    """
    Build (major, minor, conclusion) texts from (figure, mood, S, M, P).
    Figure encoding (subject–predicate order):
      - I  : major M–P; minor S–M
      - II : major P–M; minor S–M
      - III: major M–P; minor M–S
      - IV : major P–M; minor M–S
    Conclusion is always S–P.
    Returns:
        (major_text, minor_text, conclusion_text)
    """
    major_letter = mood[0]
    minor_letter = mood[1]
    concl_letter = mood[2]

    if figure == 'I':
        major_text = _render_by_letter(major_letter, term_M, term_P)  # M–P
        minor_text = _render_by_letter(minor_letter, term_S, term_M)  # S–M
    elif figure == 'II':
        major_text = _render_by_letter(major_letter, term_P, term_M)  # P–M
        minor_text = _render_by_letter(minor_letter, term_S, term_M)  # S–M
    elif figure == 'III':
        major_text = _render_by_letter(major_letter, term_M, term_P)  # M–P
        minor_text = _render_by_letter(minor_letter, term_M, term_S)  # M–S
    elif figure == 'IV':
        major_text = _render_by_letter(major_letter, term_P, term_M)  # P–M
        minor_text = _render_by_letter(minor_letter, term_M, term_S)  # M–S
    else:
        raise ValueError("Invalid figure")

    conclusion_text = _render_by_letter(concl_letter, term_S, term_P)  # S–P
    return (major_text, minor_text, conclusion_text)

# -----------------------------
# Parsing helpers for detection
# -----------------------------
def _parse_letter(sentence):
    """
    Infer letter A/E/I/O from a rendered sentence pattern, robust to:
    - universal prefixes: 所有、所有的、任何、每个、没有任何
    - existential prefixes: 有些、部分、至少有一个
    - negative tokens: 不是、不属于
    """
    s = sentence.strip()
    neg_tokens = ('不是', '不属于')

    # Universal negative special-case
    if s.startswith("没有任何"):
        return 'E'

    # Universal prefixes
    univ_prefixes = ("所有的", "所有", "任何", "每个")
    # Existential prefixes
    exist_prefixes = ("有些", "部分", "至少有一个")

    if s.startswith(univ_prefixes):
        return 'E' if any(t in s for t in neg_tokens) else 'A'
    if s.startswith(exist_prefixes):
        return 'O' if any(t in s for t in neg_tokens) else 'I'
    # Fallback
    raise ValueError("Unrecognized sentence prefix for parsing")

def _split_subject_predicate(sentence):
    """
    Split a rendered sentence into (subject, predicate) based on robust patterns.
    Handles:
      - universal prefixes: 所有、所有的、任何、每个、没有任何
      - existential prefixes: 有些、部分、至少有一个
      - link tokens: 不是、不属于、是、属于、均为、皆为
      - optional middle tokens: 都、均、皆 between subject and link
    """
    s = sentence.strip()
    # Detect prefix type
    prefixes = ["所有的", "所有", "任何", "每个", "没有任何", "有些", "部分", "至少有一个"]
    prefix = None
    for p in prefixes:
        if s.startswith(p):
            prefix = p
            break
    if prefix is None:
        raise ValueError("Unrecognized sentence for splitting subject and predicate")
    body = s[len(prefix):]

    # Normalize optional tokens before link
    link_candidates = ["不是", "不属于", "是", "属于", "均为", "皆为"]
    link = None
    idx_link = -1
    for cand in link_candidates:
        if cand in body:
            idx = body.index(cand)
            if idx_link == -1 or idx < idx_link:
                idx_link = idx
                link = cand
    if link is None:
        raise ValueError("Cannot find link token in sentence")

    subj_part = body[:idx_link]
    # Remove optional '都','均','皆' if they trail the subject part
    for opt in ("都", "均", "皆"):
        if subj_part.endswith(opt):
            subj_part = subj_part[: -len(opt)]
    pred_part = body[idx_link + len(link):]

    subj = subj_part
    pred = pred_part
    return subj, pred

# -----------------------------
# Detection and answer helpers
# -----------------------------
def detect_figure_and_mood(major_text, minor_text, conclusion_text, term_S, term_M, term_P):
    """
    Detect the figure and mood letters from the three sentences and terms.
    Returns: '[[<FIG>];[<MOOD>]]' e.g., '[[II];[EIO]]'
    """
    maj = _parse_letter(major_text)
    mino = _parse_letter(minor_text)
    concl = _parse_letter(conclusion_text)

    maj_subj, maj_pred = _split_subject_predicate(major_text)
    min_subj, min_pred = _split_subject_predicate(minor_text)
    concl_subj, concl_pred = _split_subject_predicate(conclusion_text)

    # Determine figure from positions of M in premises
    if maj_subj == term_M and maj_pred == term_P and min_subj == term_S and min_pred == term_M:
        fig = 'I'
    elif maj_subj == term_P and maj_pred == term_M and min_subj == term_S and min_pred == term_M:
        fig = 'II'
    elif maj_subj == term_M and maj_pred == term_P and min_subj == term_M and min_pred == term_S:
        fig = 'III'
    elif maj_subj == term_P and maj_pred == term_M and min_subj == term_M and min_pred == term_S:
        fig = 'IV'
    else:
        raise ValueError("Unable to determine figure from given sentences")

    # Ensure conclusion aligns S–P
    if not (concl_subj == term_S and concl_pred == term_P):
        raise ValueError("Conclusion subject-predicate mismatch")

    mood = f"{maj}{mino}{concl}"
    return f"[[{fig}];[{mood}]]"

def fill_parentheses(major_text, minor_text, conclusion_text):
    """
    Fill parentheses for:
      P()M  SIM  ∴S()P
    Returns: '[[<MajorLetter>];[<ConclusionLetter>]]' e.g., '[[E];[O]]'
    """
    maj = _parse_letter(major_text)
    concl = _parse_letter(conclusion_text)
    return f"[[{maj}];[{concl}]]"

def detect_letters(major_text, minor_text, conclusion_text):
    """
    Output letters for the three statements in fixed format:
      '[[<Major>];[<Minor>];[<Conclusion>]]'
    """
    maj = _parse_letter(major_text)
    mino = _parse_letter(minor_text)
    concl = _parse_letter(conclusion_text)
    return f"[[{maj}];[{mino}];[{concl}]]"

def make_term_binding(term_S, term_M, term_P):
    """
    Output S/M/P binding in fixed format:
      '[[<S>];[<M>];[<P>]]'
    """
    return f"[[{term_S}];[{term_M}];[{term_P}]]"

# -----------------------------
# Advanced reasoning helpers
# -----------------------------
def _distributed_terms(letter, subj_term, pred_term):
    """
    Return a list of distributed terms (subset of ['S','M','P']) for one statement,
    given letter A/E/I/O and which logical term is subject/predicate.
    """
    # Distribution rules:
    # A: subject distributed; predicate undistributed
    # E: subject distributed; predicate distributed
    # I: none distributed
    # O: predicate distributed; subject undistributed
    distributed = []
    if letter == 'A':
        distributed.append(subj_term)
    elif letter == 'E':
        distributed.append(subj_term)
        distributed.append(pred_term)
    elif letter == 'I':
        pass
    elif letter == 'O':
        distributed.append(pred_term)
    else:
        raise ValueError("Invalid letter for distribution")
    return distributed

def compute_distribution(major_text, minor_text, conclusion_text, term_S, term_M, term_P):
    """
    Compute distributed terms for each statement and output fixed string:
      '[[major:<comma-separated-terms>];[minor:<...>];[conclusion:<...>]]'
    Terms listed from set {'S','M','P'} in semantic order, e.g. 'S,M'
    Empty list shown as empty after colon.
    """
    # Parse letters
    maj_l = _parse_letter(major_text)
    min_l = _parse_letter(minor_text)
    con_l = _parse_letter(conclusion_text)
    # Split subjects/predicates
    maj_subj_text, maj_pred_text = _split_subject_predicate(major_text)
    min_subj_text, min_pred_text = _split_subject_predicate(minor_text)
    con_subj_text, con_pred_text = _split_subject_predicate(conclusion_text)

    # Map subject/predicate texts to 'S','M','P'
    def map_term(text):
        if text == term_S:
            return 'S'
        if text == term_M:
            return 'M'
        if text == term_P:
            return 'P'
        raise ValueError("Unknown term mapping")

    maj_subj_term = map_term(maj_subj_text)
    maj_pred_term = map_term(maj_pred_text)
    min_subj_term = map_term(min_subj_text)
    min_pred_term = map_term(min_pred_text)
    con_subj_term = map_term(con_subj_text)
    con_pred_term = map_term(con_pred_text)

    # Compute distributed sets
    maj_d = _distributed_terms(maj_l, maj_subj_term, maj_pred_term)
    min_d = _distributed_terms(min_l, min_subj_term, min_pred_term)
    con_d = _distributed_terms(con_l, con_subj_term, con_pred_term)

    def fmt(lst):
        return ",".join(lst)

    return f"[[major:{fmt(maj_d)}];[minor:{fmt(min_d)}];[conclusion:{fmt(con_d)}]]"

def map_mnemonic(figure, mood):
    """
    Map (figure, mood) to classical mnemonic name.
    """
    mapping = {
        ('I', 'AAA'): 'Barbara',
        ('I', 'EAE'): 'Celarent',
        ('I', 'AII'): 'Darii',
        ('I', 'EIO'): 'Ferio',
        ('II', 'EAE'): 'Cesare',
        ('II', 'AEE'): 'Camestres',
        ('II', 'EIO'): 'Festino',
        ('II', 'AOO'): 'Baroco',
        ('III', 'AII'): 'Datisi',
        ('III', 'IAI'): 'Disamis',
        ('III', 'EIO'): 'Ferison',
        ('III', 'OAO'): 'Bocardo',
        ('IV', 'AEE'): 'Camenes',
        ('IV', 'IAI'): 'Dimaris',
        ('IV', 'EIO'): 'Fresison',
    }
    name = mapping.get((figure, mood))
    if name is None:
        raise ValueError("No mnemonic for given (figure, mood)")
    return name

def middle_term_distributed(major_text, minor_text, conclusion_text, term_S, term_M, term_P):
    """
    Determine whether the middle term 'M' is distributed in at least one premise.
    Return 'True' or 'False' (string).
    """
    # Letters and splits
    maj_l = _parse_letter(major_text)
    min_l = _parse_letter(minor_text)
    maj_subj_text, maj_pred_text = _split_subject_predicate(major_text)
    min_subj_text, min_pred_text = _split_subject_predicate(minor_text)

    def map_term(text):
        if text == term_S:
            return 'S'
        if text == term_M:
            return 'M'
        if text == term_P:
            return 'P'
        raise ValueError("Unknown term mapping")

    maj_subj_term = map_term(maj_subj_text)
    maj_pred_term = map_term(maj_pred_text)
    min_subj_term = map_term(min_subj_text)
    min_pred_term = map_term(min_pred_text)

    maj_d = _distributed_terms(maj_l, maj_subj_term, maj_pred_term)
    min_d = _distributed_terms(min_l, min_subj_term, min_pred_term)

    res = ('M' in maj_d) or ('M' in min_d)
    return 'True' if res else 'False'

def check_unique(major_text, minor_text, conclusion_text, term_S, term_M, term_P):
    """
    Unique-solution check:
    - Count how many figures in {'I','II','III','IV'} match the given major/minor subject-predicate mapping.
    - Ensure conclusion is S–P.
    Only if count == 1 and conclusion matches, return True.
    """
    maj_subj, maj_pred = _split_subject_predicate(major_text)
    min_subj, min_pred = _split_subject_predicate(minor_text)
    con_subj, con_pred = _split_subject_predicate(conclusion_text)

    # Conclusion must be S–P
    if not (con_subj == term_S and con_pred == term_P):
        return False

    count = 0
    # I: major M–P, minor S–M
    if maj_subj == term_M and maj_pred == term_P and min_subj == term_S and min_pred == term_M:
        count += 1
    # II: major P–M, minor S–M
    if maj_subj == term_P and maj_pred == term_M and min_subj == term_S and min_pred == term_M:
        count += 1
    # III: major M–P, minor M–S
    if maj_subj == term_M and maj_pred == term_P and min_subj == term_M and min_pred == term_S:
        count += 1
    # IV: major P–M, minor M–S
    if maj_subj == term_P and maj_pred == term_M and min_subj == term_M and min_pred == term_S:
        count += 1

    return count == 1

def letters_mood_consistent(major_text, minor_text, conclusion_text, expected_mood):
    """
    Check whether parsed letters (major, minor, conclusion) concatenate to expected mood.
    Returns True/False.
    """
    maj = _parse_letter(major_text)
    mino = _parse_letter(minor_text)
    concl = _parse_letter(conclusion_text)
    return (maj + mino + concl) == expected_mood