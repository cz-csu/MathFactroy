# logic_9_0.py
# Helper functions for randomized categorical sentences and logic transformations with configurable negation prefix and allowed sequences.
import random
from typing import List, Tuple, Optional, Dict

# ----------------------------
# Formatting and normalization
# ----------------------------
def _strip_period(s: str) -> str:
    s = s.strip()
    return s[:-1] if s.endswith('.') else s

def _ensure_period(s: str) -> str:
    s = s.strip()
    return s if s.endswith('.') else s + '.'

def _remove_spaces_keep_punct(s: str) -> str:
    return ''.join(ch for ch in s if ch != ' ')

def _normalize_no_brackets(s: str) -> str:
    s = _ensure_period(s)
    return _remove_spaces_keep_punct(s)

def _bracketize(s: str) -> str:
    s = _ensure_period(s)
    return '[[' + _remove_spaces_keep_punct(s) + ']]'

# ----------------------------
# Vocabulary
# ----------------------------
_BASE_NOUNS = [
    'cats', 'dogs', 'birds', 'fishes', 'lions', 'tigers', 'wolves', 'bears', 'horses', 'sheep',
    'students', 'teachers', 'scholars', 'artists', 'scientists', 'philosophers', 'engineers', 'doctors', 'nurses', 'pilots',
    'robots', 'machines', 'algorithms', 'programs', 'devices', 'instruments', 'tools', 'engines', 'networks', 'systems',
    'ideas', 'theories', 'concepts', 'models', 'hypotheses', 'notions', 'propositions', 'statements', 'arguments', 'laws',
    'planets', 'stars', 'galaxies', 'comets', 'asteroids', 'mammals', 'reptiles', 'amphibians', 'insects', 'plants'
]

def gen_vocab(n: int) -> List[str]:
    n = max(10, min(n, len(_BASE_NOUNS)))
    return random.sample(_BASE_NOUNS, n)

# ----------------------------
# Operators to randomize rules
# ----------------------------
def pick_neg_prefix() -> str:
    # Choose one from non, un, anti for the negation morph
    return random.choice(['non', 'un', 'anti'])

def choose_sequences() -> List[str]:
    # Pick a subset of allowed two-step sequences with size in [2,4]
    base = ['AB', 'BA', 'AC', 'CA']
    k = random.randint(2, 4)
    return sorted(random.sample(base, k))

def choose_three_sequences(allowed_sequences: List[str]) -> List[str]:
    # Three-step sequences: first two letters must be in allowed two-step set; third step in {'A','B','C'}
    third_pool = ['A', 'B', 'C']
    cand = set()
    for seq2 in allowed_sequences:
        for t in third_pool:
            cand.add(seq2 + t)
    lst = sorted(list(cand))
    # pick size in [2, min(6, len(lst))], ensure at least 2
    if not lst:
        return []
    kmin = 2
    kmax = min(6, len(lst))
    k = random.randint(kmin, kmax)
    return sorted(random.sample(lst, k))

def make_rules_text(neg_prefix: str, allowed_sequences: List[str], allowed_three_sequences: List[str]) -> str:
    # Produce user-facing rules text without English quotes
    seq_tokens = ' '.join([f'[[{s}]]' for s in allowed_sequences])
    seq3_tokens = ' '.join([f'[[{s}]]' for s in allowed_three_sequences]) if allowed_three_sequences else 'none'
    lines = []
    lines.append('逻辑转换任务使用方法 A B C')
    lines.append('答案格式要求')
    lines.append('1 对转换输出 使用双中括号 无空格 并以句点结尾 例如 [[Somestudentsare' + neg_prefix + '-teachers.]]')
    lines.append('2 单步方法识别 输出 [[A]] [[B]] 或 [[C]]')
    lines.append('3 两步序列识别 仅使用题面允许的两步序列 ' + seq_tokens + ' 示例 [[BA]]')
    lines.append('4 三步序列识别 仅使用题面允许的三步序列 ' + seq3_tokens + ' 示例 [[BAC]]')
    lines.append('5 方法对识别 输出形如 [[A,C]] 表示对两个不同前提分别用 A 与 C 且结果一致')
    lines.append('')
    lines.append('本任务方法定义与适用性')
    lines.append('A 反质化 Obversion 适用于 A E I O')
    lines.append('B 换位 Conversion 适用于 E 与 I')
    lines.append('C 逆否 Contraposition 适用于 A')
    lines.append('')
    lines.append('否定前缀是 ' + neg_prefix + '- 表示非 P 写作 ' + neg_prefix + '-P')
    return '\n'.join(lines)

