# logic_8_0.py
import random
import time

# -----------------------------
# Utility data and helpers
# -----------------------------
NOUN_POOL = [
    'mammals', 'birds', 'reptiles', 'students', 'teachers', 'drivers', 'doctors',
    'patients', 'planets', 'stars', 'cars', 'buses', 'flowers', 'trees',
    'cats', 'dogs', 'fish', 'insects', 'artists', 'scientists', 'machines',
    'robots', 'writers', 'musicians', 'athletes', 'dancers', 'programmers',
    'engineers', 'architects', 'painters', 'philosophers', 'mathematicians'
]

# Fixed code mapping for Q4 type name
FORM_TO_CODE = {'A': 'SAP', 'E': 'SEP', 'I': 'SIP', 'O': 'SOP'}
CODE_TO_FORM = {v: k for k, v in FORM_TO_CODE.items()}

# Human readable names for relations
REL_NAME = {
    '*': 'contradiction',
    '#': 'contrariety',
    '&': 'subcontrary',
    '%': 'subalternation',
}

def pick_two_terms():
    """Return two distinct noun terms."""
    s, p = random.sample(NOUN_POOL, 2)
    return [s, p]

def pick_form():
    """Return one of A, E, I, O uniformly at random."""
    return random.choice(['A', 'E', 'I', 'O'])

def build_sentence(form, s, p):
    """Build a clear categorical sentence from form and terms."""
    if form == 'A':
        return f"All {s} are {p}"
    if form == 'E':
        return f"No {s} are {p}"
    if form == 'I':
        return f"Some {s} are {p}"
    if form == 'O':
        return f"Some {s} are not {p}"
    raise ValueError("Unknown form")

def build_q1_tokens(form, s, p):
    """Return a list of four unique tokens in random order for Q1."""
    quant = 'all' if form == 'A' else ('no' if form == 'E' else 'some')
    copula = 'are not' if form == 'O' else 'are'
    tokens = [quant, s, copula, p]
    random.shuffle(tokens)
    return tokens

def make_q1_options_line(tokens):
    """Format tokens into 'A x B y C z D w' without quotes."""
    return f"A {tokens[0]} B {tokens[1]} C {tokens[2]} D {tokens[3]}"

def make_numbered_block(sentences):
    """Make '1 s1; 2 s2; 3 s3; 4 s4'."""
    parts = []
    for i, s in enumerate(sentences, 1):
        parts.append(f"{i} {s}")
    return "; ".join(parts)

def join_by_semicolon(items):
    return "; ".join(items)

# -----------------------------
# Variant and legend generation
# -----------------------------
def relation_legend_text(letter_for_rel):
    """
    Build a legend string aligning letters to relation names.
    Always present the four letters A B C D in order with their meanings.
    """
    parts = []
    for L in ['A', 'B', 'C', 'D']:
        # find relation symbol that maps to this letter
        rel = None
        for k, v in letter_for_rel.items():
            if v == L:
                rel = k
                break
        parts.append(f"{L} means {REL_NAME[rel]}")
    return "Choose from A B C D where " + " ".join(parts)

def select_rule_variant(difficulty_level=2):
    """
    Randomly select a rule variant and produce:
      - name: 'traditional' or 'modern'
      - allowed_relations: list of relation symbols allowed in generation
      - letter_for_rel: dict mapping relation symbol to a letter in {A,B,C,D}
      - legend_text: a human friendly legend line
      - rule_desc: a concise rule description line
    Difficulty linkage:
      level 1 -> modern比例更高
      level 2 -> 中庸
      level 3 -> traditional比例更高（更复杂）
    """
    # difficulty-based weighting
    if difficulty_level <= 1:
        trad_prob = 0.35
    elif difficulty_level == 2:
        trad_prob = 0.6
    else:
        trad_prob = 0.8
    name = 'traditional' if random.random() < trad_prob else 'modern'
    if name == 'traditional':
        allowed = ['*', '#', '&', '%']
        rule_desc = ("we adopt the traditional square with existential import where the following always hold "
                     "colon A and O are contradictory semicolon E and I are contradictory semicolon "
                     "A and E are contrary semicolon I and O are subcontrary semicolon "
                     "A subalternates I and E subalternates O")
    else:
        allowed = ['*']
        rule_desc = ("we adopt the modern interpretation without existential import where only contradictions are guaranteed "
                     "colon A and O are contradictory semicolon E and I are contradictory other classical relations are not assumed")
    # Random legend mapping from relations to letters
    letters = ['A', 'B', 'C', 'D']
    random.shuffle(letters)
    rels = ['*', '#', '&', '%']
    letter_for_rel = {rel: letters[i] for i, rel in enumerate(rels)}
    legend_text = relation_legend_text(letter_for_rel)
    return {
        'name': name,
        'allowed_relations': allowed,
        'letter_for_rel': letter_for_rel,
        'legend_text': legend_text,
        'rule_desc': rule_desc
    }

