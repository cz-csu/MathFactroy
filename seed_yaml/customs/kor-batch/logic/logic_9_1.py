# logic_9_18.py
import random
import re
from typing import List, Tuple, Optional, Dict, Set

# --------------------------
# Utility: normalization and double-negation simplification
# --------------------------
def _normalize(text: str) -> str:
    s = text.strip().lower()
    s = re.sub(r'\s+', ' ', s)
    return s

def _simplify_double_not_text(text: str) -> str:
    """
    Simplify double negation in any statement:
      - 'not not X' -> 'X' (iteratively, until no 'not not ' remains)
    Apply after normalization to ensure consistency.
    """
    t = _normalize(text)
    while True:
        new_t = re.sub(r'\bnot\s+not\s+', '', t)
        new_t = re.sub(r'\s+', ' ', new_t).strip()
        if new_t == t:
            break
        t = new_t
    return t

# --------------------------
# Term pool for variety
# --------------------------
NOUNS = [
    'free riders', 'team players', 'scientists', 'artists', 'engineers', 'poets',
    'philosophers', 'musicians', 'dancers', 'programmers', 'designers', 'managers',
    'leaders', 'followers', 'optimists', 'pessimists', 'realists', 'idealists',
    'introverts', 'extroverts', 'vegetarians', 'meat eaters', 'cyclists', 'drivers',
    'swimmers', 'runners', 'mountaineers', 'readers', 'writers', 'speakers',
    'listeners', 'scholars', 'students', 'teachers', 'mentors', 'trainees',
    'volunteers', 'donors', 'voters', 'citizens', 'residents', 'visitors',
    'gamers', 'coders', 'testers', 'reviewers', 'analysts', 'strategists',
    'planners', 'organizers', 'innovators', 'entrepreneurs', 'investors',
    'researchers', 'nurses', 'doctors', 'surgeons', 'pilots', 'sailors',
    'astronauts', 'farmers', 'chefs', 'painters', 'sculptors', 'bakers',
    'singers', 'drummers', 'violinists', 'pianists', 'novelists',
    'editors', 'photographers', 'journalists', 'biologists', 'chemists',
    'physicists', 'statisticians', 'geologists', 'mathematicians',
    'librarians', 'archers', 'sprinters', 'rowers', 'hikers', 'divers',
    'climbers', 'gardeners', 'baristas', 'navigators', 'umpires',
    'referees', 'coaches', 'athletes', 'collectors', 'curators', 'directors'
]

# --------------------------
# Parsing and canonicalization
# Canonical form: (form, S, P), form in {'A','E','I','O'}
# E variants normalized: 'no S are P' and 'all S are not P' both => ('E', S, P)
# --------------------------
def _to_canonical(statement: str) -> Optional[Tuple[str, str, str]]:
    st = _simplify_double_not_text(statement)

    # 'all S are not P' => E
    m = re.match(r'^all (.+) are not (.+)$', st)
    if m:
        s = m.group(1).strip()
        p = m.group(2).strip()
        return ('E', s, p)

    m = re.match(r'^all (.+) are (.+)$', st)
    if m:
        s = m.group(1).strip()
        p = m.group(2).strip()
        return ('A', s, p)

    m = re.match(r'^no (.+) are (.+)$', st)
    if m:
        s = m.group(1).strip()
        p = m.group(2).strip()
        return ('E', s, p)

    m = re.match(r'^some (.+) are not (.+)$', st)
    if m:
        s = m.group(1).strip()
        p = m.group(2).strip()
        return ('O', s, p)

    m = re.match(r'^some (.+) are (.+)$', st)
    if m:
        s = m.group(1).strip()
        p = m.group(2).strip()
        return ('I', s, p)

    return None