# ----------------------------
# Parsing and rendering categorical sentences
# ----------------------------
def _render_sentence(form: str, S: str, P: str) -> str:
    if form == 'A':
        return f'All {S} are {P}.'
    if form == 'E':
        return f'No {S} are {P}.'
    if form == 'I':
        return f'Some {S} are {P}.'
    if form == 'O':
        return f'Some {S} are not {P}.'
    return f'All {S} are {P}.'

def _parse_sentence(s: str) -> Optional[Tuple[str, str, str]]:
    s_strip = _ensure_period(s).strip()
    if s_strip.startswith('All ') and ' are ' in s_strip:
        idx = s_strip.find(' are ')
        S = s_strip[4:idx].strip()
        P = _strip_period(s_strip[idx + len(' are '):].strip())
        return ('A', S, P)
    if s_strip.startswith('No ') and ' are ' in s_strip:
        idx = s_strip.find(' are ')
        S = s_strip[3:idx].strip()
        P = _strip_period(s_strip[idx + len(' are '):].strip())
        return ('E', S, P)
    if s_strip.startswith('Some ') and ' are not ' in s_strip:
        idx = s_strip.find(' are not ')
        S = s_strip[5:idx].strip()
        P = _strip_period(s_strip[idx + len(' are not '):].strip())
        return ('O', S, P)
    if s_strip.startswith('Some ') and ' are ' in s_strip:
        idx = s_strip.find(' are ')
        S = s_strip[5:idx].strip()
        P = _strip_period(s_strip[idx + len(' are '):].strip())
        return ('I', S, P)
    return None

# ----------------------------
# Transformations with configurable negation prefix
# ----------------------------
def _nonify(term: str, pref: str) -> str:
    return f'{pref}-{term}'

def _t_obversion(form: str, S: str, P: str, pref: str) -> Optional[Tuple[str, str, str]]:
    if form == 'A':
        return ('E', S, _nonify(P, pref))
    if form == 'E':
        return ('A', S, _nonify(P, pref))
    if form == 'I':
        return ('O', S, _nonify(P, pref))
    if form == 'O':
        return ('I', S, _nonify(P, pref))
    return None

def _t_conversion(form: str, S: str, P: str) -> Optional[Tuple[str, str, str]]:
    if form == 'E':
        return ('E', P, S)
    if form == 'I':
        return ('I', P, S)
    return None

def _t_contraposition(form: str, S: str, P: str, pref: str) -> Optional[Tuple[str, str, str]]:
    if form == 'A':
        return ('A', _nonify(P, pref), _nonify(S, pref))
    return None

def _apply_method_id(s: str, mid: str, neg_prefix: str) -> Optional[str]:
    parsed = _parse_sentence(s)
    if not parsed:
        return None
    form, S, P = parsed
    out = None
    if mid == 'A':
        out = _t_obversion(form, S, P, neg_prefix)
    elif mid == 'B':
        out = _t_conversion(form, S, P)
    elif mid == 'C':
        out = _t_contraposition(form, S, P, neg_prefix)
    if out is None:
        return None
    f2, S2, P2 = out
    return _render_sentence(f2, S2, P2)

def apply_sequence(sentence: str, seq: str, neg_prefix: str) -> str:
    cur = sentence
    for ch in seq:
        cur = _apply_method_id(cur, ch, neg_prefix)
        if cur is None:
            return _bracketize(sentence)
    return _bracketize(cur)

# Public wrappers returning bracketized strings
def method_a(s: str, neg_prefix: str) -> str:
    res = _apply_method_id(s, 'A', neg_prefix)
    return _bracketize(res if res is not None else s)

def method_b(s: str, neg_prefix: str) -> str:
    res = _apply_method_id(s, 'B', neg_prefix)
    return _bracketize(res if res is not None else s)

def method_c(s: str, neg_prefix: str) -> str:
    res = _apply_method_id(s, 'C', neg_prefix)
    return _bracketize(res if res is not None else s)