# -----------------------------
# Core relation logic
# -----------------------------
def relation_char(form1, form2):
    """Classical mapping from pair of forms to relation symbol."""
    pair = {form1, form2}
    if pair == {'A', 'O'} or pair == {'E', 'I'}:
        return '*'
    if pair == {'A', 'E'}:
        return '#'
    if pair == {'I', 'O'}:
        return '&'
    if pair == {'A', 'I'} or pair == {'E', 'O'}:
        return '%'
    # Fallback
    return '%'

def relation_char_variant(form1, form2, variant_name):
    """
    Variant aware relation:
      - traditional: same as classical
      - modern: only contradictions are guaranteed and generated
    """
    r = relation_char(form1, form2)
    if variant_name == 'modern':
        if r == '*':
            return r
        raise ValueError("Non contradictory pair generated under modern variant")
    return r

# -----------------------------
# Generators with variant support
# -----------------------------
def gen_q2_lists(s, p, difficulty_level=2):
    """
    Generate four statements for Q2 along with their forms and S,P lists.
    Keep some statements with same S,P and perturb at least one to break comparability.
    difficulty_level controls how we perturb:
      level 1: likely change predicate
      level 2: random swap/change_p
      level 3: likely swap to increase confusion
    Return dict with keys: forms, s_list, p_list, sentences.
    """
    forms = [pick_form() for _ in range(4)]
    s_list = [s, s, s, s]
    p_list = [p, p, p, p]
    idx_to_change = random.choice([1, 2, 3])
    if difficulty_level <= 1:
        mode = 'change_p'
    elif difficulty_level == 2:
        mode = random.choice(['swap', 'change_p'])
    else:
        mode = 'swap'
    if mode == 'swap':
        s_list[idx_to_change], p_list[idx_to_change] = p_list[idx_to_change], s_list[idx_to_change]
    else:
        alt = random.choice([t for t in NOUN_POOL if t not in {p, s}])
        p_list[idx_to_change] = alt
    sentences = [build_sentence(forms[i], s_list[i], p_list[i]) for i in range(4)]
    return {'forms': forms, 's_list': s_list, 'p_list': p_list, 'sentences': sentences}

def _pair_comparable(s_list, p_list, i, j):
    return s_list[i] == s_list[j] and p_list[i] == p_list[j]

def gen_q2_pairs_indices(s_list, p_list):
    """
    Randomly choose three distinct unordered pairs from indices 1..4,
    ensuring at least one comparable and at least one non-comparable pair.
    """
    all_pairs = [(1,2), (1,3), (1,4), (2,3), (2,4), (3,4)]
    comp_pairs = []
    noncomp_pairs = []
    for a, b in all_pairs:
        i, j = a - 1, b - 1
        if _pair_comparable(s_list, p_list, i, j):
            comp_pairs.append((a, b))
        else:
            noncomp_pairs.append((a, b))
    # we expect both to be non-empty due to generation logic
    if not comp_pairs or not noncomp_pairs:
        # fallback: random three pairs
        return random.sample(all_pairs, 3)
    chosen = []
    chosen.append(random.choice(comp_pairs))
    chosen.append(random.choice(noncomp_pairs))
    remaining = [p for p in all_pairs if p not in chosen]
    chosen.append(random.choice(remaining))
    random.shuffle(chosen)
    return chosen

def build_pair_line_text(pairs):
    """Build a text like 'Pairs to judge are 1 and 3; 2 and 4; 1 and 2'."""
    return "; ".join([f"{i} and {j}" for i, j in pairs])

