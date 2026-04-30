# logic_8_0.py
# -*- coding: utf-8 -*-

import hashlib
import random
from typing import List, Tuple, Optional

# -------------------------
# Stable RNG helpers
# -------------------------
def _rng_from(seed: int, tag: str) -> random.Random:
    s = f'{seed}:{tag}'.encode('utf-8')
    h = hashlib.sha256(s).hexdigest()
    v = int(h[:16], 16)
    return random.Random(v)

def gen_seed() -> int:
    # Non-deterministic seed for each generation
    return random.SystemRandom().randint(1, 10**12)

# -------------------------
# Parsing and form utilities
# -------------------------
def _strip_dot(s: str) -> str:
    return s.strip().rstrip('.')

def _parse_sentence(sentence: str) -> Tuple[str, str, str, bool, str, str]:
    """
    Parse direct categorical propositions including:
    - All S are P.
    - Some S are P.
    - No S are P.
    - All S are not P.
    - Some S are not P.
    Returns: (quant, subject, connect, neg, predicate_raw, predicate_base)
    quant ∈ {'all','some','no','a','an',''}
    connect ∈ {'are','is'}
    neg ∈ {True, False}
    predicate_base: strip leading 'not ' if present
    """
    s = _strip_dot(sentence).lower()
    quant = ''
    rest = s
    for q in ['all', 'some', 'no', 'a', 'an']:
        if rest.startswith(q + ' '):
            quant = q
            rest = rest[len(q) + 1 :]
            break

    subject = rest
    predicate = ''
    connect = 'are'
    neg = False

    if ' are not ' in rest:
        parts = rest.split(' are not ')
        subject = parts[0].strip()
        predicate = parts[1].strip()
        connect = 'are'
        neg = True
    elif ' are ' in rest:
        parts = rest.split(' are ')
        subject = parts[0].strip()
        predicate = parts[1].strip()
        connect = 'are'
        neg = False
    elif ' is not ' in rest:
        parts = rest.split(' is not ')
        subject = parts[0].strip()
        predicate = parts[1].strip()
        connect = 'is'
        neg = True
    elif ' is ' in rest:
        parts = rest.split(' is ')
        subject = parts[0].strip()
        predicate = parts[1].strip()
        connect = 'is'
        neg = False

    predicate_base = predicate
    if predicate_base.startswith('not '):
        predicate_base = predicate_base[4:].strip()

    return quant, subject, connect, neg, predicate, predicate_base

def _form_code(quant: str, connect: str, neg: bool) -> str:
    """
    Return one of {'SAP','SEP','SIP','SOP'} when applicable.
    Mapping:
      - All S are P -> SAP
      - All S are not P -> SEP
      - No S are P -> SEP
      - Some S are P -> SIP
      - Some S are not P -> SOP
    """
    if quant == 'all':
        return 'SAP' if not neg else 'SEP'
    if quant == 'no':
        return 'SEP'
    if quant == 'some':
        return 'SIP' if not neg else 'SOP'
    return ''

def _fclass(f: str) -> str:
    if f == 'SAP': return 'A'
    if f == 'SEP': return 'E'
    if f == 'SIP': return 'I'
    if f == 'SOP': return 'O'
    return ''

def _relation_type(form1: str, form2: str) -> str:
    """
    Given two forms A/E/I/O, return one of '*', '#', '&', '%'
    '*' contradictory: A vs O or E vs I
    '#' contrary: A vs E
    '&' subcontrary: I vs O
    '%' subaltern: A vs I or E vs O (either direction)
    """
    c1 = _fclass(form1)
    c2 = _fclass(form2)
    pair = {c1, c2}
    if pair == {'A', 'O'} or pair == {'E', 'I'}:
        return '*'
    if pair == {'A', 'E'}:
        return '#'
    if pair == {'I', 'O'}:
        return '&'
    if (c1, c2) in {('A', 'I'), ('I', 'A'), ('E', 'O'), ('O', 'E')}:
        return '%'
    return ''

def _have_relationship(stmt1: str, stmt2: str) -> bool:
    """
    Relationship exists only when subjects are identical and predicate terms are identical
    disregarding the presence of a leading not on the predicate.
    """
    q1, s1, c1, n1, p1_raw, p1_base = _parse_sentence(stmt1)
    q2, s2, c2, n2, p2_raw, p2_base = _parse_sentence(stmt2)
    return (s1 == s2) and (p1_base == p2_base)