# --------------------------
# Rendering utilities
# --------------------------
def _render(form: str, S: str, P: str, style_e: Optional[str] = None) -> str:
    if form == 'A':
        return _simplify_double_not_text(f'all {S} are {P}')
    if form == 'I':
        return _simplify_double_not_text(f'some {S} are {P}')
    if form == 'O':
        return _simplify_double_not_text(f'some {S} are not {P}')
    if form == 'E':
        if style_e == 'all-not':
            return _simplify_double_not_text(f'all {S} are not {P}')
        # default 'no' surface for E
        return _simplify_double_not_text(f'no {S} are {P}')
    raise ValueError('Unknown form')

def _all_e_variants(S: str, P: str) -> List[str]:
    return [
        _simplify_double_not_text(_render('E', S, P, 'no')),
        _simplify_double_not_text(_render('E', S, P, 'all-not'))
    ]

# --------------------------
# Method candidate generators
# A: Conversion (valid for E and I)
#    IMPORTANT: For E, we standardize Conversion to the 'no' surface only: no P are S.
# B: Obversion (valid for A and E). For E, toggle the two surface forms.
# C: Contraposition (valid only for A)
# --------------------------
def _method_conversion_candidates(prem: Tuple[str, str, str]) -> List[str]:
    form, S, P = prem
    outs: List[str] = []
    if form == 'E':
        # Standardize to 'no' surface after conversion to break AB/BA symmetry
        outs.append(_render('E', P, S, 'no'))
    elif form == 'I':
        outs.append(_render('I', P, S))
    return outs

def _method_obversion_from_text(premise_text: str, prem: Tuple[str, str, str]) -> List[str]:
    """
    Obversion that respects surface form for E:
      - If premise is 'no S are P' => 'all S are not P'
      - If premise is 'all S are not P' => 'no S are P'
    For A:
      - 'all S are P' => 'no S are not P'
    """
    form, S, P = prem
    outs: List[str] = []
    if form == 'A':
        outs.append(_simplify_double_not_text(f'no {S} are not {P}'))
    elif form == 'E':
        prem_n = _simplify_double_not_text(premise_text)
        e_no = _simplify_double_not_text(_render('E', S, P, 'no'))
        e_allnot = _simplify_double_not_text(_render('E', S, P, 'all-not'))
        if prem_n == e_no:
            outs.append(e_allnot)
        elif prem_n == e_allnot:
            outs.append(e_no)
        else:
            outs.extend([e_no, e_allnot])
    return outs

def _method_contraposition_candidates(prem: Tuple[str, str, str]) -> List[str]:
    form, S, P = prem
    outs: List[str] = []
    if form == 'A':
        outs.append(_simplify_double_not_text(f'all not {P} are not {S}'))
    return outs

def _apply_method_to_text(premise_text: str, method: str) -> List[str]:
    prem_c = _to_canonical(premise_text)
    if prem_c is None:
        return []
    if method == 'A':
        return [_simplify_double_not_text(x) for x in _method_conversion_candidates(prem_c)]
    if method == 'B':
        return [_simplify_double_not_text(x) for x in _method_obversion_from_text(premise_text, prem_c)]
    if method == 'C':
        return [_simplify_double_not_text(x) for x in _method_contraposition_candidates(prem_c)]
    return []

# --------------------------
# Public classifier, single or two steps
# --------------------------
METHODS = ['A', 'B', 'C']

def _chains_outputs(premise_text: str, max_len: int = 2) -> Dict[str, Set[str]]:
    """
    Return dict mapping chain string like 'A' or 'B->A' to a set of normalized outputs.
    Enumerates all chains of length 1..max_len using METHODS with double-negation simplification.
    """
    out: Dict[str, Set[str]] = {}
    prem_norm = _simplify_double_not_text(premise_text)
    # length 1
    for m1 in METHODS:
        for o1 in _apply_method_to_text(prem_norm, m1):
            chain = m1
            out.setdefault(chain, set()).add(_simplify_double_not_text(o1))
    # length 2
    if max_len >= 2:
        for m1 in METHODS:
            inters = _apply_method_to_text(prem_norm, m1)
            for inter in inters:
                for m2 in METHODS:
                    for o2 in _apply_method_to_text(inter, m2):
                        chain = f'{m1}->{m2}'
                        out.setdefault(chain, set()).add(_simplify_double_not_text(o2))
    return out