def gen_q3(s, p, allowed_relations):
    """
    Generate two pairs of forms with guaranteed allowed relationship types.
    allowed_relations is a list subset of ['*','#','&','%'].
    Return dict with keys: pairs (list of two [f1,f2] pairs), sentences (list of 4 strings).
    """
    if not allowed_relations:
        allowed_relations = ['*']
    types = allowed_relations
    chosen = random.sample(types, 2) if len(types) > 1 else [types[0], types[0]]
    pairs = []
    for t in chosen:
        if t == '*':
            pairs.append(random.choice([['A', 'O'], ['E', 'I']]))
        elif t == '#':
            pairs.append(['A', 'E'])
        elif t == '&':
            pairs.append(['I', 'O'])
        else:
            pairs.append(random.choice([['A', 'I'], ['E', 'O']]))
    sentences = []
    for f in pairs[0]:
        sentences.append(build_sentence(f, s, p))
    for f in pairs[1]:
        sentences.append(build_sentence(f, s, p))
    return {'pairs': pairs, 'sentences': sentences}

def gen_q5_cases(variant_name):
    """
    Generate 4 implication cases where the conclusion truth is determined.
    Under 'traditional' we can use all safe rules including subalternation.
    Under 'modern' use only contradiction based rules.
    Return dict with keys: cases, texts.
    """
    traditional_bank = [
        ('A', True,  'O', False, "If SAP is true then SOP is what"),
        ('E', True,  'I', False, "If SEP is true then SIP is what"),
        ('I', True,  'E', False, "If SIP is true then SEP is what"),
        ('O', True,  'A', False, "If SOP is true then SAP is what"),
        ('I', False, 'E', True,  "If SIP is false then SEP is what"),
        ('O', False, 'A', True,  "If SOP is false then SAP is what"),
        ('A', True,  'I', True,  "If SAP is true then SIP is what"),
        ('E', True,  'O', True,  "If SEP is true then SOP is what"),
    ]
    modern_bank = [
        ('A', True,  'O', False, "If SAP is true then SOP is what"),
        ('E', True,  'I', False, "If SEP is true then SIP is what"),
        ('I', True,  'E', False, "If SIP is true then SEP is what"),
        ('O', True,  'A', False, "If SOP is true then SAP is what"),
        ('I', False, 'E', True,  "If SIP is false then SEP is what"),
        ('O', False, 'A', True,  "If SOP is false then SAP is what"),
    ]
    bank = traditional_bank if variant_name == 'traditional' else modern_bank
    cases = random.sample(bank, 4)
    texts = [case[4] for case in cases]
    compact = [(c[0], c[1], c[2]) for c in cases]
    return {'cases': compact, 'texts': texts}

def infer_conclusion_truth(prem_form, prem_truth, concl_form, variant_name='traditional'):
    """Return 'true' or 'false' for the conclusion based on the selected rule set."""
    mapping_trad = {
        ('A', True, 'O'): 'false',
        ('E', True, 'I'): 'false',
        ('I', True, 'E'): 'false',
        ('O', True, 'A'): 'false',
        ('I', False, 'E'): 'true',
        ('O', False, 'A'): 'true',
        ('A', True, 'I'): 'true',
        ('E', True, 'O'): 'true',
    }
    mapping_modern = {
        ('A', True, 'O'): 'false',
        ('E', True, 'I'): 'false',
        ('I', True, 'E'): 'false',
        ('O', True, 'A'): 'false',
        ('I', False, 'E'): 'true',
        ('O', False, 'A'): 'true',
    }
    mapping = mapping_trad if variant_name == 'traditional' else mapping_modern
    key = (prem_form, prem_truth, concl_form)
    if key in mapping:
        return mapping[key]
    return 'false'

def gen_q6_forms(s, p, allowed_relations):
    """
    Generate two forms with an allowed relation. Randomize order for speakers.
    Return dict with keys: forms ([fB, fC]), texts (['B says ...','C says ...'])
    """
    if not allowed_relations:
        allowed_relations = ['*']
    t = random.choice(allowed_relations)
    if t == '*':
        forms = random.choice([['A', 'O'], ['E', 'I']])
    elif t == '#':
        forms = ['A', 'E']
    elif t == '&':
        forms = ['I', 'O']
    else:
        forms = random.choice([['A', 'I'], ['E', 'O']])
    random.shuffle(forms)
    texts = [f"B says {build_sentence(forms[0], s, p)}", f"C says {build_sentence(forms[1], s, p)}"]
    return {'forms': forms, 'texts': texts}