def _are_complements(pred1: str, pred2: str) -> bool:
    """
    Simple lexical complements used in some tasks.
    """
    pairs = {
        ('qualified', 'unqualified'),
        ('warm-blooded animals', 'cold-blooded animals'),
        ('warm blooded animals', 'cold blooded animals')
    }
    a = pred1.strip().lower()
    b = pred2.strip().lower()
    return (a, b) in pairs or (b, a) in pairs

def _sentence_from_form(form: str, subject: str, predicate: str, rng: Optional[random.Random] = None) -> str:
    """
    Build a sentence from SAP/SEP/SIP/SOP with minor variety for E:
    - SAP: All S are P.
    - SEP: either No S are P. or All S are not P.
    - SIP: Some S are P.
    - SOP: Some S are not P.
    """
    if form == 'SAP':
        return f'All {subject} are {predicate}.'
    if form == 'SEP':
        if rng is not None and rng.random() < 0.5:
            return f'No {subject} are {predicate}.'
        return f'All {subject} are not {predicate}.'
    if form == 'SIP':
        return f'Some {subject} are {predicate}.'
    if form == 'SOP':
        return f'Some {subject} are not {predicate}.'
    # fallback
    return f'All {subject} are {predicate}.'

# -------------------------
# Vocabularies
# -------------------------
_SUBJECTS = [
    'mammals', 'products', 'birds', 'fish', 'robots', 'cars', 'planets', 'stars',
    'dogs', 'cats', 'trees', 'flowers', 'machines', 'papers', 'devices',
    'vehicles', 'employees', 'artists', 'teachers', 'students'
]

_PREDICATES_POS = [
    'warm blooded animals', 'cold blooded animals', 'qualified', 'unqualified',
    'planets', 'stars', 'vertebrates', 'reptiles', 'birds',
    'red objects', 'blue objects', 'metallic objects', 'electric devices',
    'computers', 'vehicles', 'available', 'defective'
]

# For Q6 we want a predicate that works with are/are not
_Q6_PREDICATE = 'able to type on a computer'

def _pick_subject(rng: random.Random) -> str:
    return rng.choice(_SUBJECTS)

def _pick_predicate(rng: random.Random, avoid: Optional[str] = None) -> str:
    for _ in range(10):
        p = rng.choice(_PREDICATES_POS)
        if avoid is None or p != avoid:
            return p
    return rng.choice(_PREDICATES_POS)

# -------------------------
# Rule overview text generator
# -------------------------
def gen_rule_style(seed: int) -> str:
    rng = _rng_from(seed, 'RULE')
    openings = [
        'This is a categorical logic reasoning task',
        'You will solve a categorical proposition logic task',
        'This task concerns categorical logic with quantified statements'
    ]
    intro = rng.choice(openings)
    sap = 'SAP for all S are P'
    sep = 'SEP for all S are not P or no S are P'
    sip = 'SIP for some S are P'
    sop = 'SOP for some S are not P'
    rels = 'The four relation types are star contradictory hash contrary ampersand subcontrary percent subaltern'
    mapping = 'Use letters A B C D to denote relation types respectively A star contradictory B hash contrary C ampersand subcontrary D percent subaltern'
    ex_variants = [
        'Answer format requirements and examples are given in each question',
        'Please follow the answer format and examples provided in each question',
        'Use the specified answer format and the examples in each question'
    ]
    exline = rng.choice(ex_variants)
    overview = f'{intro}. We consider direct categorical propositions with quantifiers all no some and connectives are or is. Proposition codes are {sap}, {sep}, {sip}, {sop}. {rels}. {mapping}. {exline}.'
    return overview

# -------------------------
# Q1 data: sentence and options
# -------------------------
def q1_sentence(seed: int) -> str:
    rng = _rng_from(seed, 'Q1')
    subj = _pick_subject(rng)
    pred = _pick_predicate(rng, avoid=subj)
    quant_choice = rng.choice(['all', 'some', 'no'])
    if quant_choice == 'all':
        neg = rng.random() < 0.3
        if neg:
            return f'All {subj} are not {pred}.'
        return f'All {subj} are {pred}.'
    elif quant_choice == 'some':
        neg = rng.random() < 0.5
        if neg:
            return f'Some {subj} are not {pred}.'
        return f'Some {subj} are {pred}.'
    else:
        return f'No {subj} are {pred}.'

def q1_options(seed: int) -> List[str]:
    # Build tokens derived from the same sentence
    sent = q1_sentence(seed)
    q, s, c, n, p_raw, p_base = _parse_sentence(sent)
    tokens = [q if q != '' else 'all', s, c, p_base]
    # Deterministically shuffle to avoid trivial fixed mapping
    rng = _rng_from(seed, 'Q1_OPT')
    idxs = [0, 1, 2, 3]
    rng.shuffle(idxs)
    shuffled = [tokens[i] for i in idxs]
    return shuffled