def _chains_outputs_len2_distinct(premise_text: str, allowed: Optional[List[str]] = None) -> Dict[str, Set[str]]:
    """
    Return dict mapping chain string 'X->Y' to sets of outputs, only for length-2 chains,
    and only when X != Y. If 'allowed' is provided, restrict to those methods.
    """
    methods = allowed if allowed is not None else METHODS
    out: Dict[str, Set[str]] = {}
    prem_norm = _simplify_double_not_text(premise_text)
    for m1 in methods:
        inters = _apply_method_to_text(prem_norm, m1)
        for inter in inters:
            for m2 in methods:
                if m2 == m1:
                    continue
                for o2 in _apply_method_to_text(inter, m2):
                    chain = f'{m1}->{m2}'
                    out.setdefault(chain, set()).add(_simplify_double_not_text(o2))
    return out

def _matching_chains(premise_text: str, conclusion_text: str, max_len: int = 2) -> List[str]:
    concl_norm = _simplify_double_not_text(conclusion_text)
    outs = _chains_outputs(premise_text, max_len)
    return [ch for ch, setouts in outs.items() if concl_norm in setouts]

def _matching_chains_len2_distinct(premise_text: str, conclusion_text: str, allowed: Optional[List[str]] = None) -> List[str]:
    concl_norm = _simplify_double_not_text(conclusion_text)
    outs = _chains_outputs_len2_distinct(premise_text, allowed)
    return [ch for ch, setouts in outs.items() if concl_norm in setouts]

def _sanitize_chain(chain: str) -> Optional[str]:
    # Only allow 'A','B','C' or 'X->Y' where X,Y in {A,B,C}
    if chain in METHODS:
        return chain
    if '->' in chain:
        parts = chain.split('->')
        if len(parts) == 2 and parts[0] in METHODS and parts[1] in METHODS:
            return f'{parts[0]}->{parts[1]}'
    return None

def determine_chain(premise: str, conclusion: str) -> str:
    """
    Determine unique chain among length 1 or 2.
    Return 'Invalid' if none or multiple chains match.
    """
    matches = _matching_chains(premise, conclusion, 2)
    if len(matches) == 1:
        sc = _sanitize_chain(matches[0])
        return sc if sc is not None else 'Invalid'
    return 'Invalid'

def determine_chain_two_steps(premise: str, conclusion: str) -> str:
    """
    Determine unique chain among length exactly 2, with two DISTINCT steps (X != Y).
    Return 'Invalid' if none or multiple chains match.
    """
    matches = _matching_chains_len2_distinct(premise, conclusion, None)
    if len(matches) == 1:
        sc = _sanitize_chain(matches[0])
        if sc is not None and '->' in sc:
            x, y = sc.split('->')
            if x != y:
                return sc
    return 'Invalid'

# --------------------------
# Generation helpers
# --------------------------
def _allowed_methods_by_level(level: int) -> List[str]:
    if level <= 1:
        return ['A', 'B']
    elif level == 2:
        return ['A', 'B', 'C']
    else:
        return ['A', 'B', 'C']

def _choose_terms() -> Tuple[str, str]:
    s, p = random.sample(NOUNS, 2)
    return s, p

def _random_base_form_for_method(method: str) -> str:
    # pick a base form that allows applying given method
    if method == 'A':
        return random.choice(['E', 'I'])
    if method == 'B':
        return random.choice(['A', 'E'])
    if method == 'C':
        return 'A'
    return 'A'

def _render_random_e(S: str, P: str) -> str:
    return _render('E', S, P, random.choice(['no', 'all-not']))