# -----------------------------
# Solver functions for queries
# -----------------------------
def solve_q1(q1_form, q1_s_p, q1_tokens):
    """
    Return '[[X];[Y];[Z];[W]]' where each is one of A/B/C/D for S, P, C, Q respectively.
    """
    s, p = q1_s_p[0], q1_s_p[1]
    quant = 'all' if q1_form == 'A' else ('no' if q1_form == 'E' else 'some')
    copula = 'are not' if q1_form == 'O' else 'are'

    def idx_to_letter(i): return "ABCD"[i]

    s_idx = q1_tokens.index(s)
    p_idx = q1_tokens.index(p)
    c_idx = q1_tokens.index(copula)
    q_idx = q1_tokens.index(quant)

    return f"[[{idx_to_letter(s_idx)}];[{idx_to_letter(p_idx)}];[{idx_to_letter(c_idx)}];[{idx_to_letter(q_idx)}]]"

def solve_q2(forms, s_list, p_list, pairs):
    """
    Decide comparability for listed pairs under rule:
    two statements are comparable iff their subject and predicate are identical.
    Return '[[A/B];[A/B];[A/B]]' for the three pairs in 'pairs'.
    """
    def comparable(i, j):
        return s_list[i] == s_list[j] and p_list[i] == p_list[j]
    outs = []
    for (a, b) in pairs:
        i, j = a - 1, b - 1
        outs.append('A' if comparable(i, j) else 'B')
    return f"[[{outs[0]}];[{outs[1]}];[{outs[2]}]]"

def relation_letter(rel_symbol, letter_for_rel):
    """Map a relation symbol to its letter per the randomized legend."""
    return letter_for_rel[rel_symbol]

def solve_q3(q3_pairs, letter_for_rel):
    """
    Determine relation between (1,2) and (3,4) using the selected legend mapping.
    Output letters for the two pairs.
    """
    r1 = relation_char(q3_pairs[0][0], q3_pairs[0][1])
    r2 = relation_char(q3_pairs[1][0], q3_pairs[1][1])
    l1 = relation_letter(r1, letter_for_rel)
    l2 = relation_letter(r2, letter_for_rel)
    return f"[[{l1}];[{l2}]]"

def solve_q4(q4_form):
    """Return the code SAP/SEP/SIP/SOP inside double brackets."""
    return f"[[{FORM_TO_CODE[q4_form]}]]"

def solve_q5(q5_cases, variant_name='traditional'):
    """
    q5_cases: list of (prem_form, prem_truth, concl_form)
    Return '[[true/false]; ... x4]' using the selected variant.
    """
    outs = []
    for prem_form, prem_truth, concl_form in q5_cases:
        outs.append(infer_conclusion_truth(prem_form, prem_truth, concl_form, variant_name))
    return f"[[{outs[0]}];[{outs[1]}];[{outs[2]}];[{outs[3]}]]"

def solve_q6(q6_forms, letter_for_rel):
    """
    q6_forms: [fB, fC]
    Return '[[X]]' where X is the letter for the relation under legend mapping.
    """
    r = relation_char(q6_forms[0], q6_forms[1])
    l = relation_letter(r, letter_for_rel)
    return f"[[{l}]]"

# -----------------------------
# Validation for uniqueness and coherence
# -----------------------------
def validate_q1(q1_form, q1_s_p, q1_tokens):
    """Ensure tokens contain exactly one each of S P quantifier and copula."""
    if q1_form not in {'A', 'E', 'I', 'O'}:
        return False
    s, p = q1_s_p[0], q1_s_p[1]
    quant = 'all' if q1_form == 'A' else ('no' if q1_form == 'E' else 'some')
    copula = 'are not' if q1_form == 'O' else 'are'
    tset = set(q1_tokens)
    if len(q1_tokens) != 4 or len(tset) != 4:
        return False
    need = {s, p, quant, copula}
    return need.issubset(tset)

def validate_q2(forms, s_list, p_list, pairs):
    """Check indices are valid and there are exactly three pairs."""
    if len(forms) != 4 or len(s_list) != 4 or len(p_list) != 4:
        return False
    if len(pairs) != 3:
        return False
    for (a, b) in pairs:
        if not (1 <= a <= 4 and 1 <= b <= 4 and a != b):
            return False
    return True

def validate_q3(q3_pairs, allowed_relations):
    """Ensure each pair yields a relation symbol in allowed_relations."""
    for f1, f2 in q3_pairs:
        r = relation_char(f1, f2)
        if r not in allowed_relations:
            return False
    return True

def validate_q4(q4_form):
    return q4_form in {'A', 'E', 'I', 'O'}