# -------------------------
# Q2 data: four statements with relationship checks (1&2), (1&3), (3&4)
# -------------------------
def q2_statements(seed: int, idx: int) -> str:
    rng = _rng_from(seed, 'Q2')
    s1 = _pick_subject(rng)
    p1 = _pick_predicate(rng, avoid=None)
    s2 = _pick_subject(rng)
    p2 = _pick_predicate(rng, avoid=None)
    for _ in range(3):
        if s2 == s1 and p2 == p1:
            s2 = _pick_subject(rng)
            p2 = _pick_predicate(rng)

    form1 = rng.choice(['SAP', 'SIP'])
    st1 = _sentence_from_form(form1, s1, p1, rng)
    form2 = rng.choice(['SEP', 'SOP'])
    st2 = _sentence_from_form(form2, s1, p1, rng)
    form3 = rng.choice(['SAP', 'SEP', 'SIP', 'SOP'])
    st3 = _sentence_from_form(form3, s2, p2, rng)
    form4 = rng.choice(['SAP', 'SEP', 'SIP', 'SOP'])
    st4 = _sentence_from_form(form4, s2, p2, rng)

    arr = [st1, st2, st3, st4]
    i = max(1, min(4, idx)) - 1
    return arr[i]

# -------------------------
# Q3 data: relation between pairs (1&2), (3&4)
# -------------------------
def q3_statements(seed: int, idx: int) -> str:
    rng = _rng_from(seed, 'Q3')
    sA = rng.choice(['products', 'mammals'])
    sB = _pick_subject(rng)
    if rng.random() < 0.5:
        pA1, pA2 = 'qualified', 'unqualified'
    else:
        pA1, pA2 = 'warm blooded animals', 'cold blooded animals'

    rel_choices = ['*', '#', '&', '%']
    rel12 = rng.choice(rel_choices)
    rel34 = rng.choice(rel_choices)

    def make_pair(subject: str, predicate: str, rel: str) -> Tuple[str, str]:
        if rel == '*':  # contradictory
            if rng.random() < 0.5:
                return _sentence_from_form('SAP', subject, predicate, rng), _sentence_from_form('SOP', subject, predicate, rng)
            else:
                return _sentence_from_form('SEP', subject, predicate, rng), _sentence_from_form('SIP', subject, predicate, rng)
        if rel == '#':  # contrary
            return _sentence_from_form('SAP', subject, predicate, rng), _sentence_from_form('SEP', subject, predicate, rng)
        if rel == '&':  # subcontrary
            return _sentence_from_form('SIP', subject, predicate, rng), _sentence_from_form('SOP', subject, predicate, rng)
        # '%': subaltern
        if rng.random() < 0.5:
            return _sentence_from_form('SAP', subject, predicate, rng), _sentence_from_form('SIP', subject, predicate, rng)
        else:
            return _sentence_from_form('SEP', subject, predicate, rng), _sentence_from_form('SOP', subject, predicate, rng)

    st1, st2 = make_pair(sA, pA1, rel12)
    pB = _pick_predicate(rng)
    st3, st4 = make_pair(sB, pB, rel34)

    arr = [st1, st2, st3, st4]
    i = max(1, min(4, idx)) - 1
    return arr[i]

# -------------------------
# Q4 data: one sentence to classify
# -------------------------
def q4_sentence_gen(seed: int) -> str:
    rng = _rng_from(seed, 'Q4')
    subj = _pick_subject(rng)
    pred = _pick_predicate(rng, avoid=None)
    form = rng.choice(['SAP', 'SEP', 'SIP', 'SOP'])
    return _sentence_from_form(form, subj, pred, rng)

# -------------------------
# Q5 data: prompts generation and rendering + compute
# -------------------------
def _truth_from_relation(prem_form: str, prem_truth: bool, qry_form: str) -> Optional[bool]:
    """
    Return True/False if determinate, else None if undetermined.
    """
    rel = _relation_type(prem_form, qry_form)
    def is_super(f1: str, f2: str) -> bool:
        return (f1, f2) in {('SAP', 'SIP'), ('SEP', 'SOP')}
    def is_sub(f1: str, f2: str) -> bool:
        return (f1, f2) in {('SIP', 'SAP'), ('SOP', 'SEP')}

    if rel == '*':  # contradictory
        return (not prem_truth)
    if rel == '#':  # contrary
        return False if prem_truth else None
    if rel == '&':  # subcontrary
        return True if not prem_truth else None
    if rel == '%':  # subaltern
        if is_super(prem_form, qry_form) and prem_truth:
            return True
        if is_sub(prem_form, qry_form) and (not prem_truth):
            return False
        return None
    return None