def _render_base(form: str, S: str, P: str) -> str:
    if form == 'A':
        return _render('A', S, P)
    if form == 'E':
        return _render_random_e(S, P)
    if form == 'I':
        return _render('I', S, P)
    if form == 'O':
        return _render('O', S, P)
    return _render('A', S, P)

def _unique_two_step_distinct_global(prem: str, concl: str, target_chain: str) -> bool:
    """
    Uniqueness among ALL two-step DISTINCT chains drawn from METHODS.
    Verified under double-negation simplification.
    """
    matches2 = _matching_chains_len2_distinct(prem, concl, None)
    return len(matches2) == 1 and matches2[0] == target_chain

def _has_single_step_match(premise_text: str, conclusion_text: str) -> bool:
    """
    Return True iff there exists ANY single-step operation that transforms premise to conclusion.
    """
    concl_norm = _simplify_double_not_text(conclusion_text)
    outs1 = _chains_outputs(premise_text, 1)
    for setouts in outs1.values():
        if concl_norm in setouts:
            return True
    return False

def _pick_conclusion_for_chain(prem: str, chain: str) -> Optional[str]:
    prem_n = _simplify_double_not_text(prem)
    if '->' not in chain:
        outs = _apply_method_to_text(prem_n, chain)
        if not outs:
            return None
        return random.choice(list(outs))
    else:
        m1, m2 = chain.split('->')
        inters = _apply_method_to_text(prem_n, m1)
        if not inters:
            return None
        inter = random.choice(inters)
        outs = _apply_method_to_text(inter, m2)
        if not outs:
            return None
        return random.choice(list(outs))

def _deterministic_enumeration_unique_cases(allowed: List[str], term_pool: Optional[List[str]] = None) -> List[Dict[str, object]]:
    """
    Deterministic exhaustive search over a term pool to collect strictly unique two-step DISTINCT cases,
    with the additional constraint that NO single-step operation achieves the conclusion.
    Uniqueness is verified against ALL two-step DISTINCT chains from METHODS
    and cross-checked with the public classifier determine_chain_two_steps.
    All statements use double-negation simplification for consistency.
    """
    pool = term_pool if term_pool is not None else NOUNS
    cases: List[Dict[str, object]] = []
    for S in pool:
        for P in pool:
            if S == P:
                continue
            # Construct canonical E-premise 'no S are P' to leverage A->B uniqueness
            premise = _render('E', S, P, 'no')
            prem_n = _simplify_double_not_text(premise)
            # Target chain A->B with unique conclusion 'all P are not S'
            chain = 'A->B'
            conclusion = _render('E', P, S, 'all-not')
            concl_n = _simplify_double_not_text(conclusion)
            if concl_n == prem_n:
                continue
            if _has_single_step_match(prem_n, concl_n):
                continue
            if not _unique_two_step_distinct_global(prem_n, concl_n, chain):
                continue
            if determine_chain_two_steps(prem_n, concl_n) != chain:
                continue
            cases.append({
                'premise': prem_n,
                'conclusion': concl_n,
                'answer_chain': chain,
                'unique': True,
                'no_single': True
            })
    return cases