def method_from_inference(premise: str, target: str, neg_prefix: str) -> str:
    norm_target = _normalize_no_brackets(target)
    answers = []
    for tag in ['A', 'B', 'C']:
        out = _apply_method_id(premise, tag, neg_prefix)
        if out is not None and _normalize_no_brackets(out) == norm_target:
            answers.append(tag)
    if len(answers) == 1:
        return f'[[{answers[0]}]]'
    return '[[UNKNOWN]]'

# ----------------------------
# Generation helpers
# ----------------------------
def _pick_SP(vocab: List[str]) -> Tuple[str, str]:
    S, P = random.sample(vocab, 2)
    return S, P

def _rand_form_for_method(method_id: str) -> str:
    if method_id == 'A':
        return random.choice(['A', 'E', 'I', 'O'])
    if method_id == 'B':
        return random.choice(['E', 'I'])
    if method_id == 'C':
        return 'A'
    return 'A'

def make_sentence_for_method(vocab: List[str], method_id: str, neg_prefix: str) -> str:
    for _ in range(80):
        S, P = _pick_SP(vocab)
        form = _rand_form_for_method(method_id)
        s = _render_sentence(form, S, P)
        if _apply_method_id(s, method_id, neg_prefix) is not None:
            return s
    S, P = _pick_SP(vocab)
    return _render_sentence('A', S, P)

def make_identification_pair(vocab: List[str], neg_prefix: str) -> Dict[str, str]:
    # Find a premise with a unique single-step method mapping to the target
    for _ in range(3000):
        chosen = random.choice(['A', 'B', 'C'])
        premise = make_sentence_for_method(vocab, chosen, neg_prefix)
        target = _apply_method_id(premise, chosen, neg_prefix)
        if target is None:
            continue
        norm_target = _normalize_no_brackets(target)
        matches = []
        for tag in ['A', 'B', 'C']:
            out = _apply_method_id(premise, tag, neg_prefix)
            if out is not None and _normalize_no_brackets(out) == norm_target:
                matches.append(tag)
        if len(matches) == 1:
            return {'premise': premise, 'target': target, 'label': chosen}
    # Deterministic unique construction fallback will not be used here; rely on A/C applicability
    S, P = _pick_SP(vocab)
    premise = _render_sentence('A', S, P)
    target = _apply_method_id(premise, 'C', neg_prefix)
    return {'premise': premise, 'target': target if target is not None else premise, 'label': 'C'}

def _premise_form_for_sequence(seq: str) -> str:
    # Choose premise form that maximizes applicability probability for the two-step
    if seq == 'AB':
        return random.choice(['A', 'E', 'I', 'O'])
    if seq == 'BA':
        return random.choice(['E', 'I'])
    if seq == 'AC':
        return random.choice(['A', 'E', 'I', 'O'])
    if seq == 'CA':
        return 'A'
    return 'A'

def make_chain_bundle(vocab: List[str], allowed_sequences: List[str], neg_prefix: str) -> Dict[str, str]:
    # Try random sampling
    for _ in range(4000):
        seq = random.choice(allowed_sequences)
        form0 = _premise_form_for_sequence(seq)
        S, P = _pick_SP(vocab)
        premise = _render_sentence(form0, S, P)
        first, second = seq[0], seq[1]
        mid = _apply_method_id(premise, first, neg_prefix)
        if mid is None:
            continue
        target = _apply_method_id(mid, second, neg_prefix)
        if target is None:
            continue
        norm_target = _normalize_no_brackets(target)
        hits = []
        for other in allowed_sequences:
            mid2 = _apply_method_id(premise, other[0], neg_prefix)
            if mid2 is None:
                continue
            out2 = _apply_method_id(mid2, other[1], neg_prefix)
            if out2 is not None and _normalize_no_brackets(out2) == norm_target:
                hits.append(other)
        if len(hits) == 1:
            return {'premise': premise, 'target': target, 'seq': seq}
    # Exhaustive scan on allowed_sequences and many SP candidates
    for seq in allowed_sequences:
        for _ in range(2000):
            form0 = _premise_form_for_sequence(seq)
            S, P = _pick_SP(vocab)
            premise = _render_sentence(form0, S, P)
            mid = _apply_method_id(premise, seq[0], neg_prefix)
            if mid is None:
                continue
            target = _apply_method_id(mid, seq[1], neg_prefix)
            if target is None:
                continue
            norm_target = _normalize_no_brackets(target)
            hits = []
            for other in allowed_sequences:
                tmp = _apply_method_id(premise, other[0], neg_prefix)
                if tmp is None:
                    continue
                out2 = _apply_method_id(tmp, other[1], neg_prefix)
                if out2 is not None and _normalize_no_brackets(out2) == norm_target:
                    hits.append(other)
            if len(hits) == 1:
                return {'premise': premise, 'target': target, 'seq': seq}
    # As a last resort, raise to trigger regen
    raise ValueError('Failed to build unique two-step chain')