def q5_generate_prompts(seed: int) -> List[Tuple[str, bool, str]]:
    rng = _rng_from(seed, 'Q5')
    forms = ['SAP', 'SEP', 'SIP', 'SOP']
    candidates = []
    for pf in forms:
        for qf in forms:
            for b in [True, False]:
                val = _truth_from_relation(pf, b, qf)
                if val is not None:
                    candidates.append((pf, b, qf))
    rng.shuffle(candidates)
    selected = candidates[:4]
    return selected

def q5_render_prompts(prompts: List[Tuple[str, bool, str]]) -> List[str]:
    out = []
    for i, (pf, b, qf) in enumerate(prompts, start=1):
        t = 'true' if b else 'false'
        out.append(f'[{i}] If {pf} is {t} then {qf} is what')
    return out

def compute_q5_truth_implications(prompts: List[Tuple[str, bool, str]]) -> str:
    ans = []
    for pf, b, qf in prompts:
        val = _truth_from_relation(pf, b, qf)
        ans.append('true' if val else 'false')
    return '[[{}];[{}];[{}];[{}]]'.format(*ans)

# -------------------------
# Q6 data and compute
# -------------------------
def _q6_shared_label(seed: int) -> str:
    rng = _rng_from(seed, 'Q6_LABEL')
    label = rng.choice(['Alpha', 'Beta', 'Gamma', 'A', 'B', 'C'])
    return f'students in class {label}'

def q6_B_gen(seed: int) -> str:
    subject = _q6_shared_label(seed)
    return f'Some {subject} are {_Q6_PREDICATE}.'

def q6_C_gen(seed: int) -> str:
    subject = _q6_shared_label(seed)
    return f'Some {subject} are not {_Q6_PREDICATE}.'

# -------------------------
# Utility: join for desc-safe rendering
# -------------------------
def join_list(items: List[str]) -> str:
    return '; '.join(items)

# -------------------------
# Compute functions (answers)
# -------------------------
def compute_q1_spcq(sentence: str, options: List[str]) -> str:
    """
    From the sentence, find positions of S P C Q in options A B C D order.
    Output [[letter_of_S];[letter_of_P];[letter_of_C];[letter_of_Q]]
    """
    if not isinstance(options, list) or len(options) != 4:
        return '[[A];[A];[A];[A]]'
    q, s, c, n, p_raw, p_base = _parse_sentence(sentence)
    qtok = q if q != '' else 'all'
    letters = ['A', 'B', 'C', 'D']
    def pos(tok: str) -> str:
        try:
            idx = options.index(tok)
            return letters[idx]
        except ValueError:
            return 'A'
    return f'[[{pos(s)}];[{pos(p_base)}];[{pos(c)}];[{pos(qtok)}]]'

def compute_q2_relationships(s1: str, s2: str, s3: str, s4: str) -> str:
    r12 = _have_relationship(s1, s2)
    r13 = _have_relationship(s1, s3)
    r34 = _have_relationship(s3, s4)
    def enc(b: bool) -> str:
        return 'A' if b else 'B'
    return f'[[{enc(r12)}];[{enc(r13)}];[{enc(r34)}]]'

def compute_q3_relation_types(s1: str, s2: str, s3: str, s4: str) -> str:
    q1, sb1, c1, n1, p1_raw, p1_base = _parse_sentence(s1)
    q2, sb2, c2, n2, p2_raw, p2_base = _parse_sentence(s2)
    q3, sb3, c3, n3, p3_raw, p3_base = _parse_sentence(s3)
    q4, sb4, c4, n4, p4_raw, p4_base = _parse_sentence(s4)

    f12_1 = _form_code(q1, c1, n1)
    f12_2 = _form_code(q2, c2, n2)
    f34_1 = _form_code(q3, c3, n3)
    f34_2 = _form_code(q4, c4, n4)

    to_letter = {'*': 'A', '#': 'B', '&': 'C', '%': 'D'}

    if sb1 == sb2 and _are_complements(p1_base, p2_base) and q1 == 'all' and q2 == 'all':
        rel12 = '#'
    else:
        rel12 = _relation_type(f12_1, f12_2)
    rel34 = _relation_type(f34_1, f34_2)

    return f'[[{to_letter[rel12]}];[{to_letter[rel34]}]]'