def validate_q5(q5_cases, variant_name):
    """Ensure all cases are from the appropriate rule bank."""
    trad = {
        ('A', True, 'O'), ('E', True, 'I'), ('I', True, 'E'), ('O', True, 'A'),
        ('I', False, 'E'), ('O', False, 'A'), ('A', True, 'I'), ('E', True, 'O')
    }
    modern = {
        ('A', True, 'O'), ('E', True, 'I'), ('I', True, 'E'), ('O', True, 'A'),
        ('I', False, 'E'), ('O', False, 'A')
    }
    bank = trad if variant_name == 'traditional' else modern
    for triple in q5_cases:
        if tuple(triple) not in bank:
            return False
    return True

def validate_q6(q6_forms, allowed_relations):
    """Ensure the pair relation belongs to allowed_relations."""
    r = relation_char(q6_forms[0], q6_forms[1])
    return r in allowed_relations

def _legend_bijection_ok(letter_for_rel):
    """Check ABCD is a bijection to the four relation symbols."""
    values = list(letter_for_rel.values())
    keys = list(letter_for_rel.keys())
    return set(values) == {'A', 'B', 'C', 'D'} and set(keys) == {'*', '#', '&', '%'}

def _legend_text_ok(legend_text):
    """Check legend text contains all A/B/C/D descriptions."""
    return all(f"{L} means" in legend_text for L in ['A', 'B', 'C', 'D'])

def validate_global(difficulty_level, variant_name, allowed_relations, letter_for_rel, legend_text,
                    rule_desc, q1_form, q1_s_p, q1_tokens,
                    q2_forms, q2_s_list, q2_p_list, q2_pairs_idx,
                    q3_pairs, q4_form, q5_cases, q6_forms):
    """
    Global coherence and uniqueness validator with a soft time limit (<= 180s).
    Ensures:
      - Legend bijection and text coverage
      - Q2 pairs include both comparable and non-comparable at least once
      - Q3, Q6 relations within allowed set
      - Q5 cases from proper bank
      - When multiple relation types are allowed, Q3 uses two different relation types
      - All local validators pass
    """
    start = time.perf_counter()
    if not _legend_bijection_ok(letter_for_rel):
        return False
    if not _legend_text_ok(legend_text):
        return False
    # local validations
    if not validate_q1(q1_form, q1_s_p, q1_tokens):
        return False
    if not validate_q2(q2_forms, q2_s_list, q2_p_list, q2_pairs_idx):
        return False
    if not validate_q3(q3_pairs, allowed_relations):
        return False
    if not validate_q4(q4_form):
        return False
    if not validate_q5(q5_cases, variant_name):
        return False
    if not validate_q6(q6_forms, allowed_relations):
        return False
    # Q2 pair mix check: at least one comparable and one non-comparable
    comp_flags = []
    for (a, b) in q2_pairs_idx:
        i, j = a - 1, b - 1
        comp_flags.append(_pair_comparable(q2_s_list, q2_p_list, i, j))
    if True not in comp_flags or False not in comp_flags:
        return False
    # Q3 diversity: if multiple relation types allowed, enforce distinct types
    if len(allowed_relations) > 1:
        rtypes_q3 = set()
        for f1, f2 in q3_pairs:
            rtypes_q3.add(relation_char(f1, f2))
        if len(rtypes_q3) < 2:
            return False
    # time limit guard
    if time.perf_counter() - start > 180.0:
        return False
    return True

# -----------------------------
# Complexity score
# -----------------------------
def compute_complexity_score(difficulty_level, variant_name, q2_pairs_idx, allowed_relations,
                             q3_pairs, q5_cases, q6_forms):
    """
    Heuristic complexity score:
      - base by difficulty_level
      - + diversity by allowed_relations count
      - + if Q2 pairs have both comparable and non-comparable
      - + if Q3 has two distinct relation types
      - + if Q5 includes at least one subalternation case under traditional
      - + if Q6 relation not trivial contradiction when modern (minor boost when traditional)
    """
    score = 0
    score += difficulty_level * 2
    score += len(allowed_relations)
    if len(q2_pairs_idx) == 3:
        score += 1
    # Q3 distinct relation types
    rtypes = set()
    for f1, f2 in q3_pairs:
        rtypes.add(relation_char(f1, f2))
    if len(rtypes) > 1:
        score += 2
    # Q5 subalternation presence under traditional
    if variant_name == 'traditional':
        subs = {('%')}
        rtypes_q5 = set(relation_char(a, c) for a, _, c in q5_cases)
        if subs & rtypes_q5:
            score += 1
    # Q6 relation
    r6 = relation_char(q6_forms[0], q6_forms[1])
    if variant_name == 'modern':
        score += 1 if r6 == '*' else 0
    else:
        score += 1
    return score