# --------------------------
# Safe templates to guarantee solvability and uniqueness
# --------------------------
def _construct_safe_case(allowed: List[str]) -> Dict[str, object]:
    """
    Construct a guaranteed-valid case using E-form premise:
    - Premise: 'no S are P'
    - Chain: A->B
    - Conclusion: 'all P are not S'
    Ensures:
      - two distinct operations,
      - uniqueness among all methods,
      - no single-step operation reaches the conclusion.
    """
    S, P = _choose_terms()
    premise = _render('E', S, P, 'no')  # 'no S are P'
    chain = 'A->B'
    conclusion = _render('E', P, S, 'all-not')  # 'all P are not S'

    premise_n = _simplify_double_not_text(premise)
    concl_n = _simplify_double_not_text(conclusion)

    unique_ok = _unique_two_step_distinct_global(premise_n, concl_n, chain)
    no_single = not _has_single_step_match(premise_n, concl_n)

    # Guard: if due to any unforeseen edge normalization it fails, recompute via pipeline
    if not unique_ok or not no_single or determine_chain_two_steps(premise_n, concl_n) != chain:
        picked = _pick_conclusion_for_chain(premise_n, chain)
        if picked is not None:
            concl_n = _simplify_double_not_text(picked)
            unique_ok = _unique_two_step_distinct_global(premise_n, concl_n, chain)
            no_single = not _has_single_step_match(premise_n, concl_n)
        # If still not passing, rebuild with a fresh term pair
        if not unique_ok or not no_single or determine_chain_two_steps(premise_n, concl_n) != chain:
            S, P = _choose_terms()
            premise = _render('E', S, P, 'no')
            conclusion = _render('E', P, S, 'all-not')
            premise_n = _simplify_double_not_text(premise)
            concl_n = _simplify_double_not_text(conclusion)
            unique_ok = _unique_two_step_distinct_global(premise_n, concl_n, chain)
            no_single = not _has_single_step_match(premise_n, concl_n)

    return {
        'premise': premise_n,
        'conclusion': concl_n,
        'answer_chain': chain,
        'unique': unique_ok,
        'no_single': no_single
    }

# --------------------------
# Public generator
# --------------------------
def gen_case_chain(level: int) -> Dict[str, object]:
    """
    Generate a single unique TWO-STEP DISTINCT chain case:
      - premise str
      - conclusion str
      - answer_chain str like 'A->B'
      - unique bool True if exactly one two-step DISTINCT chain matches,
        and determine_chain_two_steps returns the same chain.
      - no_single bool True if no single operation alone can transform the premise to the conclusion.
    Levels:
      1: Only A and B allowed for generation.
      2/3: A/B/C allowed.
    All rendering and judging apply double-negation simplification.

    Strategy:
      - Prefer deterministic safe templates to guarantee solvable unique cases.
      - Keep randomized and exhaustive methods as backup (not必需).
    """
    allowed = _allowed_methods_by_level(level)

    # 1) Deterministic safe template (guaranteed)
    case = _construct_safe_case(allowed)
    if case['unique'] and case['no_single'] and determine_chain_two_steps(case['premise'], case['conclusion']) == case['answer_chain']:
        return case

    # 2) Randomized generation (backup, for diversity)
    for _ in range(20000):
        S, P = _choose_terms()
        # Prefer E premise for possible A->B uniqueness
        premise = _render('E', S, P, random.choice(['no', 'all-not']))
        m1 = random.choice(allowed)
        m2 = random.choice(allowed)
        if m2 == m1:
            continue  # enforce distinct steps
        chain = f'{m1}->{m2}'
        cand_concl = _pick_conclusion_for_chain(premise, chain)
        if cand_concl is None:
            continue
        premise_n = _simplify_double_not_text(premise)
        cand_concl_n = _simplify_double_not_text(cand_concl)
        if cand_concl_n == premise_n:
            continue
        if _has_single_step_match(premise_n, cand_concl_n):
            continue
        if not _unique_two_step_distinct_global(premise_n, cand_concl_n, chain):
            continue
        if determine_chain_two_steps(premise_n, cand_concl_n) != chain:
            continue
        return {
            'premise': premise_n,
            'conclusion': cand_concl_n,
            'answer_chain': chain,
            'unique': True,
            'no_single': True
        }

    # 3) Deterministic exhaustive search over a moderate pool (backup)
    moderate_pool = NOUNS[:30]
    cases = _deterministic_enumeration_unique_cases(allowed, term_pool=moderate_pool)
    if not cases:
        cases = _deterministic_enumeration_unique_cases(allowed, term_pool=NOUNS)

    if cases:
        return random.choice(cases)

    # 4) Final fallback: safe template
    return _construct_safe_case(allowed)