def compute_q4_type(sentence: str) -> str:
    q, s, c, n, p_raw, p_base = _parse_sentence(sentence)
    f = _form_code(q, c, n)
    return f'[[{f}]]'

def compute_q6_relation_BC(b_sent: str, c_sent: str) -> str:
    q1, s1, c1, n1, p1_raw, p1_base = _parse_sentence(b_sent)
    q2, s2, c2, n2, p2_raw, p2_base = _parse_sentence(c_sent)
    f1 = _form_code(q1, c1, n1)
    f2 = _form_code(q2, c2, n2)
    rel = _relation_type(f1, f2)
    to_letter = {'*': 'A', '#': 'B', '&': 'C', '%': 'D'}
    return f'[[{to_letter[rel]}]]'

# -------------------------
# Uniqueness and consistency validator
# -------------------------
def validate_uniqueness(seed: int) -> bool:
    """
    Regenerate the instance by seed and perform checks:
    - Q1: options length is 4, tokens are all present, and answer format is valid.
    - Q2: (1,2) and (3,4) are related; forms valid.
    - Q3: relations computed from the SAME four statements as Q2; valid 2-cell format.
    - Q4: form is one of SAP SEP SIP SOP.
    - Q5: prompts determinate and answer has four cells; rendered text has four items.
    - Q6: relation letter among A B C D.
    """
    # Q1
    s1 = q1_sentence(seed)
    opts = q1_options(seed)
    if not isinstance(opts, list) or len(opts) != 4:
        return False
    q, subj, conn, neg, pr_raw, pr_base = _parse_sentence(s1)
    needed = [subj, pr_base, conn, (q if q != '' else 'all')]
    for t in needed:
        if t not in opts:
            return False
    ans_q1 = compute_q1_spcq(s1, opts)
    if not (ans_q1.startswith('[[') and ans_q1.endswith(']]') and ans_q1.count('];[') == 3):
        return False
    inner = ans_q1.strip('[]')
    parts = inner.split('];[')
    letters_ok = all(p in ['A', 'B', 'C', 'D'] for p in [x.strip('[]') for x in parts])
    if not letters_ok:
        return False

    # Q2 (and shared for Q3)
    t1 = q2_statements(seed, 1)
    t2 = q2_statements(seed, 2)
    t3 = q2_statements(seed, 3)
    t4 = q2_statements(seed, 4)
    if not _have_relationship(t1, t2):
        return False
    if not _have_relationship(t3, t4):
        return False
    for txt in [t1, t2, t3, t4]:
        qv, sb, cv, nv, pr, pb = _parse_sentence(txt
        )
        if _form_code(qv, cv, nv) not in ['SAP', 'SEP', 'SIP', 'SOP']:
            return False

    # Q3: must use the SAME four statements as Q2
    out_q3 = compute_q3_relation_types(t1, t2, t3, t4)
    ok_q3 = (out_q3.startswith('[[') and out_q3.endswith(']]') and out_q3.count('];[') == 1)
    if not ok_q3:
        return False
    l1, l2 = out_q3.strip('[]').split('];[')
    if l1.strip('[]') not in ['A', 'B', 'C', 'D']: return False
    if l2.strip('[]') not in ['A', 'B', 'C', 'D']: return False

    # Q4
    q4s = q4_sentence_gen(seed)
    qv, sb, cv, nv, pr, pb = _parse_sentence(q4s)
    if _form_code(qv, cv, nv) not in ['SAP', 'SEP', 'SIP', 'SOP']:
        return False

    # Q5
    prompts = q5_generate_prompts(seed)
    if len(prompts) != 4:
        return False
    for pf, b, qf in prompts:
        if _truth_from_relation(pf, b, qf) is None:
            return False
    # Text rendering must produce 4 lines
    texts = q5_render_prompts(prompts)
    if not isinstance(texts, list) or len(texts) != 4:
        return False
    joined = join_list(texts)
    # Simple check that all four indices appear
    for tag in ['[1]', '[2]', '[3]', '[4]']:
        if tag not in joined:
            return False
    ans = compute_q5_truth_implications(prompts)
    if not (ans.startswith('[[') and ans.endswith(']]') and ans.count('];[') == 3):
        return False

    # Q6
    B = q6_B_gen(seed)
    C = q6_C_gen(seed)
    out6 = compute_q6_relation_BC(B, C)
    if out6 not in ['[[A]]', '[[B]]', '[[C]]', '[[D]]']:
        return False

    return True