def _premise_form_for_three(seq3: str) -> str:
    # heuristic to increase applicability: ensure first step can act
    first = seq3[0]
    if first == 'A':
        return random.choice(['A', 'E', 'I', 'O'])
    if first == 'B':
        return random.choice(['E', 'I'])
    if first == 'C':
        return 'A'
    return 'A'

def make_chain3_bundle(vocab: List[str], allowed_sequences: List[str], allowed_three_sequences: List[str], neg_prefix: str) -> Dict[str, str]:
    # Random search for uniqueness among allowed_three_sequences
    if not allowed_three_sequences:
        allowed_three_sequences = [allowed_sequences[0] + 'A'] if allowed_sequences else ['CAA']
    for _ in range(6000):
        seq3 = random.choice(allowed_three_sequences)
        S, P = _pick_SP(vocab)
        form0 = _premise_form_for_three(seq3)
        premise = _render_sentence(form0, S, P)
        cur = _apply_method_id(premise, seq3[0], neg_prefix)
        if cur is None:
            continue
        cur = _apply_method_id(cur, seq3[1], neg_prefix)
        if cur is None:
            continue
        target = _apply_method_id(cur, seq3[2], neg_prefix)
        if target is None:
            continue
        norm_target = _normalize_no_brackets(target)
        hits = []
        for other in allowed_three_sequences:
            tmp = _apply_method_id(premise, other[0], neg_prefix)
            if tmp is None:
                continue
            tmp = _apply_method_id(tmp, other[1], neg_prefix)
            if tmp is None:
                continue
            out2 = _apply_method_id(tmp, other[2], neg_prefix)
            if out2 is not None and _normalize_no_brackets(out2) == norm_target:
                hits.append(other)
        if len(hits) == 1:
            return {'premise': premise, 'target': target, 'seq3': seq3}
    # Exhaustive on allowed_three_sequences
    for seq3 in allowed_three_sequences:
        for _ in range(3000):
            S, P = _pick_SP(vocab)
            form0 = _premise_form_for_three(seq3)
            premise = _render_sentence(form0, S, P)
            c1 = _apply_method_id(premise, seq3[0], neg_prefix)
            if c1 is None:
                continue
            c2 = _apply_method_id(c1, seq3[1], neg_prefix)
            if c2 is None:
                continue
            target = _apply_method_id(c2, seq3[2], neg_prefix)
            if target is None:
                continue
            norm_target = _normalize_no_brackets(target)
            hits = []
            for other in allowed_three_sequences:
                t1 = _apply_method_id(premise, other[0], neg_prefix)
                if t1 is None:
                    continue
                t2 = _apply_method_id(t1, other[1], neg_prefix)
                if t2 is None:
                    continue
                out2 = _apply_method_id(t2, other[2], neg_prefix)
                if out2 is not None and _normalize_no_brackets(out2) == norm_target:
                    hits.append(other)
            if len(hits) == 1:
                return {'premise': premise, 'target': target, 'seq3': seq3}
    raise ValueError('Failed to build unique three-step chain')

def two_step_from_inference(premise: str, target: str, allowed_sequences: List[str], neg_prefix: str) -> str:
    norm_target = _normalize_no_brackets(target)
    answers = []
    for seq in allowed_sequences:
        mid = _apply_method_id(premise, seq[0], neg_prefix)
        if mid is None:
            continue
        out = _apply_method_id(mid, seq[1], neg_prefix)
        if out is not None and _normalize_no_brackets(out) == norm_target:
            answers.append(seq)
    if len(answers) == 1:
        return f'[[{answers[0]}]]'
    return '[[UNKNOWN]]'

def three_step_from_inference(premise: str, target: str, allowed_three_sequences: List[str], neg_prefix: str) -> str:
    norm_target = _normalize_no_brackets(target)
    answers = []
    for seq3 in allowed_three_sequences:
        cur = _apply_method_id(premise, seq3[0], neg_prefix)
        if cur is None:
            continue
        cur = _apply_method_id(cur, seq3[1], neg_prefix)
        if cur is None:
            continue
        out = _apply_method_id(cur, seq3[2], neg_prefix)
        if out is not None and _normalize_no_brackets(out) == norm_target:
            answers.append(seq3)
    if len(answers) == 1:
        return f'[[{answers[0]}]]'
    return '[[UNKNOWN]]'

def make_unify_bundle(vocab: List[str], neg_prefix: str) -> Dict[str, str]:
    # Find two different premises and a unique pair of methods (m1, m2) s.t. apply(m1, pa) == apply(m2, pb)
    methods = ['A', 'B', 'C']
    for _ in range(1000):
        pa = make_sentence_for_method(vocab, random.choice(methods), neg_prefix)
        for _j in range(50):
            pb = make_sentence_for_method(vocab, random.choice(methods), neg_prefix)
            if _normalize_no_brackets(pa) == _normalize_no_brackets(pb):
                continue  # avoid identical premises to reduce triviality
            hits: List[Tuple[str, str, str]] = []
            for m1 in methods:
                out1 = _apply_method_id(pa, m1, neg_prefix)
                if out1 is None:
                    continue
                for m2 in methods:
                    out2 = _apply_method_id(pb, m2, neg_prefix)
                    if out2 is None:
                        continue
                    if _normalize_no_brackets(out1) == _normalize_no_brackets(out2):
                        hits.append((m1, m2, out1))
            if len(hits) == 1:
                m1, m2, tgt = hits[0]
                return {'premise_a': pa, 'premise_b': pb, 'target': tgt, 'pair': m1 + ',' + m2}
    # Construct a guaranteed-equality pair and enforce uniqueness
    # pa: All S are P; pb: No non-P are S; then C(pa) == A(pb) == All non-P are non-S.
    for _ in range(500):
        S, P = _pick_SP(vocab)
        pa = _render_sentence('A', S, P)
        pb = _render_sentence('E', _nonify(P, neg_prefix), S)
        out1 = _apply_method_id(pa, 'C', neg_prefix)
        out2 = _apply_method_id(pb, 'A', neg_prefix)
        if out1 is None or out2 is None:
            continue
        if _normalize_no_brackets(out1) != _normalize_no_brackets(out2):
            continue
        target = out1
        norm_target = _normalize_no_brackets(target)
        hits: List[Tuple[str, str]] = []
        for m1 in methods:
            o1 = _apply_method_id(pa, m1, neg_prefix)
            if o1 is None:
                continue
            for m2 in methods:
                o2 = _apply_method_id(pb, m2, neg_prefix)
                if o2 is None:
                    continue
                if _normalize_no_brackets(o1) == norm_target and _normalize_no_brackets(o2) == norm_target:
                    hits.append((m1, m2))
        if len(hits) == 1:
            m1, m2 = hits[0]
            return {'premise_a': pa, 'premise_b': pb, 'target': target, 'pair': m1 + ',' + m2}
    # If still not unique due to pathological vocabulary, fall back to the last constructed pair while ensuring consistency
    # Choose deterministic S,P to keep stability
    S, P = _pick_SP(vocab)
    pa = _render_sentence('A', S, P)
    pb = _render_sentence('E', _nonify(P, neg_prefix), S)
    out1 = _apply_method_id(pa, 'C', neg_prefix)
    out2 = _apply_method_id(pb, 'A', neg_prefix)
    target = out1 if out1 is not None else out2 if out2 is not None else pa
    return {'premise_a': pa, 'premise_b': pb, 'target': target, 'pair': 'C,A'}

def pair_method_unify(premise_a: str, premise_b: str, target: str, neg_prefix: str) -> str:
    norm_target = _normalize_no_brackets(target)
    methods = ['A', 'B', 'C']
    answers = []
    for m1 in methods:
        out1 = _apply_method_id(premise_a, m1, neg_prefix)
        if out1 is None:
            continue
        for m2 in methods:
            out2 = _apply_method_id(premise_b, m2, neg_prefix)
            if out2 is None:
                continue
            if _normalize_no_brackets(out1) == norm_target and _normalize_no_brackets(out2) == norm_target:
                answers.append((m1, m2))
    if len(answers) == 1:
        m1, m2 = answers[0]
        return f'[[{m1},{m2}]]'
    return '[[UNKNOWN]]'